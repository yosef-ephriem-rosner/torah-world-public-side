"""The finders of lead_check.py find what they should and leave ordinary text alone. Usage: python3 scripts/replacement/lead/test_lead_check.py"""
import os, sys, tempfile, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lead_check as L
hit = lambda s: [n for n, r in L.PRIVATE if r.search(s)]
assert hit('write to some' + 'body@' + 'gmail.com') == ['mail address'] and hit('call 05' + '0-1234567') == ['mobile number'] and hit('gh' + 'p_' + 'a' * 30) == ['key']
assert not hit('noreply@anthropic.com') and not hit('sections/20261228050123456.json') and not hit('0500 to 0530')
K, S, B, SH, M, V, LM, T = '\u05e7', '\u05e9', '\u05d1', '\u05b0', '\u05de', '\u05d5\u05bc', '\u05dc', '\u05b5'
for w in (S + SH + M + V, LM + SH + M + V, S + SH + B + V): assert L.QOF_NAMES.search(w + K + T + LM) and not L.QOF_NAMES.search(w + '\u05d0' + T + LM)
assert not L.QOF_NAMES.search('\u05e9\u05de\u05d5\u05e7\u05dc')   # without vowels it can be the real word "she-mukal"
d = tempfile.mkdtemp(); old = L.git
open(os.path.join(d, 'a.json'), 'w').write('{bad'); open(os.path.join(d, 'b.py'), 'w').write('def x(:'); L.git = lambda *a, **k: ''
r = L.scan(d, ['a.json', 'b.py', '.github/workflows/x.yml']); L.git = old
assert len(r) == 3 and 'no valid JSON' in r[0] and 'b.py' in r[1] and 'workflow' in r[2], r
print('ok')
