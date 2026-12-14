"""Settings, read from ~/.config/lasertrack/config.toml.

Every key has a default here, so the file only needs what differs. Secrets
(the Plex token, the SMB password) are never in this file: the token lives in
its own 0600 file next to it, the SMB password in /etc/lasertrack.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("LASERTRACK_CONFIG_DIR", "~/.config/lasertrack")).expanduser()
DATA_DIR = Path(os.environ.get("LASERTRACK_DATA_DIR", "~/.local/share/lasertrack")).expanduser()
CONFIG_FILE = CONFIG_DIR / "config.toml"
PLEX_TOKEN_FILE = CONFIG_DIR / "plex_token"


@dataclass
class PlexConfig:
    server_name: str = "Blockbuster"
    # Optional direct URL (e.g. "http://192.168.1.x:32400"). Empty = find the
    # server through the plex.tv account, which also works if its IP changes.
    url: str = ""
    # Composite (CRT): ask Plex to transcode down. The NAS has hardware
    # transcoding, and the Pi then never decodes a Blu-ray stream itself.
    composite_resolution: str = "720x480"
    composite_bitrate_kbps: int = 2000
    # HDMI: "direct" plays the original file; "transcode" uses the values below
    # (useful on Wi-Fi, where 40 Mbps peaks may stutter).
    hdmi_mode: str = "direct"
    hdmi_resolution: str = "1920x1080"
    hdmi_bitrate_kbps: int = 12000
    progress_interval_s: float = 10.0


@dataclass
class NfcConfig:
    reader: str = "rc522"  # "rc522" or "sim" (web page only, no hardware)
    spi_bus: int = 0
    spi_device: int = 0  # CE0; the LCD will take CE1 later
    reset_gpio: int = 25
    poll_interval_s: float = 0.15
    # Seconds without a good read before the cartridge counts as removed. A
    # seated tag misses the odd read; 1 s rides through that and still feels
    # immediate when the cartridge is pulled.
    remove_after_s: float = 1.0
    # Receiver gain 0-7 (7 = 48 dB, the maximum). Raise if reads through the
    # cartridge shell are flaky.
    rx_gain: int = 7


@dataclass
class WebConfig:
    # "" binds one IPv4 and one IPv6 socket. "0.0.0.0" is IPv4 only, so
    # phones that try lasertrack.local's IPv6 address first fail; "::" is
    # IPv6 only, because asyncio sets IPV6_V6ONLY on it.
    host: str = ""
    port: int = 8080


@dataclass
class Fs42Config:
    dir: str = "~/FieldStation42"
    service: str = "fs42.service"

    @property
    def path(self) -> Path:
        return Path(self.dir).expanduser()


@dataclass
class ChannelConfig:
    """One FieldStation42 test channel built by `lasertrack fs42-setup`."""

    name: str
    number: int
    # Folders under media_root (a show's folder, Movies, or one movie's folder).
    folders: list[str]
    # How the folders play:
    #   "rotate"   each folder is its own tag; tags take turns hour by hour.
    #   "shuffle"  all folders pooled; random episodes, least-played first.
    #   "in_order" all folders pooled in the order listed, every file in
    #              path order (S01E01, S01E02, ...), looping at the end.
    play: str = "rotate"
    # Entries inside a folder to leave out, by the start of their name
    # ("A Christmas Story" matches "A Christmas Story (1983) {tmdb-850}").
    exclude: list[str] = field(default_factory=list)
    # If set, only these entries of the folders play (same matching). Each
    # include and exclude must match exactly one entry, so a typo or a
    # renamed film fails loudly instead of silently dropping out.
    include: list[str] = field(default_factory=list)
    # 0: FS42's usual half-hour slots, the gap after each item filled with
    # idents. 10, 30 or 60: no slots; exactly one ident of that length after
    # each item, then the next one starts.
    spot_s: int = 0
    # [start, end] hours: off air from start:00 to end:00 (black screen). An
    # item that starts before start:00 still plays to the end; the next one
    # starts at end:00. [] = on all day.
    blackout: list[int] = field(default_factory=list)


@dataclass
class Config:
    output: str = "composite"  # "composite" or "hdmi"; must match the boot config
    media_root: str = "/mnt/media"  # read-only CIFS mount of //NAS/storage/media
    plex: PlexConfig = field(default_factory=PlexConfig)
    nfc: NfcConfig = field(default_factory=NfcConfig)
    web: WebConfig = field(default_factory=WebConfig)
    fs42: Fs42Config = field(default_factory=Fs42Config)
    channels: list[ChannelConfig] = field(default_factory=list)


def _fill(cls, data: dict):
    known = {f for f in cls.__dataclass_fields__}
    unknown = set(data) - known
    if unknown:
        raise ValueError(f"Unknown keys in [{cls.__name__}]: {sorted(unknown)}")
    return cls(**data)


def load(path: Path = CONFIG_FILE) -> Config:
    raw: dict = {}
    if path.exists():
        with path.open("rb") as f:
            raw = tomllib.load(f)
    cfg = Config(
        output=raw.get("output", "composite"),
        media_root=raw.get("media_root", "/mnt/media"),
        plex=_fill(PlexConfig, raw.get("plex", {})),
        nfc=_fill(NfcConfig, raw.get("nfc", {})),
        web=_fill(WebConfig, raw.get("web", {})),
        fs42=_fill(Fs42Config, raw.get("fs42", {})),
        channels=[_fill(ChannelConfig, c) for c in raw.get("channels", [])],
    )
    if cfg.output not in ("composite", "hdmi"):
        raise ValueError(f"output must be 'composite' or 'hdmi', not {cfg.output!r}")
    if cfg.nfc.reader not in ("rc522", "sim"):
        raise ValueError(f"nfc.reader must be 'rc522' or 'sim', not {cfg.nfc.reader!r}")
    for ch in cfg.channels:
        if ch.play not in ("rotate", "shuffle", "in_order"):
            raise ValueError(f"channel {ch.name!r}: play must be rotate, shuffle or in_order")
        if ch.spot_s not in (0, 10, 30, 60):
            raise ValueError(f"channel {ch.name!r}: spot_s must be 0, 10, 30 or 60")
        if ch.blackout and (
            len(ch.blackout) != 2 or not all(0 <= h <= 23 for h in ch.blackout) or ch.blackout[0] == ch.blackout[1]
        ):
            raise ValueError(f"channel {ch.name!r}: blackout must be [start_hour, end_hour], 0-23, not equal")
    numbers = [ch.number for ch in cfg.channels]
    if len(numbers) != len(set(numbers)):
        raise ValueError(f"two channels share a number: {numbers}")
    return cfg
