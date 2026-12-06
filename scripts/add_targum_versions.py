#!/usr/bin/env python3
"""Add EVERY allowed Hebrew/Aramaic version of Onkelos (and Targum Jonathan) as separate commentaries, so users can compare versions
(Onkelos texts differ between editions; the version name + license + source is shown per entry). Existing 'Onkelos' entry (from add_targum.py) stays.
Usage: add_targum_versions.py --list | --book tanakh-genesis [--out out --orig orig]"""
import argparse, collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from import_export import BOOKS_URL, clean, fetch, flat, norm_license
from add_targum import targets, r2_get
ap = argparse.ArgumentParser(); ap.add_argument('--list', action='store_true'); ap.add_argument('--book'); ap.add_argument('--out', default='out'); ap.add_argument('--orig', default='orig')
a = ap.parse_args(); T = targets()
bt = collections.defaultdict(list)
for b in fetch(BOOKS_URL)['books']:
    if b['language'] == 'Hebrew' and b['versionTitle'] != 'merged': bt[b['title']].append(b)
if a.list:
    print(json.dumps([k for k, v in T.items() if v['who'] in ('Onkelos', 'Targum Jonathan') and any(len(bt.get(c, [])) > 1 for c in v['cands'])])); sys.exit()
t = T[a.book]; short = lambda v: re.sub(r'[^\w ,.\-]', '', v)[:40]
vers, log = [], []
for c in t['cands']:
    for e in bt.get(c, []):
        d = fetch(e['json_url']); lic, rank = norm_license(d.get('license'))
        if lic is None: log.append((e['versionTitle'], d.get('license'))); continue
        txt = d.get('text')
        if isinstance(txt, list): vers.append(dict(version=d.get('versionTitle'), license=lic, source=d.get('versionSource'), text=txt, title=c, he_title=d.get('heTitle')))
print(a.book, 'allowed versions:', [v['version'] for v in vers], 'rejected:', log)
man = json.loads(r2_get(f'manifest/{a.book}.json')); secs = man['secs']; docs = {}
for sec in secs:
    raw = r2_get(f"sections/{t['work']}/{sec}.json")
    if raw is None: sys.exit('missing section ' + sec)
    docs[sec] = (raw, json.loads(raw))
added = []
for v in vers:
    who = f"{t['who']} ({short(v['version'])})"; n = 0
    if any(c['who'] == t['who'] and c.get('version') == v['version'] for d in docs.values() for c in d[1]['commentary'][:200]): continue   # already shown as the main one
    for sec, (raw, d) in docs.items():
        node = v['text'][int(sec) - 1] if sec.isdigit() and int(sec) - 1 < len(v['text']) else None; seg = {}
        for i, x in enumerate(node or []):
            s = clean(' '.join(flat(x)) if isinstance(x, list) else (x or ''))
            if s and i < len(d['text']['segments']): seg[str(i + 1)] = [s]; n += 1
        d['commentary'] = [c for c in d['commentary'] if c['who'] != who]
        if seg: d['commentary'].append({'who': who, 'title': v['title'], 'he_title': v['he_title'], 'version': v['version'], 'license': v['license'], 'source': v['source'], 'seg': seg})
    if n: added.append({'title': v['title'], 'who': who, 'version': v['version'], 'license': v['license'], 'source': v['source'], 'comments_in_scope': n})
if not added: print('nothing new'); sys.exit()
for sec, (raw, d) in docs.items():
    for root, data in ((a.orig, raw), (a.out, json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode())):
        fn = os.path.join(root, 'sections', t['work'], sec + '.json'); os.makedirs(os.path.dirname(fn), exist_ok=True); open(fn, 'wb').write(data)
man['commentaries'] = [c for c in man.get('commentaries', []) if c.get('who') not in {x['who'] for x in added}] + added
os.makedirs(os.path.join(a.out, 'manifest'), exist_ok=True); json.dump(man, open(os.path.join(a.out, 'manifest', a.book + '.json'), 'w'), ensure_ascii=False, indent=1)
print('added', [x['who'] for x in added])
