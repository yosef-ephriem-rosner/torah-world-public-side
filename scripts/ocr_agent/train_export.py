# train_export.py <slug> [--repo <root>]
#   Writes the training files of ocr/WORKFLOW.md section 8 from data/ocr_work/<slug>/ (needs page images in
#   ocr/cache/<slug>/img for line boxes; pages without an image are exported without boxes):
#   data/ocr_train/<slug>.lines.jsonl   one record per printed line: page, line index, bbox in scan px, text,
#                                       source (agreed | decided | escalated), print type, image URL
#   data/ocr_train/<slug>.readers.jsonl raw reader A and B texts per page (noisy labels, model comparison)
#   data/ocr_train/gold/<slug>.jsonl    QA-sample pages (data/ocr_work/<slug>/gold/n<k>.txt = independent Opus-high read)
#                                       paired with the final text (held-out evaluation set)
# Line boxes come from snippets.rows_from_ink + align (the same mapping the decider uses); a line whose row could not be
# matched by word count gets "box_confident": false.
import sys, os, re, json, glob

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snippets as SN  # noqa: E402
import linecut  # noqa: E402
sys.path.insert(0, os.path.join(REPO, 'scripts', 'divine_name'))
import names  # noqa: E402
CHANGED = re.compile(r'ה׳|ד׳|א-ל|א־ל|אלק|אלוק|אק-י|צב-?קות|י-ה|ש-ד-י|שד-י')   # words that may stand for a holy name: the print can differ there, so training must mask them

def pages_in(d):
    return sorted(int(re.search(r'n(\d+)\.txt$', f).group(1)) for f in glob.glob(os.path.join(d, 'n*.txt')))

def main(slug, repo=REPO):
    W = os.path.join(repo, 'data', 'ocr_work', slug); T = os.path.join(repo, 'data', 'ocr_train')
    st = json.load(open(os.path.join(W, 'status.json'), encoding='utf-8')) if os.path.exists(os.path.join(W, 'status.json')) else {}
    aid = st.get('archive_id', '')
    meta = json.load(open(os.path.join(W, 'pages_meta.json'), encoding='utf-8')) if os.path.exists(os.path.join(W, 'pages_meta.json')) else {}
    os.makedirs(os.path.join(T, 'gold'), exist_ok=True)
    nl = 0
    with open(os.path.join(T, f'{slug}.lines.jsonl'), 'w', encoding='utf-8') as f:
        for k in pages_in(os.path.join(W, 'pages')):
            L = [l.strip() for l in open(os.path.join(W, 'pages', f'n{k}.txt'), encoding='utf-8') if l.strip() and l.strip() != '|SPLIT|']
            src = ['agreed'] * len(L); doubt = [False] * len(L)
            mf = os.path.join(W, 'merged', f'n{k}.txt'); df = os.path.join(W, 'decisions', f'n{k}.json')
            if os.path.exists(mf) and os.path.exists(df):
                ML = [l for l in open(mf, encoding='utf-8') if l.strip()]
                dec = json.load(open(df, encoding='utf-8'))['decisions']; it = iter(dec)
                for i, l in enumerate(ML[:len(src)]):
                    for _ in SN.D_RE.finditer(l):
                        x = next(it, {}); doubt[i] = doubt[i] or not x.get('sure', True); src[i] = 'escalated' if x.get('escalated') or src[i] == 'escalated' else 'decided'
            boxes = [None] * len(L); conf = [False] * len(L)
            ip = os.path.join(repo, 'ocr', 'cache', slug, 'img', f'n{k}.jpg')
            if os.path.exists(ip):
                from PIL import Image
                pim = Image.open(ip); cut = linecut.boxes(pim, len(L), linecut.thin(L)) if st.get('columns', 1) == 1 and '|SPLIT|' not in open(os.path.join(W, 'pages', f'n{k}.txt'), encoding='utf-8').read() else None
                rows = None if cut else SN.rows_from_ink(pim.convert('L'))[0]
                if cut: boxes = [list(b) for b in cut[0]]; conf = [x >= .5 for x in cut[1]]
                elif rows:
                    am = SN.align(rows, L)
                    for i, r in enumerate(am):
                        R = rows[r]; boxes[i] = [int(min(b[0] for b in R)), int(min(b[1] for b in R)), int(max(b[2] for b in R)), int(max(b[3] for b in R))]
                        conf[i] = len(R) == len(L[i].split()) and st.get('columns', 1) == 1   # two columns: the boxes are only a guess for now
            for i, t in enumerate(L):
                f.write(json.dumps({'archive_id': aid, 'page': k, 'line': i, 'text': t, 'box': boxes[i], 'box_confident': conf[i],
                                    'image_url': f'https://archive.org/download/{aid}/page/n{k}_w2400.jpg', 'source': src[i], 'doubtful': doubt[i], 'mask_words': [w for w, x in enumerate(t.split()) if CHANGED.search(x)],
                                    'print': meta.get(str(k), {}).get('print', 'square')}, ensure_ascii=False) + '\n'); nl += 1
    nr = 0
    with open(os.path.join(T, f'{slug}.readers.jsonl'), 'w', encoding='utf-8') as f:
        for k in pages_in(os.path.join(W, 'readerA')):
            b = os.path.join(W, 'readerB', f'n{k}.txt')
            f.write(json.dumps({'archive_id': aid, 'page': k, 'a': open(os.path.join(W, 'readerA', f'n{k}.txt'), encoding='utf-8').read(),
                                'b': open(b, encoding='utf-8').read() if os.path.exists(b) else None,
                                'a_model': st.get('pages', {}).get(str(k), {}).get('readA_model', 'opus/low'), 'b_model': st.get('pages', {}).get(str(k), {}).get('readB_model', 'opus/medium')}, ensure_ascii=False) + '\n'); nr += 1
    ng = 0
    gd = os.path.join(W, 'gold')
    if os.path.isdir(gd):
        with open(os.path.join(T, 'gold', f'{slug}.jsonl'), 'w', encoding='utf-8') as f:
            for k in pages_in(gd):
                fin = os.path.join(W, 'pages', f'n{k}.txt')
                f.write(json.dumps({'archive_id': aid, 'page': k, 'gold_read': open(os.path.join(gd, f'n{k}.txt'), encoding='utf-8').read(),
                                    'final': open(fin, encoding='utf-8').read() if os.path.exists(fin) else None}, ensure_ascii=False) + '\n'); ng += 1
    print(f'{slug}: {nl} lines, {nr} reader pages, {ng} gold pages')

if __name__ == '__main__':
    a = sys.argv[1:]; repo = REPO
    if '--repo' in a: i = a.index('--repo'); repo = a[i + 1]; del a[i:i + 2]
    main(a[0], repo)
