#!/usr/bin/env python3
"""Puts the right letter back in the name Shmuel, which an older holy-names run had written with a kuf (that spelling is never a word).
Uses the safe way of convert_move.py: the file as it is goes to a new --stage folder, is checked there, and only then the corrected copy is written.
Usage: repair_words.py sections|packs --stage NAME --state FILE [--only a,b] [--include-bavli] [--dry]   (--dry writes nothing). Prints counts only.
Undo: copy the files of sections/_dont-use-NAME/ back."""
import sys, os, re, json, time, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names as N, convert_move as C
M = N.M; T = '(?:<[^>]*>)*'; KUF, ALEF = chr(N.KUF), chr(N.ALEF)
G = M + T + M
WRONG = re.compile('(' + chr(N.SHIN) + G + '\u05de' + G + chr(N.VAV) + G + ')' + KUF + '(' + G + chr(N.LAMED) + M + ')(?![\u05d0-\u05ea])')
def rewrite(s):
    s, n = WRONG.subn(lambda m: m[1] + ALEF + m[2], s); c = N.NEW(); c['short'] = n; return s, c
def verify(old, new):
    return len(old) == len(new) and all(a == b or (a, b) == (KUF, ALEF) for a, b in zip(old, new)) and not WRONG.search(new)
N.rewrite, N.verify = rewrite, verify
real, lock, nxt = C.call, threading.Lock(), [0.0]
def call(method, url, data=None, tries=30):
    if DRY and method != 'GET': return json.dumps({'result': {'etag': C.md5(data)}}) if data is not None else b''
    with lock: t = max(time.time(), nxt[0]); nxt[0] = t + 0.35      # all sessions share 1,200 requests in 5 minutes
    time.sleep(max(0, t - time.time())); return real(method, url, data, tries)
C.call = call
if __name__ == '__main__':
    DRY = '--dry' in sys.argv; sys.argv = [x for x in sys.argv if x != '--dry']; os.environ.setdefault('CLOUDFLARE_API_TOKEN', 'proxy'); C.TOKEN = C.TOKEN or 'proxy'
    C.main()
