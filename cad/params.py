"""Shared dimensions (mm). Every model imports from here so parts stay compatible.

Sections: tolerance gauge, print geometry, fits, cassette case, cartridge,
screws, and the cartridge slot. Values marked "measured" come from Kyle's
parts; values marked "nominal" must be measured before they are trusted.
"""

# --- Tolerance gauge -------------------------------------------------------
# Clearance per side between the test tab and each slot.
GAUGE_CLEARANCES = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40]

TAB_WIDTH = 20.0      # tab cross-section, long side
TAB_THICKNESS = 4.0   # tab cross-section, short side
TAB_TONGUE = 20.0     # length of the part that goes into the slot
TAB_HANDLE = 15.0     # length of the grip
TAB_HANDLE_WIDTH = 26.0

GAUGE_HEIGHT = 8.0    # plate thickness = slot depth
GAUGE_WALL = 6.0      # material between slots and around the edge
GAUGE_LABEL_SIZE = 4.0
GAUGE_LABEL_DEPTH = 0.6

# --- Print geometry (H2D, 0.4 mm nozzle) -----------------------------------
# Walls are whole multiples of the extrusion line width so the slicer lays
# full lines with no thin gap-fill; skins are whole multiples of layer height.
LINE_WIDTH = 0.42           # Bambu Studio default for a 0.4 mm nozzle
LAYER_HEIGHT = 0.2

# --- Chosen fit -------------------------------------------------------------
FIT_CLEARANCE = 0.20  # per side; default for PLA on the H2D, refine with the gauge if a fit matters

# --- Cassette case (measured inside cavity, pegless tray) -------------------
CASE_INNER_LENGTH = 103.0
CASE_INNER_HEIGHT = 64.0
CASE_INNER_DEPTH = 14.0
J_CARD_ALLOWANCE = 0.3      # J-card front panel sits inside the lid
CASE_CLEARANCE_EDGE = 1.0   # per side, length and height: drops in, lifts out
CASE_CLEARANCE_FACE = 0.6   # per side, thickness: after the J-card allowance

# --- Cartridge envelope -----------------------------------------------------
# Axes: X = long edge (left/right), Y = up (inserts downwards along -Y,
# long edge first), Z = thickness, front face (user side) at +Z.
CART_LENGTH = CASE_INNER_LENGTH - 2 * CASE_CLEARANCE_EDGE          # 101.0
CART_HEIGHT = CASE_INNER_HEIGHT - 2 * CASE_CLEARANCE_EDGE          # 62.0
CART_THICKNESS = (CASE_INNER_DEPTH - J_CARD_ALLOWANCE
                  - 2 * CASE_CLEARANCE_FACE)                       # 12.5
CART_TOP_CHAMFER = 9.0      # bevelled top corners mark which way is up
CART_BOTTOM_RADIUS = 2.5    # bottom corners, in the outline
CART_EDGE_CHAMFER = 0.8     # front/back perimeter; chamfer not fillet so the
                            # edge on the build plate prints without overhang
CART_INSERT_DEPTH = 22.0    # provisional: how far the long edge sits in the slot

# Halves: front (screw heads) and back (threaded inserts), split parallel to the face.
CART_FRONT_HALF = 5.0       # front half thickness; back half is the rest

# Label recess on the front face; sticker is cut to fit inside it.
# The label sits LABEL_BAND in from the top edge, the top bevels and the
# bottom edge (a brand band on top, a cassette-style text bar at the bottom),
# and LABEL_MARGIN in from the sides. Top corners are bevelled parallel to the
# outline's bevel.
LABEL_MARGIN = 4.0          # side frame width between outline and recess
LABEL_DEPTH = 5 * LAYER_HEIGHT # 1.0: deep enough that the slicer supports it face-down
LABEL_BAND = 11.6           # label inset from top edge, bevels and bottom edge;
                            # the screw rows and text lines sit in the middle of it
LABEL_SCREW_CLEARANCE = 1.5 # minimum gap between any counterbore and the label (checked)
LABEL_CORNER_RADIUS = 1.0   # softens sticker corners so they don't lift
STICKER_GAP = 0.3           # sticker is this much smaller than the recess, per side

# Engraved text on the front face (centred on the screw lines).
ENGRAVE_DEPTH = 0.6
TEXT_FONT = "Arial"
BRAND_TEXT = "LASERTRACK"
BRAND_TEXT_SIZE = 6.5
BRAND_LETTER_GAP = 1.0      # minimum gap between neighbouring letters' boxes. Arial's
                            # own spacing left some letters ~0.4 mm apart, too little for
                            # the slicer to lay walls between them (needs MIN_STROKE)
