# Firmware

Programs for the cartridge's chip (WCH CH32V006F8U7), built on the Mac with
[ch32fun](https://github.com/cnlohr/ch32fun) and a Makefile. The Pi flashes
them through the slot with the WCH-LinkE.

| Folder | What |
|---|---|
| `cartridge_test/` | Bring-up test: blinks D1, sends the chip ID, answers pings. Includes the Pi-side test script |
| `include/` | A few C declarations; Homebrew's compiler comes without a C library |
| `ch32fun/` | Fetched by the Makefile at a pinned commit, not in git |

Set up once: `brew install riscv64-elf-gcc`.

```bash
cd firmware/cartridge_test
make            # build
make flash      # back up, write, verify and restart the cartridge in the slot
```

If `lasertrack.local` doesn't resolve, add `PI_IP=` and the Pi's address.
Backups of each chip go to `~/cartridge_backups` on the Pi.

Testing a cartridge, on the Pi (serial port set up with
`software/install/setup_pi.sh uart`):

```bash
python3 ~/cartridge_test/test_cartridge.py              # ID, pings, power cycles
python3 ~/cartridge_test/test_cartridge.py --hotplug 5  # pull and reinsert
```
