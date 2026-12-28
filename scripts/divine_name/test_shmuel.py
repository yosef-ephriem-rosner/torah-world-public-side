"""The name Shmuel (vowelled, with trope, with prefixes) must stay as it is in names.py, and repair_words.py must put the alef back."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names as N; keep = N.rewrite
import repair_words as R
A, K, L = chr(N.ALEF), chr(N.KUF), chr(N.LAMED); S = '\u05e9\u05c1\u05b0\u05de\u05d5\u05bc'
for pre in ('', '\u05d0\u05b6\u05dc\u05be', '\u05dc\u05b4', '\u05d5\u05bc', '\u05d5\u05bc\u05dc\u05b4', '\u05db\u05bc\u05b4'):
    for mid in ('\u05b5', '\u05b5\u0591', '\u05b5\u05bd', '\u0596\u05b5'):
        for end in ('', '\u0592', ':', ' \u05d0\u05b6\u05ea'):
            w = pre + S + A + mid + L + end; assert keep(w)[0] == w; bad = pre + S + K + mid + L + end; assert R.rewrite(bad)[0] == w and R.verify(bad, w)
for w in ('\u05e9\u05de\u05d5' + K + L, '\u05e9\u05b6\u05de\u05bc\u05d5\u05bc' + K + '\u05b8' + L): assert R.rewrite(w)[0] == w      # "she-mukal" is a real word and stays
for w in ('\u05e9\u05b0\u05c1\u05de\u05d5', '\u05dc\u05b0\u05de\u05d5', '\u05e9\u05b0\u05c1\u05d1\u05d5'): assert keep(w + '\u05d0\u05b5\u05dc')[0] == w + '\u05d0\u05b5\u05dc'   # no dot in the vav (Yerushalmi)
print('ok')
