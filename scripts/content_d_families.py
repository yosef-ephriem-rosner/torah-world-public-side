"""Content session D: families for the remaining allowed titles (docs/content_d/titles.json, produced by scripts/audit_licenses.py).
Same shape as scripts/content_c_families.py; families are named cc-d-<cat>-<group> (the `cc-` prefix keeps the catalog rebuild in import_more_b.py working)."""
import json, os
def register(FAMILIES):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'content_d', 'titles.json')
    if not os.path.exists(p): return
    T = json.load(open(p)); groups = {}
    for t, k in T.items(): groups.setdefault((k['cat'], k['cat_en'], k['group'], tuple(k['sw'])), []).append(t)
    for (cat, cat_en, group, sw), titles in groups.items():
        ts = set(titles)
        FAMILIES[f'cc-d-{cat}-{group.lower().replace(" ", "-")}'.replace('(', '').replace(')', '')] = dict(
            cat=cat, cat_en=cat_en, group=group, sw=sw, pref=[], sel=(lambda t, c, ts=ts: t in ts))
