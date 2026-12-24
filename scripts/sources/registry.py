#!/usr/bin/env python3
"""The source registry: docs/sources/registry.json + REGISTRY.md. Re-runs update records and never drop old ones or a manual verdict.
Set a manual verdict: python3 scripts/sources/registry.py set <id> ALLOWED|NOT_ALLOWED|ASK "reason" ["license"] ["quote"] ["evidence url"]"""
import datetime, json, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'sources'); J = os.path.join(D, 'registry.json')
TODAY = datetime.datetime.now(datetime.timezone.utc).date().isoformat(); V = ('ALLOWED', 'ASK', 'NOT_ALLOWED')
def load(): return {r['id']: r for r in json.load(open(J, encoding='utf-8'))} if os.path.exists(J) else {}
def verdict(r): return (r.get('manual') or {}).get('verdict') or r['verdict']
def score(r):
    m = r.get('manual') or {}; n = m.get('size') or r.get('size_open') or r.get('size') or 0; import math
    if m.get('not_seforim'): return 1.0
    return round({'ALLOWED': 50, 'ASK': 20, 'NOT_ALLOWED': 0}[verdict(r)] + min(30, 8 * math.log10(n + 1)) + (0 if r.get('already_known') else 10) + min(10, r.get('rel', 4)) - (35 if r.get('research_data') else 0) - (0 if (r.get('manual') or {}).get('verdict') != 'ALLOWED' else -15), 1)
def merge(reg, recs):
    new = 0
    for r in recs:
        o = reg.get(r['id'])
        if not o: new += 1; r['first_seen'] = TODAY; reg[r['id']] = r
        else:
            if (o['verdict'], o.get('license')) != (r['verdict'], r.get('license')):
                # A site that is merely down today must not erase evidence read earlier.
                if r['verdict'] == 'ASK' and 'not readable' in r['reason'] and o.get('quote'): o['last_error'] = f"{TODAY}: {r['reason']}"; o['last_checked'] = TODAY; continue
                o.setdefault('history', []).append({'until': TODAY, 'verdict': o['verdict'], 'license': o.get('license', ''), 'reason': o.get('reason', '')})
                if o.get('manual'): o['manual_needs_review'] = f"automatic result changed to {r['verdict']} on {TODAY}"
            for k, v in r.items():
                if v not in ('', None) or k in ('quote', 'license', 'reason', 'evidence_url'): o[k] = v
        reg[r['id']]['last_checked'] = TODAY
    return new
def save(reg):
    os.makedirs(D, exist_ok=True)
    for r in reg.values(): r['score'] = score(r); r.setdefault('manual', None)
    rs = sorted(reg.values(), key=lambda r: (-r['score'], r['id'])); tmp = J + '.tmp'
    json.dump(rs, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, J)
    c = lambda s, n=150: str(s or '').replace('|', '/').replace('\n', ' ').replace('[', '(').replace(']', ')')[:n]
    L = ['# Source registry', '', 'Made by `scripts/sources/discover.py`; do not edit by hand. Change a verdict with `scripts/sources/registry.py set`.', '', '* **ALLOWED** = an open license or public-domain statement was found. "Per item" means only items whose own record passes. A person still confirms the edition before any import.', '* **ASK** = unknown, unreadable or contradictory. Do not import.', '* **NOT_ALLOWED** = no-derivatives, all rights reserved, or private use only.', '* The archive.org rows overlap: one book can be in several collections, so do not add the sizes up.', '* "Hand" = a person or agent read the evidence and set the verdict; "auto" = pattern match only.', '', 'Totals: ' + ', '.join(f'{v} {sum(verdict(r) == v for r in rs)}' for v in V) + f'. Hand-checked: {sum(bool(r["manual"]) for r in rs)}. Updated {TODAY}.', '']
    for v in V:
        g = [r for r in rs if verdict(r) == v]; L += [f'## {v} ({len(g)})', '', '| Score | Source | Holds | Size | License | Checked by | Reason | Evidence |', '|---|---|---|---|---|---|---|---|']
        for r in g:
            m = r['manual'] or {}; q = m.get('quote') or r.get('quote')
            L.append(f"| {r['score']} | [{c(r['name'], 70)}]({r['url'].replace(' ', '%20').replace(')', '%29')}){'' if r.get('already_known') else ' (new)'} | {c(r.get('holds'), 130)} | {m.get('size') or r.get('size_open') or r.get('size') or c(r.get('size_note'))} | {c(m.get('license') or r.get('license'))} | {'hand' if m else 'auto'} | {c(m.get('reason') or r.get('reason'), 160)} | {chr(34) + c(q, 200) + chr(34) if q else ''} [link]({(m.get('evidence_url') or r.get('evidence_url') or r['url']).replace(' ', '%20').replace(')', '%29').replace('|', '%7C')}) |")
        L.append('')
    open(os.path.join(D, 'REGISTRY.md'), 'w', encoding='utf-8').write('\n'.join(L))
def set_manual(reg, id, v, reason, lic='', quote='', url='', **more):
    assert v in V and id in reg, (v, id); reg[id]['manual'] = {'verdict': v, 'reason': reason, 'license': lic, 'quote': quote, 'evidence_url': url, 'date': TODAY, **more}; reg[id].pop('manual_needs_review', None)
if __name__ == '__main__':
    reg = load()
    if sys.argv[1:2] == ['set']: set_manual(reg, *sys.argv[2:])
    save(reg)