BAR_TEXT = "HI-FI  \u00b7  120 MIN"
BAR_TEXT_SIZE = 6.5         # was 3.5: strokes came out ~0.45 mm, too thin to print
# Engraved strokes must be at least this wide to print with a 0.4 mm nozzle:
# two extrusion lines. Arial Bold strokes are about 0.13 x the font size, so
# 6.5 mm is the smallest size that clears it (checked by the cartridge script).
MIN_STROKE = 2 * LINE_WIDTH
MAX_THIN_STROKE_FRACTION = 0.25  # share of ink allowed below MIN_STROKE (serifs, tips)

# Grip ribs: grooves on the left and right ends.
RIB_COUNT = 4
RIB_WIDTH = 1.6
RIB_DEPTH = 0.8           # leaves WALL - 0.8 = 1.30 mm (3 lines) behind each groove
RIB_PITCH = 4.0
RIB_CENTER_Y = 8.0          # above the slot line, so they stay visible

# Shell construction.
WALL = 5 * LINE_WIDTH       # 2.10 outer side walls: 2 loops per side + 1 centre line
SKIN_UNDER_LABEL = 6 * LAYER_HEIGHT  # 1.2 of solid face left under the label recess
SKIN_FRONT = LABEL_DEPTH + SKIN_UNDER_LABEL  # 2.2 front face
SKIN_BACK = 8 * LAYER_HEIGHT    # 1.6 back face

# Alignment lip: the back wall's inner half stands up as a lip; the front
# wall's inner half is cut away (rebate) so the lip slides in behind a thin
# outer skirt. Lip and rebate stop around the screw bosses and the ribs.
SKIRT = 3 * LINE_WIDTH      # 1.26 outer skin at the seam; it takes the knocks on insertion
LIP_THICKNESS = 2 * LINE_WIDTH  # 0.84
LIP_HEIGHT = 2.0
LIP_CLEARANCE = 0.1         # per side; snug press. FIT_CLEARANCE (0.2) would slide
LIP_TOP_GAP = 0.2           # rebate is this much taller so the lip never bottoms out

# --- Screws: M3 x 6 low pan head (hex socket) ------------------------------
# Kyle's screws: head 5.8 mm wide, 0.9 mm tall (measured).
# Both rows sit in the middle of their band (top band / bottom bar), level
# with the text. The bottom pair is the same distance in from the end as from
# the bottom edge; the top pair sits further in, toward the logo.
TOP_SCREW_X_INSET = 14.9    # from the end (was 11.9; moved 3 mm toward the logo)
SCREW_CLEARANCE_DIA = 3.4
SCREW_HEAD_DIA = 5.8
SCREW_HEAD_HEIGHT = 0.9
SCREW_LENGTH = 6.0          # under the head
COUNTERBORE_DIA = SCREW_HEAD_DIA + 2 * FIT_CLEARANCE   # 6.2
COUNTERBORE_DEPTH = 6 * LAYER_HEIGHT                   # 1.2: head sits 0.3 below the face;
                            # whole layers so the bridge layers below line up
SCREW_ROW_INSET = LABEL_BAND / 2   # 5.8: both rows, from the top / bottom edge
BOTTOM_SCREW_INSET = SCREW_ROW_INSET  # bottom pair, from the end
UNDER_HEAD = 1.2            # floor under the head that the screw clamps
BOSS_WALL = 3 * LINE_WIDTH  # around the counterbore, hanging from the front skin
# Thread mode. "pla": screw straight into a pilot hole (test prints).
# "insert": M3 x 4 heat-set insert (final). Posts are sized for the insert
# either way, so switching never changes the outside of the part.
# Only M3 goes into inserts (Kyle has M3 only); the Pi (M2.5) and screen (M2)
# screws always thread into PLA.
SCREW_MODE = "insert"       # 2026-12-12: final parts. Pilot-sized holes ruined inserts pressed into them
PILOT_HOLE_DIA = 2.6        # M3 thread-forming into PLA; 2.5-2.8 is typical
INSERT_HOLE_DIA = 4.0       # M3 x 4 heat-set insert (e.g. Ruthex short)
INSERT_LENGTH = 4.0         # NOMINAL: M3 x 4; Kyle to confirm from the packet
# The cartridge has its own switch: it is assembled once, so its M3 screws thread
# straight into PLA (Kyle, 2026-12-20). Its posts stay sized for an insert.
CART_SCREW_MODE = "pla"
M3_HOLE = INSERT_HOLE_DIA if SCREW_MODE == "insert" else PILOT_HOLE_DIA   # what an M3 screw threads into
INSERT_SPARE = 0.7          # a blind hole runs this far past the insert or the screw tip, whichever is deeper
HOLE_DEPTH = 5.5            # 0.7 deeper than the screw reaches
POST_WALL = 4 * LINE_WIDTH  # around the insert; inserts need ~1.5 mm to grip

