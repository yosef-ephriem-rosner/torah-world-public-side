#!/bin/bash
# thread.sh <job file> : one OCR thread, book after book. Each line of the job file: <checkout> <slug> <pages, e.g. 39-47,60 or 90-23 (backwards)>
# Saved and pushed after each page. Waits 20 minutes on a usage limit. No new page after the deadline, or when the file ocr.stop exists.
S=$(cd "$(dirname "$0")" && pwd); DEADLINE=${OCR_DEADLINE:-2026-12-25 13:00:00}
export OCR_COMMIT_TRAILER=$'\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01HZLTof1j3RB4GJBs1Q6pM1'
late(){ [ "$(date -u +%s)" -ge "$(date -u -d "$DEADLINE" +%s)" ] || [ -f "$S/ocr.stop" ]; }
pages(){ for r in ${1//,/ }; do a=${r%-*}; b=${r#*-}; if [ "$a" -le "$b" ]; then seq "$a" "$b"; else seq "$a" -1 "$b"; fi; done; }
while read -r d slug spec <&9; do
  [ -z "$slug" ] && continue; cd "/home/user/wt/$d" || exit 1; echo "== book $slug"
  for k in $(pages "$spec"); do
    while :; do late && { echo "stopped before $slug n$k"; exit 0; }
      "$S/gate.sh"; late && { echo "stopped before $slug n$k"; exit 0; }
      echo "$(date -u +%H:%M:%S) start $slug n$k"; python3 ocr/run.py "$slug" auto "$k" --push < /dev/null; rc=$?; [ $rc -ne 3 ] && break
      echo "usage limit at $slug n$k, waiting"; sleep 1200; done
  done; echo "== finished $slug"
done 9< "$1"; echo "== all books of this thread done"
