"""Offline tests for the license detector. Run: python3 -m unittest tests/test_source_license.py"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts', 'sources'))
import check_license as C, net
def page(t): return C.verdict_page(C.find(net.to_text(t)))[:3]
LONG = 'A digital edition of the Mishnah which I transcribed by hand from a 1546 printing. ' * 4
class T(unittest.TestCase):
    def v(self, t, want, lic=None):
        r = page(t); self.assertEqual(r[0], want, r)
        if lic: self.assertEqual(r[2], lic)
    def test_open(self):
        self.v('<p>All texts on this site are licensed <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">like this</a></p>', 'ALLOWED', 'CC-BY-NC-SA')
        self.v('<p>Our books are released under CC BY-SA 4.0.</p>', 'ALLOWED', 'CC-BY-SA')
        self.v('The digitized books are in the public domain.', 'ALLOWED', 'PD')
        self.v('Die Digitalisate stehen unter Public Domain Mark 1.0.', 'ALLOWED', 'PD')
        self.v('The texts are under a Creative Commons Attribution-NonCommercial 4.0 International license', 'ALLOWED', 'CC-BY-NC')
    def test_nd(self):
        self.v('All texts: CC BY-NC-ND 4.0', 'NOT_ALLOWED', 'CC-BY-NC-ND')
        self.v('Images are licensed <a href="http://creativecommons.org/licenses/by-nd/3.0/">CC</a>', 'NOT_ALLOWED', 'CC-BY-ND')
        self.v('Texts are under the Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International license', 'NOT_ALLOWED')
    def test_denied(self):
        self.v('© 2024 כל הזכויות שמורות', 'NOT_ALLOWED', 'ARR')
        self.v('All texts on this site are free to use for private study.', 'NOT_ALLOWED', 'PRIVATE')
        self.v('לשימוש אישי בלבד', 'NOT_ALLOWED', 'PRIVATE')
        self.v('Copyright 2020 Foo. All Rights Reserved.', 'NOT_ALLOWED', 'ARR')
    def test_ask(self):
        self.v('Our texts are CC BY 4.0.<p>All rights reserved.</p>', 'ASK')
        self.v('These books are not in the public domain.', 'ASK')
        self.v('The metadata is available under CC0.', 'ASK')
        self.v('The source code is released under CC0.', 'ASK')
        self.v('Welcome to our library of seforim. Download free!', 'ASK')
        self.v('Images may be used for non-commercial purposes.', 'ASK')
        self.v('<a href="http://rightsstatements.org/vocab/NoC-NC/1.0/">book image rights</a>', 'ASK')
        self.v('Photo by X, CC BY 2.0', 'ASK')
    def test_repo(self):
        r = C.verdict_repo
        self.assertEqual(r('MIT', 'MIT License Permission is hereby granted, free of charge', LONG)[0], 'ASK')
        self.assertEqual(r('CC-BY-4.0', '', LONG + 'Texts were taken from Sefaria.')[0], 'ASK')
        self.assertEqual(r('CC0-1.0', '', LONG)[0], 'ALLOWED')
        self.assertEqual(r('CC0-1.0', '', 'short')[0], 'ASK')
        self.assertEqual(r('CC0-1.0', '', 'The whole Mishnah in one JSON file, very easy to use. ' * 6)[0], 'ASK')  # origin not told
        self.assertEqual(r('cc-by-nc-nd-4.0', '', LONG)[0], 'NOT_ALLOWED')
        self.assertEqual(r('MIT', '', LONG + '\nThe code is MIT. The texts are licensed under CC BY-SA 4.0.')[2], 'CC-BY-SA')
        self.assertEqual(r('CC-BY-4.0', '', LONG + 'Each text has its own license.')[0], 'ASK')
        self.assertEqual(r(None, '', LONG)[0], 'ASK')
    def test_items(self):
        pd, nd = 'http://creativecommons.org/publicdomain/mark/1.0/', 'https://creativecommons.org/licenses/by-nd/4.0/'
        self.assertEqual(C.verdict_items([pd] * 5, 5)[0], 'ALLOWED')
        self.assertEqual(C.verdict_items([nd] * 5, 5)[0], 'NOT_ALLOWED')
        self.assertEqual(C.verdict_items([pd] + [''] * 4, 5)[0], 'ASK')
if __name__ == '__main__': unittest.main()
