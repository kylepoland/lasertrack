"""Shopping list for the two custom boards, from the netlists in boards.py.

Run from the repo root:  python3 electronics/tools/bom.py
Writes electronics/board-parts.md. Kyle buys the parts himself (no JLCPCB
assembly, 2026-11-27), so this lists what to order and where (LCSC numbers, checked 2026-11-29).

Every fitted part in boards.py must have an entry in ORDER, keyed by
(value, footprint); the script stops if one is missing, so the list can't
silently fall behind the schematic. Parts that are only copper (contact pads,
spare pads, solder jumpers) and power flags are skipped.
"""

import sys
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boards  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "board-parts.md"

R0402 = "1%, 0402, 1/16 W, any brand"
CERAMIC = "ceramic, any brand"

# (value, footprint) -> (what to buy, part number and where, notes)
# LCSC numbers checked on lcsc.com 2026-11-29 (LCSC's own stock, not "Other Suppliers").
ORDER = {
    # --- ICs -----------------------------------------------------------------
    ("CH32V006F8U7", boards.MCU_FP): (
        "WCH CH32V006F8U7 microcontroller, QFN-20 3 x 3 mm (105 C grade)", "CH32V006F8U7, LCSC C55112440",
        "The U7, not the U6: LCSC stocks the U7 (2026-11-28). Same chip and pinout, rated to 105 C. "
        "Not usually stocked by DigiKey or Mouser. Flashed in the slot after assembly"),
    ("SRV05-4", "Package_TO_SOT_SMD:SOT-23-6"): (
        "Semtech SRV05-4 ESD protection array, SOT-23-6", "SRV05-4.TCT, LCSC C13612", "Marking V05"),
    ("74AHCT1G125GW", "Package_TO_SOT_SMD:SOT-353_SC-70-5"): (
        "74AHCT1G125 single buffer, SC-70-5 (SOT-353)", "TI SN74AHCT1G125DCKR, LCSC C350557",
        "Must be AHCT (5 V supply, 3.3 V-compatible input), not AHC. TI's DCK part has the same pinout and "
        "footprint as Nexperia's 74AHCT1G125GW (LCSC C12495, out of stock 2026-11-29); either works"),
    ("TPS2553", "Package_TO_SOT_SMD:SOT-23-6"): (
        "TI TPS2553 current-limited power switch, SOT-23-6", "TPS2553DBVR, LCSC C55266",
        "Not the TPS2552 (enable is active low) and not a -1 (latches off)"),
    ("AP2112K-3.3", "Package_TO_SOT_SMD:SOT-23-5"): (
        "Diodes Inc AP2112K-3.3 600 mA LDO, SOT-23-5", "AP2112K-3.3TRG1, LCSC C51118", ""),
    # --- Connectors and pins -------------------------------------------------
    ("LED A", boards.JST.format(n=3)): (
        "JST SH 3-pin vertical SMD header", "JST BM03B-SRSS-TB(LF)(SN), LCSC C160389",
        "Mates with SHR-03V-S housings or pre-made SH cables"),
    ("LED B", boards.JST.format(n=3)): None,  # same line as LED A
    ("Pogo 5V", boards.POGO_FP): (
        "Mill-Max 0906-2 spring pin, solder mount", "Mill-Max 0906-2-15-20-75-14-11-0, DigiKey",
        "Spring 75: 0.7 mm mid / 1.4 mm max stroke, 60 g at mid, 25 g preload. Hand-soldered from the bottom "
        "in a printed soldering jig, not in the slot itself (PLA softens near the iron). See assembly.md"),
    ("To Pi", "Connector_PinHeader_2.54mm:PinHeader_1x07_P2.54mm_Vertical"): (
        "2.54 mm male pin header, 1 x 7, straight", "Break from a 1 x 40 strip: BOOMELE 2.54-1*40P, LCSC C2337",
        "3 mm short end, 2.5 mm plastic, 6 mm long end: the short end goes up through the board into the "
        "slot's 2.0 mm relief groove"),
    ("WCH-LinkE", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"): (
        "2.54 mm male pin header, 1 x 2, straight", "Same 1 x 40 strip (LCSC C2337)", "As J1"),
    # --- Power ---------------------------------------------------------------
    ("0.75A hold", "Fuse:Fuse_1206_3216Metric"): (
        "Resettable PTC fuse, 1206, I-hold 0.75 A, I-trip 1.5 A, 6 V", "Bourns MF-NSMF075-2, LCSC C89653",
        "Backup only: U1 sets the limit (about 0.6 A). Not 0.5 A: a warm 0.5 A fuse can trip below U1's limit"),
    # --- Passives ------------------------------------------------------------
    ("100n", boards.C0402): ("100 nF capacitor, X7R, 16 V or more, 0402",
                             "Murata GRM155R71C104KA88D, LCSC C71629",
                             "Samsung CL05B104KO5NNNC (C1525) was out of stock 2026-11-29. Backup: YAGEO CC0402KRX7R7BB104, C60474"),
    ("1u", boards.C0402): ("1 µF capacitor, X5R or X7R, 16 V preferred (10 V min), 0402",
                           "Samsung CL05A105KA5NQNC (25 V), LCSC C52923", "Two of the three sit on 5 V"),
    ("4.7u", boards.C0603): ("4.7 µF capacitor, X5R or X7R, 10 V or more, 0603",
                             "Samsung CL10A475KA8NQNC (25 V), LCSC C69335",
                             "CL10A475KO8NNNC (C19666) was out of stock 2026-11-29. Backup: Murata GRM188R61A475KE15D (10 V), C71633"),
    ("10u", boards.C0603): ("10 µF capacitor, X5R or X7R, 16 V preferred (10 V min), 0603",
                            "Samsung CL10A106MO8NQNC (16 V), LCSC C92487",
                            "On 5 V: a 16 V part keeps more of its capacitance there"),
    ("100", boards.R0402): ("100 Ω resistor, 1%, 0402", "UNI-ROYAL 0402WGF1000TCE, LCSC C25076", ""),
    ("330", boards.R0402): ("330 Ω resistor, 1%, 0402", "UNI-ROYAL 0402WGF3300TCE, LCSC C25104", ""),
    ("1k", boards.R0402): ("1 kΩ resistor, 1%, 0402", "UNI-ROYAL 0402WGF1001TCE, LCSC C11702", ""),
    ("4.7k", boards.R0402): ("4.7 kΩ resistor, 1%, 0402", "UNI-ROYAL 0402WGF4701TCE, LCSC C25900", ""),
    ("10k", boards.R0402): ("10 kΩ resistor, 1%, 0402", "UNI-ROYAL 0402WGF1002TCE, LCSC C25744", ""),
    ("43.2k", boards.R0402): ("43.2 kΩ resistor, 1%, 0402 (E96 value)", "YAGEO RC0402FR-0743K2L, LCSC C137980",
                              "Sets U1's current limit, about 0.6 A: must be 1%"),
    ("100k", boards.R0402): ("100 kΩ resistor, 1%, 0402", "UNI-ROYAL 0402WGF1003TCE, LCSC C25741", ""),
    ("Debug", "LED_SMD:LED_0603_1608Metric"): ("LED, 0603, red (brightest at 1 mA)",
                                               "KENTO KT-0603R, LCSC C2286", "Cathode mark toward pad 1"),
}
PREFIX_ORDER = ["U", "P", "J", "F", "D", "C", "R"]   # table order: ICs, pins, connectors, ... resistors


