"""Stencil jig for the cartridge board: holds the 7.9 mm strip flush with a
flat plate so the 150 x 100 mm steel stencil has something to lie on.

The board drops into a pocket in the middle of the plate, pads down. The
pocket is a layer shallower than the board, so the board's top stands
JIG_PROUD (0.2 mm) above the plate and the stencil presses down onto it
rather than hanging over a gap: a gap lets paste smear under the stencil.
At Kyle's caliper reading of 1.5 mm the board still stands 0.1 proud.

Four low L-shaped stops at the corners keep the stencil roughly centred,
with JIG_STENCIL_PLAY (2 mm) per side to slide it until its openings sit on
the pads. Line it up by eye, then tape the long edge at +Y (the wide margin)
as a hinge. The stops leave every edge open for tape.

A notch at each end of the pocket, 1 mm deeper than its floor, lets tweezers
get under the board end to lift it out without touching the paste.

Print orientation: flat, as modelled (pocket facing up), so nothing bridges.
Turn on ironing for top surfaces in Bambu Studio: the stencil sits on that
face. Every Z face is a whole layer from the plate; the stop walls are whole
lines.

Model frame: Z up, plate top at Z = JIG_PLATE_T, X along the board, the
stencil centre (and the board centre) at X = Y = 0, hinge edge at +Y.

Run (from cad/):  uv run python models/stencil_jig.py
Outputs to cad/out/: stencil_jig.step/.stl, stencil_jig_board.stl and
stencil_jig_stencil.stl (stand-ins for renders), stencil_jig_section_*.stl.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from build123d import (Axis, Box, Keep, Plane, Pos, chamfer, export_step,
                       export_stl, split)

import params as p

OUT = Path(__file__).resolve().parent.parent / "out"

T = p.JIG_PLATE_T
SX, SY = p.STENCIL_SIZE
PLAY = p.JIG_STENCIL_PLAY
W = p.JIG_STOP_WALL
# Inside of the stops: the stencil plus its play on every side.
IN_X, IN_Y = SX / 2 + PLAY, SY / 2 + PLAY
X0, X1 = -IN_X - W - p.JIG_MARGIN, IN_X + W + p.JIG_MARGIN
Y0 = -IN_Y - W - p.JIG_MARGIN
Y1 = SY / 2 + PLAY + p.JIG_HINGE_MARGIN
PX, PY = p.JIG_POCKET
BED = (350.0, 320.0)   # H2D single-nozzle print area, roughly


def make_jig():
    plate = Pos((X0 + X1) / 2, (Y0 + Y1) / 2, T / 2) * Box(X1 - X0, Y1 - Y0, T)
    plate = chamfer(plate.edges(), p.JIG_EDGE_CHAMFER)

    # Corner stops: an L at each stencil corner, outside the play.
    h = p.JIG_STOP_H
    leg = p.JIG_STOP_LEG + PLAY + W
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (IN_X + W / 2), sy * (IN_Y + W / 2)
            along_x = Pos(sx * (IN_X + W - leg / 2), cy, T + h / 2) * Box(leg, W, h)
            along_y = Pos(cx, sy * (IN_Y + W - leg / 2), T + h / 2) * Box(W, leg, h)
            plate += along_x + along_y

    # Board pocket, centred under the stencil.
    d = p.JIG_POCKET_DEPTH
    plate -= Pos(0, 0, T - d / 2) * Box(PX, PY, d)

    # Lift notches at each end.
    nw, n_in, n_out = p.JIG_NOTCH
    nd = p.JIG_NOTCH_DEPTH
    for s in (-1, 1):
        x_mid = s * (PX / 2 + (n_out - n_in) / 2)
        plate -= Pos(x_mid, 0, T - nd / 2) * Box(n_in + n_out, nw, nd)
    return plate


def make_board(thick=p.CPCB_THICK):
    """Stand-in board sitting on the pocket floor, for renders and checks."""
    z0 = T - p.JIG_POCKET_DEPTH
    return Pos(0, 0, z0 + thick / 2) * Box(p.CPCB_LENGTH, p.CPCB_WIDTH_MEASURED, thick)


def make_stencil():
    """Stand-in stencil, centred, resting on the board's top."""
    z = T - p.JIG_POCKET_DEPTH + p.CPCB_THICK
    return Pos(0, 0, z + p.STENCIL_THICK / 2) * Box(SX, SY, p.STENCIL_THICK)


def report(name, part):
    bb = part.bounding_box()
    print(f"{name}: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm, "
          f"volume {part.volume / 1000:.2f} cm3, valid={part.is_valid}")


def whole(v, unit):
    return abs(v / unit - round(v / unit)) < 1e-6


