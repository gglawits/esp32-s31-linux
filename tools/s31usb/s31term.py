#!/usr/bin/env python3
"""Talk to the ESP32-S31 Linux shell on its USB-Serial/JTAG port.

  s31term.py boot [SECONDS]        reset the board, print everything it sends
  s31term.py run 'CMD' ['CMD'...]  run shell commands, print their output
  s31term.py script FILE           run each non-empty line of FILE as a command

Opening the port leaves DTR on and RTS off (the chip's run state), so it
does not reset the board; 'boot' pulses RTS with DTR off to reset it.
"""
import fcntl, os, re, select, struct, sys, termios, time, uuid

DEV = os.environ.get("S31_DEV", "/dev/ttyACM0")
TIOCMBIS, TIOCMBIC, DTR, RTS = 0x5416, 0x5417, 0x002, 0x004


class Port:
    def __init__(self, dev=DEV):
        self.fd = os.open(dev, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        a = termios.tcgetattr(self.fd)
        a[0] = a[1] = a[3] = 0
        a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
        a[4] = a[5] = termios.B115200
        termios.tcsetattr(self.fd, termios.TCSANOW, a)
        self.lines(TIOCMBIS, DTR)
        self.lines(TIOCMBIC, RTS)

    def lines(self, op, bits):
        fcntl.ioctl(self.fd, op, struct.pack("I", bits))

    def reset(self):
        self.lines(TIOCMBIC, DTR); self.lines(TIOCMBIS, RTS); time.sleep(0.2)
        self.lines(TIOCMBIC, RTS); time.sleep(0.05); self.lines(TIOCMBIS, DTR)

    def read(self, t):
        if not select.select([self.fd], [], [], t)[0]:
            return b""
        try:
            return os.read(self.fd, 65536)
        except BlockingIOError:
            return b""

    def write(self, data, timeout=5):
        end = time.time() + timeout
        while data:
            if not select.select([], [self.fd], [], max(0, end - time.time()))[1]:
                raise TimeoutError("board is not reading the USB port")
            n = os.write(self.fd, data)
            data = data[n:]
            time.sleep(0.002)

    def until(self, pattern, timeout):
        buf, end = b"", time.time() + timeout
        while time.time() < end:
            buf += self.read(min(0.5, max(0.01, end - time.time())))
            m = re.search(pattern, buf, re.S)
            if m:
                return buf, m
        return buf, None

    def run(self, cmd, timeout=180):
        tag = uuid.uuid4().hex[:8]
        # The markers are built by the shell, so the echoed command line
        # never matches them.
        line = f"echo B{tag}''X; {cmd}; echo E{tag}''X $?\n"
        self.write(line.encode())
        buf, m = self.until(rb"B" + tag.encode() + rb"X\r?\n(.*?)E" + tag.encode()
                            + rb"X (\d+)", timeout)
        if not m:
            return None, buf.decode(errors="replace")
        return int(m.group(2)), m.group(1).decode(errors="replace").replace("\r\n", "\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    p = Port()
    if sys.argv[1] == "boot":
        secs = float(sys.argv[2]) if len(sys.argv) > 2 else 40
        p.reset()
        t0 = time.time()
        while time.time() - t0 < secs:
            d = p.read(0.5)
            if d:
                sys.stdout.write(d.decode(errors="replace")); sys.stdout.flush()
        print(f"\n[boot capture ended after {time.time() - t0:.0f} s]")
        return 0
    cmds = sys.argv[2:]
    if sys.argv[1] == "script":
        cmds = [l.strip() for l in open(sys.argv[2]) if l.strip() and not l.startswith("#")]
    p.write(b"\n")
    p.until(rb"[#$] $", 5)
    rc_all = 0
    for c in cmds:
        rc, out = p.run(c)
        print(f"$ {c}")
        if rc is None:
            print(f"[no answer within the timeout; got: {out[-300:]!r}]"); rc_all = 1; continue
        sys.stdout.write(out)
        print(f"[exit {rc}]")
    return rc_all


if __name__ == "__main__":
    sys.exit(main())