def key_for(part):
    """Parts that are the same thing to buy share one ORDER entry."""
    if part.value.startswith("Pogo "):
        return ("Pogo 5V", part.footprint)
    if part.value == "LED B":
        return ("LED A", part.footprint)
    return (part.value, part.footprint)


def ref_key(ref):
    letters = ref.rstrip("0123456789")
    return (PREFIX_ORDER.index(letters) if letters in PREFIX_ORDER else 99, letters, int(ref[len(letters):]))


def copper_only(part):
    return (not part.footprint or part.ref.startswith(("TP", "JP"))
            or part.footprint.startswith("lasertrack:SparePads"))


def lines(groups):
    rows, missing = OrderedDict(), []
    for _, parts in groups:
        for part in parts:
            if copper_only(part):
                continue
            key = key_for(part)
            if ORDER.get(key) is None:
                missing.append(f"{part.ref} {key}")
                continue
            rows.setdefault((key, part.dnp), []).append(part.ref)
    assert not missing, f"no ORDER entry for: {missing}"
    for refs in rows.values():
        refs.sort(key=ref_key)
    return OrderedDict(sorted(rows.items(), key=lambda kv: ref_key(kv[1][0])))


def table(rows, dnp):
    out = ["| Qty | Refs | Part | Part number, where to buy | Notes |", "|---|---|---|---|---|"]
    for (key, is_dnp), refs in rows.items():
        if is_dnp != dnp:
            continue
        what, pn, note = ORDER[key]
        out.append(f"| {len(refs)} | {', '.join(refs)} | {what} | {pn} | {note} |")
    return out


