"""Tiny GET-json helper for the AI-links scripts (the live site's public API; browser-like UA because the default Python UA gets 403)."""
import json, time, urllib.parse, urllib.request
BASE = 'https://torah-world.yosefrosner39.workers.dev'
def g(path, **params):
    url = BASE + path + ('?' + urllib.parse.urlencode(params) if params else '')
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 tw-ai'}), timeout=60))
        except Exception:
            if i == 3: raise
            time.sleep(1.5 * (i + 1))
