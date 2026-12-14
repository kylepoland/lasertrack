"""Rebuilding only changed channels, and keeping their place (fs42_db)."""

import datetime as dt
import sqlite3

from lasertrack import fs42_db
from lasertrack.config import load
from lasertrack.fs42 import PENDING, channel_media, on_air_hours, setup_channels
from lasertrack.fs42_db import Snapshot, choose_start, simulate

SPOT = 30.0


def _cfg(tmp_path, channels: str):
    media = tmp_path / "media"
    for show in ("Show A", "Show B"):
        for ep in range(1, 4):
            d = media / "TV" / show / "Season 01"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{show} - S01E{ep:02d}.mkv").write_text("x")
    f = tmp_path / "config.toml"
    f.write_text(f'media_root = "{media}"\n[fs42]\ndir = "{tmp_path / "fs42"}"\n' + channels)
    return media, f


CH = '[[channels]]\nname = "A"\nnumber = 6\nfolders = ["TV/Show A"]\nplay = "in_order"\nspot_s = 30\n'


def test_rerun_with_nothing_changed_reports_no_reasons(tmp_path, monkeypatch):
    monkeypatch.setattr("lasertrack.fs42.make_bumps", lambda *a: None)
    _, f = _cfg(tmp_path, CH)
    [first] = setup_channels(load(f))
    assert first.reasons == ["new channel"]
    # Not rebuilt yet (as after --no-build or a failed build): still flagged.
    [again] = setup_channels(load(f))
    assert again.reasons == ["not rebuilt since an earlier change"]
    (first.chan_dir / PENDING).unlink()  # what a successful rebuild does
    [again] = setup_channels(load(f))
    assert again.reasons == []
    f.write_text(f.read_text().replace('["TV/Show A"]', '["TV/Show A", "TV/Show B"]'))
    assert setup_channels(load(f))[0].reasons == ["folders or exclusions changed"]
    (first.chan_dir / PENDING).unlink()
    f.write_text(f.read_text().replace("spot_s = 30", "spot_s = 10"))
    assert setup_channels(load(f))[0].reasons == ["settings changed"]


def test_dry_run_reports_without_touching_fs42(tmp_path, monkeypatch):
    monkeypatch.setattr("lasertrack.fs42.make_bumps", lambda *a: None)
    _, f = _cfg(tmp_path, CH)
    [live] = setup_channels(load(f))
    (live.chan_dir / PENDING).unlink()
    conf_before = live.conf_path.read_text()
    links_before = sorted(p.name for p in (live.chan_dir / "shows").iterdir())
    f.write_text(f.read_text().replace('["TV/Show A"]', '["TV/Show B"]').replace("spot_s = 30", "spot_s = 60"))
    [dry] = setup_channels(load(f), build_root=tmp_path / "dry")
    assert dry.reasons == ["settings changed", "folders or exclusions changed"]
    assert live.conf_path.read_text() == conf_before
    assert sorted(p.name for p in (live.chan_dir / "shows").iterdir()) == links_before
    assert not (live.chan_dir / PENDING).exists()


def test_channel_media_follows_links_and_skips_idents(tmp_path, monkeypatch):
    monkeypatch.setattr("lasertrack.fs42.make_bumps", lambda *a: None)
    media, f = _cfg(tmp_path, CH)
    [r] = setup_channels(load(f))
    (r.chan_dir / "bump").mkdir()
    (r.chan_dir / "bump" / "lt_ident_30s.mp4").write_text("x")
    found = channel_media(r.chan_dir)
    assert len(found) == 3 and all(p.startswith(str(media.resolve())) for p in found)


def _midnight_schedule(durations, start, spot, until_s, on_hours=None):
    """(index, offset) of the item on air until_s after midnight."""
    _, i, at = simulate(durations, spot, start, until_s, on_hours)
    return i, at


