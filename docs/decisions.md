# Decisions

Newest at the bottom. Each entry: what was decided, and why.

## 2026-11-16 — Toolchain

- **CAD is code, using build123d.** Parametric, free and open source, and the
  box and cartridges can share dimensions from one file so they stay
  compatible. Claude can write and check the models directly.
- **FreeCAD is the viewer.** Exported STEP files are opened in FreeCAD for
  inspection. FreeCAD was the first choice for modelling by hand; code CAD was
  chosen instead because it lets Claude do more of the work.
- **Bambu Studio is the slicer.** It imports STEP directly and supports the H2D.
- **Rejected:** Fusion 360 Personal (10-document cap, non-commercial licence),
  Onshape Free (designs are public), Blender (not parametric).

## 2026-11-16 — Electronics

- **Dev boards and breakouts only; no custom PCBs yet.**
- **Wiring is documented as pin-map tables in Markdown.** KiCad 10 is the
  fallback if a circuit gets too complicated for a table.
- **Wokwi** is available for simulating firmware and wiring before buying parts.
- **PlatformIO** for firmware, because it runs from the command line.

## 2026-11-16 — Project structure

- **One repo per project under `~/code/`**, with `cad/`, `firmware/`,
  `electronics/`, `docs/`, `vendor/`.
- **Knowledge lives in four places:** `~/.claude/CLAUDE.md` (Kyle's preferences
  across projects), `CLAUDE.md` here (this project), skills (procedures), and
  this file (decisions).
- **Skills are written after the work has been done once**, not up front. The
  first candidate is a "printable CAD" skill after the first real part prints.
- **No printer-facts file.** The H2D is consistent enough that a single
  `FIT_CLEARANCE` in `cad/params.py` is sufficient. A tolerance gauge model
  exists and can be printed if a fit turns out to matter.

## 2026-11-16 — Product direction

Full requirements are in `product.md`.

- **LaserTrack combines scheduled TV channels (FieldStation42) with
  cartridge-triggered playback (240-MP).** Kyle wants both behaviours in one
  device.
- **The cartridge is the centrepiece.** Its look and feel take priority.
- **Cartridges fit a standard cassette case, with a printed J-card.** Two
  screwed halves, visible hex screws on top, NFC tag inside.
- **Parts must be portable between a set-top box and an all-in-one TV.** The
  cartridge receptacle is designed as a standalone module for that reason.
- **V1 uses buttons on the box; the remote comes later.**
- **Navigation stays simple**, following 240-MP.
- **Print material is matte PLA.**
- **Leaning towards reading the NAS share directly and skipping Plex.** Not
  final.

## 2026-11-17 — Cartridge, first pass

Model: `cad/models/cartridge.py`, dimensions in `cad/params.py`.

- **Long-edge insertion, landscape label (N64-style).** Short-edge insertion
  with 2/3 sticking out would look odd. The portrait poster goes on the J-card;
  the cartridge gets a horizontal version of the art.
- **Envelope 101 x 62 x 12.5 mm**, from the measured inside of Kyle's cases
  (103 x 64 x 14, pegless trays). 1.0 mm clearance per side on length and
  height so it drops in and lifts out freely; 0.3 mm allowed for the J-card,
  then 0.6 mm per face. `FIT_CLEARANCE` (0.2) is for printed parts that mate,
  such as the cartridge in the box slot, not for the case.
- **Provisional insertion depth 22 mm** (about 1/3 in, 2/3 visible). Will be
  revisited when the NFC reader position and the slot are designed.
- **Two halves split parallel to the face**: front 5 mm (label recess, screw
  heads), back 7.5 mm (threaded inserts, pocket for NFC tag and weights).
- **M3 x 6 socket head cap screws from the front, into M3 x 4 heat-set
  inserts** in the back half. Inserts because machine screws strip PLA after a
  few cycles. Heads sit 0.2 mm below the face in counterbores.
- **Bevelled top corners (7 mm) mark which way is up**; bottom corners rounded.
- **Perimeter edges are chamfered, not filleted**, so the edge on the build
  plate prints without an overhang. Each half prints face-down.
- **Label recess 0.4 mm deep with notches around the screws.** The sticker
  outline is exported as `cad/out/cartridge_sticker.svg` for the H2D cutter,
  0.3 mm smaller per side than the recess.
- **Grip ribs**: four grooves on each end, above the slot line.
- **Renders for checking models**: `cad/render.py` (PyVista/VTK, dev
  dependency) writes PNGs so Claude can inspect models without FreeCAD.

## 2026-11-17 — Cartridge front face, second pass

- **Label is a plain wide shape with no screw notches.** The notched outline
  was fiddly to cut and apply. Top and bottom edges now stop 1.5 mm short of
  the counterbores; top corners are bevelled parallel to the outer bevel;
  1 mm corner radius so sticker corners don't lift. Sticker is 92.4 x 38.4 mm,
  about 2.4:1, which happens to match the 2.39:1 cinemascope ratio.
- **Top band carries an engraved "LASERTRACK"** (6.5 mm Arial Bold); **bottom
  bar carries fake cassette text** ("HI-FI · 120 MIN", 3.5 mm). Engraved
  0.6 mm deep. The bottom bar sits inside the slot when inserted, so it is
  only seen in the hand.
- **Outer top bevel increased from 7 to 9 mm** for more presence.
- **Screws moved to 9 mm from the ends** (7 mm from top/bottom) so the top
  counterbores keep about 2 mm of wall against the bigger bevel.

## 2026-11-18 — Cartridge as thin shells with posts and an alignment lip

Supersedes the solid halves and back pocket from the first pass.

- **Walls are whole multiples of the 0.42 mm line width** (H2D, 0.4 mm
  nozzle): outer walls 5 lines (2.10), seam skirt 3 lines (1.26), lip 2
  lines (0.84), counterbore bosses 3 lines (1.26), insert posts 4 lines (1.68,
  inserts need about 1.5 mm to grip). Face skins are 8 layers (1.6 mm).
  Plastic per cartridge dropped from about 54 to 25 cm^3; the 9.3 mm interior
  is free for the NFC tag and weights.
- **Why these thicknesses, given the slicer hollows thick walls.** Bambu
  Studio's standard profile prints 2 wall loops and fills anything thicker with
  sparse infill (about 15%). Every wall here is 5 lines or fewer, so it prints
  as perimeters only, effectively solid; the 1.6 mm skins equal the default 3
  bottom + 5 top shell layers, so they are solid too. Making walls thicker in
  CAD would add infill, not strength. The skirt went from 2 to 3 lines and the
  outer wall from 4 to 5 because the seam edge takes knocks every time the
  cartridge goes into the slot.
- **Screw joint near the front face.** Bosses hang from the front skin around
  each counterbore; posts rise from the back skin to meet them 4.4 mm below the
  face. The heat-set insert sits at the top of the post, so the screw only
  crosses a 1.2 mm floor under its head and 4.8 mm of it is in the insert.
- **Lip and rebate at the seam.** The back wall's inner half stands up as a
  2 mm lip; the front wall's inner half is cut away 2.2 mm deep so the lip
  slides in behind a 1.26 mm outer skirt. 0.1 mm clearance per side for a snug
  press that holds without screws (`FIT_CLEARANCE` 0.2 would slide). The lip
  stops around the corner bosses and behind the grip ribs, where the wall
  stays full thickness.
- **Grip grooves reduced to 0.8 mm deep** so 3 lines (1.30 mm) of wall remain behind them.
- **Orthographic close-up renders** (`render.py --focus`) are used to check
  sections through the joint.

## 2026-11-18 — Low pan-head screws; QC before hand-off

- **Screws are Kyle's M3 x 6 low pan heads: 5.8 mm head, 0.9 mm tall.**
  Counterbore is 6.2 mm (head + `FIT_CLEARANCE` per side) and 1.1 mm deep, so
  the head sits 0.2 mm below the face. The earlier 3.2 mm counterbore was sized
  for socket head cap screws and was far too deep.
- **The joint moved up to 2.3 mm below the face.** Posts now rise 8.6 mm from
  the back skin into the front half; the screw crosses a 1.2 mm floor and has
  4.8 mm of thread in the M3 x 4 insert. Insert hole is 5.5 deep (0.7 below
  the screw tip).
- **QC rule.** A text-placement error (both engraved lines stacked in the
  middle) reached Kyle because only some views were re-rendered after a
  rewrite. Before handing off any model: clear `cad/out/renders/`, rebuild,
  render every view of every part, look at all of them, and confirm the
  printed checks pass. The cartridge script now asserts that each engraved
  line sits clear of the label.

## 2026-11-18 — Print orientation corrected

- **Front half prints face up; back half prints back-face down.** The earlier
  note ("each half face-down, no supports") was wrong for the front half:
  face-down, the label recess, engraving and counterbores are pockets on the
  plate whose ceilings bridge over air, and the 92 x 38 mm label pocket (only
  0.4 mm deep) would sag. Face up, those features are top surfaces and the
  label floor comes out flat for the sticker. The hidden underside (skin and
  bosses) takes tree supports from the build plate.
- **Slicer:** import the two STEP files (not the assembly, not STL), Bambu
  Studio's 0.20 mm Standard profile for the H2D, matte PLA, textured PEI plate.
  Supports on for the front half only: tree (auto), on build plate only. Check
  the preview that no support lands in the 2.2 mm rebate at the seam; paint a
  support blocker there if it does. Keep elephant-foot compensation on (it
  protects the 0.1 mm lip clearance).

## 2026-11-18 — Both halves print face-down; test screws go into PLA

Supersedes "Print orientation corrected" above.

- **Front half prints face-down, with support only in the label recess.** Kyle
  has printed a cartridge with a label recess this way (support in the recess)
  and it worked; it also puts the textured-plate finish on the show face.
  The engraving (0.6 mm, small letter spans) bridges without support.
- **Counterbores print face-down without support** using bridge layers: the
  first layer over the counterbore leaves a slot the width of the clearance
  hole, the next leaves a square, then the round hole continues. Each layer
  bridges onto solid material. For this to line up with real layers the
  counterbore is a whole number of layers: 1.2 mm (head 0.3 mm below the face).
  The model asserts that every feature cut into the face is whole layers.
- **Test prints screw straight into PLA** (`SCREW_MODE = "pla"`, 2.6 mm pilot
  hole, 2.4 mm of post wall around it). Final cartridges switch to
  `"insert"` (4.0 mm hole for M3 x 4 heat-set inserts). Posts are sized for
  the insert in both modes, so switching never changes the outside.
- **Slicer:** import the two STEP files, flip the front half face-down. Support
  on, on build plate only; if it doesn't put support in the label recess,
  paint a support enforcer on the recess. No support needed anywhere else.

## 2026-11-18 — Label recess 1.0 mm deep

- **Recess deepened from 0.4 to 1.0 mm (5 layers).** At 0.4 mm Bambu Studio
  generated no support in the face-down recess. The ESPHome cartridge player
  on Printables, which Kyle has printed successfully, uses a 1 mm recess and
  the slicer supports it. With the default 0.2 mm support gap, 1 mm leaves
  room for real support layers.
- **Front skin is now 2.2 mm** (`LABEL_DEPTH + SKIN_UNDER_LABEL`), keeping
  1.2 mm of solid face under the label. Interior cavity drops from 9.3 to
  8.7 mm. The sticker now sits about 0.8 mm below the frame, which also
  protects its edges.

## 2026-11-18 — Screw layout, bottom text, internal ribs

- **Every screw is equidistant from its two nearest edges.** Kyle's call, for
  looks. Top pair: 7 mm from the top edge and 7 mm from the bevel, which moves
  them in to 11.9 mm from the ends (closer to the centre line). Bottom pair:
  centred in the bottom bar, 5.8 mm from the bottom and 5.8 mm from the ends.
  The label now sits a uniform 11.6 mm (`LABEL_BAND`) in from the top edge,
  bevels and bottom edge.
- **Bottom text 3.5 -> 6.5 mm.** At 3.5 mm Arial Bold strokes are ~0.45 mm, about
  one line with a 0.4 mm nozzle, and printed badly. Strokes scale at ~0.13 x
  the font size, so 6.5 mm is the smallest that gives two-line (0.84 mm)
  strokes. Same as the brand line, which prints well. The cartridge script now
  measures the strokes and fails if more than 25% of the ink is under 0.84 mm.
