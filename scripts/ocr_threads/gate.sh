#!/bin/bash
# waits until the 5-hour allowance is under MAX5H and the weekly one under MAXWK (official figures, one tiny call); OCR only uses what the more important sessions leave
M=${MAX5H:-0.45}; W=${MAXWK:-0.85}
while :; do r=$(python3 ${USAGE:-/home/user/tools_usage/usage.py} probe 2>/dev/null) || r='{"h5":1,"wk":1}'
 python3 -c "import json,sys;d=json.loads(sys.argv[1]);sys.exit(0 if d['h5']<$M and d['wk']<$W else 1)" "$r" && { echo "allowance: $(echo $r | cut -c1-70)"; exit 0; }
 echo "$(date -u +%H:%M) OCR waits, allowance: $(echo $r | cut -c1-70)"; [ -f "$(dirname $0)/ocr.stop" ] && exit 0; [ "$(date -u +%s)" -ge "$(date -u -d "${OCR_DEADLINE:-2026-12-25 13:00:00}" +%s)" ] && exit 0; sleep 600; done