def test_on_air_hours():
    assert on_air_hours([]) == list(range(24))
    assert on_air_hours([22, 7]) == list(range(7, 22))
    assert on_air_hours([1, 5]) == [0] + list(range(5, 24))


def test_simulate_matches_fs42_blackout_rule():
    # 48-minute items (incl. spot) from 7:00: #18 starts 21:24 and runs to
    # 22:12, then black until 7:00 next day, when #19 starts.
    d = [2850.0] * 100
    hours = set(on_air_hours([22, 7]))
    assert simulate(d, 30, 0, 6.5 * 3600, hours) == ("next", 0, 0.0)
    assert simulate(d, 30, 0, 7 * 3600, hours) == ("on", 0, 0.0)
    assert simulate(d, 30, 0, 7 * 3600 + 60, hours) == ("on", 0, 60.0)
    assert simulate(d, 30, 0, 22 * 3600 + 300, hours)[:2] == ("on", 18)
    assert simulate(d, 30, 0, 23 * 3600, hours) == ("next", 19, 0.0)
    assert simulate(d, 30, 0, 31 * 3600 + 1, hours)[:2] == ("on", 19)


def test_choose_start_puts_the_same_episode_on_now():
    durations = [1380.0, 1400.0, 1290.0, 2700.0, 1350.0] * 20  # sitcom lengths, one double
    for hours in (None, set(on_air_hours([22, 7]))):
        hits = total = 0
        for e in (0, 3, 7, 50, 99):
            for elapsed_h in (0.1, 6, 7.2, 13.5, 21.9, 23.9):
                if hours and int(elapsed_h) not in hours:
                    continue
                elapsed = elapsed_h * 3600
                total += 1
                start = choose_start(durations, SPOT, e, elapsed, 400.0, hours)
                st, on, at = simulate(durations, SPOT, start, elapsed, hours)
                if st == "on" and on == e:
                    hits += 1
                    assert abs(at - 400.0) <= durations[e] + SPOT
                else:  # e comes on next: nothing skipped
                    assert (st == "next" and on == e) or (on + 1) % len(durations) == e, (e, elapsed_h)
        # Misses happen when a double episode sits just before e (no start
        # lands on it); e then comes next, checked above.
        assert hits >= total * 2 // 3


def test_choose_start_during_the_blackout_makes_e_next():
    durations = [1300.0 + 50 * (i % 4) for i in range(60)]
    hours = set(on_air_hours([22, 7]))
    for e in (0, 10, 59):
        for elapsed_h in (3, 23.5):
            start = choose_start(durations, SPOT, e, elapsed_h * 3600, None, hours)
            st, i, _ = simulate(durations, SPOT, start, elapsed_h * 3600, hours)
            assert (st, i) == ("next", e), (e, elapsed_h)


