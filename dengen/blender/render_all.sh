#!/bin/bash
# Tüm çekimleri sırayla render eder (540x960, 16 örnek + OIDN gürültü giderme)
OUT=${1:-kare}; W=${2:-540}; H=${3:-960}; SPP=${4:-16}
cd "$(dirname "$0")"
for S in "S1 108" "S2 108" "S3 108" "S4 84" "S5 96"; do set -- $S
  blender -b --factory-startup -P dengen_blender.py -- $1 "$OUT" 0 $2 $W $H $SPP > "log_$1.txt" 2>&1
  echo "$1 bitti $(date +%T) $(ls "$OUT"/$1_*.png | wc -l) kare"
done
