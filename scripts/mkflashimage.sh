#!/bin/sh
# SPDX-License-Identifier: MIT
# Merge the flash regions of a built board (scripts/flash-args.sh, which
# checks that each file fits its partition) into one image of the whole
# flash, padded with 0xFF: an erased data partition, so the board starts
# with a clean overlay.  Write it at 0x0 with esptool write-flash.
#
#   scripts/mkflashimage.sh BOARD OUTPUT [SIZE]    (SIZE default 32MB)
set -eu

cd "$(dirname "$0")/.."
board=${1:?usage: $0 BOARD OUTPUT [SIZE]}
out=${2:?usage: $0 BOARD OUTPUT [SIZE]}
args=$(scripts/flash-args.sh "$board")
mkdir -p "$(dirname "$out")"
# shellcheck disable=SC2086
"${ESPTOOL:-esptool}" --chip esp32s31 merge-bin --pad-to-size "${3:-32MB}" \
	-o "$out" $args