# Internal ribs: two ribs across the short direction, standing on the back
# skin and stopping just under the front skin. Pressing either face lands on
# a rib, so the cartridge feels solid and sounds less hollow when it clicks
# home. They divide the cavity into a centre bay (NFC tag) and two side bays
# (weights).
INNER_RIB_X = 22.0          # rib centrelines at +/- this
INNER_RIB_THICKNESS = 3 * LINE_WIDTH  # 1.26
INNER_RIB_GAP = 0.2         # below the front skin, so the halves never touch there

# Front ribs: hang from the inside of the front skin, behind the label, where
# the face is thinnest (1.2 mm under the label) and flexed when pressed. They
# stop short of the back skin so an NFC sticker or weights still lie flat
# underneath, and they clear the back half's lip, ribs and posts.
FRONT_RIB_X = (-11.0, 0.0, 11.0)       # rib centrelines; internal, change freely
FRONT_RIB_THICKNESS = 3 * LINE_WIDTH   # 1.26
FRONT_RIB_BACK_GAP = 1.0               # above the back skin (NFC sticker, weights)

# --- Cartridge slot ---------------------------------------------------------
# Tracks: a groove up each end of the cartridge (back half only, off-centre
# in thickness) rides on a rail in the slot. The rails locate the cartridge
# and key it: a cartridge turned label-backwards meets a rail with no groove.
TRACK_Z = 4.0               # groove centre, measured from the back face
TRACK_WIDTH = 3.0
TRACK_DEPTH = 1.2           # into the end face
TRACK_LENGTH = 18.0         # from the bottom edge; stops below the slot line
TRACK_FLARE = 1.0           # groove mouth widens by this per side at the bottom edge
TRACK_PAD = 8 * LINE_WIDTH  # 3.36: end wall thickness behind the track region
RAIL_TOP_GAP = 2.0          # rail stops this far short of the groove's end
RAIL_TIP_CHAMFER = 0.8      # pointed rail top so the groove finds it

# Detent: spring ball plungers through the slot's back wall press on the
# cartridge's back face. Insertion: a shallow ramp at the bottom edge pushes
# the balls in, they ride flat for a few mm, then drop into a seat as the
# cartridge lands on the slot floor. Easy in (ramp angle), firmer out (seat rim).
# Plunger: stainless M6 x 10, hex socket, 20-pack on Amazon (B07T6TBNJN).
# NOMINAL values from typical M6 plungers -- measure when they arrive.
PLUNGER_THREAD = 6.0        # M6 x 1
PLUNGER_LENGTH = 10.0       # nominal
PLUNGER_BALL_DIA = 3.5      # nominal; measure
PLUNGER_BALL_TRAVEL = 1.0   # nominal: free ball protrusion from the body face; measure
PLUNGER_TAP_DIA = 5.0       # the plunger forms its own thread in PLA (teardrop hole)
PLUNGER_X = 30.0            # at +/- this; clear of the NFC area in the middle
PLUNGER_HEIGHT = 6.0        # ball centre above the slot floor
DETENT_DEPTH = 3 * LAYER_HEIGHT   # 0.6 seat depth in the back face (whole layers)
DETENT_SEAT_R = PLUNGER_BALL_DIA / 2 + 0.5  # seat groove radius; wider than the ball
DETENT_SEAT_OFFSET = 0.3    # seat sits this far above the ball so the preload
                            # pushes the cartridge down onto the floor (no rattle)
DETENT_PRELOAD = 0.1        # ball still compressed this much when seated
DETENT_LANE = 6.0           # seat and ramp length along X
DETENT_RAMP_ANGLE = 35.0    # degrees from the face: sets insertion force. The back
                            # face prints on the plate, so the ramp is an overhang;
                            # 35 deg keeps each layer within ~0.3 mm of the one below
DETENT_RAMP_DEPTH = 1.0     # at the bottom edge
DETENT_PAD = 8 * LAYER_HEIGHT  # 1.6: back skin locally doubled behind the seat

