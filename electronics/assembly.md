# Assembling the cartridge and slot boards

Kyle assembles both boards himself: solder paste (through a steel stencil on
the cartridge, from a syringe on the slot), a
hot plate to reflow, and an iron for the through-hole parts. JLCPCB makes the
bare boards only. Parts: `board-parts.md`. Ordering: `pcb-order-checklist.md`.
First power-up: `board-testing.md`.

## Decided (2026-11-28)

- **Single boards, edge-routed. No panel, no V-cut.** V-cut can't keep the
  1 mm corner chamfers and leaves a rough edge in a pocket with only 0.2 mm
  of clearance per side. Self-assembly doesn't need a panel.
- **A stencil for the cartridge only (top side, 0.10 mm steel, 150 × 100 mm).**
  The slot has no stencil (Kyle, 2026-11-29): its 16 surface-mount parts are
  0402s, one 0603, a 1206 and two SOT-23s, and only 2 slots get built, so
  paste from a syringe is quicker than a stencil. The cartridge's 0.4 mm
  chip is what needs a stencil.
- **A printed jig holds the cartridge board for stencilling,** because a
  7.9 mm strip gives the stencil nothing to rest on.
- **A printed jig, not the slot itself, holds the pogo pins for soldering.**
  An iron at about 330 °C sends heat up each pin into PLA, which softens at
  about 60 °C, and would distort the holes that keep the pins aligned.

## Why 0.10 mm stencils

Paste releases from a stencil opening when the opening's area is large
compared with its walls (the "area ratio", which should be at least 0.66).
The CH32V006's pads are 0.2 × 0.85 mm: at 0.10 mm the ratio is about 0.81, at
0.12 mm only about 0.67, where paste starts to stay in the stencil and the
chip gets starved pins. 0.10 mm still puts enough paste on the 0402s, the
SOT-23s and the JST connectors. The chip's centre pad is already split into
four paste squares (about 66 % coverage), which stops it floating the chip on
a puddle of solder.

Use **type 4 paste** (finer powder) for the 0.4 mm pitch chip; type 3 is
marginal at that pitch. Leaded Sn63/Pb37 no-clean melts at 183 °C and is the
most forgiving on a hot plate.

## Cartridge board (all parts on top)

1. **Stencil jig** (`cad/models/stencil_jig.py`, print flat with ironing
   on). The board drops into a pocket, pads down, and stands 0.2 mm proud of
   the plate so the stencil presses onto it. Lay the stencil inside the four
   corner stops (2 mm of play each way), slide it until the openings sit on
   the pads, and tape its long edge on the wide margin as a hinge. Flip it up
   between boards. If boards sit too proud or low, change `JIG_PROUD` (whole
   layers), not the board. Lift each board out by its ends with tweezers, in
   the notches.
2. Clean the board's top with isopropyl alcohol. Align the stencil by eye
   over the pads (there are no fiducials), squeegee once, firmly, at about
   45°. Lift straight up. Check the chip's pads under a loupe: every one
   should have a neat brick of paste, with no paste joining neighbours.
   If not, wipe it off with alcohol and print again.
3. Place parts with tweezers, following the KiCad Fab layer printed as an
   assembly drawing (the silkscreen labels are tightly packed). Polarity:
   - **U1** (CH32V006): pin 1 dot to the footprint's pin-1 mark.
   - **U2** (SRV05-4), **U3/U4** (74AHCT1G125): pin 1 to the mark.
   - **D1**: cathode mark to pad 1 (the GND side).
   - **J1/J2** (JST SH): keyed by the footprint; the two mounting tabs must
     sit on their pads.
   - JP2/JP3 come bridged 1–2 in copper: nothing to place.
4. **Reflow.** The board goes pad-side down on the plate. That face shows in
   the finished cartridge, and the gold pads are the contacts: wipe the plate
   clean first. For Sn63: about 150 °C for 60–90 s, then up to about
   215–225 °C until all the paste has gone shiny, plus 20–30 s. Slide the
   board off onto a heat-proof surface; don't knock parts while it's liquid.
5. **Inspect** under a loupe: bridges between the chip's pins (black solder
   mask may not leave a strip of mask between each pair at 0.4 mm pitch, so
   bridges are more likely), 0402s standing on end, joints that never
   wetted. Fix bridges with flux and a clean iron tip or solder wick.
6. **Clean the gold pads** on the underside with isopropyl alcohol and a
   lint-free cloth. No-clean flux left on a contact raises its resistance
   over time.

## Slot board (parts on the bottom, pins and headers through-hole)

1. **Reflow the bottom first.** Put a small dot of paste on each pad from a
   syringe (a fine needle, about 0.4 mm; a dot about half the pad's width;
   less is better than more), place parts (U1 TPS2553,
   U2 AP2112K, F1, the 0402s and 0603), and reflow with the **top side down**
   on the plate. The top has only bare through-hole pads, so it sits flat.
   As the solder melts it pulls each part onto its pads, so uneven dots don't
   matter. (Or solder by hand: tin one pad, slide the part in, solder the
   other end. Fine on 0402s, with flux and a fine tip.)
2. **Pogo pins, in a printed jig.** Print a copy of the slot floor's pin
   holes (same x positions, same 2.2 mm holes, with the pocket that locates
   the board) in PETG if available. Drop the six pins in tip-down, lay the
   board over their tails, put a weight on it, and solder each tail from the
   board's bottom: a hot iron (about 330 °C), 2–3 s per joint. **Solder P2
   (GND) last and quickly**: it joins the copper pours on both layers and
   takes the most heat. The tail sticks only 0.15 mm out of the board, so
   use a small fillet.
3. **Headers J1 and J2:** plastic on the **bottom**, with the standard
   3.0 mm **short end up through the board**. Solder on the top side. The
   short end sticks up about 1.4 mm into the slot's 2.0 mm relief groove, so
   keep the fillets low, and trim the pins if they come out tall. The long
   end hangs down for the dupont plugs.
4. Clean the flux off with isopropyl alcohol.
5. **Check:** fit the board into the printed slot. The pin flanges should sit
   against the pocket ceiling, with no header fillet touching the slot.
