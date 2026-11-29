# First order: boards, stencil and parts (2026-11-29)

What to buy for the first build, from where, and how to get the PCB and LCSC
orders into one shipment. Part details and why each part is there:
`board-parts.md` (generated from `boards.py`). Board settings:
`pcb-order-checklist.md`.

**Build target:** 5 cartridges and 2 slots at first. Kyle orders 100
cartridge boards (the fixed costs make a second order dearer than the risk)
and 5 slot boards; build 2 cartridges and test them (`board-testing.md`)
before assembling more. Quantities include
spares: about 2× on the ICs (a QFN that bridges is quicker to replace than
to rework), and the minimum pack, usually 100, on passives that cost under
$0.01 each.

Prices are LCSC's own stock on 2026-11-29, at the quantity shown (not
"Other Suppliers" listings, which add 3–7 days and minimum quantities).
Check stock again when you order: the CH32V006 had 875 left.

## 1. JLCPCB: two boards and one stencil, one checkout

| Item | Qty | Settings |
|---|---|---|
| Cartridge PCB | 100 | `cartridge_pcb/fab/cartridge_pcb_gerbers.zip`; 2 layers, 1.6 mm, **ENIG**, black (matte) mask, 0.3 mm vias, **Remove mark**, single PCB (no panel) |
| Slot PCB | 5 | `slot_pcb/fab/slot_pcb_gerbers.zip`; 2 layers, 1.6 mm, HASL lead-free, single PCB |
| Cartridge stencil | 1 | Top only, 0.10 mm, 150 × 100 mm, frameless, electropolished |

No slot stencil: its parts get paste from a syringe (`assembly.md`). Add a
syringe of the same type 4 Sn63/Pb37 paste, with fine needles.

Full settings: `pcb-order-checklist.md`, sections 2 and 3.

## 2. LCSC: everything except the pogo pins

| LCSC # | Part | For | Need | Buy | Price | Line |
|---|---|---|---|---|---|---|
| C55112440 | WCH CH32V006F8U7 (QFN-20) | cart U1 | 5 | 10 | $0.279 | $2.79 |
| C13612 | Semtech SRV05-4.TCT | cart U2 | 5 | 10 | $0.158 | $1.58 |
| C350557 | TI SN74AHCT1G125DCKR (SC-70-5) | cart U3, U4 | 10 | 15 | $0.132 | $1.98 |
| C160389 | JST BM03B-SRSS-TB(LF)(SN) | cart J1, J2 | 10 | 15 | $0.211 | $3.16 |
| C2286 | KENTO KT-0603R red LED | cart D1 | 5 | 100 | $0.0077 | $0.77 |
| C71629 | Murata GRM155R71C104KA88D, 100 nF 16 V X7R 0402 | cart C1, C4, C5 | 15 | 100 | $0.0032 | $0.32 |
| C69335 | Samsung CL10A475KA8NQNC, 4.7 µF 25 V X5R 0603 | cart C2 | 5 | 20 | $0.043 | $0.86 |
| C92487 | 10 µF 16 V X5R 0603 | cart C3, slot C1 | 7 | 20 | $0.044 | $0.87 |
| C25076 | 100 Ω 1% 0402 | cart R1–R3; slot R6 bring-up | 25 | 100 | $0.0011 | $0.11 |
| C25900 | 4.7 kΩ 1% 0402 | cart R4 | 5 | 100 | $0.0016 | $0.16 |
| C11702 | 1 kΩ 1% 0402 | cart R5; slot R2, R3, R6 | 11 | 100 | $0.0011 | $0.11 |
| C25104 | 330 Ω 1% 0402 | cart R6, R7; slot R6 bring-up | 12 | 100 | $0.0011 | $0.11 |
| C55266 | TI TPS2553DBVR | slot U1 | 2 | 4 | $0.546 | $2.18 |
| C51118 | Diodes AP2112K-3.3TRG1 | slot U2 | 2 | 5 | $0.169 | $0.84 |
| C89653 | Bourns MF-NSMF075-2 (0.75 A) | slot F1 | 2 | 20 | $0.042 | $0.84 |
| C52923 | 1 µF 25 V X5R 0402 | slot C3, C4, C5 | 6 | 100 | $0.0047 | $0.47 |
| C25741 | 100 kΩ 1% 0402 | slot R1, R4 | 4 | 100 | $0.0009 | $0.09 |
| C25744 | 10 kΩ 1% 0402 | slot R5, R8, R9 | 6 | 100 | $0.0009 | $0.09 |
| C137980 | YAGEO 43.2 kΩ 1% 0402 | slot R7 | 2 | 100 | $0.0029 | $0.29 |
| C17168 | 0 Ω 0402 | slot R6 bring-up | – | 100 | $0.0012 | $0.12 |
| C2337 | 1 × 40 pin header, 2.54 mm (3 mm short end) | slot J1, J2 (9 pins each) | 1 | 5 | $0.163 | $0.82 |
| C22459246 | SH 1.0 mm 3-pin cable, 200 mm, one end | LED chains | 10 | 10 | $0.091 | $0.91 |
| | | | | | **Parts** | **≈ $19.50** |