# Slot body. Prints upright, baseplate on the plate, mouth up.
SLOT_END_CLEAR = 0.5        # end face to slot wall; the rails locate the ends
SLOT_FACE_CLEAR = 0.3       # per face; the rails locate in thickness
SLOT_WALL = 8 * LINE_WIDTH  # 3.36 front and end walls
SLOT_BACK_WALL = 9.0        # holds the plunger thread; plunger's socket end sits just behind it
SLOT_FLOOR = 4.0            # under the pocket; the floor is the hard stop
SLOT_LEAD_IN = 1.5          # 45 deg chamfer round the mouth
BASE_THICK = 3.0
BASE_MARGIN = 8.0           # baseplate flanges beyond the slot's END walls only (X).
                            # Flush front and back so the NFC reader can sit right
                            # behind the back wall and the front panel parts in front.
BASE_HOLE_DIA = SCREW_CLEARANCE_DIA  # M3 mounting holes for the future box
BASE_HOLE_INSET = 4.0
BASE_CHAMFER = 0.6          # bottom edge on the plate

# --- Set-top box --------------------------------------------------------------
# Axes: X = width (left/right), Y = depth with the FRONT at -Y, Z = up, Z = 0 is
# the underside of the body (the feet hang below it). Style after Kyle's
# reference photos: a mint top shell and a tan bottom shell whose sides curl
# round, a lime chassis plate showing as a stripe at the seam, and white panels
# inset at the open front and back ends.
BOX_W = 250.0
BOX_D = 150.0
BOX_H = 72.0                # body; the cartridge stands ~40 mm above this
BOX_TOP_RADIUS = 20.0       # side curl of the top shell (outside)
BOX_BOTTOM_RADIUS = 20.0    # side curl of the bottom shell; its lowest part is a
                            # 45 deg facet so the bottom shell prints floor-down
SHELL_WALL = 7 * LINE_WIDTH # 2.94; the top spans 244 mm, so thicker than the
                            # cartridge's 5 lines to feel solid under a hand
BOTTOM_SKIN = 15 * LAYER_HEIGHT  # 3.0 floor (bottom shell prints floor-down)
PLATE_THICK = 15 * LAYER_HEIGHT  # 3.0 chassis plate (prints flat)
PLATE_TOP_Z = 32.0          # seam: bottom shell below, plate, top shell above
TILE_GAP = 0.2              # between the front and back top tiles (a crisp seam line)

# Front and back panels sit inside the open ends of the shells.
PANEL_THICK = 15 * LAYER_HEIGHT  # 3.0; panels print face-down, so whole layers
FRONT_PANEL_INSET = 4.0     # shell edge to panel face; a shadow line round the panel
BACK_PANEL_INSET = 2.0      # less at the back so the Pi's ports reach the panel face
FRONT_COMPONENT_DEPTH = 13.0  # room behind the front panel for its boards; the
                              # chassis plate stops this far behind the panel

# Shell screws: M3 from underneath, through a column in the bottom shell and
# the plate, into a tab on the top tile. One screw clamps all three parts.
# M3 x 35 pan head (to buy). Counterbored in the floor (bridge layers, prints
# floor-down without support).
SHELL_SCREW_X = 108.0       # flat part of the floor ends at ~113 (curl facet)
SHELL_SCREW_Y = (-44.0, -29.0, 12.0, 37.0)   # 2 per side on each top tile; the back pair
                            # stays clear of the Pi standoffs (y -11.5 and 46.5)
SHELL_SCREW_LENGTH = 35.0
TILE_TAB_THICK = 14 * LINE_WIDTH   # 5.88: tab under the top tile's side wall
TILE_TAB_HALF = 5.0         # tab half-length along Y around the screw
COLUMN_OD = 8.0
# Panels: two M3 x 6 (Kyle's) up through the floor into a tab on each panel.
PANEL_TAB_X = 80.0
PANEL_TAB_DEPTH = 10.0      # along Y, into the box
PANEL_TAB_WIDTH = 14.0      # along X
PANEL_TAB_THICK = 12 * LINE_WIDTH  # 5.04 along Z, standing on the floor (a wall in the print)
# Top edges of the panels, held by the top tiles (2026-12-31). Front: the tile
# has a groove that lowers over the panel's top edge (a lip in front, a stop
# behind). Back: a stop across the width, and two M3 x 6 through the panel's
# face into lugs. The tiles print standing, so Z here is in the layer plane
# (whole lines) and Y is up the print (whole layers).
PANEL_TOP_GAP = LAYER_HEIGHT        # 0.2 in Y, panel to lip and panel to stop
PANEL_LIP_DEPTH = 5 * LINE_WIDTH    # 2.10 down from the underside of the top, in front of the panel
PANEL_LIP_LEAD = 5 * LAYER_HEIGHT   # 1.0 chamfer that guides the panel into the groove
PANEL_STOP_DEPTH = 7 * LINE_WIDTH   # 2.94 down from the underside of the top, behind the panel
PANEL_STOP_LAND = 10 * LAYER_HEIGHT # 2.0 along Y at the stop's full depth
PANEL_TOP_SCREW_X = PANEL_TAB_X     # in line with the bottom screws
PANEL_TOP_SCREW_Z = 62.5            # counterbore 3 mm inside the panel's top edge; lug clears the jacks
PANEL_LUG_WIDTH = 24 * LINE_WIDTH   # 10.08 along X
PANEL_LUG_SOLID = 7 * LAYER_HEIGHT  # 1.4 behind the blind insert hole before the 45 deg ramp

