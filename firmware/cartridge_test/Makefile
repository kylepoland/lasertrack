# Cartridge bring-up test. Needs: brew install riscv64-elf-gcc
#   make          fetch ch32fun (pinned) and build cartridge_test.bin
#   make flash    back up, write and verify the chip in the slot, through the Pi
#                 (if the name lasertrack.local doesn't resolve: make flash PI_IP=192.168.1.x)

CH32FUN_COMMIT := d9e1565fb1ce206a90001c968d45a0c6927398bb
DEPS    := ../ch32fun
CH32FUN := $(DEPS)/ch32fun

all : build

TARGET     := cartridge_test
TARGET_MCU := CH32V006
# No C library: gcc's own stdint.h (-ffreestanding) plus the few declarations in
# ../include, which NEWLIB points ch32fun at.
NEWLIB     := ../include
EXTRA_CFLAGS += -Werror -ffreestanding
-include $(CH32FUN)/ch32fun.mk

$(CH32FUN)/ch32fun.mk :
	git init -q $(DEPS)
	git -C $(DEPS) fetch -q --depth 1 https://github.com/cnlohr/ch32fun.git $(CH32FUN_COMMIT)
	git -C $(DEPS) checkout -q $(CH32FUN_COMMIT)

flash : $(TARGET).bin
	PI_IP=$(PI_IP) ./flash.sh $(TARGET).bin

clean : cv_clean

.PHONY : all flash clean
