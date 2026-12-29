#!/usr/bin/env bash
# The strict address after a deploy: what must be there answers, what must not be there does not.
B="${1:-https://olam-hatorah.yosefrosner39.workers.dev}"; f=0
want() { local c; for i in 1 2 3; do c=$(curl -s -m 40 -o /dev/null -w '%{http_code}' ${3:+-X POST -d '{}'} "$B$2"); [ "$c" = "$1" ] && break; sleep 4; done; [ "$c" = "$1" ] && echo "ok   $1 $2" || { echo "FAIL $2: $c, not $1"; f=1; }; }
for p in / /app.js /strict.js /finder.json /api/catalog '/api/section?work=tanakh-genesis&sec=1' '/api/section?work=bavli-berakhot&sec=2a' '/api/section?work=halakhah-shulchan-arukh-orach-chayim&sec=1' '/api/links?work=bavli-berakhot&sec=2a' '/api/search?q=%D7%A9%D7%9E%D7%A2'; do want 200 "$p"; done
for p in /chavrusa.js /links.js /shiurim.js /versions.js '/api/notes?work=tanakh-genesis&sec=1' /api/chavrusa /api/chav/live /api/me /api/shiurim /api/topics /api/phone '/api/section?work=secondtemple-ben-sira&sec=1' '/api/section?work=jewishthought-words-of-peace-and-truth&sec=1' '/api/section?work=bavli-introductions-to-the-babylonian-talmud&sec=1' /img/halakhah-azamra-lishmecha/1-1.webp; do want 404 "$p"; done
for p in /api/login /api/register /api/notes /api/chavrusa /api/feedback; do want 404 "$p" post; done
exit $f
