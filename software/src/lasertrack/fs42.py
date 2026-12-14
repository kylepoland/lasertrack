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
from dataclasses import dataclass, field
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


BLACK_IMAGE = "runtime/lt_black.png"  # made by configure_main; the standby image
# Off air: FS42 loops this clip to fill each off-air hour. Not off_air_image:
# FS42 (b555e2d) stores that one unwrapped and its catalog build fails
# ("'CatalogEntry' object is not iterable"), then scheduling exits.
BLACK_VIDEO = "runtime/lt_black_300s.mp4"


def on_air_hours(blackout: list[int]) -> list[int]:
    """Hours of the day with programming; [22, 7] -> 7..21."""
    if not blackout:
        return list(range(24))
    start, end = blackout
    off = {h % 24 for h in range(start, start + (end - start) % 24)}
    return [h for h in range(24) if h not in off]


def channel_conf(
    name: str,
    number: int,
    content_dir: str,
    tags: list[str],
    play: str = "rotate",
    spot_s: int = 0,
    blackout: list[int] | None = None,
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

    blackout [start, end]: those hours get no slot. FS42 treats an hour
    without a slot as off air and loops off_air_video (black, silent) until
    the next hour; an item started before the blackout plays to its end.
    """
    slot: dict = {}
    if play == "in_order":
        slot["sequence"] = "lt_in_order"
    if spot_s:
        slot["end_bump"] = f"{BUMP_TAG}/lt_ident_{spot_s:02d}s.mp4"
    hours = {str(h): {"tags": tags[h % len(tags)], **slot} for h in on_air_hours(blackout or [])}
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
    if blackout:
        conf["off_air_video"] = BLACK_VIDEO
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
    black = fs42_dir / BLACK_IMAGE
    if not black.exists():
        black.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=720x480",
             "-frames:v", "1", str(black)],
            check=True,
        )
    video = fs42_dir / BLACK_VIDEO
    if not video.exists():
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=720x480:r=30000/1001",
             "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "300",
             "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
             str(video)],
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


def _link_folder(dst: Path, src: Path, exclude: list[str], include: list[str] | None = None) -> list[str]:
    """dst -> src, or, if include is given or any of src's entries are
    excluded, a folder of links to the entries kept: those matching an
    include prefix (all, if include is empty) and no exclude prefix.
    Returns one prefix per entry it matched, so a prefix matching two
    entries shows up twice."""
    if not src.is_dir():
        raise FileNotFoundError(f"{src} not found (is the share mounted?)")
    include = include or []
    children = sorted(c for c in src.iterdir() if not c.name.startswith("."))
    matched = [p for c in children for p in exclude + include if c.name.startswith(p)]
    if not matched and not include:
        dst.symlink_to(src, target_is_directory=True)
        return []
    dst.mkdir()
    for c in children:
        wanted = not include or any(c.name.startswith(p) for p in include)
        if wanted and not any(c.name.startswith(e) for e in exclude):
            (dst / c.name).symlink_to(c, target_is_directory=c.is_dir())
    return matched


PENDING = ".lt_rebuild_pending"  # in a channel's catalog folder
VIDEO_EXTS = {".mp4", ".mpg", ".mpeg", ".avi", ".mov", ".mkv", ".ts", ".m4v", ".webm", ".wmv"}  # FS42's list


@dataclass
class ChannelSetup:
    name: str
    conf_path: Path
    chan_dir: Path
    play: str
    spot_s: int
    blackout: list[int] = field(default_factory=list)
    # Why the channel needs a rebuild; empty = its settings and links are as
    # they were (the share's files are compared later, against FS42's catalog).
    reasons: list[str] = field(default_factory=list)


def _link_layout(chan_dir: Path) -> dict[str, str]:
    """Every link under a channel folder (bump folder aside) and its target."""
    layout = {}
    if not chan_dir.is_dir():
        return layout
    for root, dirs, files in os.walk(chan_dir):
        dirs[:] = [d for d in dirs if not (root == str(chan_dir) and d == BUMP_TAG)]
        for n in dirs + files:
            p = Path(root) / n
            if p.is_symlink():
                layout[str(p.relative_to(chan_dir))] = os.readlink(p)
    return layout


def channel_media(chan_dir: Path) -> set[str]:
    """Real paths of the video files a channel can play (idents excluded)."""
    found = set()
    for root, dirs, files in os.walk(chan_dir, followlinks=True):
        dirs[:] = [d for d in dirs if not d.startswith(".") and not (root == str(chan_dir) and d == BUMP_TAG)]
        for f in files:
            if not f.startswith(".") and Path(f).suffix.lower() in VIDEO_EXTS:
                found.add(os.path.realpath(Path(root) / f))
    return found


def setup_channels(cfg: Config, build_root: Path | None = None) -> list[ChannelSetup]:
    """Make catalog folders of symlinks into the read-only share, and confs.

    rotate: catalog/<slug>/<tag> -> /mnt/media/<folder>, one tag per folder.
    shuffle / in_order: catalog/<slug>/shows/NN <folder> -> /mnt/media/<folder>,
    numbered so path order is the order listed. FS42 reads through the links;
    the mount is read-only, so nothing FS42 does can change the media.

    Each result says whether the conf or the links changed since last time.
    With build_root (a dry run), the links go under build_root/<slug>
    instead and no conf, ident or FS42 folder is written.
    """
    dry = build_root is not None
    fs42_dir = cfg.fs42.path
    media = Path(cfg.media_root)
    results = []
    for ch in cfg.channels:
        slug = _slug(ch.name)
        live_dir = fs42_dir / "catalog" / slug
        chan_dir = build_root / slug if dry else live_dir
        conf_path = fs42_dir / "confs" / f"{slug}.json"
        old_conf = json.loads(conf_path.read_text()) if conf_path.exists() else None
        old_links = _link_layout(live_dir)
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
        chan_dir.mkdir(parents=True, exist_ok=True)
        for old in chan_dir.iterdir():
            if old.name not in (BUMP_TAG, PENDING):
                _clear_links(old)
        if pooled:
            (chan_dir / POOL_TAG).mkdir()
        used = []
        for rel, target in links:
            used += _link_folder(chan_dir / rel, target, ch.exclude, ch.include)
        for kind, prefixes in (("exclude", ch.exclude), ("include", ch.include)):
            for e in prefixes:
                if used.count(e) != 1:
                    raise ValueError(f"{ch.name}: {kind} {e!r} matched {used.count(e)} entries, not 1")
        if not dry:
            make_bumps(chan_dir / BUMP_TAG, ch.name, ch.number)
        conf = channel_conf(ch.name, ch.number, f"catalog/{slug}", tags, ch.play, ch.spot_s, ch.blackout)
        if not dry:
            conf_path.parent.mkdir(parents=True, exist_ok=True)
            conf_path.write_text(json.dumps(conf, indent=2))
        r = ChannelSetup(ch.name, conf_path, chan_dir, ch.play, ch.spot_s, list(ch.blackout))
        if (live_dir / PENDING).exists():
            r.reasons.append("not rebuilt since an earlier change")
        if old_conf is None:
            r.reasons.append("new channel")
        else:
            if old_conf != conf:
                r.reasons.append("settings changed")
            if old_links != _link_layout(chan_dir):
                r.reasons.append("folders or exclusions changed")
        if r.reasons and not dry:
            # Cleared once FS42 has rebuilt the channel, so a failed or
            # skipped (--no-build) rebuild is caught by the next run.
            (live_dir / PENDING).write_text(", ".join(r.reasons) + "\n")
        results.append(r)
    return results


def stale_channels(cfg: Config) -> list[str]:
    """Names of lt_* channels in FS42's confs that config.toml no longer lists."""
    keep = {_slug(ch.name) for ch in cfg.channels}
    confs = sorted((cfg.fs42.path / "confs").glob("lt_*.json"))
    return [json.loads(c.read_text())["station_conf"]["network_name"] for c in confs if c.stem not in keep]


def remove_stale_channels(cfg: Config) -> list[str]:
    """Delete lt_* channels no longer in config.toml: the conf, the catalog
    links and the generated idents. Nothing on the share is touched.
    Returns the removed channels' names."""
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
            (chan_dir / PENDING).unlink(missing_ok=True)
            _clear_links(chan_dir)
        removed.append(json.loads(conf.read_text())["station_conf"]["network_name"])
        conf.unlink()
    return removed


def rebuild_changed(
    cfg: Config,
    results: list[ChannelSetup],
    run,
    force_all: bool = False,
    dry: bool = False,
    randomize: bool = False,
    log=print,
) -> list[str]:
    """Rebuild the catalog and schedule of each channel that changed, keeping
    its place. `run(*args)` runs FS42's station_42.py. Returns the rebuilt
    channels' names.

    Changed: new, settings, links, or the share's files differ from FS42's
    catalog (a film or episode added or removed). For each:
      1. note what is on now and every file's play count;
      2. --rebuild_catalog (FS42 also deletes the schedule; it winds the
         sequence back to the item on at midnight);
      3. put the play counts back; for an in-order channel, set the sequence
         so the new schedule, which starts at midnight, is on that item now;
      4. --add_week.
    Unchanged channels keep their schedule, position and play counts.

    randomize: also rebuild every in-order channel and start each at a
    random episode instead (a one-off, so they don't all look in step).
    """
    import datetime as dt

    from . import fs42_db

    db = cfg.fs42.path / fs42_db.DB_NAME
    for r in results:
        if not r.reasons:
            on_disk = channel_media(r.chan_dir)
            catalogued = fs42_db.catalog_realpaths(db, r.name)
            added, gone = len(on_disk - catalogued), len(catalogued - on_disk)
            if added or gone:
                r.reasons.append(f"files on the share changed (+{added} -{gone})")
        if force_all and not r.reasons:
            r.reasons.append("--all")
        if randomize and r.play == "in_order" and r.spot_s:
            r.reasons.append("--randomize")
    todo = [r for r in results if r.reasons]
    for r in results:
        log(f"{r.name}: {'rebuild (' + ', '.join(r.reasons) + ')' if r.reasons else 'unchanged, left as it is'}")
    if not todo or dry:
        return [r.name for r in todo]
    now = dt.datetime.now()
    snaps = {r.name: fs42_db.snapshot(db, r.name, now) for r in todo}
    names = [r.name for r in todo]
    run("--rebuild_catalog", *names)
    now = dt.datetime.now()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    for r in todo:
        snap = snaps[r.name]
        fs42_db.restore_counts(db, snap)
        if r.play == "in_order" and r.spot_s:
            import random

            spot = fs42_db.spot_duration(db, r.name, r.spot_s)
            hours = set(on_air_hours(r.blackout))
            first = fs42_db.set_sequence_start(
                db, snap, now, midnight, spot, hours, rng=random.Random() if randomize else None
            )
            if first:
                was = snap.now_realpath or snap.next_realpath
                why = "random start" if randomize else f"was {'on' if snap.now_realpath else 'due'}: {Path(was).name}"
                log(f"{r.name}: {why}; today's schedule starts with {Path(first).name}")
    run("--add_week", *names)
    for r in todo:
        (cfg.fs42.path / "catalog" / _slug(r.name) / PENDING).unlink(missing_ok=True)
    return names
