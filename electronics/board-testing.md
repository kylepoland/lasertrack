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

The programming wire runs through 330 Ω (slot R6) + 100 Ω (cartridge R3),
plus dupont wires and a pogo contact. R6 was 1 kΩ on the first slot board and
the LinkE never found the chip through it; 330 Ω works (results below). If the
LinkE can't find the chip:

1. Check R6 is 330 Ω, not 1 kΩ: J2 SWIO to P5, unpowered.
2. Skip R6 as a test: with cartridge power on, touch the LinkE's SWDIO wire to
   P5's joint. If the chip answers, the cartridge is good.
3. If R6 has to go to **100 Ω** or **0 Ω**, **only connect or power the LinkE
   while the cartridge is powered.** R6 exists to limit the current the
   always-on LinkE pushes into an unpowered cartridge's pin, and that low it
   can exceed what the pin tolerates.

## 8. UART

Daemon or a serial terminal at 115200 baud on the Pi's UART: the cartridge
answers. Then hot-plug: pull and re-insert the cartridge with the box
running, several times. The box should see each removal (heartbeat timeout)
and each insertion (SENSE low, power on, answer).

## Results

| Date | Board | Step | Reading / outcome |
|---|---|---|---|
| 2026-12-31 | Cartridge 1 (U2 fitted) | 1 | No shorts: 3V3 to GND 1.5 MΩ, TX and SWIO to GND about 2.5 MΩ, 5V to GND not a short. Diode mode, red on GND: 3V3 0.45 V, TX and SWIO 0.6 V |
| 2026-12-31 | Slot 1 | 4 | Pass, powered from the Pi. P1 and P6 correct with PWR_EN high (Kyle's meter). The fall to 0 V was not reported |
| 2026-12-31 | Slot 1 + cartridge 1 | 5 | Pass: SENSE high when empty, low with the cartridge in (100 of 100 samples), also with the Pi's RXD pull-up on. Powered 10 s with no Pi undervoltage |
| 2026-12-31 | Slot 1 + cartridge 1 | 7 | **Fail: the WCH-LinkE (firmware 2.23, on the Pi) finds no chip**, at 400 kHz, 4 MHz and 6 MHz, and across 12 power cycles. R6 is still 1 kΩ |
| 2026-12-31 | Slot 1 + cartridge 1 | 7 | **Pass with R6 bypassed**: CH32V006, 62 KB flash, read protection off, ID `45-d3-ab-cd-af-14-bd-74` |
| 2026-12-31 | Slot 1 (R6 now 330 Ω) + cartridge 1 | 7 | **Pass, chip read through J2**: 14 of 14 reads, same ID, at 400 kHz, 4 MHz and 6 MHz |
| 2026-12-31 | Slot 1 (R6 330 Ω) + cartridge 1 | 7 | **Pass, flashed through J2**: `firmware/cartridge_test` written and read back identical (the chip was blank before). It runs: HELLO lines with the right ID arrive on the Pi's RXD once a second. D1 not looked at (closed shell) |
| 2026-12-31 | Slot 1 (R6 330 Ω) + cartridge 1 | 8 | **Pass, UART both ways** at 115200 on `/dev/ttyAMA0`: right ID, 1000 of 1000 pings (slowest 14 ms), no receive errors or garbled lines, 20 of 20 power cycles restarted cleanly with 0.8 s off |
| 2026-12-31 | Slot 1 (R6 330 Ω) + cartridge 1 | 8 | **Pass, hot-plug**: pulled and reinserted 5 times while powered; each removal was noticed and each return answered with the same ID after a clean power-on. No Pi undervoltage |

### Where step 7 stands (2026-12-31)

The path LinkE wire, J2, R6, P5, cartridge pad is connected: with a weak Pi
pull-up on it, SWIO reads low with cartridge power off and high with it on, the
same as TX. U2 is on that line, so this proves nothing about R3 or the chip.
Next, in order:

1. Done: U1's pin 1 dot matches the silkscreen mark; no bridges visible on the
   three sides in Kyle's photo. SWIO pad to R3's chip end 100 Ω, R3's chip end to
   pin 15 0.3 Ω, R3's chip end to GND in the MΩ. A joint hidden under the chip
   can't be ruled out this way. (Positions: `swio_probe_points.png`.)
2. Done, **and it worked**: with the LinkE's SWDIO wire touched to P5's joint
   (skipping R6), the chip answered 3 times, at 400 kHz and 4 MHz, with the same
   ID each time. With R6's 1 kΩ in the path it never answered, so 1 kΩ is too
   much. The cartridge and its chip are good.
3. Done: slot R6 swapped to 330 Ω, and the chip reads every time through J2.
   `boards.py` now says 330 Ω.

Still to do: the boot back-feed measurement (step 6), seeing D1 blink, and the
LED outputs (not tested).

### Testing from the Pi

- Set the pins after every boot, with cartridge power off:
  `pinctrl set 14,15,24 ip pn && pinctrl set 23 op dl`. **GPIO 15's pull matters
  too:** with the UART off it defaults to a pull-down (about 50 kΩ), which
  against the 100 kΩ pull-up R4 leaves an empty slot near 1.1 V, so it can
  read as "cartridge present".
- Cartridge power: `pinctrl set 23 op dh` (on), `pinctrl set 23 op dl` (off).
- `minichlink` is built on the Pi in `~/ch32fun/minichlink`. With cartridge
  power on: `./minichlink -C linke -i`. The copy in `minichlink-slowtest` also
  takes `LT_SPEED` (3 = 400 kHz, 2 = 4 MHz, 1 = 6 MHz).
