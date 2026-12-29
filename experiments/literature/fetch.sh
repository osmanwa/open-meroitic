#!/bin/sh
# usage: fetch.sh OUTNAME URL   (saves into experiments/literature/raw/, prints type and size)
cd "$(dirname "$0")/raw" || exit 1
curl -sSL -m 240 -A "Mozilla/5.0 (research client)" -o "$1" "$2"
echo "$1: $(file -b "$1" | cut -c1-50) $(wc -c <"$1")"
