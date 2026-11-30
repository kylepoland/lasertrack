"""Command line: `lasertrack <command>`. Run `lasertrack -h` for the list."""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
from pathlib import Path

from . import config


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="lasertrack")
    ap.add_argument("-v", "--verbose", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("run", help="run the daemon (normally started by systemd)")
    sub.add_parser("plex-login", help="link this box to Plex with a plex.tv/link code")
    sub.add_parser("plex-check", help="connect to Plex and list libraries")

    p = sub.add_parser("probe", help="classify media files by how well the Pi can play them")
    p.add_argument("roots", nargs="*", help="folders to scan (default: media_root)")
    p.add_argument("-o", "--out", default="~/lasertrack-probe.csv")
    p.add_argument("-j", "--workers", type=int, default=4)
    p.add_argument("--limit", type=int)

    b = sub.add_parser("bench", help="play sample files and count dropped frames")
    b.add_argument("files", nargs="*")
    b.add_argument("--from", dest="probe_csv", help="pick samples from a probe CSV")
    b.add_argument("--per-group", type=int, default=2)
    b.add_argument("--seconds", type=float, default=60)
    b.add_argument("--hwdec", default="auto-safe,v4l2m2m-copy,drm,no", help="comma list of mpv hwdec values to try")
    b.add_argument("--mpv", default="", help='extra mpv options for every run, e.g. "profile=fast,vo=dmabuf-wayland"')
    b.add_argument("--group", action="append", help="only bench this probe group (repeatable)")
    b.add_argument("-o", "--out", default="~/lasertrack-bench.csv")

    f = sub.add_parser("fs42-setup", help="symlink test channels into FieldStation42 and build schedules")
    f.add_argument("--no-build", action="store_true", help="only write links and confs")
    f.add_argument("--all", action="store_true", help="rebuild every channel, changed or not")
    f.add_argument("--dry-run", action="store_true", help="print what would be rebuilt and why; change nothing")
    f.add_argument("--randomize", action="store_true", help="start every in-order channel at a random episode")

    n = sub.add_parser("nfc-test", help="print tag UIDs as they are read (stop the daemon first)")
    n.add_argument("--seconds", type=float, default=0, help="0 = until Ctrl-C")

    args = ap.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    cfg = config.load()

    if args.cmd == "run":
        from .daemon import Daemon

        Daemon(cfg).run()

    elif args.cmd == "plex-login":
        from .plex import login_with_pin

        login_with_pin()

    elif args.cmd == "plex-check":
        from .plex import connect

        server = connect(cfg.plex)
        print(f"Server: {server.friendlyName} ({server.version}) at {server._baseurl}")
        for s in server.library.sections():
            print(f"  {s.type:<8} {s.title}  ({s.totalSize} items)")

    elif args.cmd == "probe":
        from .probe import run

        roots = [Path(r) for r in args.roots] or [Path(cfg.media_root)]
        run(roots, Path(args.out).expanduser(), args.workers, args.limit)

    elif args.cmd == "bench":
        from .bench import run

        run(
            args.files,
            Path(args.probe_csv).expanduser() if args.probe_csv else None,
            args.per_group,
            args.seconds,
            args.hwdec.split(","),
            cfg.fs42.service,
            Path(args.out).expanduser(),
            args.mpv,
            args.group,
        )

    elif args.cmd == "fs42-setup":
        from .fs42 import setup_channels

        if not cfg.channels:
            sys.exit("No [[channels]] in config.toml.")
        from . import fs42_db
        from .fs42 import (
            configure_main,
            is_active,
            rebuild_changed,
            remove_stale_channels,
            stale_channels,
        )

        db = cfg.fs42.path / fs42_db.DB_NAME
        py = str(cfg.fs42.path / "env" / "bin" / "python3")

        def fs42(*a: str) -> None:
            subprocess.run([py, "station_42.py", *a], cwd=cfg.fs42.path, check=True)

        if args.dry_run:
            import tempfile

            for name in stale_channels(cfg):
                print(f"{name}: would be removed")
            with tempfile.TemporaryDirectory() as tmp:
                results = setup_channels(cfg, build_root=Path(tmp))
                rebuild_changed(cfg, results, fs42, force_all=args.all, dry=True, randomize=args.randomize)
            print("Dry run: nothing was changed.")
            return
        removed = remove_stale_channels(cfg)
        for name in removed:
            fs42_db.drop_station(db, name)
            print(f"removed channel {name}")
        results = setup_channels(cfg)
        configure_main(cfg.fs42.path)
        if not args.no_build:
            from .fs42 import start, stop

            # A running FS42 player rebuilds any schedule it finds missing,
            # from the confs it loaded at start (the old ones), racing our
            # rebuild. So it is stopped before FS42's first command (the
            # screen is black meanwhile) and started again afterwards; it
            # reads the new confs and schedules when it starts.
            was_active = is_active(cfg.fs42.service)
            paused = False

            def fs42_paused(*a: str) -> None:
                nonlocal paused
                if was_active and not paused:
                    stop(cfg.fs42.service)
                    paused = True
                    print(f"stopped {cfg.fs42.service} during the rebuild")
                fs42(*a)

            try:
                rebuild_changed(cfg, results, fs42_paused, force_all=args.all, randomize=args.randomize)
            finally:
                if paused:
                    start(cfg.fs42.service)
                    print(f"started {cfg.fs42.service}")
                elif removed and was_active:
                    subprocess.run(["systemctl", "--user", "restart", cfg.fs42.service], check=False)
                    print(f"restarted {cfg.fs42.service}")

    elif args.cmd == "nfc-test":
        import time

        from .nfc import PresenceTracker, Rc522, format_uid

        r = Rc522(cfg.nfc.spi_bus, cfg.nfc.spi_device, cfg.nfc.reset_gpio, cfg.nfc.rx_gain)
        tracker = PresenceTracker(cfg.nfc.remove_after_s)
        print("Hold a tag to the reader (Ctrl-C to stop).")
        end = time.monotonic() + args.seconds if args.seconds else None
        # Count single reads (no retry) too, to see the reader's raw miss rate.
        first_ok = first_miss = 0
        try:
            while end is None or time.monotonic() < end:
                raw = r.read_uid()
                if tracker.current is not None:
                    first_ok += raw is not None
                    first_miss += raw is None
                if raw is None:
                    r.antenna_cycle()
                    raw = r.read_uid()
                ev = tracker.update(format_uid(raw) if raw else None)
                if ev:
                    print(ev[0], ev[1] or "")
                time.sleep(cfg.nfc.poll_interval_s)
        except KeyboardInterrupt:
            pass
        finally:
            r.close()
        n = first_ok + first_miss
        if n:
            print(f"While a tag was present: first-try reads {first_ok}/{n} "
                  f"({100 * first_ok / n:.0f}%); with retry, misses {tracker.misses}")


if __name__ == "__main__":
    main()