- **Two internal ribs** (3 lines, 1.26 mm) across the short direction at
  x = +/-22, from the back skin to 0.2 mm under the front skin. Pressing either
  face lands on a rib, so the shell feels solid and sounds less hollow when it
  clicks home. They leave a 42.7 mm centre bay for the NFC tag and side bays
  for weights.
- **Bottom posts are webbed to the corner walls.** At 5.8 mm in, the post sat
  0.02 mm off the wall, a sliver the slicer can't print.

## 2026-11-18 — Cartridge slot: tracks plus ball-plunger detents

Models: `cad/models/slot.py` (slot with baseplate) and the slot features in
`cad/models/cartridge.py`. Research summary: a click feels crisp when
resistance builds and then drops away suddenly (the "tactile ratio" in switch
design), not when force is high. So friction is kept low everywhere except one
detent, and the cartridge lands on a hard floor as the detent drops.

- **Spring ball plungers, not printed springs.** The slot sees every insertion
  for years; with plungers its wearing part is steel, and each cartridge's
  seat only sees that cartridge's insertions. PLA flexures fatigue and creep.
  The feel is tuned by screwing the plungers in or out. PETG printed springs
  are the fallback (Kyle has PETG).
- **Plungers: stainless M6 x 10 hex-socket, 20-pack (Amazon B07T6TBNJN).**
  Easy to get. Ball 3.5 mm and travel 1.0 mm are NOMINAL (typical M6); Amazon
  blocked automated reading, so measure them when they arrive and update
  `params.py`.
- **Plungers press on the back face, not the ends.** An M6 body is 6 mm wide;
  putting it in an end rail would need a track wider than the back half, and it
  would cross the seam. On the back face the ball works on a flat, solid skin
  (doubled to 3.2 mm behind the seat), the plunger sockets are hidden at the
  back of the box, and the preload pushes the cartridge forward against the
  rails. Two plungers at x = +/-30, 6 mm above the floor: clear of a centred NFC
  tag and a reader behind the slot.
- **Detent profile.** A 35 deg, 1.0 mm entry ramp at the bottom edge (35 deg
  rather than shallower because the back face prints on the plate and the ramp
  is an overhang), a short flat, then a 0.6 mm (3-layer) cylindrical seat
  wider than the ball (R 2.25). The seat sits 0.3 mm above the ball, so the
  preload drives the cartridge down onto the floor (no rattle) and the click
  coincides with landing. Insertion climbs 35 deg; removal climbs the 43 deg
  seat rim, so it goes in easier than it comes out.
- **Tracks on the ends, back half only, off-centre (z 2.5–5.5).** They locate
  the cartridge (rails fill the track less `FIT_CLEARANCE` per side) and key it:
  turned label-backwards, the tracks are on the wrong side and the cartridge
  stops on the rails. 1.2 mm deep, running 18 mm up from the bottom edge so
  they're hidden when inserted; the end wall is thickened to 3.36 mm behind
  them. The rails start 6 mm below the mouth with pointed tops.
- **Everything else has clearance** (0.5 mm at the ends, 0.3 mm at the faces)
  so nothing drags before the click; a 1.5 mm lead-in chamfer round the mouth.
- **Slot prints upright, baseplate down, no support.** Plunger holes are
  horizontal 5.0 mm teardrops; the plunger forms its own thread in them (9 mm
  of engagement). Slice the slot with 4+ wall loops so the threads bite
  perimeters rather than sparse infill. Baseplate has four M3 holes for the
  future box.
- **Setting the plungers:** screw in until the ball stands 1.1 mm proud of the
  back wall face (body flush to +0.1), then tune by feel. The slot script
  prints this number from the measured ball values.

## 2026-11-18 — Top screws level with the logo; logo letter spacing

Supersedes the top-screw placement in "Screw layout, bottom text, internal ribs".

- **Top screws and the logo sit in the middle of the top band**, 5.8 mm below
  the top edge, the same as the bottom row and bottom text in the bottom bar.
  `LABEL_BAND` (11.6) is now a plain parameter; both screw rows and both text
  lines are derived from it.
- **Top screws moved 3 mm toward the logo**: 14.9 mm from the ends (was 11.9).
  Counterbore clearances: 2.7 to the top edge, 5.2 to the bevel, 2.7 to the label.
- **Logo letters laid out one by one with 1.0 mm between letter boxes.** With
  Arial's own spacing some letters were ~0.4 mm apart, not enough for the
  slicer to lay walls between them (two lines, 0.84 mm). The logo is now 49.2 mm
  wide (was 44.3). A raster check confirms no plastic narrower than 0.84 mm is
  left between letters; what the check still flags is inside-corner rounding
  and the small counter inside each A.
- **Top posts webbed to the top wall**, like the bottom ones: at 5.8 mm in, the
  post edge sat 0.02 mm off the wall.

## 2026-11-18 — Software architecture

Details in `product.md` (Software, Media).

- **FieldStation42 for channels, plus a small LaserTrack daemon in Python for
  everything else** (option (a)). Scheduling channels is most of FS42's work,
  so rewriting it (option (c)) would waste effort; 240-MP (option (b)) has no
  channels and is C++/Qt under GPL. We borrow 240-MP's look, not its code.
  Python matches FS42 and the `python-plexapi` library.
- **The daemon owns all input** and switches modes by stopping FS42's player
  and starting its own mpv, and back. Buttons change meaning by mode, so
  letting FS42 and mpv read keys directly would make them fight.
- **Cartridges play through Plex; channels read the NAS share.** Supersedes
  the "skip Plex" lean of 2026-11-16, for cartridges only. Kyle wants a
  cartridge to resume where he left off and to show up in Plex's Continue
  Watching on his phone; that needs Plex's saved positions and progress
  reports. Channels must not touch Plex watch history.
- **A cartridge stores only its tag UID**; the box holds the mapping. Tags are
  Kyle's NTAG215 stickers.
- **No menus on the TV; cartridges are assigned from a web page on a phone.**
  Keeps the TV side passive and the button count low, following 240-MP's
  "navigation is not complicated".
- **No duplicate transcoded library for the channels.** Kyle's call: disk
  space is expensive. How channels get playable quality is still open.

## 2026-11-18 — Electronics, first pass

Parts list in `product.md` (Hardware).

- **Raspberry Pi 4 only, no microcontroller in V1.** The RC522, buttons, knob,
  IR receiver and screen all wire to Pi GPIO. Considered a Raspberry Pi Pico
  as a USB front-panel controller. It would give instant-on (the Pi takes
  20–30 s to boot), precise LED timing, a self-contained receptacle module,
  and protect the Pi from wiring mistakes, at the cost of a second program and
  a serial link. For buttons and NFC it adds no reliability: Linux's kernel
  drivers (`gpio-keys`, `rotary-encoder`) work on interrupts and don't drop
  presses, and NFC reliability depends on the antenna, not the board. Plain
  cartridge LEDs can run from a GPIO pin through a transistor. A Pico comes in
  only if the cartridge LEDs become colour effects: addressable LEDs and
  smooth hardware fades on the Pi 4 would use the PWM block that drives the
  headphone-jack audio, which the CRT needs.
- **Output chosen by a DIP switch read at boot** through a conditional
  `[gpioN=1]` section in `config.txt`. Only one TV is connected at a time and
  it rarely changes, so a boot-time switch is simplest and most reliable.
  Mirroring both outputs at once was considered and dropped (fiddly on a Pi 4);
  an HDMI-to-composite converter was rejected because the Pi's own composite
  looks better on a CRT.
- **1.54" 240×240 IPS LCD (ST7789), not OLED.** A colour OLED's blacks look
  better, but a channel number shown for hours would burn in. The LCD also
  has more pixels (240×240 vs 128×128).
- **Controls: Power, Play/Pause, Stop/Eject, Ch ▲, Ch ▼, and a volume knob
  with push-to-mute.** Power is on GPIO3, which can both shut the Pi down
  safely and wake it.
- **IR receiver in V1; the remote itself later.** The receiver costs about $1
  and Linux supports it out of the box; adding the window to the front panel
  now avoids redesigning the box. A custom printed remote is a separate
  project (its own microcontroller, battery life, enclosure).
- **Also in the box:** heatsink and temperature-switched fan, panel-mount
  back-panel ports (USB-C, HDMI, Ethernet, RCA), official 5 V 3 A supply.

## Open questions

See the **Open** items in `product.md`. The biggest are how channels play the
Blu-ray rips without a duplicate library, which NAS and network the box uses,
and the cartridge's internal layout within a cassette's 12 mm thickness.

## 2026-11-19 — Software v1

Code: `software/`; setup and test plan in `software/README.md`.

- **Pi OS 64-bit with desktop (Trixie).** FieldStation42's docs recommend
  Trixie, and its player opens a window, so the desktop session is kept.
  Running without a desktop was not confirmed in its docs.
- **`software/` holds the Pi code**, separate from `firmware/`, which stays
  for PlatformIO microcontroller projects.
- **Media share mounted read-only.** Only `//192.168.1.157/storage/media` is
  mounted, at `/mnt/media`, with `ro` and read-only file modes; setup refuses
  to finish unless a test write fails. Kyle's priority is that nothing on the
  Pi can harm the library. A read-only OMV user for the Pi is the next layer
  (server-side, so it holds even if the Pi is misconfigured).
- **FieldStation42 sees the library through symlinks.** FS42 has no SMB
  support of its own; its docs recommend symlinking content folders into its
  catalog. A symlink is only a pointer; removing it removes the pointer.
- **FS42 runs as our own systemd user service (`fs42.service`)**, started and
  stopped by the daemon. Not FS42's `install_services.sh`, so the service name
  and behaviour are known and nothing starts it behind the daemon's back.
  Both start from the desktop session (XDG autostart) because they need its
  Wayland display.
- **One `mpv.conf` for both players.** FS42 sets no decoder options and has no
  setting to pass them, but its mpv reads `~/.config/mpv/mpv.conf`.
- **The MKV question is answered by measuring.** `lasertrack probe` sorts every
  file by codec (Pi 4: H.264 8-bit and HEVC in hardware; MPEG-2, VC-1, AV1 and
  H.264 10-bit in software). `lasertrack bench` plays samples on the real
  output and counts dropped frames per decoder setting. Fixes for failing
  files are chosen after seeing how many there are.
- **Cartridges on composite play a Plex transcode (720x480, 2 Mbps).** The NAS
  has hardware transcoding, and the Pi then never decodes a Blu-ray stream for
  a cartridge, whatever its codec. HDMI direct-plays the file.
- **Plex sign-in by plex.tv/link code.** No password typed on the Pi; the
  token is in a 0600 file. The server is found by name through the account,
  so its IP isn't hard-coded.
- **Own RC522 driver.** The common Python libraries return only the first 4
  bytes of a 7-byte NTAG215 UID. The driver does the full ISO 14443A select
  and halts the tag after each read so the next poll wakes it again. Removal
  needs 3 missed polls (~0.5 s) so a single missed read doesn't eject.
- **RC522 on SPI0 CE0, reset on GPIO 25** (`electronics/rc522.md`). CE1 is
  left for the LCD; GPIO 3 for the power button.
- **Simulated reader** on the web page, so Plex playback can be tested before
  the reader is wired.
- **Composite is NTSC 480i** (`video=Composite-1:720x480@60ie`), assumed for a
  North American CRT. `setup_pi.sh output` switches between composite and HDMI
  until the DIP switch exists.

## 2026-11-19 — Raw MKVs play on the Pi 4: measured, no re-encoding

First run on the Pi (Pi 4 2 GB, Wi-Fi, composite 480i). `lasertrack probe`
over the whole library (1,660 files): 1,238 H.264 1080p (median 26, max
41 Mbps), 172 HEVC 10-bit **4K** (Seinfeld, Casper; median 66, max 86 Mbps),
178 HEVC 10-bit SD (Golden Girls), 72 VC-1 1080p (3 films, The Office S5).
Audio is mostly DTS-HD MA.

