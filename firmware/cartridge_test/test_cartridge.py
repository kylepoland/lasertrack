#!/usr/bin/env python3
"""Cartridge and slot bring-up test. Runs on the Pi, with cartridge_test.bin flashed.

    python3 test_cartridge.py                       ID, 1000 pings, 20 power cycles (about 1 min)
    python3 test_cartridge.py --expect 45d3abcd...  also check the chip ID
    python3 test_cartridge.py --hotplug 5           you pull and reinsert it 5 times

Needs the serial port: software/install/setup_pi.sh uart, then a reboot.
Power order follows electronics/slot_pcb.md: GPIO 14 becomes UART TX only after
the cartridge has power, and goes back to an input before power goes off.
"""
import argparse
import re
import subprocess
import sys
import time

import serial

TX, RX, PWR_EN, SENSE = 14, 15, 23, 24
OFF_TIME = 0.8         # seconds; the slot needs at least 0.5 to drain both rails
HEARTBEAT_TIMEOUT = 2.5  # the cartridge says HELLO every second
HELLO = re.compile(r"^HELLO id=([0-9a-f]{16}) up=(\d+) reset=(\S+) rxerr=(\d+)$")


def pin(number, *state):
    subprocess.run(["pinctrl", "set", str(number), *state], check=True)


def present():
    """Only meaningful with power off: the cartridge's 4.7k pulls SENSE low."""
    out = subprocess.run(["pinctrl", "get", str(SENSE)], check=True, capture_output=True, text=True).stdout
    return "| lo" in out


class Slot:
    def __init__(self, port):
        self.power(False)
        self.uart = serial.Serial(port, 115200, timeout=0.05)
        pin(TX, "ip", "pn")     # opening the port may claim the pin for the UART
        pin(RX, "a0", "pu")
        pin(SENSE, "ip", "pn")
        self.buffer = b""
        self.garbled = []

    def power(self, on):
        if on:
            pin(PWR_EN, "op", "dh")
            time.sleep(0.02)    # the rails ramp in about 1 ms
            pin(TX, "a0", "pn")
        else:
            pin(TX, "ip", "pn")
            pin(PWR_EN, "op", "dl")

    def start(self):
        """Power on from off, forgetting anything heard before."""
        self.uart.reset_input_buffer()
        self.buffer = b""
        self.power(True)

    def line(self, timeout):
        """Next whole line, or None."""
        end = time.monotonic() + timeout
        while b"\n" not in self.buffer:
            if time.monotonic() > end:
                return None
            self.buffer += self.uart.read(self.uart.in_waiting or 1)
        raw, self.buffer = self.buffer.split(b"\n", 1)
        return raw.decode("ascii", "replace").strip("\x00\r")

    def hello(self, timeout=HEARTBEAT_TIMEOUT):
        """Next HELLO as (id, uptime, reset cause, receive errors), or None."""
        end = time.monotonic() + timeout
        while (left := end - time.monotonic()) > 0:
            text = self.line(left)
            if text is None:
                return None
            if match := HELLO.match(text):
                return match[1], int(match[2]), match[3], int(match[4])
            self.garbled.append(text)
        return None

    def ping(self, text):
        self.uart.write(f"PING {text}\n".encode())
        end = time.monotonic() + 0.25
        while (left := end - time.monotonic()) > 0:
            reply = self.line(left)
            if reply == f"PONG {text}":
                return True
            if reply is not None and not HELLO.match(reply):
                self.garbled.append(reply)
        return False


def report(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)
    return ok


def main_tests(slot, expect):
    slot.start()
    first = slot.hello()
    if not report("RX, chip ID", first is not None and (not expect or first[0] == expect),
                  f"{first[0]}, started by {first[2]}" if first else "no HELLO heard"):
        return False
    chip = first[0]
    ok = True

    count, lost, slowest = 1000, 0, 0.0
    for n in range(count):
        began = time.monotonic()
        if slot.ping(f"{n} the quick brown fox"):
            slowest = max(slowest, time.monotonic() - began)
        else:
            lost += 1
            if n == 9 and lost == 10:
                count = 10
                break       # TX is dead; no point timing out 1000 times
    ok &= report("TX, pings", lost == 0, f"{count - lost} of {count} answered, slowest {slowest * 1000:.0f} ms")
    after = slot.hello()
    ok &= report("receive errors", bool(after) and after[3] == 0, f"{after[3]} on the cartridge" if after else "no HELLO")
    ok &= report("garbled lines", not slot.garbled, f"{len(slot.garbled)} on the Pi {slot.garbled[:3] or ''}")
    slot.garbled.clear()

    good, problems = 0, []
    for n in range(20):
        slot.power(False)
        time.sleep(OFF_TIME)
        seen = present()
        slot.start()
        hello = slot.hello()
        if seen and hello and hello[:3] == (chip, 0, "power-on"):
            good += 1
        else:
            problems.append((n, "present" if seen else "not detected", hello))
    ok &= report("power cycles", good == 20, f"{good} of 20 clean restarts {problems[:3] or ''}")
    return ok


def hotplug(slot, rounds):
    slot.start()
    first = slot.hello()
    if not first:
        return report("hot-plug", False, "cartridge not answering at the start")
    good = 0
    for n in range(1, rounds + 1):
        print(f"[{n}/{rounds}] Pull the cartridge out and keep it out...", flush=True)
        end = time.monotonic() + 60
        while slot.hello():
            if time.monotonic() > end:
                return report("hot-plug", False, "timed out waiting for you to pull it")
        slot.power(False)
        time.sleep(OFF_TIME)
        while present():     # still in, or being wiggled
            if time.monotonic() > end:
                return report("hot-plug", False, "went quiet but still looks inserted")
            time.sleep(0.05)
        print(f"[{n}/{rounds}] Removal seen. Put it back in...", flush=True)
        end, steady = time.monotonic() + 60, 0
        while steady < 6:    # 0.3 s without a break: it has stopped bouncing
            if time.monotonic() > end:
                return report("hot-plug", False, "timed out waiting for it to go back in")
            steady = steady + 1 if present() else 0
            time.sleep(0.05)
        slot.start()
        hello = slot.hello()
        fine = bool(hello) and hello[0] == first[0] and hello[2] == "power-on"
        print(f"[{n}/{rounds}] {'Back and answering' if fine else f'PROBLEM: {hello}'}", flush=True)
        good += fine
    return report("hot-plug", good == rounds, f"{good} of {rounds}")


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--port", default="/dev/ttyAMA0")
    args.add_argument("--expect", default="", help="chip ID to check for")
    args.add_argument("--hotplug", type=int, default=0, metavar="N")
    args = args.parse_args()

    slot = Slot(args.port)
    try:
        time.sleep(OFF_TIME)
        if not present():
            sys.exit("No cartridge in the slot; power left off.")
        ok = hotplug(slot, args.hotplug) if args.hotplug else main_tests(slot, args.expect.lower().replace("-", ""))
    finally:
        slot.power(False)
        print("Cartridge power is off.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
