"""Read-only R2 client: paced (all sessions share 1,200 requests in 5 minutes), retries on 429/971, keeps a local copy."""
import json, os, re, threading, time, urllib.error, urllib.parse, urllib.request
API = "https://api.cloudflare.com/client/v4/accounts/a0f797077a0c7924e2be43c9d174ecb1/r2/buckets/torah-world-data/objects"

class R2:
    def __init__(self, cache, rate=2.0):
        self.cache, self.gap = cache, 1.0 / rate
        self.lock, self.next, self.count = threading.Lock(), 0.0, 0
        os.makedirs(cache, exist_ok=True)

    def _wait(self):
        with self.lock:
            t = max(time.time(), self.next); self.next = t + self.gap; self.count += 1
        time.sleep(max(0, t - time.time()))

    def _slow(self, sec):
        with self.lock: self.next = max(self.next, time.time() + min(sec, 60))

    def _share(self, h):
        """the answer says how many requests everybody together has left: keep 200 of them free for the other jobs"""
        m = re.search(r'r=(\d+);t=(\d+)', h)
        if m and int(m[1]) < 500: self._slow(min(int(m[2]), 15, int(m[2]) / max(int(m[1]) - 200, 1)))

    def _call(self, url):
        last = None
        for n in range(80):
            self._wait()
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": "Bearer " + (os.environ.get("CLOUDFLARE_API_TOKEN") or "dummy")}), timeout=60) as r: b = r.read(); self._share(r.headers.get('Ratelimit') or ''); return b
            except urllib.error.HTTPError as e:
                if e.code == 404: return None
                last = e; print('answer', e.code, 'retry after', e.headers.get('Retry-After'), flush=True); self._slow(float(e.headers.get("Retry-After") or 0) or min(60, 5 * (n + 1)) if e.code == 429 else 2 * (n + 1))
            except Exception as e: last = e; print('no answer', repr(e)[:80], flush=True); self._slow(min(10, 2 * (n + 1)))
        raise RuntimeError(f"gave up: {url[-80:]}: {last}")

    def get(self, key):
        p = os.path.join(self.cache, key)
        if os.path.exists(p): return open(p, "rb").read()
        if os.path.exists(p + ".none"): return None
        b = self._call(API + "/" + urllib.parse.quote(key, safe="/"))
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
        if b is None:
            if type(self) is R2: open(p + ".none", "w").close()
            return None
        with open(p + ".part", "wb") as f: f.write(b)
        os.replace(p + ".part", p); return b

    def json(self, key):
        b = self.get(key); return json.loads(b) if b is not None else None

    def list(self, prefix):
        p = os.path.join(self.cache, "_list", prefix.replace("/", "_") + ".json")
        if os.path.exists(p): return json.load(open(p))
        out, cur = [], ""
        while True:
            q = {"prefix": prefix, "per_page": 1000}
            if cur: q["cursor"] = cur
            d = json.loads(self._call(API + "?" + urllib.parse.urlencode(q)))
            out += [[o["key"], int(o["size"])] for o in d["result"]]
            cur = (d.get("result_info") or {}).get("cursor")
            if not cur or not (d.get("result_info") or {}).get("is_truncated", True): break
        os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(out, open(p, "w")); return out