def main():
    md = ["# Cartridge and slot boards: parts to buy", "",
          "Generated by `electronics/tools/bom.py` from the netlists in `tools/boards.py`;",
          "edit those and rerun, don't edit this file. Quantities are **per board**.",
          "Why each part is there: `cartridge_pcb.md`, `slot_pcb.md`, `docs/cartridge.md`.", "",
          "Everything is from LCSC except the pogo pins (DigiKey). Passives are generic:",
          "any brand with the listed value, size and rating will do if a number goes",
          "out of stock. Quantities and totals for an order: `first-order.md`.", ""]
    for title, groups, extra in (
            ("Cartridge PCB", boards.cartridge_groups(),
             "Contact pads, spare power pads (J5) and solder jumpers (JP2, JP3) are copper on the board: nothing to buy."),
            ("Slot PCB", boards.slot_groups(),
             "Mounting holes take the M3 low pan heads Kyle already has.")):
        rows = lines(groups)
        md += [f"## {title}", "", *table(rows, False), "", extra, ""]
        if any(d for (_, d) in rows):
            md += ["Not fitted on v1 (footprints are on the board; buy only to add them):", "",
                   *table(rows, True), ""]
    md += ["## Also needed", "",
           "| Item | Notes |", "|---|---|",
           "| Bare PCBs | Gerbers in `cartridge_pcb/fab/` and `slot_pcb/fab/`. Cartridge: 2 layers, 1.6 mm, ENIG, "
           "black mask, 0.3 mm via holes (\"0.3mm/(0.4/0.45mm)\"). Slot: 2 layers, 1.6 mm |",
           "| WCH-LinkE programmer | About $8, not stocked by LCSC: WCH's official AliExpress store or Amazon. Programs cartridges through the slot's J2 |",
           "| Dupont jumper wires, female-female | 7 for the Pi header, 2 for the LinkE |",
           "| JST SH cables | Pre-made 3-pin SH cables, 200 mm, connector on one end (XYECONN XY-SH1.0-28B-200-DD3-3A, LCSC C22459246) |",
           "| Spare resistors for programming bring-up | 0402, about 10 each: **100 Ω** (extra, beyond the "
           "cartridge's three) and **0 Ω** (UNI-ROYAL 0402WGF0000TCE, LCSC C17168); spare 330 Ω come with the cartridge's order. Swapped into the "
           "slot's R6, 330 then 100 then 0 Ω, if the WCH-LinkE won't connect through 1 kΩ "
           "(`board-testing.md`, step 7) |",
           "| Stencil (with the PCB order) | Cartridge only: top side, 0.10 mm steel, 150 x 100 mm (`pcb-order-checklist.md`). "
           "The slot gets paste from a syringe |",
           "| Assembly supplies | Solder paste, hot plate, isopropyl alcohol for cleaning flux off the gold pads, "
           "a loupe. The cartridge's QFN can't be done with an iron alone (`assembly.md`) |",
           ""]
    OUT.write_text("\n".join(md))
    print(f"wrote {OUT.relative_to(ROOT.parent)}")


if __name__ == "__main__":
    main()