# Feet: four printed bars glued into shallow pockets in the floor.
FOOT_W = 10.0               # X
FOOT_L = 40.0               # Y
FOOT_H = 5.0
FOOT_X = 85.0
FOOT_Y = 45.0
FOOT_POCKET = 5 * LAYER_HEIGHT   # 1.0
FOOT_CLEARANCE = 0.2

# Slot placement: the slot's top is flush with the box top (its rim shows as
# a bezel); it stands on four risers on the chassis plate.
SLOT_CENTER_Y = -30.0       # cartridge mid-thickness, from the box centre
RISER_OD = 8.0
SLOT_SCREW_LENGTH = 8.0     # M3 x 8 through the slot's base into a riser

# Raspberry Pi 4 (Kyle's). NOMINAL from the Pi 4 drawing: 85 x 56 board, M2.5
# holes 3.5 in from the edges, 58 mm apart along the board. Component side up
# with the Ethernet/USB end at the back panel, the USB-C/micro-HDMI/AV edge
# faces +X (the right wall) and the GPIO edge faces -X (the middle).
PI_L = 85.0
PI_W = 56.0
PI_T = 1.6
PI_HOLE_INSET = 3.5
PI_HOLE_SPAN = 58.0
PI_X0 = -3.0                # board's GPIO edge; the port edge (x0 + 56) stays clear of the slot's
                            # back-right riser (x 54.4) and leaves room for the plugs to the wall
PI_STANDOFF = 8.0           # plate top to board underside
PI_STANDOFF_OD = 6.0
PI_PILOT = 2.2              # M2.5 thread-forming into PLA
PI_PORT_OVERHANG = 2.5      # NOMINAL: Ethernet/USB faces beyond the board edge
PI_PORT_HEIGHT = 16.0       # USB stack above the board
PI_PORT_DEPTH = 21.0        # Ethernet jack length along the board
PI_FAN_STACK = 17.0         # heatsink + 30 mm fan above the board (envelope)
PI_GPIO_STACK = 22.5        # header + Dupont housings above the board
PI_PLUG = (12.0, 9.0)       # plug envelope across (Y) and up (Z), centred on each port
PI_PLUGS = ((11.2, 20.0),   # USB-C: right-angle plug, needs 20 (Kyle)
            (54.0, 40.0))   # AV: straight plug, needs 40 (Kyle). (Y from the board's front end, room in X)
                            # The micro-HDMI ports are unused (HDMI dropped 2026-12-03).

# Top grille over the Pi's fan: slots along Y.
GRILLE_SLOT_W = 2.5
GRILLE_PITCH = 5.0
GRILLE_X = 36.0             # extent across the slots (kept on the flat top)
GRILLE_Y = 50.0             # slot length

# Slot board headers in the box (slot_pcb.py). J1 and J2 point down; a straight
# dupont plug goes on each, and the plate has an opening under them.
HEADER_BODY_H = 2.5         # NOMINAL: plastic spacer of a 2.54 mm pin header
DUPONT_HOUSING_L = 14.0     # NOMINAL: dupont female housing length
DUPONT_WIRE_BEND = 8.0      # below the plug before the wires turn sideways
HEADER_OPENING_MARGIN = 3.0 # in X beyond the outer pins: fingers on the plugs
HEADER_OPENING_Y = 5.0      # in Y beyond the plug faces: room for the wires

# --- Front panel parts ----------------------------------------------------
# Every part is a parameter block so a different screen or button can be
# swapped in by editing values here.
CONTROL_Z = 44.0            # centre line of the screen, buttons, toggle and knob

