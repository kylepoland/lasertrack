"""Panel test pieces: try the bought parts in real panel geometry before
printing the full front and back panels.

Four prints, all flat and FACE-DOWN like the real panels (front face on the
plate, textured), 3 mm thick like the panels so threaded bushings and nuts
engage the same way:
  front_left   Slice of the real front panel: screen window and its posts,
               Power button hole, status LED, left button-board posts.
  front_right  Slice of the real front panel: IR window, encoder hole, right
               button-board posts.
  back         Slice of the real back panel: toggle, HDMI cutout and ears,
               AV jack, DC jack, the Pi's Ethernet/USB cutout.
  ladder       Each round hole at nominal and +/-0.2, +/-0.4 mm, and the HDMI
               cutout at four sizes. Sizes are engraved on the back (top) face.
  screen       Four screen mounts, each a window and four posts as on the real
               panel. A, B, C assume screw holes of 2.0, 2.2 and 2.4 mm (the
               hole edge is 1.5 mm from the board edges, measured, so the hole
               size moves the centres). Kyle's drill bits put the hole between
               1.98 and 2.38, so A, B, C are 2.0, 2.2, 2.4. D is B with the board turned round
               (header pins on the other side). Labels and a PINS mark are on
               the back face. Screw the screen onto the one that lines up.
               3 mm thick like the panel, so the M2 screws get the same
               depth as in the box.

The slices are cut from box.py's own panels, so they can't drift from them.
Pick the ladder hole that fits each part, set that size in params.py, and the
panels follow on the next build.

Run (from cad/):  uv run python models/panel_test.py   (~15 s; builds the box panels)
Outputs to cad/out/: panel_test_<piece>.step/.stl, in print orientation.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build123d import Box, Cylinder, Pos, Rot, export_step, export_stl, extrude

import box as bx
import cartridge as cart
import params as p

OUT = bx.OUT
T = p.PANEL_THICK
LABEL_DEPTH = 2 * p.LAYER_HEIGHT
LABEL_SIZE = 3.2
STEPS = (-0.4, -0.2, 0.0, 0.2, 0.4)
HDMI_STEPS = (0.0, 0.4, 0.8, 1.2)

# (x0, x1, z0, z1) of each slice, in box coordinates.
FRONT_LEFT = (-114.0, -38.0, 22.0, 66.0)
FRONT_RIGHT = (38.0, 112.0, 22.0, 66.0)
BACK = (-52.0, 120.0, 36.0, 63.0)

SCREEN_VARIANTS = (("A", 2.0, -1), ("B", 2.2, -1), ("C", 2.4, -1), ("D", 2.2, 1))
SCREEN_MARGIN = 7.0          # plate beyond the board on every side

LADDER_ROWS = (
    ("DC", p.DC_JACK_HOLE),
    ("ENC", p.ENC_HOLE),
    ("AV", p.AV_JACK_HOLE),
    ("SW", p.TOGGLE_HOLE),
    ("IR", p.IR_HOLE),
    ("LED", p.LED_HOLE),
)


def slice_panel(panel, x0, x1, z0, z1):
    return panel & bx.box(x0, x1, -bx.HD - 50, bx.HD + 50, z0, z1)


def front_print(part):
    """Front face (min Y) onto the plate: Y -> Z."""
    part = Rot(90, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


def back_print(part):
    """Back panel's outer face (max Y) onto the plate."""
    part = Rot(-90, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


def label(text, x, y):
    return Pos(x, y, T - LABEL_DEPTH) * extrude(cart.make_text(text, LABEL_SIZE), LABEL_DEPTH + 0.01)


def make_ladder():
    col_name = 14.0
    pitch_x = max(d for _, d in LADDER_ROWS) + max(STEPS) + 5.0
    row_h = max(d for _, d in LADDER_ROWS) + max(STEPS) + LABEL_SIZE + 5.0
    hw, hh = p.HDMI_CUTOUT
    hdmi_pitch = max(hw + max(HDMI_STEPS), p.HDMI_EAR_SPAN + 6.0) + 4.0
    hdmi_row = hh + max(HDMI_STEPS) + LABEL_SIZE + 8.0
    width = col_name + max(len(STEPS) * pitch_x, 2 * hdmi_pitch) + 2.0
    rows_y = [-(i + 0.5) * row_h for i in range(len(LADDER_ROWS))]
    hdmi_y = [-(len(LADDER_ROWS) * row_h + (j + 0.5) * hdmi_row) for j in range(2)]
    depth = len(LADDER_ROWS) * row_h + 2 * hdmi_row + 2.0
    plate = Pos(width / 2, -depth / 2 + 1.0, T / 2) * Box(width, depth, T)
    holes = []
    for (name, nominal), y in zip(LADDER_ROWS, rows_y):
        plate -= label(name, col_name / 2, y)
        for i, dd in enumerate(STEPS):
            d = nominal + dd
            x = col_name + (i + 0.5) * pitch_x
            hy = y + LABEL_SIZE / 2 + 0.5
            plate -= Pos(x, hy, T / 2) * Cylinder(d / 2, T + 2)
            plate -= label(f"{d:.1f}", x, hy - nominal / 2 - 0.4 - 1.0 - LABEL_SIZE / 2)
            holes.append((name, d, x, hy))
    for j in range(2):
        y = hdmi_y[j]
        plate -= label("HDMI", col_name / 2, y)
        for k in range(2):
            dd = HDMI_STEPS[2 * j + k]
            w, h = hw + dd, hh + dd
            x = col_name + (k + 0.5) * hdmi_pitch
            hy = y + LABEL_SIZE / 2 + 1.0
            plate -= Pos(x, hy, T / 2) * Box(w, h, T + 2)
            for sx in (-1, 1):
                plate -= Pos(x + sx * p.HDMI_EAR_SPAN / 2, hy, T / 2) * Cylinder(p.PILOT_HOLE_DIA / 2, T + 2)
            plate -= label(f"{w:.1f}x{h:.1f}", x, hy - h / 2 - 1.2 - LABEL_SIZE / 2)
    return plate, holes, pitch_x


def make_screen_mount(name, hole_dia, pins):
    """One mount in print orientation: face down, posts up, centred on the glass."""
    bw, bh = p.LCD_BOARD
    m = SCREEN_MARGIN
    bxc = bx.lcd_board_x(p.LCD_X, pins)
    cz = p.CONTROL_Z
    plate = bx.box(bxc - bw / 2 - m, bxc + bw / 2 + m, bx.FP_FRONT, bx.FP_BACK, cz - bh / 2 - m, cz + bh / 2 + m)
    plate = bx.add_lcd(plate, bx.FP_BACK, hole_dia, p.LCD_X, pins)
    part = Rot(90, 0, 0) * plate               # face down; X unchanged, box +Z -> print -Y
    part = Pos(-p.LCD_X, cz, -bx.FP_FRONT) * part   # glass centre at the origin, face at Z = 0
    bb = part.bounding_box()
    assert abs(bb.min.Z) < 1e-6
    # Labels on the back face: the variant in the margin below the board (box -Z = print +Y)...
    part -= label(f"{name} {hole_dia:.1f}", bb.center().X, bb.max.Y - m / 2)
    # ...and PINS in the margin on the pins side, turned to run along it.
    edge = bxc - p.LCD_X + pins * (bw / 2 + m / 2)
    part -= Pos(edge, 0, T - LABEL_DEPTH) * Rot(0, 0, 90) * extrude(cart.make_text("PINS", LABEL_SIZE), LABEL_DEPTH + 0.01)
    return part


def make_screen_fixture():
    mounts = [make_screen_mount(*v) for v in SCREEN_VARIANTS]
    w = max(m.bounding_box().size.X for m in mounts) + 3.0
    h = max(m.bounding_box().size.Y for m in mounts) + 3.0
    placed = []
    for i, m in enumerate(mounts):
        c = m.bounding_box().center()
        placed.append(Pos((i % 2 - 0.5) * w - c.X, (0.5 - i // 2) * h - c.Y, 0) * m)
    return placed


def check(pieces, holes, pitch_x):
    for name, part in pieces.items():
        bb = part.bounding_box()
        print(f"panel_test_{name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, "
              f"volume {part.volume / 1000:.1f} cm^3")
        assert bb.size.X <= 325 and bb.size.Y <= 320
        assert abs(bb.min.Z) < 1e-6
    # The slices are T thick at the face, with posts and nothing else standing up.
    for name in ("front_left", "front_right", "back"):
        assert pieces[name].bounding_box().size.Z >= T - 1e-6
    # Narrowest web between neighbouring ladder holes.
    web = min(pitch_x - (a[1] + b[1]) / 2 for a, b in zip(holes, holes[1:]) if a[0] == b[0])
    print(f"ladder: {len(holes)} round holes, steps {STEPS}; narrowest web {web:.1f} mm "
          f"({web / p.LINE_WIDTH:.1f} lines); labels {LABEL_DEPTH:.1f} deep on the top face")
    assert web >= 4 * p.LINE_WIDTH
    assert abs(LABEL_DEPTH / p.LAYER_HEIGHT - round(LABEL_DEPTH / p.LAYER_HEIGHT)) < 1e-9
    # Each slice holds the features it is for.
    for what, x, z, box_ in (("screen", p.LCD_X, p.CONTROL_Z, FRONT_LEFT),
                             ("Power", p.BUTTON_X[0], p.CONTROL_Z, FRONT_LEFT),
                             ("LED", p.LED_X, p.LED_Z, FRONT_LEFT),
                             ("IR", p.IR_X, p.CONTROL_Z, FRONT_RIGHT),
                             ("encoder", p.ENC_X, p.CONTROL_Z, FRONT_RIGHT),
                             ("toggle", p.TOGGLE_X, p.BACK_ROW_Z, BACK),
                             ("HDMI ears", p.HDMI_X - p.HDMI_EAR_SPAN / 2, p.BACK_ROW_Z, BACK),
                             ("DC jack", p.DC_JACK_X, p.BACK_ROW_Z, BACK),
                             ("Pi ports", bx.PI_X1, bx.PI_ZT, BACK)):
        x0, x1, z0, z1 = box_
        assert x0 + 5 < x < x1 - 5 or what == "Pi ports" and x0 < x <= x1, f"{what} not in its slice"
        assert z0 + 3 < z < z1 - 3, f"{what} too close to the slice edge"
    for name, d, pins in SCREEN_VARIANTS:
        wall = bx.lcd_post_wall(d)
        posts = bx.lcd_posts(d, p.LCD_X, pins)
        span = (max(x for x, _ in posts) - min(x for x, _ in posts), max(z for _, z in posts) - min(z for _, z in posts))
        print(f"screen {name}: hole {d} -> screws on {span[0]:.1f} x {span[1]:.1f}, pins {'-X' if pins < 0 else '+X'}, "
              f"post wall beside the glass {wall:.2f}")
        assert wall >= 0.6, f"screen {name}: post too thin"
    lcd_r = bx.lcd_posts()
    assert all(FRONT_LEFT[0] + 3 < x < FRONT_LEFT[1] - 3 and FRONT_LEFT[2] + 3 < z < FRONT_LEFT[3] - 3
               for x, z in lcd_r), "screen posts cut by the slice"
    print("slices: screen + posts, Power, LED | IR, encoder | toggle, HDMI, AV, DC, Pi ports: all inside")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    front, back = bx.make_front_panel(), bx.make_back_panel()
    ladder, holes, pitch_x = make_ladder()
    pieces = {
        "front_left": front_print(slice_panel(front, *FRONT_LEFT)),
        "front_right": front_print(slice_panel(front, *FRONT_RIGHT)),
        "back": back_print(slice_panel(back, *BACK)),
        "ladder": Pos(0, 0, 0) * ladder,
    }
    from build123d import Compound
    mounts = make_screen_fixture()
    pieces["screen"] = Compound(mounts)
    bb = pieces["ladder"].bounding_box()
    pieces["ladder"] = Pos(-bb.center().X, -bb.center().Y, 0) * pieces["ladder"]
    check(pieces, holes, pitch_x)
    for name, part in pieces.items():
        export_step(part, str(OUT / f"panel_test_{name}.step"))
        export_stl(part, str(OUT / f"panel_test_{name}.stl"))
