# Archived boards

Boards kept for reference, not built from. Each folder is a complete KiCad
project; its library tables point at `../../lib`, so it opens in place.
`electronics/tools/` no longer generates these: they're frozen.

| Folder | What | Archived |
|---|---|---|
| `cartridge_pcb_v1_4layer/` | Cartridge PCB v1: 4 layers, routed by Kyle, with the e-ink display connector, image flash and Qwiic. Gerbers in `fab/`. Replaced by the 2-layer v2 without those parts. | 2026-11-28 |

The library symbol `CH32V006F8U6` was renamed `CH32V006F8U7` afterwards; the
archived schematic keeps its own embedded copy, so it still opens. Running
"Update from library" on it would not find the old name.
