# Linux on the Waveshare ESP32-S31-Zero

This repo builds Linux for one board: the **Waveshare ESP32-S31-Zero**
(ESP32-S31, 32 MB flash, 32 MB octal PSRAM). The console runs on the USB
Serial/JTAG port, the board's only USB port.

It is based on [annoyedmilk/esp32-s31-linux](https://github.com/annoyedmilk/esp32-s31-linux)
(Linux, OpenSBI, Buildroot, and Wi-Fi through ESP-Hosted). All board-specific
changes are on the `s31usb` branch. `main` is annoyedmilk's code, unchanged.
Details: [docs/s31usb.md](docs/s31usb.md).

## Build and flash

```sh
make bootloader opensbi rootfs BOARD=s31usb
esptool --chip esp32s31 -p /dev/ttyACM0 -b 921600 write-flash $(scripts/flash-args.sh s31usb)
```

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
connection with `wpa_cli status` and `ip addr show wlan0`. To remove a
network, edit `/etc/wpa_supplicant.conf` with `sudo vim`.

## TinyCC

The image includes TinyCC (`tcc`) for compiling C on the board:

```sh
tcc -o rgb-cycle rgb-cycle.c && sudo ./rgb-cycle
```

Limitations of this riscv32 port: `float`, `double` and `long long` are not
implemented, so use only integer, pointer and struct code. Programs compiled
with tcc are also not optimized. An example program is in `tools/s31usb/rgb-cycle.c`.

## Also included

bash, curl, Lua, MicroPython, vim, nano, tmux, htop, jq, sqlite3, strace,
sudo, and SSH (dropbear).
