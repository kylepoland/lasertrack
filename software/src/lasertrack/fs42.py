"""FieldStation42: start/stop its player, and build the test channels.

FS42 runs unmodified (decided 2026-11-18). Its player is a systemd user
service (`fs42.service`, installed by setup_pi.sh). Stopping it quits its mpv
and frees the screen; starting it again tunes to whatever is scheduled now.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import time
from pathlib import Path

from .config import Config

log = logging.getLogger(__name__)

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def _systemctl(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True)


def start(service: str) -> None:
    r = _systemctl("start", service)
    if r.returncode:
        log.error("Could not start %s: %s", service, r.stderr.strip())


def stop(service: str) -> None:
    r = _systemctl("stop", service)  # waits until the process has exited
    if r.returncode:
        log.error("Could not stop %s: %s", service, r.stderr.strip())


def is_active(service: str) -> bool:
    return _systemctl("is-active", "--quiet", service).returncode == 0


def _mpv_get(sock: Path, prop: str):
    import socket

    s = socket.socket(socket.AF_UNIX)
    s.settimeout(1.0)
    try:
        s.connect(str(sock))
        s.sendall((json.dumps({"command": ["get_property", prop]}) + "\n").encode())
        buf = b""
        while b"\n" not in buf:
            chunk = s.recv(4096)
            if not chunk:
                break
            buf += chunk
        for line in buf.split(b"\n"):
            if b'"error"' in line:
                return json.loads(line).get("data")
    except OSError:
        return None
    finally:
        s.close()


def wait_on_screen(fs42_dir: Path, timeout_s: float = 20.0) -> bool:
    """Wait until FS42's mpv window is up and showing video.

    Used on cartridge removal: our player stays on top until this returns,
    so the desktop never shows while FS42 starts.
    """
    sock = fs42_dir / "runtime" / "mpv.socket"
    end = time.monotonic() + timeout_s
    while time.monotonic() < end:
        if _mpv_get(sock, "vo-configured") and _mpv_get(sock, "time-pos") is not None:
            time.sleep(0.3)
            return True
        time.sleep(0.2)
    log.warning("FieldStation42 not on screen after %.0fs", timeout_s)
    return False


BUMP_TAG = "bump"
BUMP_SECONDS = (10, 30, 60)


def make_bumps(folder: Path, name: str, number: int) -> None:
    """Placeholder station-ID clips: colour bars with the channel's name.

    Stored on the Pi's SD card, not the NAS. Replace them with real bumps or
    commercials later; FS42 picks up whatever video is in the folder.
    """
    folder.mkdir(parents=True, exist_ok=True)
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    label = f"{name.upper()}   CH {number:02d}".replace(":", "\\:")
    for secs in BUMP_SECONDS:
        out = folder / f"lt_ident_{secs:02d}s.mp4"
        if out.exists():
            continue
        vf = (
            f"drawbox=y=ih*0.38:w=iw:h=ih*0.24:color=black@0.85:t=fill,"
            f"drawtext=fontfile={font}:text='{label}':fontcolor=white:fontsize=40:"
            f"x=(w-text_w)/2:y=(h-text_h)/2"
        )
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y",
             "-f", "lavfi", "-i", "smptebars=size=720x480:rate=30000/1001",
             "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", str(secs), "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out)],
            check=True,
        )


POOL_TAG = "shows"  # the one tag of a "shuffle" or "in_order" channel


def channel_conf(
    name: str, number: int, content_dir: str, tags: list[str], play: str = "rotate", spot_s: int = 0
) -> dict:
    """A 'standard' FS42 channel that plays its tags round the clock.

    Commercial-free: FS42 fills the gap between a show's end and the next
    slot with clips from the `bump` folder (it requires one even for
    commercial-free channels), and with break_strategy "end" all of that
    filler comes after the show, never in the middle of it.

    play "rotate": tags take turns hour by hour. "shuffle": one pooled tag,
    random picks (FS42 favours the least-played). "in_order": one pooled tag
    played as an FS42 sequence: files in path order, looping at the end.

    spot_s > 0: schedule_increment 0 (no half-hour slots) and that ident as
    every slot's end_bump, so each item is followed by exactly one spot.
    """
    slot: dict = {}
    if play == "in_order":
        slot["sequence"] = "lt_in_order"
    if spot_s:
        slot["end_bump"] = f"{BUMP_TAG}/lt_ident_{spot_s:02d}s.mp4"
    hours = {str(h): {"tags": tags[h % len(tags)], **slot} for h in range(24)}
    conf = {
        "network_name": name,
        "channel_number": number,
        "content_dir": content_dir,
        "commercial_free": True,
        "break_strategy": "end",
        "bump_dir": BUMP_TAG,
        "commercial_dir": "commercial",
    }
    if spot_s:
        conf["schedule_increment"] = 0
    for day in DAYS:
        conf[day] = dict(hours)
    return {"station_conf": conf}


def configure_main(fs42_dir: Path) -> Path:
    """Settings in FS42's main_config.json (its api_key is left alone).

    - standby_image: black instead of the FS42 logo, shown while the player
      starts; with the daemon's handover the logo would otherwise flash up
      every time a cartridge is removed.
    - schedule_agent: extend schedules a week at a time when a day is left;
      --add_week alone built only ~3.5 days.
    """
    black = fs42_dir / "runtime" / "lt_black.png"
    if not black.exists():
        black.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=720x480",
             "-frames:v", "1", str(black)],
            check=True,
        )
    path = fs42_dir / "confs" / "main_config.json"
    conf = json.loads(path.read_text()) if path.exists() else {}
    conf["standby_image"] = "runtime/lt_black.png"
    conf.setdefault("schedule_agent", {"trigger_add_at": "day", "amount_to_add": "week"})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(conf, indent=2))
    return path


def _slug(name: str) -> str:
    # lt_ prefix marks folders/confs LaserTrack made, so they're easy to find.
    slug = "".join(c if c.isalnum() else "_" for c in name.lower())
    return slug if slug.startswith("lt_") else "lt_" + slug


def _clear_links(path: Path) -> None:
    """Remove a symlink, or a folder holding only symlinks and folders.

    Only links are unlinked (never what they point to); a real file inside
    makes rmdir fail loudly rather than be deleted.
    """
    if path.is_symlink():
        path.unlink()
        return
    if not path.exists():
        return
    for root, dirs, files in os.walk(path, topdown=False):
        for n in files + dirs:
            p = Path(root) / n
            if p.is_symlink():
                p.unlink()
            elif p.is_dir():
                p.rmdir()
            else:
                raise RuntimeError(f"{p} is a real file; not removing it")
    path.rmdir()


def _link_folder(dst: Path, src: Path, exclude: list[str]) -> list[str]:
    """dst -> src, or, if any of src's entries are excluded, a folder of links
    to the rest. Returns the exclude prefixes that matched here."""
    if not src.is_dir():
        raise FileNotFoundError(f"{src} not found (is the share mounted?)")
    children = sorted(c for c in src.iterdir() if not c.name.startswith("."))
    used = [e for e in exclude if any(c.name.startswith(e) for c in children)]
    if not used:
        dst.symlink_to(src, target_is_directory=True)
        return []
    dst.mkdir()
    for c in children:
        if not any(c.name.startswith(e) for e in exclude):
            (dst / c.name).symlink_to(c, target_is_directory=c.is_dir())
    return used


def setup_channels(cfg: Config, dry_run: bool = False) -> list[Path]:
    """Make catalog folders of symlinks into the read-only share, and confs.

    rotate: catalog/<slug>/<tag> -> /mnt/media/<folder>, one tag per folder.
    shuffle / in_order: catalog/<slug>/shows/NN <folder> -> /mnt/media/<folder>,
    numbered so path order is the order listed. FS42 reads through the links;
    the mount is read-only, so nothing FS42 does can change the media.
    """
    fs42_dir = cfg.fs42.path
    media = Path(cfg.media_root)
    written = []
    for ch in cfg.channels:
        slug = _slug(ch.name)
        chan_dir = fs42_dir / "catalog" / slug
        pooled = ch.play != "rotate"
        tags = [POOL_TAG] if pooled else []
        links = []
        for i, folder in enumerate(ch.folders):
            if pooled:
                links.append((Path(POOL_TAG) / f"{i + 1:02d} {Path(folder).name}", media / folder))
            else:
                tag = "".join(c if c.isalnum() else "_" for c in Path(folder).name.lower())
                tags.append(tag)
                links.append((Path(tag), media / folder))
        if not dry_run:
            chan_dir.mkdir(parents=True, exist_ok=True)
            for old in chan_dir.iterdir():
                if old.name != BUMP_TAG:
                    _clear_links(old)
            if pooled:
                (chan_dir / POOL_TAG).mkdir()
            used = []
            for rel, target in links:
                used += _link_folder(chan_dir / rel, target, ch.exclude)
            for e in ch.exclude:
                if used.count(e) != 1:
                    raise ValueError(f"{ch.name}: exclude {e!r} matched {used.count(e)} folders, not 1")
            make_bumps(chan_dir / BUMP_TAG, ch.name, ch.number)
        conf_path = fs42_dir / "confs" / f"{slug}.json"
        conf = channel_conf(ch.name, ch.number, f"catalog/{slug}", tags, ch.play, ch.spot_s)
        if not dry_run:
            conf_path.parent.mkdir(parents=True, exist_ok=True)
            conf_path.write_text(json.dumps(conf, indent=2))
        written.append(conf_path)
    return written


def remove_stale_channels(cfg: Config) -> list[Path]:
    """Delete lt_* channels no longer in config.toml: the conf, the catalog
    links and the generated idents. Nothing on the share is touched."""
    fs42_dir = cfg.fs42.path
    keep = {_slug(ch.name) for ch in cfg.channels}
    removed = []
    for conf in sorted((fs42_dir / "confs").glob("lt_*.json")):
        slug = conf.stem
        if slug in keep:
            continue
        chan_dir = fs42_dir / "catalog" / slug
        if chan_dir.is_dir():
            for ident in (chan_dir / BUMP_TAG).glob("lt_ident_*.mp4"):
                ident.unlink()
            _clear_links(chan_dir)
        conf.unlink()
        removed.append(conf)
    return removed
