"""Reads and small writes on FieldStation42's database (runtime/fs42_fluid.db).

Used by `lasertrack fs42-setup` so that rebuilding a channel doesn't lose
its place: before the rebuild, note what is on now and every file's play
count; afterwards, put the counts back and point an in-order channel's
sequence at the episode that makes the new schedule (which FS42 starts at
midnight) reach the same episode now.

FS42 stays unmodified. Each write here mirrors one FS42 does itself:
`update_sequence_index_by_path` sets named_sequence.current_index (the next
file the scheduler takes), and play counts live in catalog_entries.count.
Files are matched by `realpath` (the file on the share), so renamed or
renumbered catalog links don't matter.
"""

from __future__ import annotations

import datetime as dt
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

DB_NAME = "runtime/fs42_fluid.db"
SEQUENCE = "lt_in_order"  # the sequence name fs42.channel_conf gives in-order slots
SEQUENCE_TAG = "shows"


def _connect(db: Path) -> sqlite3.Connection | None:
    if not db.exists():
        return None
    return sqlite3.connect(db)


def _ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s)


@dataclass
class Snapshot:
    """What a channel had before its rebuild."""

    station: str
    counts: dict[str, int] = field(default_factory=dict)  # realpath -> plays
    now_realpath: str | None = None  # the item on air at snapshot time
    now_offset_s: float = 0.0  # how far into that block (item + spot) it was
    next_realpath: str | None = None  # if nothing was on (blackout): the next item due


def snapshot(db: Path, station: str, now: dt.datetime) -> Snapshot:
    snap = Snapshot(station)
    con = _connect(db)
    if con is None:
        return snap
    with con:
        for realpath, count in con.execute(
            "SELECT realpath, count FROM catalog_entries WHERE station = ? AND content_type = 'feature'",
            (station,),
        ):
            if realpath:
                snap.counts[realpath] = max(count, snap.counts.get(realpath, 0))
        # content_json holds the catalog entry id of the block's main item
        # (off-air blocks hold something else and are skipped).
        blocks = sorted(
            con.execute("SELECT start_time, end_time, content_json FROM liquid_blocks WHERE station = ?", (station,)),
            key=lambda b: _ts(b[0]),
        )
        for start, end, content in blocks:
            if _ts(end) <= now:
                continue
            try:
                row = con.execute("SELECT realpath FROM catalog_entries WHERE id = ?", (int(content),)).fetchone()
            except (TypeError, ValueError):
                row = None
            if not row:
                continue  # off air
            if _ts(start) <= now:
                snap.now_realpath = row[0]
                snap.now_offset_s = (now - _ts(start)).total_seconds()
            else:
                snap.next_realpath = row[0]
            break
    con.close()
    return snap


def catalog_realpaths(db: Path, station: str) -> set[str]:
    """The files (not idents) in a channel's FS42 catalog."""
    con = _connect(db)
    if con is None:
        return set()
    with con:
        rows = con.execute(
            "SELECT realpath FROM catalog_entries WHERE station = ? AND content_type = 'feature'", (station,)
        ).fetchall()
    con.close()
    return {r[0] for r in rows if r[0]}


def restore_counts(db: Path, snap: Snapshot) -> int:
    """Put play counts back after a catalog rebuild. Returns rows updated."""
    con = _connect(db)
    if con is None or not snap.counts:
        return 0
    with con:
        n = 0
        for realpath, count in snap.counts.items():
            n += con.execute(
                "UPDATE catalog_entries SET count = ? WHERE station = ? AND realpath = ?",
                (count, snap.station, realpath),
            ).rowcount
    con.close()
    return n


