#!/bin/bash
# publish.sh <slug> <ocr dir> <work dir> : a finished OCR sefer goes live in place of its photo-only book: text, notes, photos beside it, links both ways.
# Afterwards: Actions "Build search index" with only=<book id>. A run can be repeated.
set -e; cd "$(dirname "$0")/../.."; export CLOUDFLARE_API_TOKEN=${CLOUDFLARE_API_TOKEN:-dummy}; W=$3; O=$W/out-$1; mkdir -p "$W"; [ -d "$O" ] && mv "$O" "$O.$(date +%s)"
python3 scripts/ocr_book/import_book.py "$1" --ocr "$2" --out "$O"
python3 scripts/ocr_book/links.py "$O" --cache "$W/live" --work "$W/links-$1"-$(date +%s)
[ "$4" = --go ] || { echo "trial only; add --go to publish"; exit 0; }
python3 scripts/upload_pack.py "$O"
python3 - "$O" <<'P'
import json, os, sys
bid = os.listdir(sys.argv[1] + '/manifest')[0][:-5]; p = 'data/scans/photo_books.json'; d = json.load(open(p, encoding='utf-8'))
for b in d['books']:
    if b['id'] == bid: b['done'] = True
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
P
python3 scripts/scans/photo_book.py --work "$W/photo" --list-only
python3 scripts/ocr_book/links.py "$O" --cache "$W/live" --work "$W/pub-$1-$(date +%s)" --publish