# Screen: 1.54" 240x240 ST7789 module. Board and glass position MEASURED by
# Kyle 2026-12-01. Holes take M2 (an M2.5 screw won't pass). Glass height not
# measured (assumed centred).
# Seen from the front (glass side), the header pins are on the LEFT (-X).
LCD_X = -88.0               # centre of the glass and the window
LCD_BOARD = (43.6, 32.0)    # MEASURED: X (pins edge to far edge), Z
LCD_HOLE_EDGE = 1.5         # MEASURED: board edge to the hole's edge, both ways, all four
LCD_HOLE_DIA = 2.0          # FITTED 2026-12-03: fixture mount A (2.0) lined up; drill bits said 1.98-2.38. Sets the hole centres
LCD_HOLE_INSET = LCD_HOLE_EDGE + LCD_HOLE_DIA / 2
LCD_HOLES = (LCD_BOARD[0] - 2 * LCD_HOLE_INSET, LCD_BOARD[1] - 2 * LCD_HOLE_INSET)
LCD_GLASS_PIN_SIDE = 5.0    # MEASURED: board edge on the pins side to the glass
LCD_GLASS_FAR_SIDE = 8.0    # MEASURED: other edge to the glass (active screen; sets the window)
LCD_MODULE_FAR_SIDE = 3.5   # MEASURED 2026-12-03: other edge to the display module, which overhangs
                            # the active glass on that side; the far posts are cut flat short of it
LCD_GLASS = (LCD_BOARD[0] - LCD_GLASS_PIN_SIDE - LCD_GLASS_FAR_SIDE, 31.0)  # height NOMINAL, assumed centred
LCD_PINS_X = -1             # pins toward -X
LCD_BOARD_X = LCD_X - LCD_PINS_X * (LCD_GLASS_FAR_SIDE - LCD_GLASS_PIN_SIDE) / 2   # board centre
LCD_ACTIVE = 27.7
LCD_WINDOW_MARGIN = 0.6     # window larger than the active area, per side
LCD_FACE_HEIGHT = 2.0       # FITTED 2026-12-03: PCB top to glass face (post length); 3.0 left a 1 mm gap
LCD_PILOT = 1.7             # M2 thread-forming into PLA (screen holes take M2)
LCD_PCB_THICK = 1.6         # NOMINAL: standard board
LCD_SCREW_LENGTH = 5.0      # Kyle's M2 x 5
LCD_SCREW_SPARE = 0.6       # pilot runs this far past the screw tip
LCD_FACE_SKIN = 5 * LAYER_HEIGHT   # 1.0: panel left in front of the blind pilot (prints face-down)

# Buttons: 12 x 12 mm tactile switches (7.3 mm tall with plunger) soldered to
# a strip of perfboard behind the panel, pressed through printed caps.
BUTTON_X = (-48.0, -30.0, -12.0, 6.0, 24.0)   # Power, Play/Pause, Stop, Ch up, Ch down
CAP_DIA = 10.0
CAP_PROUD = 2.0             # in front of the panel face
CAP_FLANGE_DIA = 13.0       # behind the panel; keeps the cap in
CAP_FLANGE = 6 * LAYER_HEIGHT   # 1.2
TACT_SIZE = 12.0
TACT_HEIGHT = 7.3           # board to plunger top
BUTTON_BOARD = (-60.0, 40.0, 30.0, 60.0)   # perfboard x0, x1, z0, z1 (cut to size; ends short of the toggle)
BUTTON_BOARD_T = 1.6
BUTTON_BOARD_HOLE_INSET = 3.0
# IR receiver: on the button board, its lens (4 x 6 MEASURED) pressed against
# the back of the panel behind one perforation hole, so it doesn't show. IR_X,
# IR_Z must be a perforation point (box.py asserts it). No status LED (dropped
# 2026-12-03; the screen shows a boot spinner instead).
IR_X, IR_Z = 35.8, 48.73    # between Ch down and the toggle: one of only two perforations
                            # whose receiver body lands on the board clear of switches and posts
IR_BODY = (6.0, 7.0)        # NOMINAL: receiver body behind the lens (X, Z)
# Mode toggle (cartridge / TV), where the IR used to be, beside the knob.
TOGGLE_X = 48.0
TOGGLE_HOLE = 6.0           # TEST-FIT 2026-12-01 (ladder)
TOGGLE_NUT = 11.5           # NOMINAL: M6 nut across corners (perforation keep-out)
TOGGLE_BODY = (8.0, 13.0, 20.0)   # NOMINAL MTS-102: X, Z (lever moves up/down), depth incl. lugs