`lasertrack bench` on the CRT showed every dropped frame was at the display,
never the decoder: mpv's default high-quality scalers can't take 1080p/4K down
to 480 lines on the Pi 4's GPU (25% dropped for H.264).

- **`profile=fast` in `mpv.conf`** (cheap bilinear scaling): H.264 dropped
  0%. At 480 lines the quality difference can't be seen.
- **`hwdec=v4l2m2m-copy,drm`**: H.264 on the Pi's stateful decoder, HEVC
  (including 4K 10-bit) zero-copy via `drm` (`drm-copy` dropped 43%, software
  11%). VC-1 falls through to software.
- **Result with that `mpv.conf`: 0% dropped in every group over Wi-Fi**,
  including the 86 Mbps 4K file. VC-1 is marginal (0% and 1.8% in two runs)
  and may stutter occasionally; `vd-lavc-skiploopfilter=all` is the next
  lever if it does.
- **So channels read the raw files** and the "no duplicate library" goal holds.
  Supersedes the open question in `product.md` (Media).
- **Plex is reached directly at `http://192.168.1.232:32400`.** Discovery
  through plex.tv worked but tried dead addresses (Docker bridge, IPv6) for
  about a minute first.
- **FieldStation42's first catalog build is slow** over Wi-Fi: it ffprobes
  each file one at a time for duration (~22 min for 1,660 files), then again
  for chapters. Results are cached, so later rebuilds only see new files.

## 2026-11-20 — First end-to-end run: channels and a cartridge on the CRT

- **FS42 channels need a bump folder even when commercial-free.** It fills
  the gap between a show's end and the next slot with bumps, and failed to
  schedule (`KeyError: 'bump_dir'`) without one. `lasertrack fs42-setup` now
  generates placeholder station-ID clips (colour bars with the channel name;
  10, 30, 60 s) on the SD card, and sets `break_strategy: "end"` so all
  filler comes after the show, never inside a film. Real bumps or commercials
  can replace them; their look is not decided.
- **Placeholder clips rather than FS42's "autobump".** Autobump renders a web
  page through a browser engine, a heavy and untested dependency on a 2 GB Pi.
- **FS42's schedule agent is on** (`main_config.json`: add a week when a day
  is left). `--add_week` built only ~3.5 days.
- **Channels verified:** channel 3 tuned to Interstellar at the scheduled
  point, H.264 on the hardware decoder, 0 dropped frames, mpv ~83% of one
  core. Audio goes to the 3.5 mm jack (PipeWire's default "Built-in Audio",
  bcm2835 Headphones), so composite carries sound without extra setup.
- **Cartridge verified (simulated tag):** insert → UNASSIGNED card and FS42
  stopped → assign Casper from the web page → plays. Plex sends the 4K HEVC
  film as 718x404 H.264 at ~1.3 Mbps (hardware decoded, 0 drops). Remove →
  channels return.
- **Plex ignores positions under 60 s** and keeps the previous one. A
  cartridge pulled in its first minute doesn't move the saved position. This
  is Plex's rule; no change needed.

## 2026-11-20 — Cartridge front ribs

- **Three ribs hang from the inside of the front skin, behind the label**
  (x = -11, 0, +11; 3 lines, 1.26 mm). Kyle's print showed the label area is
  the flexy part: it is the thinnest face (1.2 mm under the 1 mm recess) and
  the centre bay spans 42.7 mm between the back half's ribs. They stop 1.0 mm
  above the back skin so an NFC sticker or weights still lie flat under them,
  and stay inside the back half's lip so the halves close. Positions are a
  param (`FRONT_RIB_X`); they are internal, so they can change freely.

## 2026-11-20 — Set-top box, first pass

Model: `cad/models/box.py`; parts to buy: `electronics/box-parts.md`.

- **Look follows Kyle's reference photos**: mint top shell and tan bottom shell
  with curled sides, a lime chassis plate showing as a 3 mm stripe along the
  seam, white panels inset in the open front and back ends, orange knob,
  black bar feet. Body 250 x 150 x 72 mm plus 5 mm feet; the cartridge stands
  40 mm above the top. 72 rather than 65 because the slot (26 mm) must be
  flush with the top and the Pi's GPIO plugs (22.5 mm over the board) must
  clear the top curl.
- **The slot's rim is the bezel.** The slot module stands on four risers on
  the plate, its top flush with the box top, so insertion depth and the
  visible 40 mm are unchanged and the module stays self-contained for the
  all-in-one TV.
- **Slot baseplate flanges moved to the ends only.** The old 8 mm all-round
  baseplate blocked the spot right behind the back wall where the NFC reader
  has to be. Pocket, rails and plungers are unchanged; the slot already
  printed still works as a test piece but the box needs a reprint.
- **Top shell prints standing on its front end**; every curve is then in the
  layer plane, so the curls print clean (the reference was printed this way,
  hence its tiles). It is split into two tiles at the slot's back wall so the
  slot notch is open at the top of the print.
- **Bottom shell prints floor-down.** Its lowest curl is a 45 deg facet, so
  nothing overhangs past 45 deg, and screw columns can rise from the floor.
- **One screw clamps three parts:** M3 x 35 from underneath, through a column
  in the bottom shell and the plate, into a tab under the top tile (eight in
  all). Counterbores in the floor use the cartridge's bridge-layer trick.
  Panels are held by two M3 x 6 each, up through the floor into a tab. All
  screws are on the underside, so the top and sides stay clean.
- **Pi 4 on the plate at the back right**, Ethernet/USB end straight through
  a cutout in the back panel (no extension cables for those), cable edge
  facing the middle, fan exhausting through a slotted grille in the top.
- **NFC reader stands upright 3 mm behind the slot's back wall**, through a
  slot in the plate, on a printed cradle whose height (`READER_BOTTOM_Z`) is
  set after the read test. Its loop is ~16 mm below a sticker placed low in
  the cartridge's centre bay. Unproven: test before trusting it.
- **Power: 5 V 4 A barrel-jack supply (Mean Well GST25 series) into a
  panel-mount 5.5 x 2.1 jack, then a short barrel-to-USB-C lead into the
  Pi.** A fixed 5 V supply avoids the Pi 4's USB-C cable and charger
  problems and looks cleaner; going through the Pi's USB-C keeps its input
  protection, which feeding the GPIO 5 V pins would bypass. 4 A leaves room
  for the fan, screen and cartridge LEDs. Supersedes the official USB-C
  supply and panel USB-C in the 2026-11-18 electronics pass.
- **Back panel:** power jack, one 3.5 mm 4-pole AV jack (Kyle's cable splits
  it into video and stereo audio, so no RCA jacks), HDMI, the Pi's own
  Ethernet/USB, and the HDMI/composite switch.
- **Output switch is a panel-mount mini toggle instead of a DIP switch.** It
  mounts in a round hole on the back panel; a DIP switch needs a board behind
  a window. It loses the spare DIP positions; add a second toggle if one is
  wanted.
- **Front panel:** screen, five buttons on printed caps, IR window, status
  LED, volume knob, engraved LASERTRACK, and a perforated field that is the
  fan's air intake. Screen: Adafruit 1.54" 240x240 ST7789 (product 3787).
  Buttons: 12 x 12 tactile switches on a perfboard strip. Knob: EC11 encoder.
  None are bought yet; each has a param block so another part can be swapped
  in.
- **Bought parts are modelled as stand-ins** (Pi with plug envelopes, screen,
  button board, encoder, reader, jacks) and the build fails if any part
  overlaps another.

## 2026-11-21 — Wait for the clock at boot; no channel-change effect; RC522 wired

- **Channels start only after the clock has synced.** The Pi 4 has no
  battery-backed clock: after a reboot it ran on Friday's saved time, the
  services started, then NTP jumped the clock 34 hours forward. FieldStation42
  stayed in a slot that had ended (Interstellar's filler at 21:20 instead of
  Galaxy Quest from 21:00) until restarted. The daemon now waits up to 2 min
  for `NTPSynchronized=yes` before starting FS42, and restarts FS42 once if
  the sync comes later. A battery RTC (the Pi 5 has one; a Pi 4 needs an
  add-on board) would remove the dependency on the network.
- **FS42 runs with `-t none` (no channel-change effect).** Its default "short"
  effect degrades reception with an mpv `geq` filter that computes every
  pixel on the CPU over full 1080p frames; on the Pi 4 that stuttered and
  garbled the picture. If a static effect is wanted, a short pre-rendered
  static clip would cost nothing.
- **RC522 wired per `electronics/rc522.md` and detected** (VersionReg 0x92, a
  genuine NXP MFRC522). The daemon now uses the real reader.

## 2026-11-21 — Real tag, handover polish, Wi-Fi limit

- **The RC522 reads NTAG215 UIDs in full** (e.g. `04:B2:EC:6F:3E:61:80`) but a
  seated tag misses reads in bursts; with "removed after 3 missed polls" the
  daemon ejected and re-inserted every 1–2 s, flashing between the
  UNASSIGNED card and the desktop. Now: removal is **time-based** (no good
  read for 1.0 s), and a missed read is retried once after switching the RF
  field off and on, which restarts the tag cleanly. `lasertrack nfc-test`
  reports the first-try read rate to measure the reader through a printed
  cartridge later.
- **Gapless handover.** Insert: our mpv opens a black card and waits until
  its window is on screen (`vo-configured`), then FS42 is stopped underneath.
  Remove: our window goes black and stays up while FS42 starts; it closes
  only when FS42's mpv reports a window and a playing position. Measured
  ~3 s each way.
- **FS42 starts on black** (`standby_image` = `runtime/lt_black.png` in its
  `main_config.json`) instead of its logo, which flashed up on every removal.
- **Kiosk session.** `~/.config/labwc/autostart` replaces Pi OS's session
  autostart: no desktop icons or taskbar, a black `swaybg` background, and the
  daemon. Any gap between windows is black, like a TV changing channel.
  Deleting that file restores the normal desktop.
- **Overscan left alone.** CRTs crop the picture edges by design and broadcast
  content is framed for it; shrinking the picture with KMS margins would show
  black borders. On-screen text instead keeps ~10% margins (mpv
  `osd-margin-x/y`). Revisit if Kyle wants the full frame visible.
- **Channel stutter is Wi-Fi bandwidth, not decoding.** The network is
  2.4 GHz only (130 Mbit/s link, channel 1); mpv received 3–5 MB/s
  (24–40 Mbit/s) against Galaxy Quest's 35–38 Mbit/s video + TrueHD, so its
  ~1 s cache drained and paused. Decoding stayed at 0 dropped frames. The
  earlier bench passed because 45 s runs started with a full cache.
  **Ethernet is the fix for channels.** Cartridges are unaffected (Plex sends
  ~1.3 Mbit/s). If Ethernet can't reach the box, the options are 5 GHz Wi-Fi
  or Plex-transcoded channels (a product decision, not made).

## 2026-11-24 — Smart cartridges: contact pads and a PCB replace NFC

Details, part choices and open items are in `cartridge.md`.

- **Each cartridge gets a small custom PCB with 5 gold pads on its bottom
  edge; pogo pins in the slot floor contact them.** NFC inside a printed
  cartridge dropped out for more than a second at a time (2026-11-21), and
  software couldn't hide it. Contacts don't drop out and also carry power.
  This **reverses "no custom PCBs yet" (2026-11-16)**.
- **No NFC.** The RC522 and NTAG215 stickers are retired once the PCB works.
  This supersedes the NTAG215 decision (2026-11-18).
- **A microcontroller on every cartridge**, identified by its factory unique
  ID, so every cartridge runs the same firmware. The box flashes it through
  the slot. This **reverses "no microcontroller in V1" (2026-11-18)**: the
  cartridge lights and a possible future screen need one, and a WCH RISC-V
  chip costs cents.
- **5 pads: GND, DATA, 3V3, SWIO, 5V.** 5 V is included now so later add-ons
  have power without a new pad layout.
- **The pad side has no through-holes**; add-ons connect on top through
  surface-mount connectors. LEDs sit elsewhere in the cartridge and are wired
  to the PCB.
- **Slot pins are Mill-Max 0906 spring pins.** The extra push-out force
  (about 3 N) is fine: the detent already grips hard.
