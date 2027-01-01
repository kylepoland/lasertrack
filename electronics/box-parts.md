# Set-top box: parts to buy

Parts the box model (`cad/models/box.py`) is drawn around. Each has a
parameter block in `cad/params.py`; values marked NOMINAL there come from a
product page and must be measured when the part arrives. Swapping a part
means editing its block and rebuilding.

| Part | Suggested | Notes | Params |
|---|---|---|---|
| Screen | 1.54" 240x240 ST7789 module (Kyle's) | SPI, 3.3 V logic and power. Board 43.6 x 32 measured, M2 holes (2.0, fitted) with their edges 1.5 from the board edges, glass 5 / 8 mm from the pins / far edge, display module 3.5 mm from the far edge | `LCD_*` |
| Buttons (5) | 12 x 12 x 7.3 mm tactile switches (a pack with caps is fine; the printed caps replace them) | Soldered on a perfboard strip cut to 120 x 30 mm (from a 9 x 15 cm board) | `BUTTON_*`, `TACT_*`, `CAP_*` |
| Volume knob | EC11 rotary encoder with push switch, 20 mm D shaft, M7 bushing | Nut on the front of the panel; printed knob | `ENC_*`, `KNOB_*` |
| IR receiver | TSOP38238-type (Kyle's; lens 4 x 6 mm) | On the button board between Ch down and the toggle, its lens pressed against the back of the panel behind one perforation hole | `IR_*` |
| Power supply | Mean Well GST25A05-P1J (5 V 4 A, 5.5 x 2.1 mm barrel, centre positive), or the wall-plug version GST25U05-P1J | Desktop brick needs a C14 mains cord; the wall-plug version doesn't | — |
| Power jack | 5.5 x 2.1 mm panel-mount barrel jack, threaded (M8 nut) | `DC_JACK_HOLE` 7.8, test-fitted on the ladder | `DC_JACK_*` |
| Power lead inside | Short 5.5 x 2.1 mm plug to USB-C plug cable, 18-20 AWG | Jack to the Pi's USB-C, so the Pi's own input circuit stays in use. Kyle's has a right-angle USB-C end (20 mm beside the Pi) | `PI_PLUGS` |
| Composite + audio | 3.5 mm 4-pole panel-mount extension (male to female), ~30 cm | Kyle's existing cable plugs into it and splits video and stereo audio. Its straight plug needs 40 mm beside the Pi | `AV_JACK_*`, `PI_PLUGS` |
| Mode switch | Mini toggle switch, SPDT, 6 mm bushing (MTS-102 type) | Front panel beside the knob: TV / CARTRIDGE mode. Body size NOMINAL | `TOGGLE_*` |
| Fan | 30 x 30 mm 5 V fan on a Pi 4 heatsink, total under 17 mm above the board | Exhausts up through the top grille | `PI_FAN_STACK` |
| Shell screws (8) | M3 x 35 pan head, hex socket | Up through the floor, columns and plate into the top tiles | `SHELL_SCREW_*` |
| Panel and board screws | M3 x 6 low pan head (Kyle has these) | Panels (6: four up through the floor, two through the back panel's face), button board (4), slot onto risers needs M3 x 8 (4) | — |
| Heat-set inserts (26) | M3 x 4 (Kyle has these; length to confirm), into 4.0 mm holes | Top-tile tabs (8), slot risers (4), panel tabs (4), back top tile's panel lugs (2), button-board posts (4), slot back wall for the slot PCB screws (4). Pi and screen screws thread straight into PLA | `SCREW_MODE`, `INSERT_*` |
| Pi screws | M2.5 x 6 (4) | Pi onto the plate standoffs | `PI_PILOT` |
| Screen screws | M2 x 5 (4), Kyle has these | Screen onto its posts (its holes are too small for M2.5); blind pilots 4.0 deep | `LCD_PILOT`, `LCD_SCREW_LENGTH` |
| Feet | Printed, glued in | Or stick-on rubber bumpers | `FOOT_*` |

Already owned: Raspberry Pi 4 (2 GB), spring ball plungers, and (2026-11-30) every part above
except the PCBs; their sizes still need measuring (see `cad/models/panel_test.py`).
The RC522 reader is no longer used (pogo pins replaced NFC).