# Volume: EC11 rotary encoder with push, M7 bushing, 6 mm D shaft.
ENC_X = 88.0
ENC_HOLE = 7.0              # TEST-FIT 2026-12-01 (ladder)
ENC_BODY = (12.5, 12.5, 7.0)   # behind the panel (X, Z, depth)
ENC_SHAFT_DIA = 6.0
ENC_SHAFT_FLAT = 4.5        # across the D flat
KNOB_DIA = 32.0
KNOB_H = 14.0
KNOB_GAP = 1.5              # knob to panel face
KNOB_BORE_DEPTH = 10.0
KNOB_GRIP_COUNT = 24        # shallow flutes round the side

# Perforated intake round the controls (the fan pulls air in here and out the top).
PERF_DIA = 2.4
PERF_PITCH = 4.8
PERF_KEEPOUT = 3.0          # clear ring round each control
PERF_EDGE = 6.0             # clear band inside the panel edge

PANEL_TEXT = "LASERTRACK"
PANEL_TEXT_Z = 58.0
PANEL_TEXT_X = -12.0

# --- Back panel parts -----------------------------------------------------
BACK_ROW_Z = 50.0
# Right of the Pi's port window, behind which the AV plug runs to the wall.
DC_JACK_X, DC_JACK_HOLE = 75.0, 7.8     # 5.5 x 2.1 panel jack; TEST-FIT 2026-12-01 (ladder)
AV_JACK_X, AV_JACK_HOLE = 95.0, 8.0     # 3.5 mm 4-pole panel extension; TEST-FIT 2026-12-01 (8.0 on the DC row)

# --- Cartridge PCB and slot pogo pins (cartridge_pcb.py, slot_pcb.py) -------
# Shared with the KiCad board outlines (electronics/tools/boards.py). Design
# notes: docs/cartridge.md. Same cartridge frame as above (X length, Y up,
# Z = 0 at the back face).
# The board is clamped between the halves: lips under its long edges hold it
# in, ledges over them take the pogo pins' push. In print (both halves face
# down) the lips and ledges are walls in Y (whole lines) and every Z face is a
# whole layer from the plate.
CPCB_LENGTH = 81.0          # stops 0.5 short of the bottom screw posts' webs (x = +/-41.0)
CPCB_WIDTH = 7.9            # drawn outline in KiCad (layout.py); JLCPCB tolerance +/-0.2
CPCB_WIDTH_MEASURED = 7.8   # measured on Kyle's boards (2026-12-20); the pocket fits this
CPCB_THICK = 1.6            # standard FR-4; +/-10 % from the fab
CPCB_CORNER_CHAMFER = 1.0   # 45 deg on the four outline corners (Kyle); also clears the
                            # printed pocket's slightly rounded inside corners
CPCB_POCKET_Z = (10 * LAYER_HEIGHT, CART_THICKNESS - 13 * LAYER_HEIGHT)  # 2.0 .. 9.9
                            # 7.9 wide: 0.05 per side on the measured board, the closest
                            # whole-layer fit. Snug so the board braces the bottom edge
                            # against pinching (8.3 flexed). Centre unchanged (5.95).
CPCB_WINDOW_Z = (13 * LAYER_HEIGHT, CART_THICKNESS - 16 * LAYER_HEIGHT)  # 2.6 .. 9.3
CPCB_END_CLEAR = 0.2        # board end to pocket end, each end
CPCB_END_LIP = 1.0          # window stops this far inside the pocket ends
CPCB_LIP = 2 * LINE_WIDTH   # 0.84: lip under the board; the pads sit this far up
CPCB_GROOVE_PLAY = 0.2      # groove is this much taller than the board; the pins
                            # push the board up against the ledges when seated
CPCB_LEDGE = 5 * LINE_WIDTH # 2.10: ledge over the board, takes the pins' push; widest
                            # wall that still prints solid (3 lines delaminated)
CPCB_PART_KEEPOUT = 0.25    # parts on top stay this far inside the window line
CPCB_PART_HEIGHT = 8.0      # envelope checked above the board: connector + plug

# Contact pads: 6 along the length, gold, on the board's underside.
CPAD_COUNT = 6
CPAD_PITCH = 14.0
CPAD_X = tuple((i - (CPAD_COUNT - 1) / 2) * CPAD_PITCH for i in range(CPAD_COUNT))  # -35 .. 35
CPAD_SIZE = (3.0, 4.0)      # along X, across Z
CPAD_NAMES = ("5V", "GND", "TX", "RX", "SWIO", "3V3")   # box side; TX = box -> cartridge

