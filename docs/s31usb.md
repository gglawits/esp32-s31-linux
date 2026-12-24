# The s31usb board: Waveshare ESP32-S31-Zero

`BOARD=s31usb` builds the system for the Waveshare ESP32-S31-Zero with
32 MB of flash and 32 MB of octal PSRAM, whose only port is the USB
Serial/JTAG of the chip.

## What differs from the stock boards

- **Console on the USB Serial/JTAG.** Linux has a console on the CDC-ACM
  port (`ttyGS0`, driver `linux/drivers/tty/serial/esp32_acm.c`, hooked in
  by `linux/patches/0025-*`). The interrupt is CLIC input 41: input 40 is
  the chained second GPIO interrupt of `&pinctrl`. The radio firmware on
  hart 0 logs to UART0 only (`CONFIG_ESP_CONSOLE_SECONDARY_NONE`), so the
  two do not share the port.
- **32 MB PSRAM.** `PSRAM_SIZE=0x02000000` in `boards/s31usb.conf` reaches
  the loader (`CONFIG_S31_LINUX_PSRAM_SIZE`), OpenSBI
  (`ESP32S31_PSRAM_SIZE`) and the device tree. Linux has about 27 MB.
- **32 MB flash.** `bootloader/partitions-s31usb.csv`: a 22 MB squashfs
  root and a 4 MB UBIFS data partition as the writable overlay.
- **RGB LED.** The WS2812B on GPIO60, as `/sys/class/leds/rgb:status`.
- **Userland.** bash, GNU coreutils, curl, Lua with modules, MicroPython,
  vim (normal features, no runtime files), nano, tmux, htop, jq, sqlite3,
  strace, sudo and TinyCC 0.9.28rc (`br2-external/package/tcc-s31`), with
  `float`, `double`, `long long` and `long double`. `file` is left out to
  make room. The tcc-s31 package is a prebuilt binary with no source:
  `patch-fpu.py` replaces the 28 FPU CSR accesses (`frrm`, `csrs fflags`)
  of its soft-float routines, which killed it with SIGILL on this
  FPU-less rv32imac core. Its headers in `files/sysinclude` are musl's,
  fixed up for riscv32, plus Linux UAPI headers.
- **Users.** `greg` (password `esp32s31`) is in the `sudo` group; root has
  the password `esp32s31` for `su`. Root cannot log in directly: the
  consoles ask for a login and `/etc/securetty` is empty, and dropbear runs
  with `-w`. Change the passwords on the board with `passwd`.

## Build and flash

```sh
make bootloader opensbi rootfs BOARD=s31usb BR_JOBS=16
esptool --chip esp32s31 -p /dev/ttyACM0 -b 921600 erase-region 0x1C00000 0x400000
esptool --chip esp32s31 -p /dev/ttyACM0 -b 921600 write-flash $(scripts/flash-args.sh s31usb)
```

Erasing the data partition starts from a clean overlay; leave it out to
keep the files and settings on the board.

## Tools

`tools/s31usb/s31term.py` talks to the console: `boot N` resets the board
and captures N seconds, `run CMD...` runs commands, `script FILE` runs the
lines of a file (`board-tests.txt`). It expects a shell prompt: log in
first. `tools/s31usb/rgb-cycle.c` cycles the LED through red, green and
blue (`tcc -o rgb-cycle rgb-cycle.c && sudo ./rgb-cycle`).
