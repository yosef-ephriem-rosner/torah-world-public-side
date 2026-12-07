#!/usr/bin/env python3
"""Probe the rights status of a Hebrew Wikisource work: prints the main page wikitext head, templates used (permission/copyright), and the page-history size.
Usage: license_probe.py "חשוקי חמד" "חבל נחלתו"   (run in Actions; Wikimedia blocks the sandbox)"""
import json, re, sys, time, urllib.parse, urllib.request
API = 'https://he.wikisource.org/w/api.php'; UA = {'user-agent': 'TorahWorldBot/1.0 (nonprofit; license check)'}
def get(**p):
    p['format'] = 'json'; time.sleep(0.4); return json.load(urllib.request.urlopen(urllib.request.Request(API + '?' + urllib.parse.urlencode(p), headers=UA), timeout=60))
for name in sys.argv[1:]:
    print('=' * 70, name)
    mem = get(action='query', list='categorymembers', cmtitle='קטגוריה:' + name, cmlimit=15, cmnamespace=0)['query']['categorymembers']
    print('sample pages:', [m['title'] for m in mem][:8])
    for t in [name] + [m['title'] for m in mem][:3]:
        r = get(action='query', prop='revisions|templates|categories', titles=t, rvprop='content', rvslots='main', tllimit=60, cllimit=60)
        for p in r['query']['pages'].values():
            rv = (p.get('revisions') or [{}])[0].get('slots', {}).get('main', {}).get('*', '')
            print('--', t, '| templates:', [x['title'] for x in p.get('templates', [])][:25]); print('   categories:', [c['title'] for c in p.get('categories', [])][:15])
            for m in re.finditer(r'[^\n]*(רשות|היתר|זכויות יוצרים|רישיון|הסכמה|פורסם ברשות|copyright|permission|CC)[^\n]*', rv, re.I): print('   >>', m.group(0)[:300])
    for t in ['ויקיטקסט:' + name, 'מחבר:' + name]:
        r = get(action='query', prop='revisions', titles=t, rvprop='content', rvslots='main')
        for p in r['query']['pages'].values():
            rv = (p.get('revisions') or [{}])[0].get('slots', {}).get('main', {}).get('*', '')
            if rv: print('-- project page', t, ':', rv[:1200])