Notes:

- **Substitutes (2026-11-29):** C1525 (100 nF) and C19666 (4.7 µF) were out
  of stock at checkout, so they were swapped for the rows above. Backups if
  those run out too: 100 nF YAGEO CC0402KRX7R7BB104 (C60474); 4.7 µF Murata
  GRM188R61A475KE15D (C71633, 10 V, fine on 3.3 V).

- **Minimums:** LCSC sells 0402 passives in 100s, the 0603 caps and fuse in
  10s or 20s, and the ICs from 1 to 10. A "Buy" of 100 is the minimum
  pack, not a guess.
- **Buffer:** Nexperia's 74AHCT1G125GW (C12495) is out of stock at LCSC. TI's
  SN74AHCT1G125DCKR has the same pinout (1 OE, 2 A, 3 GND, 4 Y, 5 VCC) and the
  same SC-70-5 footprint. Don't use the MDD or JSMSEMI copies (C52953352,
  C53114384).
- **LED cables:** check the wire colour order against J1's pins (5V, DATA,
  GND) before soldering LEDs. Cable makers don't agree on which colour is
  pin 1.
- **More chips for later:** the CH32V006 drops to $0.22 at 50+. If you plan
  more cartridges soon, buying them now costs little and protects against
  the low stock.

## 3. DigiKey: pogo pins

| Part | For | Need | Buy |
|---|---|---|---|
| Mill-Max **0906-2-15-20-75-14-11-0** | slot P1–P6 | 12 (2 slots) | **14** |

Checked against Mill-Max's drawing: 0906-2 = length A 5.0 mm (flange underside
to tip), tail 0.43 × 1.75 mm, spring 75 = 0.7 mm mid stroke, 1.4 mm max,
60 g at mid stroke, 25 g preload. How it fits the slot and cartridge:
`docs/decisions.md`, 2026-11-29.

DigiKey ships separately from the US.

## 4. Other

| Item | Where |
|---|---|
| WCH-LinkE programmer (about $8) | Not at LCSC: WCH's official AliExpress store or Amazon |
| Dupont wires, female-female | 9 per slot (7 Pi, 2 LinkE). Anywhere |
| Solder paste (type 4, Sn63/Pb37 no-clean), isopropyl alcohol | `assembly.md` |

## 5. One shipment for JLCPCB + LCSC

From LCSC's help page "Combine Your LCSC and JLCPCB Orders" (read
2026-11-29). JLCPCB and LCSC are sister companies: LCSC can hold your parts
until the boards reach its Hong Kong warehouse, then send everything in one
box.

Rules: both orders on the **same account** (one login works on both sites),
in the **same currency** (USD). Once combined, the shipment can't be split.
The stencil counts as a JLCPCB order and combines too.

1. **JLCPCB first.** Put both boards and the stencil in one cart and check
   out once. That makes one JLCPCB shipment; combining separate JLCPCB
   orders is a request to JLCPCB support, not LCSC.
2. **Ship the JLCPCB order to LCSC's warehouse, not to your home.** At
   JLCPCB checkout, enter this address. It can't be changed after you pay.

   | Field | Value |
   |---|---|
   | Country/Region | Hong Kong, China |
   | State | NT |
   | City | KWAI CHUNG |
   | Street address | NOS.35/41 TAI LIN PAI ROAD |
   | Building / house no. | FTB1 2/F Gold Base IND. BLDG. |
   | Postal code | 999077 |
   | Name | Your own first and last name |
   | Phone | (+852) 36112905 (the warehouse's) |

   Pick JLCPCB's cheapest shipping to Hong Kong: it's only the hop to the
   warehouse.
3. **Then the LCSC order.** At LCSC checkout, choose to combine it with the
   JLCPCB order, which should show up there. Enter your home address for
   this order. LCSC recalculates shipping for the whole box and emails if
   there's anything more to pay.
4. **If the JLCPCB order doesn't show at LCSC checkout,** or you placed the
   LCSC order first: email support@lcsc.com with both order numbers and ask
   them to combine them, **before the LCSC order ships**.
5. The box leaves once the boards reach the warehouse (JLCPCB's build time
   plus a day or two). For the US, pick a shipping option at LCSC that
   includes duties and tariffs, so the courier doesn't bill you on delivery.

The DigiKey order (pogo pins) ships on its own from the US.
