# Linux on the Waveshare ESP32-S31-Zero

This repo builds Linux for one board: the **Waveshare ESP32-S31-Zero**
(ESP32-S31, 32 MB flash, 32 MB octal PSRAM). The console runs on the USB
Serial/JTAG port, the board's only USB port.

It is based on [annoyedmilk/esp32-s31-linux](https://github.com/annoyedmilk/esp32-s31-linux)
(Linux, OpenSBI, Buildroot, and Wi-Fi through ESP-Hosted). All board-specific
changes are on the `s31usb` branch. `main` is annoyedmilk's code, unchanged.
Details: [docs/s31usb.md](docs/s31usb.md).

## Flash the ready-made image

`images/esp32-s31-zero-flash-32MB.bin` is the whole 32 MB flash: boot loader,
radio firmware, OpenSBI, Linux and the root filesystem. Install
[esptool](https://github.com/espressif/esptool) (`pip install esptool`, v5 or
later), connect the board by USB and run:

```sh
esptool --chip esp32s31 -p /dev/ttyACM0 -b 921600 write-flash 0x0 images/esp32-s31-zero-flash-32MB.bin
```

This takes about 5 minutes. It erases everything on the board, including
saved files and Wi-Fi settings. If esptool cannot connect, hold BOOT, press
and release RESET, release BOOT, and try again. On Windows, use the COM port
of the board instead of `/dev/ttyACM0`.

## Build it yourself

```sh
make bootloader opensbi rootfs BOARD=s31usb
scripts/mkflashimage.sh s31usb images/esp32-s31-zero-flash-32MB.bin
```

To write only the parts, keeping the files on the board:
`esptool --chip esp32s31 -p /dev/ttyACM0 -b 921600 write-flash $(scripts/flash-args.sh s31usb)`.

## Log in

Use the serial console (`minicom -D /dev/ttyACM0 -b 115200`) or SSH.

- User: `greg`
- Password: `esp32s31`

`greg` can use `sudo` and `su` (root's password is also `esp32s31`).
Direct root login is disabled. Change both passwords with `passwd`.

## Wi-Fi

The radio supports 2.4 GHz only. To add a network:

```sh
sudo sh -c 'wpa_passphrase "MySSID" "MyPassword" >> /etc/wpa_supplicant.conf'
sudo /etc/init.d/S40wifi restart
```

The setting persists across reboots. DHCP runs automatically; check the
connection with `sudo wpa_cli status` and `ip addr show wlan0`. To remove a
network, edit `/etc/wpa_supplicant.conf` with `sudo vim`.

## TinyCC

The image includes TinyCC (`tcc`) 0.9.28rc for compiling C on the board,
with `float`, `double`, `long long` and `long double`:

```sh
tcc -o rgb-cycle rgb-cycle.c && sudo ./rgb-cycle
tcc -o prog prog.c -lm
tcc -run prog.c
```

An example program is in `tools/s31usb/rgb-cycle.c`.

Limitations:

- The generated code is not optimized: it runs much slower than gcc -O2 code.
- Inline assembly is unreliable.
- It is a prebuilt binary from a third party, with no source in this repo.
  Its soft-float routines used FPU instructions that the ESP32-S31 lacks,
  so the build patches them out (`br2-external/package/tcc-s31/patch-fpu.py`).
- Only C: no C++.

## Also included

bash, curl, Lua, MicroPython, vim, nano, tmux, htop, jq, sqlite3, strace,
sudo, and SSH (dropbear). `file` is left out to make room for TinyCC.