def check(jig):
    lh, lw = p.LAYER_HEIGHT, p.LINE_WIDTH
    print("checks:")
    for name, v in (("plate", T), ("pocket depth", p.JIG_POCKET_DEPTH),
                    ("notch depth", p.JIG_NOTCH_DEPTH), ("stop height", p.JIG_STOP_H)):
        assert whole(v, lh), f"{name} {v} is not whole layers"
        print(f"  {name} {v:.2f} mm = {round(v / lh)} layers")
    assert whole(W, lw), "stop wall is not whole lines"
    print(f"  stop wall {W:.2f} mm = {round(W / lw)} lines")

    for label, t in (("nominal 1.6", p.CPCB_THICK), ("caliper 1.5", p.CPCB_THICK_READING)):
        proud = t - p.JIG_POCKET_DEPTH
        assert 0.05 <= proud <= 0.25, f"board ({label}) stands {proud:.2f} proud"
        print(f"  board {label}: top stands {proud:.2f} mm proud of the plate")
    assert p.JIG_NOTCH_DEPTH > p.JIG_POCKET_DEPTH, "notch must go below the pocket floor"
    assert T - p.JIG_NOTCH_DEPTH >= 8 * lh - 1e-9, "floor under the notch under 8 layers"
    print(f"  floor under pocket {T - p.JIG_POCKET_DEPTH:.2f}, under notch "
          f"{T - p.JIG_NOTCH_DEPTH:.2f} mm")

    for label, bw in (("measured 7.8", p.CPCB_WIDTH_MEASURED), ("drawn 7.9", p.CPCB_WIDTH)):
        c = (PY - bw) / 2
        assert c >= 0.1, f"board ({label}) too tight in the pocket"
        print(f"  pocket width {PY:.2f}: {c:.2f} per side on a {label} board")
    print(f"  pocket length {PX:.2f}: {(PX - p.CPCB_LENGTH) / 2:.2f} per end")

    # The notch reaches under the board end but stays clear of the end pads.
    pad_end = max(p.CPAD_X) + p.CPAD_SIZE[0] / 2
    notch_in = p.CPCB_LENGTH / 2 + p.FIT_CLEARANCE - p.JIG_NOTCH[1]
    assert notch_in > pad_end + 1.0, "lift notch runs under a contact pad"
    print(f"  lift notch starts at x = {notch_in:.2f}, end pad ends at {pad_end:.2f}")

    # Stencil: centred over the board with play inside the stops, all of it on plastic.
    assert abs(PLAY - (IN_X - SX / 2)) < 1e-9 and abs(PLAY - (IN_Y - SY / 2)) < 1e-9
    print(f"  stencil play {PLAY:.2f} per side; slides +/-{PLAY:.1f} mm in X and Y")
    tape = Y1 - (SY / 2 + PLAY)
    print(f"  hinge margin past the stencil edge: {tape:.1f}-{tape + 2 * PLAY:.1f} mm; "
          f"open edge between hinge stops {2 * (IN_X + W - p.JIG_STOP_LEG - PLAY - W):.1f} mm")
    sten = make_stencil()
    assert (sten & jig).volume < 1e-6, "stencil overlaps the jig"
    for dx, dy in ((PLAY, PLAY), (-PLAY, -PLAY), (PLAY, -PLAY), (-PLAY, PLAY)):
        moved = Pos(dx - 0.01 * (dx > 0) + 0.01 * (dx < 0),
                    dy - 0.01 * (dy > 0) + 0.01 * (dy < 0), 0) * sten
        assert (moved & jig).volume < 1e-6, "stencil hits a stop inside its play"
    # The stencil lies on the plate, 0.2 above it at the board: steel sags that much.
    print(f"  stencil rests {p.JIG_PROUD:.2f} above the plate at the board, on plate beyond")

    board = make_board()
    assert (board & jig).volume < 1e-6, "board overlaps the jig"

    bb = jig.bounding_box()
    assert bb.size.X <= BED[0] and bb.size.Y <= BED[1], "jig does not fit the bed"
    assert abs(bb.min.Z) < 1e-9
    print(f"  plate {bb.size.X:.1f} x {bb.size.Y:.1f} mm (bed {BED[0]:.0f} x {BED[1]:.0f})")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    jig = make_jig()
    board, stencil = make_board(), make_stencil()
    report("stencil_jig", jig)
    export_step(jig, str(OUT / "stencil_jig.step"))
    export_stl(jig, str(OUT / "stencil_jig.stl"))
    export_stl(board, str(OUT / "stencil_jig_board.stl"))
    export_stl(stencil, str(OUT / "stencil_jig_stencil.stl"))

    # Sections for renders, cut through the middle: across the pocket (keeps
    # x < 0; the side view looks at it from +X) and along the board through
    # both lift notches (keeps y > 0; the front view looks at it from -Y).
    for name, plane in (("across", Plane.YZ), ("along", Plane.XZ)):
        for part_name, part in (("jig", jig), ("board", board), ("stencil", stencil)):
            cut = split(part, plane, keep=Keep.BOTTOM)
            export_stl(cut, str(OUT / f"stencil_jig_section_{name}_{part_name}.stl"))
    check(jig)
    print(f"wrote STEP/STL files to {OUT}")
