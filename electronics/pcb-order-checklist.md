# PCB order checklist

Go through this before every JLCPCB order of the cartridge and slot boards.
Tick the boxes in a copy, or ask Claude to go through it against the repo.
Why each setting is what it is: `assembly.md`, `docs/cartridge.md`,
`docs/decisions.md`.

## 1. Design is finished (blocking)

### Slot board: apply the 2026-11-28 review fixes in KiCad

Done 2026-11-28 (Kyle routed; Claude checked: DRC 0 with schematic parity,
only the four mounting holes reported as not in the schematic). Kept here
as the record of what changed.

`boards.py` and the slot schematic already have these; the routed board
doesn't yet (Kyle routes; `layout.py` never touches a routed board).

- [ ] Open `slot_pcb.kicad_pcb`, **Tools → Update PCB from Schematic**. This
      brings in:
  - [ ] F1 value `0.75A hold` (same 1206 footprint, no copper change).
  - [ ] **U2 pin 3 (EN) now on net 5V_CART**, not PWR_EN. Delete the PWR_EN
        track to U2 pin 3, then route pin 3 to pin 1 (VIN). Pin 2 (GND)
        sits between them, so go around the end of pin 2 or through a via.
        The long PWR_EN run across the board to U2 can go: PWR_EN now only
        needs to reach U1 pin 3 and R1.
  - [ ] **New R9 (10 kΩ, 0402)** from 3V3_CART to GND: place it next to C5
        and route it.
- [x] Slot silkscreen: every part labelled at 1.0 mm, header pin names,
      pogo pin names on both sides (2026-11-28, `slot_pcb.md`).
- [ ] DRC: 0 violations, 0 unconnected. Run with schematic parity too.

### Both boards

- [ ] ERC 0 on both schematics (`kicad-cli sch erc …`).
- [ ] DRC 0 on both boards (`kicad-cli pcb drc …`).
- [ ] Export each board's STEP and run `uv run python models/pcb_fit.py` from
      `cad/`: the boards, parts included, fit the printed parts.
- [ ] Cartridge silkscreen says **v1**; the slot's says v1.
- [ ] Regenerate Gerbers: `python3 electronics/tools/fab.py <board>.kicad_pcb`
      for each board. **Check each `fab/*_gerbers.zip` is newer than its
      `.kicad_pcb`.**
- [ ] Open each zip in JLCPCB's Gerber viewer (or KiCad's GerbView) and look
      at every layer: outline with its 1 mm corner chamfers, gold pads on
      the cartridge bottom with **no paste** on them, paste only where parts
      go.
- [ ] Commit, so what's ordered is in git.

## 2. JLCPCB board settings

| Setting | Cartridge | Slot |
|---|---|---|
| Base material | FR-4 | FR-4 |
| Layers | 2 | 2 |
| Dimensions | 81 × 7.9 mm (read from the Gerbers: check) | 84 × 18.6 mm (check) |
| Quantity | **100** (Kyle, 2026-11-29: the fixed costs make a second order dearer than the risk) | Smallest offered (5) |
| Delivery format | **Single PCB. No panel, no V-cut** | Single PCB |
| Thickness | 1.6 mm | 1.6 mm |
| Solder mask | Black (matte if offered) | Any: it's hidden |
| Silkscreen | White | White |
| Surface finish | **ENIG** (gold contact pads) | HASL, leaded or lead-free (2026-11-29 order: leaded, the only HASL offered with a coloured mask; it matches the Sn63/Pb37 paste). Not OSP: two heat cycles |
| Outer copper | 1 oz | 1 oz |
| Via covering | **Tented** | Tented |
| Min via hole / diameter | 0.3 mm / (0.4/0.45 mm) | 0.3 mm / (0.4/0.45 mm) |
| Board outline tolerance | ±0.2 mm (regular) | ±0.2 mm |
| Mark on PCB | **Remove mark**: the bottom face shows, so no order number there. If removing costs too much, specify the position on the top side | Order number is fine (hidden) |
| Gold fingers, castellated holes | No | No |
| Confirm production file | Yes: check JLCPCB's processed files before they make the boards | Yes |

Notes:

- The cartridge pocket clears the board by only 0.2 mm per side, which is why
  the board is 7.9 mm wide (JLCPCB's outline tolerance is ±0.2 mm). Don't
  pick a finer tolerance option; it isn't needed.
- The slot's pogo-pin holes are 0.6 mm drilled. JLCPCB's plated-hole
  tolerance (about +0.13 / −0.08 mm) leaves 0.52–0.73 mm finished, still above
  Mill-Max's 0.51 mm minimum.

## 3. JLCPCB stencil settings (in the same order)

Cartridge only. **No slot stencil** (2026-11-29): its parts get paste from a
syringe (`assembly.md`).

| Setting | Cartridge |
|---|---|
| Stencil side | **Top only** |
| Thickness | **0.10 mm** |
| Size | **150 × 100 mm** (room to tape a hinge on the jig plate) |
| Type | Frameless (non-framework) |
| Polishing process | **Electropolishing** (JLCPCB recommends it for pitches of 0.5 mm or less; the chip is 0.4 mm, and sanding risks starved pins) |
| Fiducials | None |

## 4. Parts and supplies (separate order)

- [ ] Everything in `first-order.md` (LCSC numbers, quantities for 5
      cartridges and 2 slots, spares included), from LCSC; pogo pins from
      DigiKey.
- [ ] **One shipment:** JLCPCB order shipped to LCSC's Hong Kong warehouse,
      LCSC order combined with it at checkout (`first-order.md`, section 5).
- [ ] Bring-up spares for the slot's R6: 0402 **100 Ω** and **0 Ω**, about
      10 each (`board-testing.md`, step 7).
- [ ] Fuse F1 is **0.75 A hold**, not 0.5 A.
- [ ] Solder paste: type 4, no-clean (leaded Sn63/Pb37 is easiest on a hot
      plate).
- [ ] Isopropyl alcohol and lint-free wipes (flux off the gold pads).
- [ ] WCH-LinkE programmer, dupont wires, JST SH cables (`board-parts.md`).

## 5. Before the boards arrive

- [ ] Print the cartridge stencil jig and the pogo-pin soldering jig
      (`assembly.md`).
- [ ] Print the KiCad Fab layer of each board as an assembly drawing.
- [ ] Read `board-testing.md` so the bench supply and meter are ready.