def _fake_fs42_db(path, station, files, durations, now, on_index, offset_s):
    """A database shaped like FS42's: catalog, an in-order sequence, and a
    schedule with `files[on_index]` on air `offset_s` before `now`."""
    con = sqlite3.connect(path)
    con.executescript(
        """CREATE TABLE catalog_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, station TEXT, path TEXT,
             title TEXT, duration REAL, tag TEXT, count INTEGER DEFAULT 0, realpath TEXT,
             content_type TEXT DEFAULT 'feature');
           CREATE TABLE liquid_blocks (id INTEGER PRIMARY KEY AUTOINCREMENT, station TEXT, start_time TEXT,
             end_time TEXT, content_json TEXT);
           CREATE TABLE named_sequence (id INTEGER PRIMARY KEY AUTOINCREMENT, station TEXT, sequence_name TEXT,
             tag_path TEXT, current_index INTEGER);
           CREATE TABLE sequence_entries (id INTEGER PRIMARY KEY AUTOINCREMENT, fpath TEXT,
             sequence_index INTEGER, named_sequence_id INTEGER);"""
    )
    ids = []
    for i, (f, d) in enumerate(zip(files, durations)):
        cur = con.execute(
            "INSERT INTO catalog_entries (station, path, title, duration, tag, count, realpath) VALUES (?,?,?,?,?,?,?)",
            (station, f"catalog/x/shows/01 Show/{f}", f, d, "shows", i % 3, f"/mnt/media/TV/Show/{f}"),
        )
        ids.append(cur.lastrowid)
    con.execute(
        "INSERT INTO catalog_entries (station, path, title, duration, tag, realpath, content_type) "
        "VALUES (?, 'catalog/x/bump/lt_ident_30s.mp4', 'id', 29.9966, 'bump', '/x', 'bump')",
        (station,),
    )
    start = now - dt.timedelta(seconds=offset_s)
    con.execute(
        "INSERT INTO liquid_blocks (station, start_time, end_time, content_json) VALUES (?,?,?,?)",
        (station, str(start), str(start + dt.timedelta(seconds=durations[on_index] + SPOT)), str(ids[on_index])),
    )
    con.execute("INSERT INTO named_sequence (station, sequence_name, tag_path, current_index) VALUES (?, 'lt_in_order', 'shows', 0)", (station,))
    for i, f in enumerate(files):
        con.execute("INSERT INTO sequence_entries (fpath, sequence_index, named_sequence_id) VALUES (?,?,1)",
                    (f"catalog/x/shows/01 Show/{f}", i))
    con.commit()
    return con


def _simulate_rebuild(con, station, new_prefix):
    """What FS42's --rebuild_catalog does to the rows we rely on: schedule
    gone, catalog rewritten (new ids, counts 0), links possibly renamed."""
    con.execute("DELETE FROM liquid_blocks WHERE station = ?", (station,))
    rows = con.execute("SELECT path, title, duration, tag, realpath, content_type FROM catalog_entries").fetchall()
    con.execute("DELETE FROM catalog_entries")
    for p, t, d, tag, rp, ct in rows:
        con.execute(
            "INSERT INTO catalog_entries (station, path, title, duration, tag, count, realpath, content_type) VALUES (?,?,?,?,?,0,?,?)",
            (station, p.replace("01 Show", new_prefix), t, d, tag, rp, ct),
        )
    con.execute("UPDATE sequence_entries SET fpath = replace(fpath, '01 Show', ?)", (new_prefix,))
    con.commit()


def test_snapshot_rebuild_restore_keeps_the_place_and_counts(tmp_path):
    db = tmp_path / "fs42_fluid.db"
    files = [f"S01E{i:02d}.mkv" for i in range(1, 41)]
    durations = [1300.0 + 37 * (i % 5) for i in range(40)]
    now = dt.datetime(2026, 11, 30, 20, 15)
    midnight = now.replace(hour=0, minute=0)
    con = _fake_fs42_db(db, "A", files, durations, now, on_index=33, offset_s=600)

    snap = fs42_db.snapshot(db, "A", now)
    assert snap.now_realpath.endswith("S01E34.mkv") and abs(snap.now_offset_s - 600) < 1
    assert sum(snap.counts.values()) == sum(i % 3 for i in range(40))

    _simulate_rebuild(con, "A", "02 Show")  # renumbered link folder too
    assert fs42_db.restore_counts(db, snap) == 40
    spot = fs42_db.spot_duration(db, "A", 30)
    assert abs(spot - 29.9966) < 1e-6
    first = fs42_db.set_sequence_start(db, snap, now, midnight, spot)
    assert first.startswith("catalog/x/shows/02 Show/")

    (start,) = con.execute("SELECT current_index FROM named_sequence").fetchone()
    on, at = _midnight_schedule(durations, start, spot, (now - midnight).total_seconds())
    assert files[on] == "S01E34.mkv" and abs(at - 600) < durations[on]
    assert con.execute("SELECT sum(count) FROM catalog_entries").fetchone()[0] == sum(i % 3 for i in range(40))


