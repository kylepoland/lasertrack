# Archived boards

Boards kept for reference, not built from. Each folder is a complete KiCad
project; its library tables point at `../../lib`, so it opens in place.
`electronics/tools/` no longer generates these: they're frozen.

| Folder | What | Archived |
|---|---|---|
| `cartridge_pcb_4layer_draft/` | 4-layer cartridge draft, routed by Kyle, with the e-ink display connector, image flash and Qwiic. Never manufactured, so it has no version number: the first board ordered (2 layers, without those parts) is v1. Was `cartridge_pcb_v1_4layer/` until 2026-11-28. | 2026-11-28 |

The library symbol `CH32V006F8U6` was renamed `CH32V006F8U7` afterwards; the
archived schematic keeps its own embedded copy, so it still opens. Running
"Update from library" on it would not find the old name.
