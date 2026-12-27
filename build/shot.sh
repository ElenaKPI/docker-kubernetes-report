#!/bin/bash
# Знімок сторінки у (headless) Google Chrome:  build/shot.sh <файл.png> <адреса> [ширина] [висота]
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="${3:-1000}"; H="${4:-620}"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1.5 \
  --window-size="$W,$H" --virtual-time-budget=6000 --no-first-run \
  --user-data-dir="${TMPDIR:-/tmp}/report-chrome-profile" \
  --screenshot="$ROOT/img/$1" "$2" >/dev/null 2>&1
ls -l "$ROOT/img/$1" | awk '{print $5, $9}'
