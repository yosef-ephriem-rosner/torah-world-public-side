#!/usr/bin/env python3
"""Is every live sefer in the license ledger? Prints the missing ones; exit 1 when there are any (then run build_ledger.py). Part of every import: docs/SOURCE_ONBOARDING.md."""
import csv, json, os, sys, urllib.request
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'ledger', 'ledger.csv'); have = {r['book_id'] for r in csv.DictReader(open(L, encoding='utf-8')) if r['license']}
B = json.load(urllib.request.urlopen(urllib.request.Request('https://torah-world.yosefrosner39.workers.dev/api/catalog', headers={'User-Agent': 'tw-ledger'}), timeout=60))['books']
miss = [b['id'] for b in B if b['id'] not in have]; none = [b['id'] for b in B if not b.get('base_license')]
print(len(B), 'live seforim;', len(miss), 'not in the ledger', miss[:15], ';', len(none), 'without a license label', none[:15]); sys.exit(1 if miss or none else 0)
