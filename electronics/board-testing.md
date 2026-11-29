# Testing the cartridge and slot boards

First power-up of newly assembled boards, in order. Each step catches a fault
before the next step can make it worse. Use a bench supply with a current
limit if one is available; otherwise power the slot from the Pi only after
the slot's own checks pass. Pin maps: `cartridge_pcb.md`, `slot_pcb.md`.
Assembly: `assembly.md`.

Write the results (date, board, readings) at the bottom of this file.

## 1. Cartridge, unpowered

- Loupe check: no bridges on the chip, nothing standing on end, polarity of
  U1, U2, U3, U4 and D1 (`assembly.md`).
- Meter, resistance from each pad to the GND pad (pad 2):
  - 5V pad and 3V3 pad: not a short. The reading climbs as the capacitors
    charge.
  - RX pad (pad 4): about 4.7 kΩ (the presence resistor R4).
  - TX and SWIO pads: high (no short).

## 2. Cartridge, powered on the bench (no slot yet)

- 3V3 pad at 3.3 V, current limit 50 mA. A blank chip draws a few mA. Tens of
  mA means a short or a part in backwards: switch off and look.
- 5V pad at 5 V, limit 100 mA. The two buffers draw almost nothing.

## 3. Slot, unpowered

- Meter: +5V_PI to GND (J1 pins 1–2) not shorted; +3V3_PI to GND (J1 pins
  7–2) not shorted; P1 and P6 not shorted to P2.

## 4. Slot, powered, no cartridge

Power J1 pin 1 at 5 V (limit 300 mA) and pin 7 at 3.3 V, GND on pin 2. PWR_EN
(pin 5) is pulled low by R1 when nothing drives it.

- PWR_EN low: P1 and P6 at 0 V. SENSE (pin 6) high, about 3.3 V.
- PWR_EN tied to 3.3 V: P1 about 5 V, P6 3.3 V.
- PWR_EN back to low: **both P1 and P6 fall to 0 V** within about half a
  second. P6 falling is R9's job (added 2026-11-28); if P6 hangs at a volt or
  two, check R9.
- Optional: a 5 Ω, 5 W resistor across P1–P2 for a few seconds with PWR_EN
  high. The current should hold near 0.6 A (U1's limit), not climb. U1 gets
  hot and may cycle; that's expected. Don't leave it.

## 5. Slot and cartridge together

- Cartridge seated, PWR_EN low: SENSE reads low, about 0.15 V (0.4 V once the
  Pi's UART pull-up is on). This is presence detection.

## 6. Pi boot back-feed (from the 2026-11-28 review)

With the UART enabled, the Pi turns GPIO 14 into UART TX while it boots,
before the LaserTrack daemon can make it an input. TX idles high (3.3 V), so
it can feed an unpowered cartridge through 1 kΩ (slot R2) + 100 Ω
(cartridge R1) and the chip's internal protection diode. At about 2 mA this
does no harm, but it can hold the chip half-awake at 2–2.7 V, so it may not
reset cleanly when the slot turns power on.

There is a second path (found in the 2026-11-29 review): the cartridge's ESD
array (U2, SRV05-4) has a diode from each data pad to its VCC pin, which is
the 5 V rail. TX can lift the cartridge's 5 V, and with it the slot's
5V_CART, to about 2.5 V. The slot's 3.3 V regulator has its enable tied to
its input, so it can switch on from that and feed the chip a couple of
volts. The always-on WCH-LinkE's idle SWIO can do the same through R6. The
software fixes below cover both paths.

**Measure it:** cartridge seated, slot wired to the Pi, PWR_EN low. Reboot
the Pi and watch the cartridge's 3V3 (P6 to P2) **and its 5V (P1 to P2)**
during boot and once it has settled. Repeat with the WCH-LinkE plugged in
over USB.

- **Under about 0.5 V:** no problem.
- **Higher:** fix it in software. Either
  - in the daemon, on start-up: set GPIO 14 to an input, hold PWR_EN low for
    at least 0.5 s, then follow the power sequence in `slot_pcb.md`; or
  - don't let the boot firmware claim the pin: leave GPIO 14 an input at
    boot and switch it to its UART function only after PWR_EN is on (for
    example `pinctrl set 14 a0` for the PL011 UART or `a5` for the mini
    UART on Pi OS Bookworm; check which UART is in use).

## 7. Programming through the slot

WCH-LinkE on J2 (GND, SWIO). Turn PWR_EN on first, then flash a blink
program that toggles D1 on PC3.

The programming wire runs through 1 kΩ (slot R6) + 100 Ω (cartridge R3),
plus dupont wires and a pogo contact. WCH's single-wire link may or may not
like that much resistance. If the LinkE can't find the chip:

1. Try a slower programming speed in the flashing tool.
2. Swap **slot R6** for a smaller value, one step at a time:
   **330 Ω** (spares from the cartridge's R6/R7 order), then **100 Ω**, then
   **0 Ω**. The 100 Ω and 0 Ω spares are on `board-parts.md`.
3. Below 330 Ω, **only connect or power the LinkE while the cartridge is
   powered.** R6 exists to limit the current the always-on LinkE pushes into
   an unpowered cartridge's pin. With 100 Ω or 0 Ω, that current can exceed
   what the chip's pin tolerates.

Record which R6 value worked, and change `boards.py` to match.

## 8. UART

Daemon or a serial terminal at 115200 baud on the Pi's UART: the cartridge
answers. Then hot-plug: pull and re-insert the cartridge with the box
running, several times. The box should see each removal (heartbeat timeout)
and each insertion (SENSE low, power on, answer).

## Results

| Date | Board | Step | Reading / outcome |
|---|---|---|---|
| | | | |
