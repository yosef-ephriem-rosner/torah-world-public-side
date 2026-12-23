#!/bin/bash
# Build the offline edition from the live site's data: offline/make_all.sh WORKDIR   (needs python3, node, CLOUDFLARE_API_TOKEN with R2 read)
set -e
cd "$(dirname "$0")/.."; W=${1:-out/offline}; mkdir -p "$W"
[ -d offline/node_modules ] || (cd offline && npm ci --no-audit --no-fund)
python3 offline/fetch_r2.py "$W/r2"
python3 offline/legacy.py "$W/r2"
python3 offline/pack.py "$W/r2" "$W/TorahWorld-Offline"
python3 offline/build_app.py "$W/TorahWorld-Offline"
