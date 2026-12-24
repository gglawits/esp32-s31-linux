#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Remove the FPU CSR accesses from the prebuilt tcc: patch-fpu.py IN OUT

The soft-float routines linked into files/tcc were built for a CPU with
an FPU: they read the rounding mode (frrm) and set the exception flags
(csrs/csrsi fflags).  The ESP32-S31 (rv32imac) has no FPU, so tcc died
with SIGILL on the first floating-point constant.  Each frrm rd becomes
li rd,0 (round to nearest, the soft-float default) and each fflags write
a nop.  The input and output are checked against known SHA-256 sums.
"""
import hashlib, struct, sys

IN_SHA = "a09bee0cb86f19e3aba0d6a54fe85d1934079c30f20d78258a5d0231cffaf1d2"
OUT_SHA = "c239802f35de42359d6a849d2a23c939dff68104f0f94d53ca2c78622dd92530"
# File offsets (equal to the addresses: the text segment starts at 0).
SITES = """
24e66 25018 254dc 2643e 26522 26cee 26fa2 27038 270aa 27134 2719e 27228
272aa 27bb2 27e64 28dde 28f3e 29070 290ac 291ae 292c2 29314 293c2 29422
29528 29676 297ae 29a3a
"""

def main(src, dst):
    data = bytearray(open(src, "rb").read())
    if hashlib.sha256(data).hexdigest() != IN_SHA:
        sys.exit("patch-fpu: %s is not the expected tcc binary" % src)
    for site in SITES.split():
        off = int(site, 16)
        w, = struct.unpack_from("<I", data, off)
        opc, f3, rd, rs1, csr = w & 0x7F, (w >> 12) & 7, (w >> 7) & 31, (w >> 15) & 31, w >> 20
        if opc == 0x73 and csr == 0x002 and f3 == 2 and rs1 == 0:
            new = 0x13 | rd << 7          # frrm rd -> addi rd,zero,0
        elif opc == 0x73 and csr == 0x001 and f3 in (2, 6) and rd == 0:
            new = 0x13                    # csrs[i] fflags -> nop
        else:
            sys.exit("patch-fpu: unexpected instruction %08x at %x" % (w, off))
        struct.pack_into("<I", data, off, new)
    if hashlib.sha256(data).hexdigest() != OUT_SHA:
        sys.exit("patch-fpu: the patched binary has the wrong checksum")
    with open(dst, "wb") as f:
        f.write(data)

if __name__ == "__main__":
    main(*sys.argv[1:3])