- **The game-board idea is a separate project**, not part of LaserTrack.
- **Proposed, to confirm:** CH32V006 (screen-capable) rather than CH32V003;
  pins 5.08 mm apart; 3.3 V regulator on the cartridge; JST-SH connectors for
  LEDs, Qwiic and a display; a small slot PCB instead of perfboard.

## 2026-11-24 — Cartridge PCB revised: 6 pads, power from the box, e-ink

Details in `cartridge.md`.

- **6 pads, full-duplex UART** (was 5, half-duplex): 5V, GND, TX, RX, SWIO,
  3V3. One wire each way lets either side talk at any time, with no echo
  handling and room for higher speeds. The data pads go to chip pins that can
  also do I²C. I²C isn't the default because a cartridge pulled mid-message can
  hang the bus, the Pi's hardware I²C handles clock stretching badly, its main
  I²C pins are taken by the power button (GPIO3), and only the box could start
  a conversation.
- **Pads spread along the cartridge** (14 mm pitch proposed, 70 mm span)
  because it looks better. The wide gaps also rule out a pin bridging two pads.
- **The 3V3 pad powers the cartridge; no regulator on the cartridge.** The
  cartridge's 3.3 V load is small (chip, e-ink, sensors). The slot board makes
  3.3 V from the 5 V supply, not the Pi's rail: one regulator in the box
  instead of one per cartridge, and no jumper.
- **Displays would be e-ink.** No backlight, and the image stays with the
  power off. The backlight MOSFET is a footprint only (not fitted), bypassed
  by default, so its connector pin is a plain GPIO (BUSY for e-ink).
- **Flexibility rule:** every connector signal goes to a chip pin; parts that
  would lock a pin to one job get a bypass jumper or are left unfitted.
- **Debug LED added.**
- **Internal ribs may be shortened or removed** to make room for the PCB and
  connectors; a little face flex is acceptable.
