#!/usr/bin/env python3
"""AI-suggested topic tags (tier 'ai'): the model may ONLY choose topic ids from the taxonomy; every tag is stored with p='ai', a confidence, and the model name.
Key handling: ANTHROPIC_API_KEY from the environment (GitHub secret in the workflow; never printed, never committed). Without a key the script only prints the plan (--plan) and exits.
Budget: --max-tokens (input+output total, default 800000) is enforced from the API's usage numbers; the run stops cleanly when reached.
Candidates: passages come from the live site (/api/section) for a work list; the model sees a numbered batch of passages (first 700 chars each) and the topic menu (id | en | he) once per batch.
Output: JSONL (one tag per line) -> merged into the shards with build_tags.py --merge-ai FILE (publishes only tags with confidence >= --min-conf).
Usage: ai_tag.py --works bavli-bava-metzia,halakhah-mishneh-torah-sabbath --per-work 40 --out ai.jsonl [--plan]"""
import os, sys, re, json, argparse, random, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
MODEL = os.environ.get('TOPIC_AI_MODEL', 'claude-haiku-5-5')
SYSTEM = ("You tag passages of Jewish texts (Hebrew/Aramaic) with topics. You get a TOPIC MENU (id | English | Hebrew) and numbered PASSAGES. "
          "For each passage return the ids of the topics that the passage is substantially ABOUT (at most 3), each with a confidence between 0 and 1. "
          "Use ONLY ids from the menu. If no topic fits, return an empty list. Do not tag a passage because a word merely appears in it. "
          'Answer with JSON only: {"1":[["topic-id",0.9]],"2":[]}')
CF_MODEL = os.environ.get('TOPIC_CF_MODEL', '@cf/meta/llama-3.3-70b-instruct-fp8-fast')
def call_cf(system, user, max_out=900):
    """Cloudflare Workers AI REST backend (no Anthropic key needed): CLOUDFLARE_API_TOKEN (Workers AI permission) + CLOUDFLARE_ACCOUNT_ID."""
    acc = os.environ['CLOUDFLARE_ACCOUNT_ID']
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{CF_MODEL}', data=json.dumps({'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}], 'max_tokens': max_out}).encode(),
        headers={'authorization': 'Bearer ' + os.environ['CLOUDFLARE_API_TOKEN'], 'content-type': 'application/json'})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r: j = json.load(r)
            res = j.get('result') or {}; u = res.get('usage') or {}
            return {'usage': {'input_tokens': u.get('prompt_tokens', 0), 'output_tokens': u.get('completion_tokens', 0)}, 'content': [{'text': res.get('response') if isinstance(res.get('response'), str) else json.dumps(res.get('response'))}]}
        except Exception as e:
            time.sleep(2 ** (i + 1)); err = e
    raise err
def call(key, system, user, max_out=900):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps({'model': MODEL, 'max_tokens': max_out, 'system': system, 'messages': [{'role': 'user', 'content': user}]}).encode(),
        headers={'x-api-key': key, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
        except Exception as e:
            time.sleep(2 ** (i + 1)); err = e
    raise err
def menu(topics): return '\n'.join(f"{t['id']} | {t['en']} | {t['he']}" for t in topics)
def passages(cat, works, per_work, seed=7):
    rnd = random.Random(seed); out = []
    for w in works:
        secs = cat.books[w]['secs']; picks = rnd.sample(secs, min(len(secs), max(1, per_work // 3)))
        for s in picks:
            try: d = C.http_json(f'/api/section?work={w}&sec={s}')
            except Exception: continue
            segs = [x for x in d.get('segments', []) if len(C.heb(x['he'])) > 60]
            for x in rnd.sample(segs, min(len(segs), 3)): out.append({'w': w, 's': s, 'i': x['idx'], 'text': C.heb(x['he'])[:700]})
    return out[:per_work * len(works)]
def main():
    global MODEL
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--works', required=True); ap.add_argument('--per-work', type=int, default=40); ap.add_argument('--batch', type=int, default=12)
    ap.add_argument('--max-tokens', type=int, default=800000); ap.add_argument('--min-conf', type=float, default=0.7); ap.add_argument('--out', default='ai.jsonl'); ap.add_argument('--plan', action='store_true'); ap.add_argument('--catalog')
    a = ap.parse_args(); topics = C.load_topics(); cat = C.Catalog(C.load_catalog(a.catalog))
    _par = {t.get('p') for t in topics if t.get('p')}; topics = [t for t in topics if t['id'] not in _par]     # leaf topics only: umbrella topics caused most wrong tags in the hand check
    a.min_conf = max(a.min_conf, float(os.environ.get('TOPIC_AI_MIN_CONF', '0.9'))); ids = {t['id'] for t in topics}
    ps = passages(cat, a.works.split(','), a.per_work); mt = menu(topics)
    est = (len(mt) // 3 + 250) * (len(ps) // a.batch + 1) + sum(len(p['text']) // 2 for p in ps) + len(ps) * 40
    print(f'{len(ps)} passages, ~{est} tokens estimated, model {MODEL}')
    key = os.environ.get('ANTHROPIC_API_KEY'); cf = not key and os.environ.get('CLOUDFLARE_API_TOKEN') and os.environ.get('CLOUDFLARE_ACCOUNT_ID')
    if cf: MODEL = CF_MODEL
    if a.plan or not (key or cf):
        print('plan only' if a.plan else 'ANTHROPIC_API_KEY not set: nothing sent'); return
    used = 0; n = 0
    with open(a.out, 'w', encoding='utf-8') as f:
        for k in range(0, len(ps), a.batch):
            if used >= a.max_tokens: print('token budget reached'); break
            b = ps[k:k + a.batch]
            user = 'TOPIC MENU\n' + mt + '\n\nPASSAGES\n' + '\n'.join(f"{j + 1}. {p['text']}" for j, p in enumerate(b))
            r = call_cf(SYSTEM, user) if cf else call(key, SYSTEM, user); used += r['usage']['input_tokens'] + r['usage']['output_tokens']
            try: res = json.loads(re.search(r'\{.*\}', r['content'][0]['text'], re.S).group())
            except Exception: continue
            for j, p in enumerate(b):
                for tid, c in (res.get(str(j + 1)) or [])[:3]:
                    if tid in ids and float(c) >= a.min_conf:
                        f.write(json.dumps({'t': tid, 'w': p['w'], 's': p['s'], 'i': p['i'], 'j': p['i'], 'c': round(min(0.9, float(c)) * 0.9, 2), 'p': 'ai', 'r': 'model ' + MODEL}, ensure_ascii=False) + '\n'); n += 1
    print(f'{n} tags written to {a.out}; tokens used {used}')
if __name__ == '__main__': main()
