#!/bin/bash
# chain.sh <wait-for script name> <checkout> <slug> <pages...>: starts when the earlier book of this thread is finished. Same rules as ocr2.sh.
S=/tmp/claude-0/s/578445011238/scratchpad; w=$1; d=$2; slug=$3; shift 3
while pgrep -f "$w" > /dev/null; do sleep 15; done
cd /home/user/wt/$d; export OCR_COMMIT_TRAILER=$'\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01HZLTof1j3RB4GJBs1Q6pM1'
late(){ [ "$(date -u +%s)" -ge "$(date -u -d '2026-12-25 13:00:00' +%s)" ] || [ -f $S/ocr.stop ]; }
for k in "$@"; do
  while :; do late && { echo "stopped before n$k"; exit 0; }
    echo "$(date -u +%H:%M:%S) start n$k"; python3 ocr/run.py $slug auto $k --push; rc=$?; [ $rc -ne 3 ] && break; echo "usage limit at n$k, waiting"; sleep 1200; done
done; echo "all requested pages done"
