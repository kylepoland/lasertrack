"""Rebuilding only changed channels, and keeping their place (fs42_db)."""

import datetime as dt
import sqlite3

from lasertrack import fs42_db
from lasertrack.config import load
from lasertrack.fs42 import PENDING, channel_media, setup_channels
from lasertrack.fs42_db import Snapshot, back_calc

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


def _midnight_schedule(durations, start, spot, until_s):
    """What FS42 builds with schedule_increment 0: from midnight, item then
    spot, back to back, from index `start`. Returns (index, offset) at until_s."""
    t, i = 0.0, start
    while True:
        length = durations[i] + spot
        if t + length > until_s:
            return i, until_s - t
        t += length
        i = (i + 1) % len(durations)


def test_back_calc_puts_the_same_episode_on_now():
    durations = [1380.0, 1400.0, 1290.0, 2700.0, 1350.0] * 20  # sitcom lengths, one double
    hits = 0
    for e in (0, 3, 7, 50, 99):
        for elapsed_h in (0.1, 6, 13.5, 23.9):
            elapsed = elapsed_h * 3600
            offset = 400.0
            start = back_calc(durations, SPOT, e, elapsed, offset)
            on, at = _midnight_schedule(durations, start, SPOT, elapsed)
            if on == e:
                hits += 1
                assert abs(at - offset) <= durations[e] + SPOT
            else:  # the one before is on now, and e comes on next: nothing skipped
                assert (on + 1) % len(durations) == e, (e, elapsed_h)
    assert hits >= 18  # of 20


def test_back_calc_wraps_and_handles_a_short_item_after_long_ones():
    # Item 1 is short, item 0 very long: there may be no start that has 1 on
    # air now; then it comes on a little later, nothing skipped.
    durations = [7000.0, 600.0, 7000.0]
    start = back_calc(durations, SPOT, 1, 5000.0, 100.0)
    on, _ = _midnight_schedule(durations, start, SPOT, 5000.0)
    assert on in (1, 0)  # 1 now, or 0 with 1 next
    assert _midnight_schedule(durations, start, SPOT, 5000.0 + 7100)[0] in (1, 2)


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