- **Proposed:** PCB clamped between the two halves (ledge above, lip
  overlapping the pad face's edges) rather than two countersunk screws, to
  keep the pad face free of holes. Vertical-entry JST-SH connectors.

## 2026-11-24 — Cartridge PCB clamped between the halves; proposals confirmed

- **The cartridge PCB is clamped between the two halves, with no screws.** A
  printed ledge above the strip takes the pogo pins' upward push. A thin lip
  on each half overlaps the pad face's edges (about 0.5 mm) so the board can't
  drop out. Screwing the halves together holds the board along its whole
  length. Rejected: two countersunk screws through the PCB, because they put
  holes and screw heads on the visible pad face and cost extra at JLCPCB.
- **Confirmed (were proposals):** CH32V006 in TSSOP-20; pads at 14 mm pitch
  (x = ±7, ±21, ±35); an 80 mm × about 8 mm strip; vertical-entry JST-SH
  connectors; a small custom slot PCB instead of perfboard, with its own 3.3 V
  regulator, load switches and fuses; Mill-Max 0906-2 pins for all six.

## 2026-11-24 — Ready for PCB design: board size, chip package, order rules

- **Cartridge PCB 81 × 8.0 × 1.6 mm**, measured against the cartridge CAD: the
  length stops 0.5 mm short of the bottom screw posts (x = ±41.0), and the
  width leaves 0.2 mm per side in an 8.4 mm pocket inside the 8.7 mm between
  the skins. Lips cover 0.5 mm of each long edge below, ledges 0.5 mm above,
  leaving a 7.0 mm window. 1.6 mm is the standard, cheapest and stiffest
  thickness. Details in `cartridge.md`.
- **Pads recessed about 0.9 mm** inside the window (the lip thickness). The
  slot's pins stand that much taller, which changes nothing about their stroke.
- **Chip package changed to QFN-20 (CH32V006F8U6).** The TSSOP-20 is
  6.4 × 6.5 mm and the component zone between the ledges is about 6.5 mm.
  QFN-20 is the same chip in 3 × 3 mm; JLCPCB solders it.
- **All internal ribs removed in `cartridge_pcb`** (a new model; `cartridge.py`
  stays as the pre-PCB design). Revisit stiffness after a v1 print.
- **Every part must be in stock at JLCPCB**, checked at BOM time and again
  before ordering.
- **Fitted / not fitted is chosen at order time.** All footprints stay on the
  board; only the BOM changes. Connectors may be left off v1.
- **Order size decided when the design is done**, from a cost comparison of
  prototype-then-production against going straight to 20+.
- **Slot board designed alongside the cartridge PCB**, from the Mill-Max 0906
  drawing; no need to wait for the pins to arrive.
- **KiCad 10.0.8 installed**; `kicad-cli` runs the checks and exports.

## 2026-11-24 — Schematics and first models of both boards

- **Schematics are generated from a Python netlist** (`electronics/tools/
  boards.py`) rather than drawn by hand. Each pin gets a net label, with no
  drawn wires. The design stays reviewable as text, Claude can change it
  reliably, and KiCad's ERC checks the result (both pass with 0 violations).
  Board layout will still be done in KiCad.
- **Cartridge chip pins** (CH32V006F8U6, from WCH's datasheet V1.8): box UART
  on PC5/PC6 (USART1 remap 6), the same two pins are I²C remap 2, so the pads
  can switch to I²C in firmware. Qwiic on the default I²C (PC1/PC2); SPI
  remap 4 (PD4/PD5/PD6) for display and flash; LED data on timer pins PD2 and
  PD3; debug LED on PC3; spares PA2, PD7 (also reset) and PD5. Full table:
  `electronics/cartridge_pcb.md`.
- **Image flash is a W25Q32 (4 MB, SOIC-8 150 mil)**, not a W25Q128: the
  128 Mbit part only comes in the wider 208 mil package, which doesn't fit the
  strip. 4 MB holds hundreds of e-ink images.
- **Slot PCB power:** one Pi GPIO (23) enables both the TPS22917 5 V load
  switch and the AP2112K 3.3 V regulator; a 0.5 A polyfuse protects the Pi's
  5 V. Presence: a 1 MΩ pull-up on the RX line against the cartridge's 100 kΩ,
  read on GPIO 24. 1 kΩ in series with the Pi's UART pins. The Pi keeps its TX
  pin an input until power is on, so it never powers a cartridge through a
  data pin.
- **Cartridge PCB 7.9 mm wide (was 8.0)**: JLCPCB's ±0.2 mm outline tolerance
  must still fit the 8.3 mm pocket, whose faces sit on whole layers.
- **1 mm chamfers on the PCB corners** (Kyle), on both boards.
- **`cartridge_pcb.py` and `slot_pcb.py` are new models**; `cartridge.py` and
  `slot.py` stay as the pre-PCB design. Seated pin compression 0.76 mm. The
  slot PCB sits in a pocket in the slot's underside, screwed into the back
  wall. The box still uses `slot.py` until it gets taller risers.

## 2026-11-24 — PCB placement

- **Placement is generated with KiCad's Python** (`electronics/tools/
  layout.py`), with the outline, pad and pin positions read from
  `cad/params.py`, so the boards and the CAD can't drift apart. Both boards
  pass KiCad's DRC except for the connections not yet routed. Exported to
  STEP with their parts, they fit the printed parts with zero overlap
  (`cad/models/pcb_fit.py`). The tallest part on the cartridge board is
  4.3 mm.
- **Dropped to fit the 81 × 7.9 mm strip:** the LCD backlight switch (Q1,
  JP4, R10, R11; displays are e-ink, and LCD modules usually switch their own
  backlight) and the flash's three pull-ups (WP and HOLD tied to 3.3 V). The
  LED buffers are SC-70 instead of SOT-23-5. The spare pads are a 2 × 3 grid
  at 1.5 mm.
- **Board orientation:** seen from the top, +x right, the cartridge front
  (label side) is down the screen on both boards. The first placement had
  this mirrored, which the STEP fit check caught.
- **Slot PCB header pins come through the board top**, so the slot's pocket
  ceiling has 2 mm relief grooves over both header rows. Underneath, the
  headers hang 8.4 mm below the slot: the box needs taller risers.
- **Ground pours on both layers of both boards.** On the cartridge's bottom
  they sit under the black mask between the gold pads.

## 2026-11-25 — Slot PCB routed

- **Kyle routes the boards by hand in KiCad** instead of an autorouter, to
  learn it. The slot board is done: 0.5 mm tracks for power (and the
  PWR_EN, CT and QOD control lines; wide does no harm there), 0.2 mm for
  signals, 0.6/0.3 mm vias. DRC: 0 violations, 0 unconnected, matches the
  schematic. Its STEP still fits the slot with zero overlap.
- **Ground stitching vias** (13) near U1 and U2, beside the signal vias and
  along the edges tie the top and bottom pours together. Both pours stay one
  piece each.
- **Small parts moved while routing** (C1, C2, C3, C5, R7); the pogo pins,
  screw holes and headers stay where the CAD puts them. Decoupling caps are
  within about 4 mm of their chips.
- **`layout.py` now skips a board that already has tracks** (`--force`
  rebuilds it), so a rerun can't wipe hand routing. Routed boards take
  schematic changes through Update PCB from Schematic.

## 2026-11-25 — Cartridge PCB goes to 4 layers

- **Kyle tried routing the cartridge on 2 layers and it didn't fit.** On a
  7.9 mm strip every layer has to carry signals, so the ground pours broke
  into pieces that each needed stitching, and the pad side couldn't be
  routed for looks without cutting the ground apart. The attempt was
  deleted.
- **4 layers, 1.6 mm thick** (so no CAD changes): F.Cu signals and parts,
  In1 a solid ground plane, In2 a split power plane (+5V under the LED end,
  x < -6.5 mm, where pad 1, the LED connectors and buffers are; +3V3 under
  the rest, 0.5 mm gap), B.Cu the gold pads and signals. Ground and power
  are one via each, which roughly halves the routing.
- **No pours on the outer layers** of the cartridge, so there are no islands
  to manage and the pad side is free for show routing under the black mask.
- The slot board stays 2 layers; it's routed and has room.
- To confirm: JLCPCB's price difference for 4 layers, in the cost
  comparison before ordering.

## 2026-11-25 — Autorouting the cartridge PCB

- **Kyle's hand routing was kept** (committed as is) and an autorouted copy
  made beside it: `cartridge_pcb_autoroute.kicad_pcb`, with Kyle's part moves
  (C3 to the LED end, C6 by the flash) and his widths: signals 0.2, +3V3 0.25,
  +5V and GND 0.3 mm (now net classes in that copy's project).
- **Freerouting 2.5.0** (free, open source), run from the command line with
  Homebrew's Java. On its own it routed every signal but left all ground and
  power pins unconnected: it found no room for the vias to the planes. A
  script now places those stubs first (42 of 45 pins; the three exceptions are
  J5's +3V3 and U2's +5V, over the wrong half of In2, and U1's centre pad,
  joined to pin 4 by a 0.2 mm track) and Freerouting routes around them.
  Steps in `electronics/tools/autoroute/README.md`.
- **Result: 5 connections left to finish by hand** (U2 +5V, DISP_BUSY,
  DISP_RST, CART_RX, PAD_SWIO, all around the microcontroller), 0 rule
  violations apart from two stub ends of those nets. The board still fits the
  shell with zero overlap.
- **That copy uses 0.45 / 0.2 mm vias** instead of 0.6 / 0.3: at the same
  settings the bigger via left 11 connections instead of 5. JLCPCB's
  capabilities page lists no surcharge for a 0.2 mm hole when the via is at
  least 0.45 mm across (checked 2026-11-25). Kyle's call whether to keep it;
  confirm with JLCPCB's DFM check before ordering.
- **Kept (Kyle, 2026-11-26): 0.45 / 0.2 mm vias on the cartridge PCB.** Still
  run JLCPCB's DFM check on the Gerbers before ordering.

## 2026-11-26 — Cartridge PCB routed; first JLCPCB quote

- **Kyle finished the autorouted copy by hand** and it became the board:
  `cartridge_pcb_autoroute.*` renamed to `cartridge_pcb.*` (his partial hand
  routing is in git at 85264c0). DRC 0 violations, 0 unconnected after a zone
  refill; fit check 0 overlap.
- **J5's pad nets differ from the schematic** (changed during hand routing):
  the board has 1 PD5/MISO, 2 PD7, 3 PA2, 4 +3V3, 5 +5V, 6 GND. Until the
  schematic matches, never run Update PCB from Schematic on this board.
- **JLCPCB files come from `electronics/tools/fab.py`** (Gerber zip, BOM,
  CPL, settings from JLCPCB's KiCad guide) into `electronics/cartridge_pcb/fab/`.
  Only U1 has an LCSC number so far.
- **JLCPCB panelizes the board** (too small to assemble on its own): 10 per
  panel, V-cut along the long edges. JLCPCB wants copper 0.4 mm from a V-cut
  line; this board's tracks come to 0.325 mm and the planes to 0.3 mm (the
  routing used the 0.3 mm edge rule). Fine for a quote; to settle before
  ordering.

- **LCSC numbers for the passives and the LED** (all JLCPCB Basic parts) are
  a table in `fab.py` until the schematic is next regenerated; JLCPCB's
  matcher picked 01005 parts for the 0402 pads (it read "1005Metric" as the
  imperial size), so the BOM now names packages plainly ("0402") and gives
  part numbers. **Debug LED: red** (KT-0603R, C2286), not the white one
  JLCPCB suggested: through 1 kΩ at 3.3 V a white LED (≈3 V) barely lights.
  Colour is Kyle's call.

## 2026-11-27 — Pi web pages listen on IPv4 and IPv6

- **Both web servers bind host `""`** (one IPv4 and one IPv6 socket): the
  LaserTrack page (default in `software/src/lasertrack/config.py`) and
  FieldStation42 (`"server_host": ""` in its `confs/main_config.json` on the
  Pi; a supported setting, so FS42 stays unmodified). Before, both bound
  `0.0.0.0` (IPv4 only), and `lasertrack.local` resolves to an IPv6 address
  first, so Kyle's phone couldn't open either page while the Mac (which falls
  back to IPv4) could. `"::"` was tried first and is IPv6 only: asyncio sets
  `IPV6_V6ONLY` on it, whatever the Linux default.
- **Pi unreachable while channels still play** (it reaches the wired NAS):
  on 2026-11-27, after the U7 Pro Outdoor AP's 8.8.14 firmware update, Wi-Fi
  clients on that AP couldn't reach each other. Restarting the AP fixed it;
  roll the firmware back if it returns. The FS42 page on :4242 asks for the
  `api_key` from its `main_config.json`.

## 2026-11-27 — Cartridge PCB review fixes

- **U2 (SRV05-4) pin 6 unconnected; it was on +3V3.** The slot's 3.3 V
  regulator has no soft start and shares the 5 V load switch's enable, so
  3.3 V comes up before 5 V. Through U2's internal diode from pin 6 to VCC
  (+5V), the 3.3 V rail would charge the 5 V rail and the LED strips, skipping
  the soft start. The 3V3 pad needs no clamp: 4.7 µF absorbs a static discharge
  (8 kV × 100 pF / 4.7 µF ≈ 0.17 V). Kyle removed the track; the schematic
  (`boards.py`) and the pad net now match.
- **The schematic's J5 now matches the board** (1 PD5/MISO, 2 PD7, 3 PA2,
  4 +3V3, 5 +5V, 6 GND). Schematic parity shows no net differences now, only
  fields (Note, LCSC, BOM exclusion).
- **CH32V006F8U6 pins checked against WCH's datasheet V1.7** (table 2-1-1 and
  notes 4–5): every pin number and remap in `cartridge_pcb.md` matches. On
  this package PD7 is the reset pin (note 5) and is bonded to PA4 (note 4).
- Ignored for now (Kyle): copper to the V-cut edges (0.3 mm vs JLCPCB's 0.4)
  and LCSC numbers for J1–J4, U2–U4.

## 2026-11-27 — Via size: 0.2 mm holes are not free

- **Correction to 2026-11-25/26:** JLCPCB does charge for 0.2 mm via holes.
  Choosing "0.2mm/(0.3/0.35mm)" forces the 4-wire Kelvin test and FR4 Tg155,
  which nearly doubled Kyle's quote. The capabilities page lists no line-item
  surcharge, but the order form adds these options.
- **0.25 mm holes fit without any routing change:** with every via set to a
  0.25 mm hole and the 0.45 mm pad kept, DRC shows 0 errors (0.1 mm annular
  ring). A 0.3 mm hole does not fit (0.075 mm ring, 169 hole-clearance
  errors) without rerouting.
- **0.25 mm holes also raise the price** (Kyle, 2026-11-27). The cheap option
  is "0.3mm/(0.4/0.45mm)". Keeping the 0.45 mm via pad and drilling 0.3 mm
  (0.075 mm ring, which JLCPCB's form names as allowed) gives 0 DRC errors
  once the board rules are set to that ring and a 0.2 mm hole clearance; the
  tightest hole-to-copper gap is 0.226 mm. A 0.5 mm pad instead gives 165
  clearance errors.
- **Applied (Kyle, 2026-11-27): all 118 cartridge vias are 0.3 mm holes in
  0.45 mm pads.** Board rules: via ring 0.075, hole clearance 0.2, minimum hole
  0.3 (so DRC flags any new smaller via). Order with "0.3mm/(0.4/0.45mm)".
- **No order-number marker** (2026-11-27): JLCPCB's form now offers "Mark on
  PCB: Remove Mark" (selected by default, no charge shown) or a 2D barcode,
  with no option to place the order number. With Remove Mark the
  `JLCJLCJLCJLC` text would print as written, so it was deleted from the board.

## 2026-11-27 — Board review fixes: presence, current limit, sequencing

From a review of both boards. JLCPCB assembly is off (Kyle, 2026-11-27):
Kyle orders the components himself, so LCSC numbers, the JLCPCB minimum
assembly size and placement rotations no longer matter.

- **Presence resistors: cartridge R4 100 kΩ → 4.7 kΩ, slot R4 1 MΩ → 100 kΩ.**
  The Pi's internal pulls (~50–65 kΩ) swamped the old 1 MΩ / 100 kΩ divider:
  GPIO 24's default pull-down made an empty slot read "present", and the
  ~50 kΩ pull-up the UART puts on RXD (GPIO 15, through 1 kΩ) made a present
  cartridge read about 2.2 V, "empty". Now a cartridge gives 0.4 V even with
  the RXD pull-up on. GPIO 24's pull must still be turned off
  (`gpio=24=ip,pn`); noted in `electronics/slot_pcb.md`. The cartridge's TX
  drives 4.7 kΩ easily (0.7 mA).
- **Slot U1: TPS22917 load switch → TPS2553 current-limited switch.** The
  TPS22917 had no current limit, so a key across the live 5V and GND pins
  would load the Pi's own 5 V until the polyfuse tripped (seconds), likely
  browning the Pi out. The TPS2553 limits to about 0.6 A within 2 µs and
  retries. Same SOT-23-6 footprint, and pins 1 (IN), 2 (GND), 3 (EN, active
  high) and 6 (OUT) match the TPS22917, so it dropped onto the routed board.
  R7 is now its ILIM resistor (43.2 kΩ: 544 / 605 / 673 mA min / typ / max,
  TI SLVS841G table 9-2), chosen so the 0.5 A budget is always available;
  F1 stays as a backup. C2 (the TPS22917's rise-time cap) is gone; the
  TPS2553 soft-starts in about 1 ms. It has no output discharge (only the
  TPS25530-1 does, and that latches off), so R8, 10 kΩ, bleeds 5V_CART.
  FAULT is left unconnected: no spare header pin.
- **The 3.3 V regulator now runs from 5V_CART (after U1) instead of the
  fused 5 V.** 3.3 V used to come up before 5 V (the LDO is faster than the
  soft start), so the cartridge chip's data outputs could feed the 5 V rail
  and LED strips through U2's (SRV05-4) diodes to its VCC pin, the same
  problem that removed U2 pin 6 from +3V3 (2026-11-26). An LDO's output
  can't exceed its input, so 3.3 V can no longer lead 5 V, up or down, and
  both rails now share U1's current limit. Done by re-netting the existing
  track to U2 and C4.
- **Slot R6 (SWIO) 100 Ω → 1 kΩ.** The WCH-LinkE is powered from the Pi all
  the time; 200 Ω total let it push several mA into an unpowered cartridge,
  or into a cartridge that lost ground first on removal. 1 kΩ with ~20 pF of
  pin and trace is a 20 ns edge, far below SDI bit times.
- **Cartridge U2's ground via moved to 0.125 mm below pin 2** (was 1.6 mm
  away along a track): a static discharge's path to the ground plane should
  be as short as possible.
- Also: a dangling 0.025 mm CART_TX stub deleted; zones refilled and saved
  (the saved fill was stale, which made 9 signal vias appear to touch the
  planes in DRC; the Gerbers were never affected, since `fab.py` refills).
- **Not changed: the SRV05-4 keeps pin 5 (VCC) on +5V.** Checked against
  Kyle's copy of the Semtech datasheet (2008), applications information: pins
  1, 3, 4, 6 are I/O, pin 2 ground, pin 5 the positive reference. It lists
  three options: (1) pin 5 straight to the supply, which also protects the
  power line ("The internal TVS diode prevents over-voltage on the supply
  rail"), as in its USB example with pin 5 on VBUS; (2) pin 5 to the supply
  through 100 kΩ; (3) pin 5 unconnected, the internal TVS as the reference.
  Ours is option 1, and our 5 V rail reaches an exposed pad, which is the case
  it's meant for. (Its DVI example leaves pin 5 open only because that supply
  isn't exposed.) Option 3, with the 5V pad moved to the spare I/O pin 6,
  would remove the last back-feed path, but needs rerouting at U2 where the
  gap between its pad rows and the SPARE_PD7 track is too narrow for a 5 V
  track. The sequencing fix already covers power-up and power-down; the one
  remaining case, a 5V pad losing contact before the data pads on removal, is
  brief and limited by the 100 Ω resistors. Ratings: VRWM 5 V, VBR 6 V min
  (1 mA), leakage 5 µA max at 5 V, so a 5.1–5.25 V Pi supply only adds a few
  µA of leakage.

## 2026-11-28 — Cartridge PCB v2: no screen, no Qwiic, 2 layers

- **Removed the e-ink display connector (J4), the image flash (U5, C6) and
  the Qwiic connector with its pull-ups and jumper (J3, R8, R9, JP1).** Kyle
  doesn't plan a screen, and nothing was going to plug into Qwiic. The
  footprints cost nothing on bare boards, but they took most of the strip's
  width and length and added SPI and I²C routing. Supersedes "Displays would
  be e-ink" and the room-for-add-ons part of 2026-11-24 as far as the board
  goes.
- **Spare pads (J5) now carry PC1 / PC2 (the chip's default I²C pins) and
  PA2 (ADC),** so a button, sensor or I²C module can still be wired in. No
  pull-ups on the board: the chip's internal ones or a module's own. PD7
  (also NRST) and PD5 left the pads; 9 chip pins are now unconnected, set as
  pulled inputs in firmware.
- **Chip is the CH32V006F8U7**, the 105 °C grade of the F8U6 with the same
  QFN-20 pinout: LCSC stocks the U7, not the U6. Kept the CH32V006 over the
  CH32V003 even without a screen: same footprint and placement, about the
  same price, more room for LED animations.
- **2 layers, to try** (was 4, 2026-11-25): with the display and flash gone
  there's far less to route. GND pours top and bottom, power as tracks. Back
  to 4 layers if Kyle's hand routing doesn't close.
- **The routed 4-layer v1 is archived** in
  `electronics/archive/cartridge_pcb_v1_4layer/` (schematic, board, Gerbers),
  with its library paths pointed two levels up so it still opens. The v2
  board was regenerated unrouted by `layout.py`, same placement as v1 minus
  the removed parts; x > 10 mm is now empty.
- **Every free chip pin goes to a spare pad** (Kyle, same day): a second
  bare-pad grid, J6 (2 × 5, 1.5 mm), carries the nine pins that were left
  unconnected (PD7, PA1, PD0, PC0, PC4, PC7, PD4, PD5, PD6) plus GND. J5
  stays as it was so Kyle's placement holds. PD7 is also NRST: pulling that
  pad low resets the chip until firmware turns reset off. The board was
  regenerated with `layout.py` (J6 at x = 24), keeping Kyle's part moves,
  which are now in its placement table.
- **`layout.py --force` now has to name the board** (`--force cartridge_pcb`):
  a bare `--force` rebuilt the routed slot board too, which was restored from
  git straight away.
- **Spare pads regrouped with wider spacing** (Kyle, same day): J5 on the
  left is now power only (5V, 3V3, GND, GND; 2 × 2 at 2.7 mm, 1.5 mm pads),
  near the 5V and GND contact pads. J6 on the right holds all 12 free chip
  pins and two GND (2 × 7 at 3.0 mm, 1.8 mm pads, x ≈ 16.6–36.4). Both leave
  1.2 mm between pads instead of 0.4 mm, for hand-soldering wires. J5's
  pitch is what fits between R1/R7 and U2. J6 is flat copper, so it may sit
  over the detent zone, where tall parts can't.
- **v2 routed on 2 layers; spare I/O pads dropped** (Kyle, same day). He
  routed the board by hand on 2 layers (231 tracks, 45 vias) and deleted J6
  to keep things simple; only the J5 power pads remain. The 12 unused chip
  pins are no-connects in the schematic again.
- **C2 pad 2 and U4 pad 1 connect solidly to the GND pour** (no thermal
  relief), set on those two pads: only one thermal spoke fitted around each,
  which DRC flags as a starved thermal. Thermal reliefs help hand-soldering
  with an iron; these boards are reflowed (hot plate or hot air), where a
  solid connection is fine and gives C2, the chip's 4.7 µF, a better ground.
- **`pcb_fit.py` skips solid pairs whose bounding boxes don't meet**:
  OpenCascade reported a 0.0008 mm³ phantom between the slot board and a
  cartridge board 4.3 mm above it.
- **Kyle's finishing pass on the routed v2** (same evening): 10 GND stitching
  vias tying the top and bottom pours together (55 vias in all, 0.6 / 0.3 mm);
  PAD_TX, PAD_RX and PAD_SWIO rerouted on the bottom with shorter, straighter
  runs (their two vias moved, to (-3.39, 2.5) and (3.07, -1.99)); a 3V3 run on
  the bottom straightened; silkscreen labels "5v" and "3.3v" by J5 and
  "LaserTrack Cartridge v1" on the empty right end. DRC: 0 violations, 0
  unconnected. Gerbers regenerated into `cartridge_pcb/fab/` from this board.
- **Open:** the silkscreen says "v1", while the docs call this board v2 (the
  archived 4-layer board is v1). Left as Kyle set it.
- **Open:** 29 schematic-parity notes remain until Update PCB from Schematic
  is run in KiCad (no-connect pin net names, symbol "Note" fields, the solder
  jumpers' BOM flag). None affect the copper.

## 2026-11-28 — Board review: slot power fixes, v1 naming, assembly plan

From a full review of both boards before ordering (ERC and DRC were clean,
Gerbers matched the boards, and every IC's pinout checked out).

- **Slot F1 polyfuse is 0.75 A hold** (was 0.5 A). The fuse never set the
  limit: U1 (TPS2553, R7 43.2 kΩ) holds the cartridge to 544–673 mA. A
  polyfuse's hold current drops as it warms, so a 0.5 A fuse in a warm box
  could trip at about 0.4 A, below U1's limit, and look like a random
  dropout. 0.75 A sits above U1's maximum and still trips (I-trip about
  1.5 A) if U1 ever fails shorted. Same 1206 footprint.
- **R9, 10 kΩ, bleeds 3V3_CART to 0 V when off.** R8 already did this for the
  5 V rail; without R9 the 3.3 V rail's ~6 µF leaked away slowly, so a power
  cycle meant to reset a stuck cartridge could leave the chip half-powered.
  Keep power off at least 0.5 s between cycles.
- **U2 (AP2112K) enable is tied to its own input, 5V_CART** (was PWR_EN). U1
  already switches U2's input, so the separate enable did nothing useful,
  and on PWR_EN it rose about 1 ms before U2's input during U1's soft start.
  Now enable can never lead the input, whatever the regulator allows.
- These three are in `boards.py`, the slot schematic, `slot_pcb.md` and
  `board-parts.md`. **The routed slot board still needs Update PCB from
  Schematic and a little routing by Kyle** (listed in
  `electronics/pcb-order-checklist.md`).
- **The first manufactured cartridge board is v1** (Kyle). The 4-layer board
  was never made, so it gets no version: its folder is now
  `electronics/archive/cartridge_pcb_4layer_draft/` (was
  `cartridge_pcb_v1_4layer/`). Schematic revision and the board's Fab text
  say v1; the silkscreen already did. Earlier entries in this log call the
  current board "v2" and the draft "v1": read them as "v1" and "the 4-layer
  draft".
- **Assembly:** Kyle assembles both boards with steel stencils, paste and a
  hot plate. **Single edge-routed boards, no panel, no V-cut**: V-cut can't
  keep the corner chamfers and leaves rough edges in a 0.2 mm-clearance
  pocket. **Stencils 0.10 mm** (the chip's 0.2 mm pads release paste poorly
  from 0.12 mm), cartridge top only, slot bottom only. A printed jig holds
  the 7.9 mm cartridge strip flush for stencilling. **Pogo pins are soldered
  in a printed jig, not in the slot**, because the iron's heat would soften
  the PLA holes that align them. Details: `electronics/assembly.md`.
- **Programming through 1.1 kΩ is untested.** If the WCH-LinkE can't connect,
  slot R6 steps down 330 → 100 → 0 Ω; below 330 Ω, the LinkE is only
  connected while the cartridge is powered. 100 Ω and 0 Ω spares are on the
  shopping list. Steps: `electronics/board-testing.md`.
- **The Pi drives UART TX from boot**, which can back-feed an unpowered
  cartridge through 1.1 kΩ (harmless current, but may stop a clean reset).
  Measured at bring-up; the fix, if needed, is in software
  (`electronics/board-testing.md`, step 6).
- New documents: `electronics/pcb-order-checklist.md` (go through before
  ordering), `electronics/assembly.md`, `electronics/board-testing.md`.
- Left as they are (judged fine): the ESD array 9–23 mm from the RX and
  SWIO pads (the 100 Ω resistors protect the chip), 0.5 mm thermal spokes on
  0402 pads (a hot plate heats evenly), ENIG on contacts that land straight
  down without wiping, one GND wire to the Pi.

## 2026-11-28 — Slot board: review fixes routed, silkscreen labels

- **Kyle applied the review fixes to the routed slot board**: Update PCB from
  Schematic (F1 0.75 A, U2 pin 3 on 5V_CART, R9 added), the PWR_EN branch to
  U2 deleted, U2 pin 3 joined to pin 1 through two vias and a short top-layer
  link at x = 27.5 (around GND pin 2), R9 placed right of C5. Checked: DRC 0
  with schematic parity; only the four mounting holes show as "not in the
  schematic", which they never are. R9's value came through blank and was
  set to 10k.
- **Every slot part is labelled on the silkscreen at JLCPCB's minimum: 1.0 mm
  text, 0.16 mm stroke** (JLCPCB asks for at least 1.0 mm and 0.153 mm).
  References sit next to their parts on the bottom, where Kyle assembles.
  J1/J2 get pin names (5V GND TX RX EN SNS 3V3; GND SWIO) because a wrong
  dupont wire on the Pi is the costliest mistake on this board. Pogo pins get
  "P1 5V" … "P6 3V3" on both sides: the top is hidden once the board is in
  the slot, but it's what Kyle sees loading pins into the soldering jig. The
  board name went from 0.8 mm (below the minimum) to 1.0 mm. Placed by a
  pcbnew script; checked in renders of both sides and by DRC.
- Slot Gerbers regenerated from this board.
- **Lesson:** a pcbnew script that loads a `.kicad_pcb` with no `.kicad_pro`
  beside it saves KiCad's default design rules into the project file. That
  happened once here and was restored from git straight away. Always load
  the board from its own folder.
- **Cartridge silkscreen stroke raised from 0.15 to 0.16 mm** (all 22 texts:
  references, "5v", "3.3v", the board name), to clear JLCPCB's 0.153 mm
  minimum like the slot board. Heights were already 1.0 mm. DRC 0; cartridge
  Gerbers regenerated.

## 2026-11-29 — Final pre-order review of both boards

- **No design changes.** Both schematics ERC 0; both boards DRC 0 with
  schematic parity (the slot's four mounting holes are the only "extra
  footprints", as always). Board STEPs re-exported and `pcb_fit.py` run:
  zero overlap for the cartridge board in the shell (seated and resting on
  the lips), the slot board in the slot, and the slot board against the
  seated cartridge. Gold pads have no paste and no bottom silkscreen; the
  QFN's exposed pad is joined solidly to GND; nothing sits under the slot's
  screw heads.
- **Slot Gerbers regenerated.** The zip was made at 22:41 on 2026-11-28,
  before the last silkscreen commit (22:51). Compared with the old zip, only
  the bottom silkscreen changed (drill files differ only in their dates).
  Always check the zip is newer than the board before ordering.
- **A second back-feed path is documented, not changed in hardware.** The
  Pi's boot-time TX (or the LinkE's idle SWIO) can lift the cartridge's 5 V
  through the SRV05-4's diodes to VCC, and the slot's AP2112K, with EN tied
  to its input, can then switch on. The software fix already planned (keep
  GPIO 14 an input until PWR_EN is on) covers it; bring-up step 6 now also
  measures the 5 V pad.
- **Left for firmware:** the LED buffers' inputs float while the chip is in
  reset, so firmware sends "all off" to both LED chains first thing.
- **Pinout:** already checked against WCH's datasheet V1.7 (2026-11-26
  entry, table 2-1-1 and notes 4–5), and Kyle checked it himself again
  before ordering. (This entry first said it wasn't verified; that was
  wrong.)

## 2026-11-29 — First order: pogo pins confirmed, parts from LCSC

- **Pogo pins stay Mill-Max 0906-2-15-20-75-14-11-0** (DigiKey). Checked
  against Kyle's screenshots of the Mill-Max page: length A 5.0 mm, tail
  0.43 × 1.75 mm, spring 75 = 0.7 mm mid stroke, 1.4 mm max, 60 g at mid,
  25 g preload. In `slot_pcb.py` (rebuilt, all overlaps 0): the flange sits on
  the board top, under a 3.2 mm floor, so free tips stand 1.8 mm above the
  floor. The seated pad is 1.04 mm above it, so compression is 0.76 mm,
  0.64 mm short of the 1.4 limit. The barrel top stays 0.51 mm below the
  floor; the 2.2 mm holes clear the 1.83 mm flange and 1.63 mm press ring;
  the 1.75 mm tail pokes 0.15 mm out of the 1.6 mm board. Pin tip vs pad:
  1.26 mm to spare across and 0.46 mm along the length at full end play.
  Six pins push out with about 3.7 N.
  **A longer pin would be worse:** 0906-3 (5.51) would compress 1.27 of
  1.4 mm, and 0906-4 would bottom out. Board thickness doesn't change the
  compression, because the flange and the floor both reference the board's
  top face.
- **Parts come from LCSC, except the pogo pins (DigiKey) and the WCH-LinkE
  (not stocked by LCSC).** LCSC numbers are in `bom.py` and
  `board-parts.md`. All were LCSC's own stock on 2026-11-29. Order
  quantities, prices and the combined-shipping steps are in
  `electronics/first-order.md`. Build target: 5 cartridges and 2 slots;
  parts for the first order come to about $19.
- **Buffer is TI SN74AHCT1G125DCKR** (C350557) in place of Nexperia's
  74AHCT1G125GW, which is out of stock at LCSC. Same function, pinout and
  SC-70-5 footprint, so the board doesn't change. Cheap copies (MDD,
  JSMSEMI) avoided.
- **Boards and parts ship as one box:** JLCPCB orders go to LCSC's Hong
  Kong warehouse, and the LCSC order is combined with them at checkout
  (LCSC help page, "Combine Your LCSC and JLCPCB Orders").

## 2026-11-29 — Order settings: 100 cartridge boards, no slot stencil

- **100 cartridge boards in the first order** (Kyle). JLCPCB's fixed costs
  (engineering fee, ENIG) make a second order dearer than the risk of a
  mistake after five reviews. What a new board can't fix (pinout,
  footprints, nets, pad positions against the pins) has been checked
  repeatedly; fit is tuned on the printed parts, and programming, back-feed
  and LED start-up are fixed on the slot board or in software. Build and
  test 2 cartridges before assembling more. The slot board stays at 5.
- **No stencil for the slot board** (Kyle): 16 surface-mount parts (0402s,
  one 0603, one 1206, two SOT-23s) on 2 boards. Paste from a syringe, then
  the hot plate, or an iron. The cartridge stencil is 150 × 100 mm so it
  rests on the jig plate with room for a tape hinge.

## 2026-11-30 — Channel lineup: movies, sitcoms, one-show marathons

Kyle's lineup, replacing the test channels 3 (Movies) and 4 (all of TV):

| Ch | Name | Plays |
|---|---|---|
| 3 | LT Movies | Movies folder, minus El Camino, A Christmas Story, Christmas Vacation; FS42's usual slots |
| 4 | Sitcoms | Parks and Rec, The Office, Seinfeld pooled; random episodes |
| 5 | Breaking Bad | Breaking Bad, then El Camino, then Better Call Saul, in order, looping |
| 6–9 | The Office, Parks and Rec, Seinfeld, Downton Abbey | One show each, every episode in order, looping |

- **Channels 4–9: one 30 s spot after every item, no slots.** FS42's
  `schedule_increment: 0` schedules items back to back, and each hour's
  slot names the 30 s ident as its `end_bump`, so it plays once after
  every episode. With the default 30-minute slots a 22-minute episode
  would be followed by ~8 minutes of filler.
- **"In order" is an FS42 sequence.** It plays files sorted by path and
  wraps to the start. The share's names sort correctly (zero-padded
  `Season 01`, `S01E01`). The Breaking Bad channel's folders are linked as
  `01 Breaking Bad`, `02 El Camino…`, `03 Better Call Saul`, so path order
  is the order wanted.
- **Sitcoms pool every episode into one tag** rather than rotating shows
  by hour, so the order is random across shows. FS42 picks the
  least-played episode first, so all ~480 play before any repeats. Shows
  come up in proportion to their episode counts.
- **Exclusions make the tag a folder of per-movie links** instead of one
  link to `Movies`. A film added to the NAS later appears on channel 3
  only after `lasertrack fs42-setup` is rerun.
- **The 30 s spot is the placeholder ident** (colour bars and the channel
  name). Real spots can replace `catalog/<channel>/bump/lt_ident_30s.mp4`.
- **`fs42-setup` now starts the schedules over**: it removes `lt_*`
  channels no longer in the config, deletes all schedules and restarts
  sequences, so in-order channels begin again at episode 1 each time it
  runs. (Superseded the same day; see below.)

## 2026-11-30 — Rebuild only changed channels, and keep their place

- **`fs42-setup` rebuilds only the channels that changed** (Kyle): a new
  channel, its conf (settings), its links (folders or exclusions), or the
  share's files differing from FS42's catalog (a film or episode added or
  removed). The rest keep their schedule, position and play counts.
  `--dry-run` prints what would rebuild and why; `--all` rebuilds everything.
- **A failed or skipped rebuild is remembered.** The conf is written before
  FS42 rebuilds, so the next run would see no difference; a
  `.lt_rebuild_pending` file in the channel's catalog folder flags it until
  the rebuild finishes.
- **Correction:** the earlier note that keeping positions would skip a week
  was wrong. When FS42 deletes a schedule it winds each sequence back to the
  episode on at midnight today, and the new schedule starts at midnight. The
  reset to episode 1 came only from our `--rebuild_sequences` step, now
  dropped.
- **An in-order channel carries on from the episode that was on now, not at
  midnight.** Before the rebuild, the episode on air is noted by its real
  file on the share (so renamed or renumbered links don't matter). Afterwards
  the sequence is set to start at midnight with the episode that makes the
  new schedule (episode + spot, back to back) reach that one now. A schedule
  must start with a whole episode at midnight, so the episode is right but
  the minute can be off by up to most of an episode. When a long episode
  just before it means no start lands on it, the one before plays now and
  it comes on next, so nothing is skipped. Checked against a copy of the
  Pi's database: 35 of 35 cases (5 channels × 7 times) on the right episode.
- **Play counts are saved and put back** (by real file), so a rebuilt
  Sitcoms or Movies channel doesn't restart its "least played first" cycle.
- **Writes to FS42's database mirror FS42's own** (`current_index` as its
  `update_sequence_index_by_path` sets it; `catalog_entries.count`), so FS42
  stays unmodified. A removed channel's rows (schedule, catalog, sequences)
  are deleted too; LT TV's 1,653 leftover catalog rows go on the next run.

## 2026-11-30 — Night blackout on the in-order channels; one-off random starts

- **Channels 5–9 are off air 22:00–07:00** (Kyle): `blackout = [22, 7]`.
  Those hours get no slot; FS42 treats an hour without one as off air and
  loops `off_air_video`, a 5-minute black, silent clip
  (`runtime/lt_black_300s.mp4`, made by `fs42-setup`). Not `off_air_image`:
  FS42 (b555e2d) stores that one wrongly, its catalog build logs
  "'CatalogEntry' object is not iterable", and scheduling then exits with
  "no time slots". That failed the first run on the Pi.
  An episode that starts before 22:00 plays to its end (FS42 schedules the
  whole item in the hour it starts), then the screen is black until 07:00,
  when the next episode starts. Movies and Sitcoms stay on all night.
- **Place-keeping simulates FS42 instead of assuming back-to-back play.**
  With a blackout, the schedule from midnight is black until 07:00, so the
  start episode is found by simulating FS42's rule (items back to back in
  on-air hours, an item runs to its end, black to the next hour otherwise)
  from each candidate start. If nothing was on (rebuilt during the
  blackout), the episode that was due next is made the one due next.
  Checked against a copy of the Pi's database, moving from no blackout to
  the blackout: 34 of 35 cases on the right episode, 1 "comes next".
- **`fs42-setup --randomize`**: rebuild every in-order channel and start
  each at a random episode (Kyle; a one-off, so the five channels don't all
  run in step from S01E01). Play counts are still kept.
- **`fs42-setup` stops FS42 while it rebuilds** and starts it afterwards
  (the screen is black for a minute or two). The running player has a
  schedule agent that rebuilds any channel left without a schedule, from
  the confs it loaded when it started. In the failed run it rebuilt The
  Office with the old settings (no blackout) while ours was in progress.
- **Verified on the Pi (2026-11-30, 14:45 → 14:52):** only channels 5–9
  rebuilt; Movies and Sitcoms played on untouched; every in-order channel
  was on the same episode as before (Parks and Rec and Seinfeld to the
  minute). Each night, the last episode starting before 22:00 plays to its
  end, then black until the next episode at 07:00. `--randomize` then put
  the five channels at random points.

## 2026-11-30 — Box updated for the pogo-pin slot; panel test pieces

- **`box.py` now uses `slot_pcb.py` and `cartridge_pcb.py`.** The slot is
  1 mm deeper, so the risers are 13 mm (were 14) and the rim stays flush
  with the top. The slot board, pogo pins, its screw heads and the cartridge
  PCB are in the overlap check (34 parts, zero overlaps).
- **NFC reader, its cradle and its plate slot removed** from the box (NFC was
  replaced on 2026-11-24).
- **The slot board's headers stay straight; the plate gets an opening under
  them** (Kyle). J1 (to the Pi) and J2 (programmer) plus straight dupont
  plugs reach 3.3 mm below the plate top. A 40 x 15 mm opening under both
  lets the plugs and wires drop into the bottom shell, which has ~18 mm
  under the plugs for the wires to bend; they loop back up to the Pi. Chosen
  over right-angle headers (a parts change) and a taller box. The header
  body and dupont housing lengths are NOMINAL in `params.py`.
- **Panel test pieces before the panels** (`cad/models/panel_test.py`). Kyle
  now has all the box's bought parts except the PCBs. Three slices cut from
  the real front and back panels, so they can't drift from them, plus a
  ladder of each round hole at nominal and +/-0.2, +/-0.4 mm and the HDMI
  cutout at four sizes. All 3 mm thick and printed face-down like the panels,
  so bushings and nuts engage as they will in the box. The winning sizes go
  into `params.py`; the panels follow on the next build.

## 2026-12-01 — Panel hole sizes from the ladder; screen measured

- **Hole sizes from Kyle's ladder test fit:** DC jack 7.8 (was 8.0), AV
  jack 8.0 (was 6.2; it fit the 8.0 hole on the DC row), encoder 7.0 (was
  7.4), toggle 6.0 (was 6.2). HDMI and LED not reported yet. The IR
  receiver isn't round, so its 6.0 hole is a placeholder until it's measured.
- **Screen measured:** board 43.6 x 32 (not the 43.7 x 41.8 assumed from the
  Adafruit page), each screw hole's edge 1.5 mm in from both board edges,
  glass 5 mm from the pins edge and 8 mm from the other. The window stays
  centred on the glass at the same place on the panel; the board sits 1.5 mm
  off it, away from the pins. Pins on the left seen from the front (assumed:
  that's how Kyle described it looking at the glass).
- **Screen posts are cut flat 0.2 mm short of the glass**, since the glass is
  only 5 mm from the board edge and the holes sit in that strip.
- **Screen fixture** (`panel_test.py`, `panel_test_screen`): the hole diameter
  isn't measured, and it moves the hole centres, so four mounts try 2.2, 2.6
  and 3.0 mm holes, and 2.6 with the board turned round. Full 3 mm thickness
  rather than a thin plate (Kyle offered either), so the M2.5 x 6 screws get
  the same depth as in the panel. The winner sets `LCD_HOLE_DIA` and, for D,
  `LCD_PINS_X`.
- **Screen holes take M2, about 2.2 mm** (same day). An M2.5 screw won't pass;
  a 5/64" (1.98 mm) drill bit passes and a 3/32" (2.38 mm) doesn't. So
  `LCD_HOLE_DIA` is 2.2 (screws on 38.4 x 26.8) and the post pilots are
  1.7 mm for M2 thread-forming into PLA (were 2.2 for M2.5). Screen screws
  are M2 x 5 or x 6. The fixture's mounts now bracket the drill-bit range:
  A 2.0, B 2.2, C 2.4, D = B turned round.

## 2026-12-03: Top-tile screw tabs are solid

- **The back top tile's screw tabs run solid down to its print face** (Kyle,
  before printing it). The tile prints standing on the split seam, which is
  inside the box, so nothing sits there. Each side's two tabs are now one bar
  from the seam to past the back screw, with no 45 deg ramps: fewer
  overhangs to go wrong for a little more plastic. The right-hand bar runs
  over the Pi's front-right standoff, so it has a teardrop notch (standoff
  plus `FIT_CLEARANCE`, 45 deg roof up), still printable without support.
- **The front top tile's two tabs per side are merged the same way**, but its
  bar keeps one 45 deg ramp at the front: that tile prints on the front end,
  where the front panel sits, so the bar can't reach the plate.
- `render.py` gained a `bottom` view for Z-up parts, and `qc_renders.sh`
  renders the tabs from below and the standoff notch.

## 2026-12-03: Screen holes 2.0 mm; far-side posts cut for the display module

- **Screen holes are 2.0 mm** (screws on 38.6 x 27.0): mount A of the
  four-way fixture lined up. The others are dropped; the fixture is now one
  mount exactly as on the panel.
- **On the far side (away from the pins) the display module overhangs the
  active glass**, reaching 3.5 mm from the board edge (Kyle measured;
  `LCD_MODULE_FAR_SIDE`). The window stays sized to the glass, since the
  overhang isn't screen. Those two posts are cut flat `FIT_CLEARANCE` short of
  the module, 0.8 mm from the screw centre, which opens the 1.7 mm pilot on
  that side: C-shaped posts. The M2 thread still bites on about 286 deg, and
  the box check asserts at least 240. Kyle chose cutting over any other fix.
- The screen stand-in in `box.py` now includes the module, so the overlap
  check guards these posts.
- **Screen posts 1 mm shorter, pilots deeper** (same day, from the reprinted
  fixture). The 3.0 mm posts (`LCD_FACE_HEIGHT`, a nominal guess) left a
  1 mm gap between the screen and the window, so they are 2.0 (fitted). Kyle's
  M2 x 5 screws bottomed out: the pilot stopped at the panel's back face and
  was only 2.4 deep for 3.4 mm of screw past the 1.6 board. The pilot is now
  blind into the panel, 4.0 deep from the post top (screw + 0.6 spare),
  leaving 1.0 mm (5 layers) of the 3 mm panel solid at the face, which prints
  face-down. The box check asserts the pilot outruns the screw and the face
  skin stays whole layers.
- **Screen mount confirmed** (same day): the reprinted `panel_test_screen`
  (2.0 holes, 2.0 posts, C-shaped far posts, 4.0 pilots, M2 x 5) fitted
  perfectly. The front panel is built by the same `add_lcd` with the same
  params, so it carries this mount unchanged.

## 2026-12-03: Pi turned round and moved central; front panel controls reshuffled

- **The Pi was modelled mirrored.** With the Ethernet/USB end at the back
  panel and the component side up, the USB-C/micro-HDMI/AV edge faces +X;
  the model had it facing the middle, which only an upside-down board does
  (Kyle spotted it on the printed parts). Fixed: GPIO edge at -X, ports +X.
- **Pi moved to x -3..53** (was 60.5..116.5). Kyle's plugs need room beside
  that edge: 20 mm for the right-angle USB-C, 40 mm for the straight AV plug
  (`PI_PLUGS`). Moving just enough for 40 mm (x 25..81) would sit the board
  0.6 mm over the slot's back-right riser (x 54.4..62.4, reaching y -14.4
  against the board's front edge at -15), so the Pi goes left of it: 1.4 mm
  clear of the riser, 69 mm to the wall. The grille follows the fan, so the
  printed back top tile's vents are now off the fan; Kyle uses it for fit
  tests and reprints it before final assembly. The plate's standoffs and the
  back panel's port window move with the Pi.
- **HDMI dropped for now** (Kyle): no cutout or ears on the back panel, no
  HDMI rows on the ladder. Composite only; `config.txt` set for composite.
- **The toggle is now the TV / CARTRIDGE mode switch, on the front panel**
  in the IR's old hole beside the knob (Kyle). A cartridge can stay in the
  slot while the box plays TV until the switch is flipped. The HDMI/composite
  switch is gone with HDMI. Toggle body (8 x 13 x 20 mm) is NOMINAL.
- **Button board trimmed to x 40** (was 60) so the toggle's body clears it.
- **No status LED** (Kyle): the screen shows a loading icon at boot instead.
- **IR receiver behind a perforation** (Kyle's idea): its 4 x 6 mm lens sits
  against the back of the panel behind one 2.4 mm intake hole, so nothing
  shows. Through 3 mm of panel the hole still gives about +/-38 deg of view,
  and remotes are bright, so range should be fine; to be confirmed on the
  printed panel. Only two perforations land the receiver on the button board
  clear of the switches and posts, both at x 35.8 between Ch down and the
  toggle; it uses the upper one (z 48.7). `box.py` asserts it sits on a
  perforation.
- **Back jacks moved right of the Pi window:** DC at x 75, AV at x 95. The AV
  plug runs beside the Pi at y 33..45, in front of the jack bodies (y 52+).

## 2026-12-12: Box M3 holes take heat-set inserts

- **What went wrong.** Kyle pressed M3 inserts into the printed top tiles and
  plate, and the melted PLA filled the insert threads. Every box M3 hole was a
  2.6 mm pilot for screwing straight into PLA; the box model ignored
  `SCREW_MODE`, and an earlier answer wrongly said the box already allowed
  inserts.
- **`SCREW_MODE = "insert"`, and the box follows it** through `M3_HOLE`: 4.0 mm
  holes for the M3 x 4 inserts in the top-tile tabs, slot risers, panel tabs
  and button-board posts (20 inserts). The riser and button-post holes are blind,
  running 0.7 mm past the insert or the screw tip, whichever is deeper.
  Button-board posts grew from 6.0 to 7.36 (insert + 4 lines of wall).
- **Pi (M2.5) and screen (M2) stay screwed straight into PLA**: Kyle only has
  M3 inserts.
- **Checks:** at least 1.68 mm (4 lines) of wall round every insert; the
  insert is shorter than its tab; each screw reaches into its insert.
- `INSERT_LENGTH` 4.0 is nominal until Kyle confirms it from the packet.

## 2026-12-14 — Movies split: regular films (ch 3) and Christmas Movies (ch 10)

- **Rankin/Bass specials moved out of Movies into a TV show** (Kyle):
  `TV/Rankin-Bass Holiday Classics/Season 00/… - S00Exx - Title.mkv`,
  matched to TheTVDB's "Rankin-Bass Holiday Classics" (166661), whose
  Season 0 numbers the specials. That show's Episode ordering in Plex must
  be TheTVDB (Aired): the library default (The Movie Database) has no
  titles for these specials and shows "Episode 2". Set on the show only, so
  other shows keep their numbering.
- **Channel 3 = the 32 regular films; channel 10 = the 11 Christmas films**
  (Kyle's lists; Serendipity and The Family Man count as Christmas). Both
  read the one Movies folder: channel 10 `include`s the Christmas titles,
  channel 3 `exclude`s them and El Camino (still on the NAS for channel 5).
  Each prefix must match exactly one folder, so a typo or rename fails the
  setup instead of quietly moving a film. A new film lands on channel 3 by
  default; a new Christmas film needs adding to both lists.
- **Random order, reshuffled every pass, is FS42's own behaviour:** it
  picks at random among the least-played films, so each plays once per
  pass. Channel 3's counts were zeroed once (the 7 films carried over from
  the old channel had counts, so the first pass repeated after 26).
- **One 30 s spot after each film, no waiting for the half hour** (Kyle):
  `spot_s = 30` on both, as on the TV channels.

## 2026-12-20: Cartridge screws thread straight into PLA

- **The cartridge has its own switch, `CART_SCREW_MODE = "pla"`.** Kyle: a
  cartridge is assembled once in most cases, so heat-set inserts are not worth
  it there. Its back-half posts get 2.6 mm pilots (2.38 mm of wall); the M3 x 6
  screws have 4.8 mm of thread. Applies to both `cartridge.py` and
  `cartridge_pcb.py`.
- The posts stay sized for an insert, so switching back later changes only the
  hole, never the outside.
- The box and slot keep `SCREW_MODE = "insert"`: they come apart for service.

## 2026-12-20: Cartridge PCB ledge rebuilt; pocket fits the measured board

- **The ledges over the board now stand on the skins.** Kyle's print showed
  the back ledge peeling off, held only at the detent pads. The cause was in
  the model: the frame was built from the pocket face (z 1.8) but the back
  skin stops at 1.6, so the ledge started one layer above air. The front
  ledge was not attached at all (a loose solid). The frame is now solid from
  skin to skin, and the build asserts each half is one solid.
- **Ledges widened from 3 lines (1.26) to 5 lines (2.1)** (Kyle: wider, not
  taller). Five lines is still printed solid, and gives more bonded area
  against the pins' push.
- **Pocket 8.3 -> 7.9 mm, for Kyle's measured 7.8 mm board** (drawn 7.9).
  Pinching the bottom middle flexed; a snug board braces the two halves.
  Pocket faces must be whole layers, so 7.9 (0.05 per side) is the closest
  fit; 7.7 would be tighter than the board. Each face moved in one layer, so
  the board's centre line, the pads and the slot are unchanged.
  `CPCB_WIDTH_MEASURED` holds the measured value; `CPCB_WIDTH` stays the
  KiCad outline. Tune `CPCB_POCKET_Z` after printing if needed.

## 2026-12-20: Cartridge stencil jig (`cad/models/stencil_jig.py`)

- **The board stands 0.2 mm proud of the plate** (pocket 1.4 mm = 7 layers,
  for a nominal 1.6 mm board). Kyle's cheap calipers read 1.5 mm, so the jig
  is designed for 1.6 and checked at 1.5, where it is still 0.1 proud. Proud,
  not flush: the stencil then presses onto the board, while a board sitting
  low leaves a gap that lets paste smear under the stencil (Kyle's idea).
- **Pocket 81.4 x 8.2 mm**: `FIT_CLEARANCE` around the board, width from the
  measured 7.8 mm. Lift notches at both ends, 1 mm below the pocket floor and
  3 mm under the board end (clear of the end pads), let tweezers lift the board
  without touching the paste.
- **Stencil located by four L-shaped corner stops with 2 mm of play per side**,
  not a tight frame. The board's openings are centred on the 150 x 100 stencil,
  but it is lined up by eye and taped, so the stops only keep it roughly
  centred. Corners only, so every edge stays open for tape.
- **Tape hinge on one long edge** (+Y), which gets a 20 mm margin of plate for
  the tape. Line up, tape the hinge, then the stencil flips up and down
  between boards.
- Prints flat, pocket up, nothing bridges; ironing on for top surfaces.

## 2026-12-31: Panels' top edges held by the top tiles

- **Why:** the front and back panels were fixed only at the bottom, by two
  screws each, and flexed. Kyle had printed the bottom shell, the plate and the
  front panel, but not the top tiles or the back panel, so the change is only
  in those three. The other parts' STLs are byte-identical to before.
- **Front: a groove in the front tile, no screws.** A lip in front (1.9 mm
  over the panel) and a stop behind hold the top edge both ways, nearly the
  full width. It needs no front panel reprint and no screw heads on the front.
  Screw lugs were rejected here: the tile prints on its front end, so a lug's
  face toward the panel would hang over the plate and need support. The lip
  prints on the plate and the stop's face is a 45 deg ramp.
- **Back: a stop across the width plus two M3 x 6 through the panel's face**
  into inserts in lugs on the back tile, in line with the bottom screws. That
  tile prints back end up, so the lugs grow from 45 deg ramps and the insert
  holes are vertical. The stop takes the push of plugging cables in. The heads
  sit in counterbores in the face that prints down (bridge layers, no support).
- **Assembly order changes:** the front panel goes on before the front tile,
  which lowers over it, and the tile must come off before the panel does. The
  back panel can still go on last and come off by itself.
- `PANEL_TOP_GAP` (0.2) sets the play at both panels. It is a guess until
  printed; lower it if the front panel rattles.

## 2026-12-31: Slot R6 (SWIO) 1 kΩ → 330 Ω

- **Why:** on the first boards the WCH-LinkE never found the cartridge's chip
  through 1 kΩ, at any speed. With R6 bypassed it answered, and with 330 Ω
  fitted it read the chip 14 times out of 14 at all three speeds.
- 330 Ω still limits what the always-on LinkE can push into an unpowered
  cartridge (roughly 6 mA at 3.3 V with the cartridge's own 100 Ω), so the LinkE can stay
  plugged in. Lower values would need it connected only while the cartridge has
  power, so 100 Ω and 0 Ω were not tried.
- Only the value changes, not the copper, so the Gerbers stay valid.

## 2026-12-31: Cartridge firmware uses ch32fun and a Makefile, not PlatformIO

- **Why:** ch32fun supports the CH32V006 directly, and `minichlink`, which
  already reads and writes the chip through the slot, is part of it.
  PlatformIO would add a layer for nothing. Replaces the 2026-11-16 choice for
  the cartridge.
- **Built on the Mac, flashed by the Pi.** The compiler is large, so it stays
  off the Pi's SD card. ch32fun is fetched at a pinned commit, not committed.
- **Serial port: `miniuart-bt`.** GPIO 14/15 get the Pi's better UART
  (`/dev/ttyAMA0`), which doesn't depend on the core clock; Bluetooth moves to
  the basic one (nothing is paired). Linux's serial login console is removed.
  Set by `software/install/setup_pi.sh uart`.