def test_episode_gone_starts_from_the_top(tmp_path):
    db = tmp_path / "fs42_fluid.db"
    con = _fake_fs42_db(db, "A", ["a.mkv", "b.mkv"], [1300.0, 1300.0], dt.datetime(2026, 11, 30, 9), 1, 10)
    snap = Snapshot("A", now_realpath="/mnt/media/TV/Gone/x.mkv")
    fs42_db.set_sequence_start(db, snap, dt.datetime(2026, 11, 30, 9), dt.datetime(2026, 11, 30), SPOT)
    con.execute("UPDATE named_sequence SET current_index = current_index")  # refresh
    assert con.execute("SELECT current_index FROM named_sequence").fetchone()[0] == 0


def test_drop_station_removes_its_rows(tmp_path):
    db = tmp_path / "fs42_fluid.db"
    con = _fake_fs42_db(db, "LT TV", ["a.mkv"], [1300.0], dt.datetime(2026, 11, 30, 9), 0, 10)
    fs42_db.drop_station(db, "LT TV")
    for t in ("catalog_entries", "liquid_blocks", "named_sequence", "sequence_entries"):
        assert con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] == 0


def test_rebuild_changed_end_to_end_with_a_stand_in_fs42(tmp_path, monkeypatch):
    """Only the changed channel is rebuilt; its counts and place survive."""
    monkeypatch.setattr("lasertrack.fs42.make_bumps", lambda *a: None)
    from lasertrack.fs42 import rebuild_changed

    two = CH + '[[channels]]\nname = "B"\nnumber = 7\nfolders = ["TV/Show B"]\nplay = "in_order"\nspot_s = 30\n'
    media, f = _cfg(tmp_path, two)
    cfg = load(f)
    results = setup_channels(cfg)
    for r in results:
        (r.chan_dir / PENDING).unlink()
    # FS42's database: channel A mid-way through its 2nd episode.
    files = [f"Show A - S01E{i:02d}.mkv" for i in range(1, 4)]
    db = cfg.fs42.path / fs42_db.DB_NAME
    db.parent.mkdir(parents=True)
    now = dt.datetime.now()
    con = _fake_fs42_db(db, "A", files, [1300.0] * 3, now, on_index=1, offset_s=200)
    con.execute("UPDATE catalog_entries SET realpath = ? || substr(realpath, length('/mnt/media/TV/Show/') + 1)",
                (str(media.resolve() / "TV" / "Show A" / "Season 01") + "/",))
    con.commit()
    assert channel_media(results[0].chan_dir) == fs42_db.catalog_realpaths(db, "A")
    # B is "catalogued" too, so only A's change counts.
    for p in channel_media(results[1].chan_dir):
        con.execute("INSERT INTO catalog_entries (station, path, title, duration, tag, realpath) VALUES ('B','x','x',1,'shows',?)", (p,))
    con.commit()

    results = setup_channels(cfg)
    assert [r.reasons for r in results] == [[], []]
    results[0].reasons.append("settings changed")  # pretend A's settings changed
    calls = []

    def stand_in(*args):
        calls.append(args)
        if args[0] == "--rebuild_catalog":
            _simulate_rebuild(con, "A", "01 Show")

    log = []
    assert rebuild_changed(cfg, results, stand_in, log=log.append) == ["A"]
    assert calls == [("--rebuild_catalog", "A"), ("--add_week", "A")]
    assert any(line.startswith("B: unchanged") for line in log)
    (start,) = con.execute("SELECT current_index FROM named_sequence WHERE station = 'A'").fetchone()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    on, _ = _midnight_schedule([1300.0] * 3, start, 29.9966, (now - midnight).total_seconds())
    assert on in (1, 0)  # on now, or next if the 3-episode loop can't land it
    assert con.execute("SELECT sum(count) FROM catalog_entries WHERE station = 'A'").fetchone()[0] == 0 + 1 + 2
    assert not (results[0].chan_dir / PENDING).exists()


