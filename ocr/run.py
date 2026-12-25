#!/usr/bin/env python3
"""OCR v2 runner (see ocr/WORKFLOW.md). Plain script; the LLM is only called to read or decide text.

  python3 ocr/run.py <slug> init <archive_id> "<book name>"   create data/ocr_work/<slug>/status.json
  python3 ocr/run.py <slug> prep    <pages>   download page images into ocr/cache/<slug>/img (not in git)
  python3 ocr/run.py <slug> readA   <pages>   reader A (Opus low)    -> readerA/n<k>.txt
  python3 ocr/run.py <slug> readB   <pages>   reader B (Opus medium, strips offset by half a strip) -> readerB/n<k>.txt
  python3 ocr/run.py <slug> merge   <pages>   dualread merge -> merged/n<k>.txt
  python3 ocr/run.py <slug> decide  <pages>   snippets + ONE decider call per page (Opus medium) -> decisions/n<k>.json
  python3 ocr/run.py <slug> escalate <pages>  snippets with sure=false -> Opus high, snippet only
  python3 ocr/run.py <slug> final   <pages>   apply decisions -> pages/n<k>.txt, disputes log, pages_meta quality
  python3 ocr/run.py <slug> gold    <pages>   independent third reading (Opus high) of a TEST page -> gold/n<k>.txt (never used to correct the page)
  python3 ocr/run.py <slug> auto    <pages>   per page: prep, readA, readB, merge, decide, final (no escalation;
                                              decided 2026-12-08: the Opus-high recheck changed 28 of 140 spots for ~20% cost)
  python3 ocr/run.py <slug> status            table of page states and cost
Options: --push (commit + push after every page: the SAVE-AFTER-EVERY-PAGE rule), --backend cli|api (api: to build).
<pages>: "13-22" or "13,15,17".
On a usage-limit error the run stops cleanly; state is on disk, rerun the same command later.
"""
import sys, os, re, json, subprocess, time, glob, shutil, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'scripts', 'ocr_agent'))
import snippets as SN  # noqa: E402
import dualread as DR  # noqa: E402
sys.path.insert(0, os.path.join(REPO, 'scripts', 'divine_name'))
import names as NM  # noqa: E402  the owner's rule: a holy name is never written out in a file, not even in raw readings

MODELS = {'readA': ('sonnet', 'medium'), 'readB': ('opus', 'medium'), 'decide': ('opus', 'medium'), 'escalate': ('opus', 'high'), 'gold': ('opus', 'high')}
MODELS_SEEN = set()   # reader A = Sonnet medium since 25 Dec 2026: $0.06 a page in place of $0.14; on 4 pages it differed from the final text in 0.8% of the words, and every difference is decided on the picture
ORDER = ['todo', 'prepped', 'readA', 'readB', 'merged', 'decided', 'final', 'published']


class UsageLimit(Exception):
    pass


def W(slug, *p): return os.path.join(REPO, 'data', 'ocr_work', slug, *p)
def C(slug, *p): return os.path.join(REPO, 'ocr', 'cache', slug, *p)


def load_status(slug):
    return json.load(open(W(slug, 'status.json'), encoding='utf-8'))


