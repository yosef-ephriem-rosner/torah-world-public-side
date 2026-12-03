"""Shard store: a local directory (tests / dry runs) or the R2 bucket (via scripts/links/r2.py, token from env). Keys: topics/index.json, topics/by-topic/<id>.json, topics/by-work/<work>.json"""
import os, json, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'links')); sys.path.insert(0, os.path.join(HERE, '..'))
class LocalStore:
    def __init__(self, d): self.d = d
    def get(self, key):
        f = os.path.join(self.d, key)
        return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None
    def put(self, key, obj):
        f = os.path.join(self.d, key); os.makedirs(os.path.dirname(f), exist_ok=True)
        json.dump(obj, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    def put_many(self, items):
        for k, o in items: self.put(k, o)
class R2Store:
    """reads with REST (works with any token that can read R2), writes with scripts/upload_r2.call (retry/backoff)"""
    def __init__(self):
        import r2; self.r2 = r2
    def get(self, key):
        try: return json.loads(self.r2.rest_get(key))
        except Exception: return None
    def put(self, key, obj):
        import tempfile
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, separators=(',', ':')); p = f.name
        ok = self.r2.put(key, p); os.remove(p)
        if not ok: raise RuntimeError('upload failed ' + key)
    def put_many(self, items):
        import tempfile
        tmp = []
        for k, o in items:
            f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8'); json.dump(o, f, ensure_ascii=False, separators=(',', ':')); f.close(); tmp.append((k, f.name))
        res = self.r2.put_many(tmp)
        for _, p in tmp: os.remove(p)
        if not all(res): raise RuntimeError('some uploads failed')