# Pogo pins: Mill-Max 0906-2-15-20-75-14-11-0, from Mill-Max's drawing (Kyle's copy).
POGO_LENGTH = 5.0           # flange underside to tip, uncompressed (0906-2)
POGO_STROKE = 1.4           # max
POGO_MID = 0.7              # rated working travel
POGO_PLUNGER_DIA = 1.07
POGO_BARREL_DIA = 1.63      # press ring; the barrel above it is 1.5
POGO_FLANGE_DIA = 1.83
POGO_BARREL_H = 2.69        # flange underside to barrel top
POGO_TAIL = (0.43, 1.75)    # diameter, length below the flange
POGO_HOLE_DIA = 2.2         # through the slot floor: flange + clearance

# Slot PCB: screwed into a pocket in the slot's underside, pin flanges against
# the pocket ceiling, parts on the underside. The pocket locates the board so
# the pins line up with their floor holes.
SPCB_LENGTH = 84.0
SPCB_Z = (-8.3, 10.3)       # under the back wall (screws) to past the pins
SPCB_THICK = 1.6
SPCB_CORNER_CHAMFER = 1.0
SPCB_POCKET_CLEAR = 0.2     # per side, in X and Z
SPCB_POCKET_PLAY = 0.2      # pocket is this much deeper than the board
SPCB_FLOOR = 16 * LAYER_HEIGHT   # 3.2: slot floor above the board; sets pin compression
SPCB_SCREW_X = (-38.0, -14.0, 14.0, 38.0)   # M3 low pan heads up into the back wall
SPCB_SCREW_Z = -4.8         # middle of the slot's back wall
# 2.54 mm pin headers on the slot PCB's underside (to the Pi, to the WCH-LinkE).
# Their pin tails stick ~1.3 mm out of the board's top, so the pocket ceiling
# gets a relief groove over each row.
SPCB_HEADERS = ((-7.62, 7), (21.5, 2))   # (x of pin 1, pin count), 2.54 mm pitch
SPCB_HEADER_Z = 0.5                      # CAD z of both pin rows
SPCB_HEADER_RELIEF = (2.6, 10 * LAYER_HEIGHT)   # groove width, depth (2.0) into the floor

# --- Cartridge stencil jig (stencil_jig.py) ---------------------------------
# A plate that holds the cartridge board for stencilling (electronics/assembly.md).
# Z up, plate top at Z = JIG_PLATE_T, X along the board, the hinge edge at +Y.
STENCIL_SIZE = (150.0, 100.0)   # JLCPCB frameless, 0.10 mm; board openings centred
STENCIL_THICK = 0.10
CPCB_THICK_READING = 1.5        # Kyle's cheap calipers (2026-12-20); not trusted, so
                                # the jig is designed for 1.6 and checked at both
JIG_PLATE_T = 20 * LAYER_HEIGHT # 4.0
JIG_PROUD = 1 * LAYER_HEIGHT    # a 1.6 mm board stands 0.2 above the plate (0.1 at
                                # the 1.5 reading) so the stencil presses onto it
JIG_POCKET_DEPTH = CPCB_THICK - JIG_PROUD    # 1.4, whole layers
JIG_POCKET = (CPCB_LENGTH + 2 * FIT_CLEARANCE, CPCB_WIDTH_MEASURED + 2 * FIT_CLEARANCE)  # 81.4 x 8.2
JIG_NOTCH = (6.0, 3.0, 4.0)     # lift notch at each pocket end: width (Y), run under the
                                # board end, run past it (X); tweezers get under the board
JIG_NOTCH_DEPTH = 12 * LAYER_HEIGHT          # 2.4 from the top: 1.0 below the pocket floor
JIG_STENCIL_PLAY = 2.0          # per side inside the corner stops: line up by eye, then tape
JIG_STOP_WALL = 5 * LINE_WIDTH  # 2.10, prints solid
JIG_STOP_LEG = 12.0             # each leg of the L, from the stencil corner
JIG_STOP_H = 5 * LAYER_HEIGHT   # 1.0 above the plate
JIG_MARGIN = 4.0                # plate beyond the stops (front, left, right)
JIG_HINGE_MARGIN = 20.0         # plate beyond the stencil's hinge edge: room for tape
JIG_EDGE_CHAMFER = 0.6          # plate edges; bottom edge sits on the build plate