def test_blackout_conf_has_no_slots_at_night():
    from lasertrack.fs42 import channel_conf

    c = channel_conf("S", 8, "catalog/lt_s", ["shows"], "in_order", 30, [22, 7])["station_conf"]
    assert sorted(c["monday"], key=int) == [str(h) for h in range(7, 22)]
    assert c["off_air_video"] == "runtime/lt_black_300s.mp4" and "off_air_image" not in c
    assert "off_air_video" not in channel_conf("S", 8, "x", ["shows"], "in_order", 30)["station_conf"]


def test_randomize_rebuilds_in_order_channels_only(tmp_path, monkeypatch):
    monkeypatch.setattr("lasertrack.fs42.make_bumps", lambda *a: None)
    from lasertrack.fs42 import rebuild_changed

    shuffle = '[[channels]]\nname = "Mix"\nnumber = 4\nfolders = ["TV/Show B"]\nplay = "shuffle"\nspot_s = 30\n'
    _, f = _cfg(tmp_path, CH + shuffle)
    cfg = load(f)
    results = setup_channels(cfg)
    for r in results:
        (r.chan_dir / PENDING).unlink()
        r.reasons.clear()
    monkeypatch.setattr("lasertrack.fs42.channel_media", lambda d: set())
    assert rebuild_changed(cfg, results, None, dry=True, randomize=True, log=lambda *_: None) == ["A"]


def test_random_start_sets_some_index(tmp_path):
    import random

    db = tmp_path / "fs42_fluid.db"
    now = dt.datetime(2026, 11, 30, 12)
    con = _fake_fs42_db(db, "A", [f"{i}.mkv" for i in range(50)], [1300.0] * 50, now, 3, 10)
    snap = fs42_db.snapshot(db, "A", now)
    picks = set()
    for seed in range(5):
        fs42_db.set_sequence_start(db, snap, now, now.replace(hour=0), SPOT, rng=random.Random(seed))
        picks.add(con.execute("SELECT current_index FROM named_sequence").fetchone()[0])
    assert len(picks) > 1


def test_include_keeps_only_listed_films(tmp_path, monkeypatch):
    monkeypatch.setattr("lasertrack.fs42.make_bumps", lambda *a: None)
    import pytest

    media = tmp_path / "media" / "Movies"
    for m in ("Elf (2003)", "Home Alone (1990)", "Home Alone 2- Lost in New York (1992)", "Avatar (2009)"):
        (media / m).mkdir(parents=True)
        (media / m / "x.mkv").write_text("x")
    f = tmp_path / "config.toml"
    base = f'media_root = "{tmp_path / "media"}"\n[fs42]\ndir = "{tmp_path / "fs42"}"\n'
    f.write_text(base + '[[channels]]\nname = "Xmas"\nnumber = 10\nfolders = ["Movies"]\n'
                 'include = ["Elf (", "Home Alone (", "Home Alone 2"]\n'
                 '[[channels]]\nname = "Films"\nnumber = 3\nfolders = ["Movies"]\n'
                 'exclude = ["Elf (", "Home Alone (", "Home Alone 2"]\n')
    xmas, films = setup_channels(load(f))
    assert sorted(p.name for p in (xmas.chan_dir / "movies").iterdir()) == [
        "Elf (2003)", "Home Alone (1990)", "Home Alone 2- Lost in New York (1992)"]
    assert [p.name for p in (films.chan_dir / "movies").iterdir()] == ["Avatar (2009)"]
    # A prefix matching two films is refused rather than guessed.
    f.write_text(base + '[[channels]]\nname = "Xmas"\nnumber = 10\nfolders = ["Movies"]\ninclude = ["Home Alone"]\n')
    with pytest.raises(ValueError, match="matched 2 entries"):
        setup_channels(load(f))
