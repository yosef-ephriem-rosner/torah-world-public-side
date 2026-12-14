#!/bin/bash
# Build the whole offline edition from Sefaria's official export (needs only python3 + internet, ~15 min, ~3 GB temp space).
# Usage: offline/make_all.sh [WORKDIR]   -> WORKDIR/TorahWorld-Offline (folder) and WORKDIR/TorahWorld-Offline.zip
set -e
cd "$(dirname "$0")/.."
W=${1:-offline_work}; mkdir -p "$W"; W=$(cd "$W" && pwd)
list() { python3 -c "import json,sys; [print(t) for t in json.load(sys.stdin)]"; }
for c in Tanakh Mishnah Talmud; do python3 scripts/import_export.py --list-books $c | list; done |
  xargs -d '\n' -P 4 -I{} sh -c 'python3 scripts/import_export.py --book "$1" --out "$2/raw" || echo "FAILED $1"' _ {} "$W"
# Halakhah / Midrash families + everything the content C/D audits cleared (titles are listed by the importer itself)
for f in all cc-all cc-d-all; do python3 scripts/import_more_b.py --list $f | list; done | sort -u |
  xargs -d '\n' -P 4 -I{} sh -c 'python3 scripts/import_more_b.py --title "$1" --out "$2/raw2" || echo "FAILED $1"' _ {} "$W"
# Yerushalmi + Tosefta
python3 scripts/import_more.py --list-books all | list |
  xargs -d '\n' -P 4 -I{} sh -c 'python3 scripts/import_more.py --book "$1" --out "$2/raw2" || echo "FAILED $1"' _ {} "$W"
# Musar / Chasidut / Kabbalah / Jewish thought / Liturgy
for f in musar chasidut kabbalah jewishthought liturgy; do python3 scripts/import_thought.py --plan $f --chunk 8 | list; done |
  xargs -d '\n' -P 4 -I{} sh -c 'python3 scripts/import_thought.py --books "$1" --out "$2/raw2" || echo "FAILED $1"' _ {} "$W"
python3 offline/build_offline.py --raw "$W/raw" --raw "$W/raw2" --out "$W/TorahWorld-Offline" ${NO_COMM_INDEX:+--no-comm-index}
rm -rf "$W/raw" "$W/raw2"   # free disk before zipping
(cd "$W" && python3 -c "
import shutil; shutil.make_archive('TorahWorld-Offline','zip','.','TorahWorld-Offline')")
ls -la "$W"/TorahWorld-Offline.zip
