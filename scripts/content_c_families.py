"""Content session C: families for extra works (see docs/content_c/titles.json, produced by the license audit)."""
import json, os
def register(FAMILIES):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'content_c', 'titles.json')
    if not os.path.exists(p): return
    T = json.load(open(p)); groups = {}
    for t, k in T.items(): groups.setdefault((k['cat'], k['cat_en'], k['group'], tuple(k['sw'])), []).append(t)
    for (cat, cat_en, group, sw), titles in groups.items():
        ts = set(titles)
        FAMILIES[f'cc-{cat}-{group.lower().replace(" ", "-")}'.replace('(', '').replace(')', '')] = dict(
            cat=cat, cat_en=cat_en, group=group, sw=sw, pref=[], sel=(lambda t, c, ts=ts: t in ts))