def save_status(slug, st):
    json.dump(st, open(W(slug, 'status.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def set_state(st, k, state, **kw):
    p = st['pages'].setdefault(str(k), {'state': 'todo', 'cost_usd': 0.0, 'tokens': 0})
    if ORDER.index(state) > ORDER.index(p['state']): p['state'] = state
    for x, v in kw.items():
        if x in ('cost_usd', 'tokens'): p[x] = round(p.get(x, 0) + v, 4)
        else: p[x] = v


def pages_arg(s):
    out = []
    for part in s.split(','):
        if '-' in part: a, b = part.split('-'); out += list(range(int(a), int(b) + 1))
        elif part: out.append(int(part))
    return out


def git_save(slug, msg):
    att = os.environ.get('OCR_COMMIT_TRAILER', '\n\nCo-Authored-By: Claude <noreply@anthropic.com>')
    subprocess.run(['git', '-C', REPO, 'add', W(slug)] + glob.glob(os.path.join(REPO, 'data', 'ocr_train', slug + '.*')) + glob.glob(os.path.join(REPO, 'data', 'ocr_train', 'gold', slug + '.jsonl')), check=True)
    if subprocess.run(['git', '-C', REPO, 'diff', '--cached', '--quiet']).returncode == 0: return
    subprocess.run(['git', '-C', REPO, 'commit', '-q', '-m', msg + att], check=True)
    # pushes the CURRENT branch (never main: a push to main redeploys the live site)
    br = subprocess.run(['git', '-C', REPO, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if br in ('main', 'HEAD', ''): print('WARNING: not on a work branch; commit is local'); return
    for i in range(4):
        if subprocess.run(['git', '-C', REPO, 'push', '-q', '-u', 'origin', br]).returncode == 0: return
        time.sleep(2 ** (i + 1))
    print('WARNING: push failed; commit is local')


def glossary(slug):
    slug = os.environ.get('OCR_GLOSSARY_SLUG', slug)
    g = open(os.path.join(REPO, 'ocr', 'GLOSSARY.md'), encoding='utf-8').read()
    # general sections + this book's section only (keeps the prompt short)
    parts = re.split(r'\n(?=## )', g)
    return '\n'.join(p for p in parts if p.startswith('# ') or p.startswith('## Rules') or p.startswith('## General')
                     or p.startswith(f'## {slug}')).strip()


def clean_reply(t):
    """drop the chat header line ("Reply #N") that the owner's session rules add to every answer; it is never part of a page"""
    return re.sub(r'^\s*(?:[*_`#]*\s*Reply\s*#?\s*\d+[ .:*_`]*\r?\n)+', '', t, flags=re.I)


def call_cli(prompt, cwd, model, effort, max_turns=4):
    cmd = ['claude', '-p', prompt, '--model', model, '--effort', effort, '--max-turns', str(max_turns),
           '--output-format', 'json', '--strict-mcp-config', '--tools', 'Read', '--allowedTools', 'Read', '--setting-sources', '']
    MODELS_SEEN.clear()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL,
                       env={**os.environ, 'FORCE_PROMPT_CACHING_5M': '1'})   # the pictures are read once: the short cache costs a third less than the long one
    try: j = json.loads(r.stdout)
    except Exception: raise RuntimeError(f'claude -p failed: {r.stdout[-500:]} {r.stderr[-500:]}')
    txt = clean_reply(j.get('result') or '')
    if j.get('is_error') and re.search(r'limit|429|quota', txt + str(j.get('subtype')), re.I): raise UsageLimit(txt)
    MODELS_SEEN.update(m for m in (j.get('modelUsage') or {}) if model in m)   # record which version really answered
    u = j.get('usage', {})
    tok = sum(u.get(x, 0) or 0 for x in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens', 'output_tokens'))
    return txt, float(j.get('total_cost_usd') or 0), tok, j


def call(backend, *a, **kw):
    if backend == 'cli': return call_cli(*a, **kw)
    raise SystemExit('api backend not built yet (needs ANTHROPIC_API_KEY; see ocr/WORKFLOW.md section 2)')


# ---------------- stages ----------------
def fetch_image(aid, k, fp):
    """Page photo. archive.org sometimes keeps a cut-off copy of one size; another width then gives the same photo complete."""
    err = None
    for w in (2400, 1800, 2000, *range(2390, 1700, -60)):
        for i in range(2):
            try:
                req = urllib.request.Request(f'https://archive.org/download/{aid}/page/n{k}_w{w}.jpg', headers={'user-agent': 'TorahWorldBot/1.0'})
                d = urllib.request.urlopen(req, timeout=180).read(); break
            except Exception as e: err = e; d = None; time.sleep(1)
        if d and d[-2:] == b'\xff\xd9': open(fp, 'wb').write(d); return
    raise err or OSError(f'n{k}: no complete photo')

def prep(slug, st, k):
    os.makedirs(C(slug, 'img'), exist_ok=True)
    fp = C(slug, 'img', f'n{k}.jpg')
    if not os.path.exists(fp) or os.path.getsize(fp) == 0:
        fetch_image(st['archive_id'], k, fp)
    from PIL import Image
    im = Image.open(fp)
    if im.size[0] < 2000:  # archive.org serves some pages only at scan size (e.g. 927 px): enlarge like its 3360 px pages
        im.convert('L').resize((3360, int(im.size[1] * 3360 / im.size[0])), Image.LANCZOS).save(fp, quality=92)
    xml = C(slug, 'djvu.xml')
    if not os.path.exists(xml):
        try:
            url = f"https://archive.org/download/{st['archive_id']}/{st['archive_id']}_djvu.xml"
            req = urllib.request.Request(url, headers={'user-agent': 'TorahWorldBot/1.0'})
            open(xml, 'wb').write(urllib.request.urlopen(req, timeout=300).read())
        except Exception as e: print('no djvu.xml:', e)
    set_state(st, k, 'prepped')


def strips(slug, k, offset):
    """Cut the page into strips of ~10 printed rows (letters ~30 px, width <= 1500 px); offset=True shifts by 5 rows."""
    from PIL import Image
    img = Image.open(C(slug, 'img', f'n{k}.jpg')).convert('L')
    rows, hs = SN.rows_from_ink(img)
    out = C(slug, 'strips', f'n{k}{"b" if offset else "a"}'); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    if not rows: return out, []
    y = sorted({r[0][1] for r in rows}); x0 = min(b[0] for r in rows for b in r); x1 = max(b[2] for r in rows for b in r)
    scale = min(2.5, max(0.4, 30 / (hs * 0.6)))
    if (x1 - x0) * scale > 1500: scale = 1500 / (x1 - x0)
    starts = list(range(5 if offset else 0, len(rows), 10))
    if offset: starts = [0] + starts
    names = []
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else len(rows)
        top = max(0, min(b[1] for r in rows[s:e] for b in r) - hs * .6)
        bot = min(img.size[1], max(b[3] for r in rows[s:e] for b in r) + hs * .6)
        c = img.crop((int(max(0, x0 - 20)), int(top), int(min(img.size[0], x1 + 20)), int(bot)))
        c = c.resize((int(c.size[0] * scale), int(c.size[1] * scale)))
        n = f's{i + 1:02d}.jpg'; c.save(os.path.join(out, n), quality=88); names.append(n)
    return out, names


def read(slug, st, k, which, backend):
    model, effort = MODELS[which]
    d, names = strips(slug, k, which != 'readA')
    prev = ''
    pf = W(slug, 'pages', f"n{k - st.get('step', 1)}.txt")      # step -1: a volume bound backwards
    if os.path.exists(pf): prev = '\n'.join([l for l in open(pf, encoding='utf-8').read().split('\n') if l.strip() and l != '|SPLIT|'][-2:])
    p = open(os.path.join(REPO, 'ocr', 'prompts', 'read.txt'), encoding='utf-8').read()
    p = p.replace('{BOOK}', st['book']).replace('{PAGE}', str(k)).replace('{STRIPS}', ', '.join(names)) \
         .replace('{GLOSSARY}', glossary(slug)).replace('{PREV}', prev or '(none)')
    txt, cost, tok, _ = call(backend, p, d, model, effort, max_turns=3)
    heb = [l for l in txt.split('\n') if re.search(r'[\u05d0-\u05ea]{2}', l) and '[?]' not in l]
    if len(heb) < 3 or re.search(r"can't transcribe|couldn't transcribe|cannot transcribe", txt, re.I):
        raise RuntimeError('reader returned no usable text (image problem?): ' + txt[:150].replace('\n', ' '))
    txt = '\n'.join(NM.rewrite(l)[0] for l in txt.split('\n'))
    if re.search(r'Reply\s*#', txt): raise RuntimeError('chat header left inside the page text')
    sub = {'readA': 'readerA', 'readB': 'readerB', 'gold': 'gold'}[which]
    os.makedirs(W(slug, sub), exist_ok=True)
    open(W(slug, sub, f'n{k}.txt'), 'w', encoding='utf-8').write(txt.strip() + '\n')
    if which == 'gold': p = st['pages'][str(k)]; p['gold_cost'] = round(cost, 4); p['cost_usd'] = round(p.get('cost_usd', 0) + cost, 4); p['tokens'] = p.get('tokens', 0) + tok; return
    set_state(st, k, which, cost_usd=cost, tokens=tok, **{f'{which}_cost': round(cost, 4)}, **{f'{which}_model': '+'.join(sorted(MODELS_SEEN)) + '/' + effort})


def merge(slug, st, k):
    os.makedirs(W(slug, 'merged'), exist_ok=True)
    DR.merge(W(slug, 'readerA', f'n{k}.txt'), W(slug, 'readerB', f'n{k}.txt'), W(slug, 'merged', f'n{k}.txt'))
    txt = open(W(slug, 'merged', f'n{k}.txt'), encoding='utf-8').read()
    nd = txt.count('⟦'); nw = len(txt.split())
    set_state(st, k, 'merged', disputes=nd, words=nw, dispute_rate=round(nd / max(1, nw), 3))


def parse_json_array(txt):
    m = re.search(r'\[.*\]', txt, re.S)
    if not m: raise ValueError('no JSON array in answer: ' + txt[:300])
    return json.loads(m.group(0))


def decide(slug, st, k, backend, escalate=False):
    stage = 'escalate' if escalate else 'decide'
    model, effort = MODELS[stage]
    dec_f = W(slug, 'decisions', f'n{k}.json')
    prior = json.load(open(dec_f, encoding='utf-8')) if os.path.exists(dec_f) else None
    out = C(slug, 'snip', f'n{k}'); shutil.rmtree(out, ignore_errors=True)
    ds = SN.main(W(slug, 'merged', f'n{k}.txt'), C(slug, 'img', f'n{k}.jpg'), C(slug, 'djvu.xml'), k, out)
    if not ds:
        os.makedirs(W(slug, 'decisions'), exist_ok=True)
        json.dump({'page': k, 'decisions': []}, open(dec_f, 'w', encoding='utf-8')); set_state(st, k, 'decided'); return
    todo = ds
    if escalate:
        unsure = {x['id'] for x in prior['decisions'] if not x.get('sure', True)}
        todo = [x for x in ds if x['id'] in unsure]
        if not todo: return
    sheets = sorted({x['sheet'] for x in todo})
    items = '\n'.join(f"#{x['id']} (on {x['sheet']}): A = «{x['a']}»  B = «{x['b']}»\n    line: {x['ctx']}" for x in todo)
    p = open(os.path.join(REPO, 'ocr', 'prompts', 'decide.txt'), encoding='utf-8').read()
    p = p.replace('{BOOK}', st['book']).replace('{PAGE}', str(k)).replace('{SHEETS}', ', '.join(sheets)) \
         .replace('{GLOSSARY}', glossary(slug)).replace('{ITEMS}', items)
    txt, cost, tok, _ = call(backend, p, out, model, effort, max_turns=3)
    ans = {int(x['id']): x for x in parse_json_array(txt)}
    if escalate:
        for x in prior['decisions']:
            if x['id'] in ans:
                a = ans[x['id']]; x.update({'first': {'choice': x['choice'], 'text': x['text']}, 'choice': a.get('choice'),
                                            'text': a.get('text', ''), 'sure': a.get('sure', True), 'escalated': True})
        rec = prior; rec['escalate_cost_usd'] = round(cost, 4); rec['escalate_tokens'] = tok
    else:
        rec = {'page': k, 'model': f"{'+'.join(sorted(MODELS_SEEN)) or model}/{effort}", 'cost_usd': round(cost, 4), 'tokens': tok, 'decisions': []}
        for x in ds:
            a = ans.get(x['id'], {'choice': 'missing', 'text': '[?]', 'sure': False})
            text = a.get('text', '')
            if a.get('choice') == 'A': text = x['a']
            elif a.get('choice') == 'B': text = x['b']
            text = NM.rewrite(text)[0]
            rec['decisions'].append({'id': x['id'], 'line': x['line'], 'a': x['a'], 'b': x['b'], 'choice': a.get('choice'),
                                     'text': text, 'sure': bool(a.get('sure', False)), 'box': x['box']})
    os.makedirs(W(slug, 'decisions'), exist_ok=True)
    json.dump(rec, open(dec_f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    set_state(st, k, 'decided', cost_usd=cost, tokens=tok, **{f'{stage}_cost': round(cost, 4),
              'unsure': sum(1 for x in rec['decisions'] if not x.get('sure', True))})


def final(slug, st, k):
    L = [l.rstrip('\n') for l in open(W(slug, 'merged', f'n{k}.txt'), encoding='utf-8') if l.strip()]
    rec = json.load(open(W(slug, 'decisions', f'n{k}.json'), encoding='utf-8'))
    D = iter(rec['decisions']); out = []
    for l in L:
        out.append(' '.join(SN.D_RE.sub(lambda m: next(D)['text'], l).split()))
    os.makedirs(W(slug, 'pages'), exist_ok=True)
    open(W(slug, 'pages', f'n{k}.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    nw = max(1, sum(len(l.split()) for l in out)); dec = rec['decisions']
    unsure = sum(1 for x in dec if not x.get('sure', True)); q_marks = sum(l.count('[?]') for l in out)
    # quality: 0.97 base, minus doubtful spots and [?] relative to page size, floor 0.8
    q = round(max(0.8, 0.97 - (unsure + q_marks) / nw * 2 - (0.02 if len(dec) / nw > 0.08 else 0)), 3)
    meta_f = W(slug, 'pages_meta.json')
    meta = json.load(open(meta_f, encoding='utf-8')) if os.path.exists(meta_f) else {}
    meta[str(k)] = {'quality': q, 'passes': 3 if any(x.get('escalated') for x in dec) else 2,
                    'print': meta.get(str(k), {}).get('print', st.get('print', 'square'))}
    json.dump(meta, open(meta_f, 'w', encoding='utf-8'), ensure_ascii=False)
    os.makedirs(os.path.join(REPO, 'data', 'ocr_train'), exist_ok=True)
    with open(os.path.join(REPO, 'data', 'ocr_train', f'{slug}.disputes.jsonl'), 'a', encoding='utf-8') as f:
        for x in dec:
            f.write(json.dumps({'archive_id': st['archive_id'], 'page': k, 'a': x['a'], 'b': x['b'], 'final': x['text'],
                                'choice': x['choice'], 'sure': x.get('sure', True), 'escalated': x.get('escalated', False)},
                               ensure_ascii=False) + '\n')
    set_state(st, k, 'final', quality=q)


def split_of(k):
    """fixed for ever by page number: 1 page in 10 is kept for the final test, 1 in 10 for choosing between models; these never go into training"""
    return 'test' if k % 10 == 0 else 'val' if k % 10 == 5 else 'train'


def train(slug, st):
    """everything a later model of our own needs, rebuilt after every page (docs/OCR_TRAINING.md)"""
    import hashlib
    from PIL import Image
    import train_export
    train_export.main(slug, REPO)                       # line boxes + text, raw readers, gold pairs
    meta = json.load(open(W(slug, 'pages_meta.json'), encoding='utf-8')); T = os.path.join(REPO, 'data', 'ocr_train', slug + '.pages.jsonl'); old = {}
    if os.path.exists(T): old = {r['page']: r for r in map(json.loads, open(T, encoding='utf-8'))}
    out = []
    for f in sorted(glob.glob(W(slug, 'pages', 'n*.txt')), key=lambda f: int(re.search(r'n(\d+)\.txt', f).group(1))):
        k = int(re.search(r'n(\d+)\.txt', f).group(1)); p = st['pages'].get(str(k), {}); ip = C(slug, 'img', f'n{k}.jpg'); o = old.get(k, {})
        text = open(f, encoding='utf-8').read().strip(); im = Image.open(ip).size if os.path.exists(ip) else o.get('image_size')
        out.append({'schema': 1, 'id': f"{st['archive_id']}/n{k}", 'book': st['book'], 'archive_id': st['archive_id'], 'page': k, 'image_url': f"https://archive.org/download/{st['archive_id']}/page/n{k}_w2400.jpg",
                    'image_size': list(im) if im else None, 'image_sha256': hashlib.sha256(open(ip, 'rb').read()).hexdigest() if os.path.exists(ip) else o.get('image_sha256'), 'license': st.get('license', 'Public Domain'),
                    'text': text, 'lines': len([l for l in text.split('\n') if l.strip() and l.strip() != '|SPLIT|']), 'columns': 2 if '|SPLIT|' in text else 1, 'print': meta.get(str(k), {}).get('print', 'square'), 'language': 'he',
                    'quality': p.get('quality'), 'words': p.get('words'), 'disputes': p.get('disputes'), 'unsure': p.get('unsure') or 0, 'illegible': text.count('[?]'), 'split': split_of(k), 'gold': os.path.exists(W(slug, 'gold', f'n{k}.txt')),
                    'made_by': {'method': 'two independent model readings, disagreements decided on the image', 'reader_a': p.get('readA_model'), 'reader_b': p.get('readB_model')}, 'checked_by_person': bool(o.get('checked_by_person'))})
    with open(T, 'w', encoding='utf-8') as f: f.write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in out))


def status(slug):
    st = load_status(slug); tot = 0
    print(f"{slug} ({st['archive_id']})\npage | state | disputes | unsure | quality | cost $ | tokens")
    for k in sorted(st['pages'], key=int):
        p = st['pages'][k]; tot += p.get('cost_usd', 0)
        print(f"n{k} | {p['state']} | {p.get('disputes', '')} | {p.get('unsure', '')} | {p.get('quality', '')} | {p.get('cost_usd', 0):.3f} | {p.get('tokens', 0)}")
    print(f'total cost ${tot:.2f} (list price)')


def main():
    a = sys.argv[1:]
    push = '--push' in a; a = [x for x in a if x != '--push']
    backend = 'cli'
    if '--backend' in a: i = a.index('--backend'); backend = a[i + 1]; del a[i:i + 2]
    slug, cmd = a[0], a[1]
    if cmd == 'init':
        os.makedirs(W(slug), exist_ok=True)
        st = load_status(slug) if os.path.exists(W(slug, 'status.json')) else {'pages': {}}
        st.update({'archive_id': a[2], 'book': a[3]}); save_status(slug, st); return
    if cmd == 'status': return status(slug)
    st = load_status(slug)
    for k in pages_arg(a[2]):
        try:
            if cmd == 'prep': prep(slug, st, k)
            elif cmd in ('readA', 'readB'): read(slug, st, k, cmd, backend)
            elif cmd == 'merge': merge(slug, st, k)
            elif cmd == 'decide': decide(slug, st, k, backend)
            elif cmd == 'escalate': decide(slug, st, k, backend, escalate=True)
            elif cmd == 'final': final(slug, st, k); train(slug, st)
            elif cmd == 'gold': read(slug, st, k, 'gold', backend); train(slug, st)
            elif cmd == 'auto':
                done = st['pages'].get(str(k), {}).get('state', 'todo')
                for stage, need in (('prep', 'prepped'), ('readA', 'readA'), ('readB', 'readB'), ('merge', 'merged'),
                                    ('decide', 'decided'), ('final', 'final')):
                    if ORDER.index(done) >= ORDER.index(need): continue
                    if stage == 'prep': prep(slug, st, k)
                    elif stage in ('readA', 'readB'): read(slug, st, k, stage, backend)
                    elif stage == 'merge': merge(slug, st, k)
                    elif stage == 'decide': decide(slug, st, k, backend)
                    else: final(slug, st, k)
                    save_status(slug, st)
                if split_of(k) == 'test' and not os.path.exists(W(slug, 'gold', f'n{k}.txt')): read(slug, st, k, 'gold', backend); save_status(slug, st)
                train(slug, st)
            else: raise SystemExit(__doc__)
        except UsageLimit as e:
            save_status(slug, st); print('USAGE LIMIT - stopped cleanly at page', k, ':', str(e)[:200]); sys.exit(3)
        except Exception as e:
            print(f'n{k} {cmd} FAILED: {e}'); st['pages'].setdefault(str(k), {'state': 'todo'})['error'] = f'{cmd}: {e}'[:300]
            save_status(slug, st); continue
        st['pages'][str(k)].pop('error', None)
        save_status(slug, st)
        p = st['pages'][str(k)]
        print(f"n{k} {cmd} ok | state {p['state']} | cost ${p.get('cost_usd', 0):.3f}", flush=True)
        if push: git_save(slug, f'OCR {slug} n{k}: {cmd}')


if __name__ == '__main__':
    main()
