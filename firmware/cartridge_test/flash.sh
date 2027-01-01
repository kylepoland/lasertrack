#!/bin/bash
# Write a program to the cartridge in the slot, through the WCH-LinkE on the Pi.
# Usage: ./flash.sh program.bin     (PI_IP=192.168.1.x if lasertrack.local doesn't resolve)
# Backs up the chip first (~/cartridge_backups on the Pi), reads back and
# compares what was written, then power-cycles the cartridge and leaves it on.
set -euo pipefail
BIN=${1:?usage: flash.sh program.bin}
OPTS=(-o ConnectTimeout=8 -o BatchMode=yes -o StrictHostKeyChecking=yes)
[ -n "${PI_IP:-}" ] && OPTS+=(-o "HostName=$PI_IP" -o HostKeyAlias=lasertrack.local)
scp -q "${OPTS[@]}" "$BIN" lasertrack:/tmp/cartridge_new.bin
ssh "${OPTS[@]}" lasertrack bash -s <<'PI'
set -euo pipefail
LINK="$HOME/ch32fun/minichlink/minichlink"
FLASH_SIZE=63488   # 62 KB
run() { timeout 60 "$LINK" -C linke "$@" > /tmp/minichlink.log 2>&1 || { cat /tmp/minichlink.log; echo "FAILED: minichlink $*"; exit 1; }; }

# Presence reads low only with the cartridge in, and is only valid with its power off.
pinctrl set 14 ip pn; pinctrl set 23 op dl; sleep 1
pinctrl set 15,24 ip pn; sleep 0.1
pinctrl get 24 | grep -q '| lo' || { echo "No cartridge in the slot; power left off."; exit 1; }
pinctrl set 23 op dh; sleep 0.5

mkdir -p ~/cartridge_backups
run -i
id=$(sed -n 's/^Part UUID: *//p' /tmp/minichlink.log | tr -d ' -' | head -1)
backup=~/cartridge_backups/${id:-unknown}-$(date +%Y%m%d-%H%M%S).bin
run -r "$backup" flash $FLASH_SIZE
[ "$(stat -c %s "$backup")" = $FLASH_SIZE ] || { echo "Backup is the wrong size; nothing written."; exit 1; }
echo "chip $id, backup $backup: $(python3 -c "
import sys; d = open(sys.argv[1], 'rb').read()
print('blank' if len(set(d)) == 1 or len({d[i:i+4] for i in range(0, len(d), 4)}) == 1 else 'holds a program', d[:8].hex())" "$backup")"

run -w /tmp/cartridge_new.bin flash
size=$(stat -c %s /tmp/cartridge_new.bin)
run -r /tmp/cartridge_read.bin flash $size
cmp /tmp/cartridge_new.bin /tmp/cartridge_read.bin || { echo "FAILED: the chip doesn't hold what was written"; exit 1; }
echo "written and verified: $size bytes"

pinctrl set 23 op dl; sleep 1; pinctrl set 23 op dh
echo "power-cycled; cartridge power is on"
PI
