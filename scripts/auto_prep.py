#!/usr/bin/env python3
"""Research, prepare, check and upload new seforim from Hebrew Wikisource in one run, without AI.

  python3 scripts/auto_prep.py                      research + prepare + check; uploads nothing
  python3 scripts/auto_prep.py --publish id1,id2    the same for these works only, then ONE upload of all that passed
Options: --out DIR (default auto_out), --max-works N (default 10), --skip-import (check what is already in --out),
         --catalog FILE (saved copy of /api/catalog instead of the live site)

It takes the works listed in scripts/wikisource/works.json that are not live yet. It also lists Wikisource categories
(docs/wikisource/discovered.json) with no live sefer of the same name, as ideas for new entries in works.json.
The checks are mechanical and do not replace reading samples: read <out>/samples.txt before --publish.
Wikisource blocks the Claude sandbox: run it on GitHub (workflow "Auto prep") or on a computer.
"""
import argparse, json, os, re, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'divine_name'))
import names  # noqa: E402

LIVE = 'https://torah-world.yosefrosner39.workers.dev/api/catalog'


def clean(x):
    """every word that is printed or written to a report goes through the holy-name rules"""
    return names.walk(x, names.NEW())


def norm(s):
    return re.sub(r'[^א-ת]', '', s or '')


def live_books(path):
    if path:
        with open(path, encoding='utf-8') as f:
            return json.load(f)['books']
    req = urllib.request.Request(LIVE, headers={'User-Agent': 'tw-auto-prep'})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)['books']


def check(work_dir, work, live_titles):
    """-> (problems, number of sections, sample lines)"""
    problems, texts, sample = [], [], []
    d = os.path.join(work_dir, 'sections', work['cat'], work['id'])
    files = sorted(f for f in os.listdir(d) if f.endswith('.json')) if os.path.isdir(d) else []
    if not files:
        return ['no sections'], 0, []
    for f in files:
        with open(os.path.join(d, f), encoding='utf-8') as fh:
            doc = json.load(fh)
        t = doc.get('text') or {}
        if not t.get('license') or not t.get('source'):
            problems.append(f'{f}: no license or source')
        text = '\n'.join(t.get('segments') or [])
        if re.search(r'\{\{|\}\}|\[\[|\]\]|<[^>]*>', text):
            problems.append(f'{f}: wiki markup left in the text')
        texts.append(text)
    if len(set(texts)) < len(texts):
        problems.append(f'{len(texts) - len(set(texts))} sections repeat another section word for word')
    for i in sorted({0, len(files) // 2, len(files) - 1}):
        sample += [f'-- {files[i]}'] + texts[i].split('\n')[:5]
    if norm(work['he']) in live_titles:
        problems.append('a live sefer has the same Hebrew title')
    return problems, len(files), sample


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='auto_out')
    ap.add_argument('--publish', default='')
    ap.add_argument('--max-works', type=int, default=10)
    ap.add_argument('--skip-import', action='store_true')
    ap.add_argument('--catalog', default='')
    a = ap.parse_args()
    if a.publish and not os.environ.get('CLOUDFLARE_API_TOKEN'):
        sys.exit('CLOUDFLARE_API_TOKEN missing: nothing was done')

    with open(os.path.join(HERE, 'wikisource', 'works.json'), encoding='utf-8') as f:
        works = json.load(f)
    books = live_books(a.catalog)
    live_ids = {b['id'] for b in books}
    live_titles = {norm(b.get('he')) for b in books} - {''}

    wanted = [x.strip() for x in a.publish.split(',') if x.strip()]
    unknown = set(wanted) - {w['id'] for w in works}
    if unknown:
        sys.exit('not in works.json: ' + ', '.join(sorted(unknown)))
    todo = [w for w in works if f"{w['cat']}-{w['id']}" not in live_ids]
    if wanted:
        todo = [w for w in todo if w['id'] in wanted]
    todo = todo[:len(wanted) or a.max_works]

    os.makedirs(a.out, exist_ok=True)
    report = [f'# Auto prep: {len(books)} live seforim, {len(works)} works configured, {len(todo)} to prepare', '']
    samples, good = [], []
    for w in todo:
        wd = os.path.join(a.out, 'works', w['id'])
        if not a.skip_import:
            shutil.rmtree(wd, ignore_errors=True)
            r = subprocess.run([sys.executable, os.path.join(HERE, 'wikisource', 'import_ws.py'),
                                '--work', w['id'], '--out', wd], capture_output=True, text=True)
            if r.returncode:
                last = (r.stderr.strip().split('\n') or [''])[-1][:200]
                report.append(f"- FAILED `{w['id']}`: {last}")
                continue
        problems, n, sample = check(wd, w, live_titles)
        if problems:
            report.append(f"- HELD `{w['id']}` ({n} sections): {'; '.join(problems[:3])}")
        else:
            report.append(f"- PASSED `{w['id']}` ({n} sections): {w['title']}")
            good.append((w, wd))
        samples += [f"===== {w['id']}: {w['title']}"] + sample

    found = os.path.join(ROOT, 'docs', 'wikisource', 'discovered.json')
    if os.path.exists(found):
        with open(found, encoding='utf-8') as f:
            cats = json.load(f)
        configured = {norm(w['he']) for w in works}
        ideas = sorted(((v['pages'], c) for c, v in cats.items()
                        if v['pages'] >= 10 and norm(c) not in live_titles | configured), reverse=True)
        report += ['', f'## Ideas: Wikisource categories with no live sefer of the same name ({len(ideas)}, largest 60)',
                   'A category is not always one sefer, and the sefer may be live under another name.', '']
        report += [f'- {c}: {n} pages' for n, c in ideas[:60]]

    code = 0
    if wanted:
        missing = set(wanted) - {w['id'] for w, _ in good}
        if missing:
            report += ['', 'Not uploaded (already live, failed or held): ' + ', '.join(sorted(missing))]
            code = 1
        if good:
            stage = os.path.join(a.out, 'upload')
            shutil.rmtree(stage, ignore_errors=True)
            for _, wd in good:
                shutil.copytree(wd, stage, dirs_exist_ok=True)
            r = subprocess.run([sys.executable, os.path.join(HERE, 'upload_pack.py'), stage, '--threads', '2'])
            report += ['', f"Upload of {len(good)} sefer(im): {'done' if r.returncode == 0 else 'FAILED, see the log'}",
                       'Still to run: the workflows "Build search index" and "License ledger".']
            code = code or r.returncode

    text = '\n'.join(clean(report)) + '\n'
    with open(os.path.join(a.out, 'report.md'), 'w', encoding='utf-8') as f:
        f.write(text)
    with open(os.path.join(a.out, 'samples.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(clean(samples)) + '\n')
    print(text)
    sys.exit(code)


if __name__ == '__main__':
    main()
