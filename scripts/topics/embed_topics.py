#!/usr/bin/env python3
"""Topic embeddings for idea search (Cloudflare Workers AI, model @cf/baai/bge-m3, multilingual he/en). Writes topics/emb.json:
{model, dim, ids:[topic ids per vector], v: base64 of int8 vectors (unit length x127)}. Three vectors per topic: English (name + aliases + description), Hebrew (name + aliases), and name only.
Incremental: --only-new keeps vectors of topics whose text did not change (hash in `h`). Needs CLOUDFLARE_API_TOKEN (+ account id lookup); the worker embeds the user's query with the AI binding and compares.
Usage: embed_topics.py [--out DIR | --r2] [--only-new]"""
import os, sys, json, base64, hashlib, argparse, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common as C, store as S
import upload_r2 as U
MODEL = '@cf/baai/bge-m3'
def embed(texts):
    acct = U.account(); out = []
    for i in range(0, len(texts), 40):
        st, b = U.call('POST', f'{U.API}/accounts/{acct}/ai/run/{MODEL}', json.dumps({'text': texts[i:i + 40]}).encode(), 'application/json')
        out += json.loads(b)['result']['data']
    return out
def quant(v):
    n = sum(x * x for x in v) ** 0.5 or 1
    return bytes((max(-127, min(127, round(x / n * 127))) & 255) for x in v)
def texts_for(t):
    en = ' · '.join([t['en']] + t.get('al', {}).get('en', [])[:10]) + '. ' + t.get('d', '')
    he = ' · '.join([t['he']] + t.get('al', {}).get('he', [])[:10])
    return {'en': en, 'he': he, 'name': f"{t['he']} — {t['en']}"}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out'); ap.add_argument('--r2', action='store_true'); ap.add_argument('--only-new', action='store_true'); a = ap.parse_args()
    topics = C.load_topics(); st = S.R2Store() if a.r2 else S.LocalStore(a.out or os.path.join(C.ROOT, 'out'))
    old = (st.get('topics/emb.json') or {}) if a.only_new else {}
    oldv = {}
    if old:
        raw = base64.b64decode(old['v']); d = old['dim']
        for k, (tid, kind) in enumerate(zip(old['ids'], old['kinds'])): oldv[(tid, kind, old['h'][k])] = raw[k * d:(k + 1) * d]
    ids, kinds, hs, vecs, todo = [], [], [], [], []
    for t in topics:
        for kind, txt in texts_for(t).items():
            h = hashlib.sha1(txt.encode()).hexdigest()[:10]; key = (t['id'], kind, h)
            ids.append(t['id']); kinds.append(kind); hs.append(h)
            if key in oldv: vecs.append(oldv[key])
            else: vecs.append(None); todo.append((len(vecs) - 1, txt))
    print(len(ids), 'vectors,', len(todo), 'to embed')
    if todo:
        for (k, _), v in zip(todo, embed([x for _, x in todo])): vecs[k] = quant(v)
    st.put('topics/emb.json', {'schema': 1, 'model': MODEL, 'dim': 1024, 'ids': ids, 'kinds': kinds, 'h': hs, 'v': base64.b64encode(b''.join(vecs)).decode()})
if __name__ == '__main__': main()
