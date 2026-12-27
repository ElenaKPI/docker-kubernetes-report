#!/bin/bash
# Виконує команди й записує їх разом із виводом у logs/<id>.txt —
# ці файли потім вставляються у звіт як блоки «Термінал».
#
#   build/rec.sh [-a] [-C тека] [-m макс_рядків] <id> 'команда 1' 'команда 2' ...
#     -a  дописати до наявного файлу      -C  робоча тека для команд
#     -b  стислий вивід docker build (без рядків перебігу завантаження шарів)
#     -p  стислий вивід docker push / pull (без проміжних рядків Waiting, Downloading тощо)
#     -m  скільки рядків виводу однієї команди залишати (за замовчуванням 30)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APPEND=0; DIR="$PWD"; MAX=30; BUILD=0; PUSH=0
while getopts "abpC:m:" opt; do
  case $opt in a) APPEND=1 ;; b) BUILD=1 ;; p) PUSH=1 ;; C) DIR="$OPTARG" ;; m) MAX="$OPTARG" ;; esac
done
shift $((OPTIND - 1))
ID="$1"; shift
OUT="$ROOT/logs/$ID.txt"
[ "$APPEND" = 0 ] && : > "$OUT"
cd "$DIR" || exit 1
for CMD in "$@"; do
  if [[ "$CMD" == \#* ]]; then echo "$CMD" >> "$OUT"; continue; fi
  echo "\$ $CMD" >> "$OUT"
  bash -c "$CMD" 2>&1 \
    | perl -pe 's/\e\[[0-9;?]*[A-Za-z]//g; s/\e\][^\a]*\a//g; s/^.*\r(?!$)//; s/\r$//' \
    | sed -e "s|$HOME|~|g" \
    | if [ "$BUILD" = 1 ]; then grep -v -E '^$|^#[0-9]+ (sha256:|extracting|resolve |transferring|exporting (manifest|config|attestation|layers)|unpacking|naming to .* [0-9.]+s$)|^#[0-9]+ \\.\\.\\.$'; else cat; fi \
    | if [ "$PUSH" = 1 ]; then grep -v -E '^[0-9a-f]{12}: (Waiting|Preparing|Pushing|Pulling fs layer|Downloading|Verifying Checksum|Download complete|Extracting|Retrying)'; else cat; fi \
    | awk -v max="$MAX" '
        { line[NR] = $0 }
        END {
          if (NR <= max) { for (i = 1; i <= NR; i++) print line[i]; exit }
          head = int(max * 0.6); tail = max - head
          for (i = 1; i <= head; i++) print line[i]
          printf "# … пропущено рядків: %d …\n", NR - max
          for (i = NR - tail + 1; i <= NR; i++) print line[i]
        }' | tee -a "$OUT"
  echo >> "$OUT"
done