def simulate(
    durations: list[float], spot_s: float, start: int, until_s: float, on_hours: set[int] | None = None
) -> tuple[str, int, float]:
    """FS42's schedule from midnight with schedule_increment 0, starting at
    item `start`: during on-air hours items play back to back, each with a
    spot, an item started in an on-air hour runs to its end; in an off-air
    hour nothing plays until the next hour. Returns ("on", i, offset) for the
    item on air `until_s` after midnight, or ("next", i, 0) if nothing is on
    and i plays next."""
    on_hours = set(range(24)) if on_hours is None else on_hours
    n = len(durations)
    t, i = 0.0, start
    while True:
        if t > until_s:
            return ("next", i, 0.0)  # jumped past `until` through off-air time
        if int(t // 3600) % 24 in on_hours:
            length = durations[i] + spot_s
            if t + length > until_s:
                return ("on", i, until_s - t)
            t += length
            i = (i + 1) % n
        else:
            t = (t // 3600 + 1) * 3600


def choose_start(
    durations: list[float],
    spot_s: float,
    e: int,
    elapsed_s: float,
    offset_s: float | None,
    on_hours: set[int] | None = None,
) -> int:
    """Index to start a midnight schedule at, so that `elapsed_s` after
    midnight item `e` is on air (offset_s into it), or, with offset_s None
    (nothing was on, e.g. during a blackout), `e` is the next to play.

    Tries starting at e, then 1, 2, ... items before it (wrapping like the
    loop), simulating FS42 each time. Best: e where it was. Otherwise the
    nearest start from which e comes next (the one before is on, or nothing
    is), so nothing is skipped. Last resort: start at e.
    """
    n = len(durations)
    if n == 0 or sum(durations) <= 0:
        return e
    best, fallback = None, None  # (score, index)
    before = 0.0
    for k in range(n):
        start = (e - k) % n  # e starts `before` (or later, past a blackout) after midnight
        state, i, at = simulate(durations, spot_s, start, elapsed_s, on_hours)
        if offset_s is not None and state == "on" and i == e:
            score = abs(at - offset_s)
            if best is None or score < best[0]:
                best = (score, start)
        elif offset_s is None and state == "next" and i == e:
            if best is None:
                best = (k, start)
        elif (state == "next" and i == e) or (state == "on" and (i + 1) % n == e):
            if fallback is None:
                fallback = (k, start)
        if before > elapsed_s:
            break  # e already starts after now; further back only gets later
        before += durations[(e - k - 1) % n] + spot_s
    if best:
        return best[1]
    if fallback:
        return fallback[1]
    return e


def set_sequence_start(
    db: Path,
    snap: Snapshot,
    now: dt.datetime,
    midnight: dt.datetime,
    spot_s: float,
    on_hours: set[int] | None = None,
    rng=None,
) -> str | None:
    """Point the channel's in-order sequence so the new schedule (built from
    `midnight`) has the snapshot's item on air at `now`, or due next if
    nothing was on. With `rng` (a random.Random), start at a random item
    instead. Returns the file it will start at midnight, or None if nothing
    was changed."""
    con = _connect(db)
    if con is None:
        return None
    with con:
        row = con.execute(
            "SELECT id FROM named_sequence WHERE station = ? AND sequence_name = ? AND tag_path = ?",
            (snap.station, SEQUENCE, SEQUENCE_TAG),
        ).fetchone()
        if not row:
            return None
        seq_id = row[0]
        entries = con.execute(
            "SELECT se.sequence_index, se.fpath, ce.realpath, ce.duration FROM sequence_entries se "
            "LEFT JOIN catalog_entries ce ON ce.station = ? AND ce.path = se.fpath "
            "WHERE se.named_sequence_id = ? ORDER BY se.sequence_index",
            (snap.station, seq_id),
        ).fetchall()
        if not entries:
            return None
        realpaths = [r[2] for r in entries]
        durations = [r[3] or 0.0 for r in entries]
        elapsed = (now - midnight).total_seconds()
        if rng is not None:
            start = rng.randrange(len(entries))
        elif snap.now_realpath in realpaths:
            e = realpaths.index(snap.now_realpath)
            start = choose_start(durations, spot_s, e, elapsed, snap.now_offset_s, on_hours)
        elif snap.next_realpath in realpaths:
            e = realpaths.index(snap.next_realpath)
            start = choose_start(durations, spot_s, e, elapsed, None, on_hours)
        elif snap.now_realpath or snap.next_realpath:
            start = 0  # what was on is no longer in the channel: from the top
        else:
            return None
        con.execute("UPDATE named_sequence SET current_index = ? WHERE id = ?", (entries[start][0], seq_id))
    con.close()
    return entries[start][1]


def spot_duration(db: Path, station: str, spot_s: int) -> float:
    """The catalogued length of the channel's spot clip (29.997 s, not 30)."""
    con = _connect(db)
    if con is None:
        return float(spot_s)
    with con:
        row = con.execute(
            "SELECT duration FROM catalog_entries WHERE station = ? AND path LIKE ?",
            (station, f"%/lt_ident_{spot_s:02d}s.mp4"),
        ).fetchone()
    con.close()
    return row[0] if row else float(spot_s)


def drop_station(db: Path, station: str) -> None:
    """Forget a removed channel: its schedule, catalog and sequences."""
    con = _connect(db)
    if con is None:
        return
    with con:
        con.execute("DELETE FROM liquid_blocks WHERE station = ?", (station,))
        con.execute("DELETE FROM catalog_entries WHERE station = ?", (station,))
        ids = [r[0] for r in con.execute("SELECT id FROM named_sequence WHERE station = ?", (station,))]
        for i in ids:
            con.execute("DELETE FROM sequence_entries WHERE named_sequence_id = ?", (i,))
        con.execute("DELETE FROM named_sequence WHERE station = ?", (station,))
    con.close()
