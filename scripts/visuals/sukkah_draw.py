"""Drawings for Sukkah 40a-46b (own work, CC0). Measures only from the sources named in make_sukkah.py."""
from math import atan2, cos, sin, degrees
from vlib import *
def P(d, cls='ln', w=2, extra=''): return f'<path class="{cls}" stroke-width="{w}" fill="none" d="{d}" {extra}/>'
def R(x, y, w, h, cls='bx', sw=2, rx=6): return f'<rect class="{cls}" stroke-width="{sw}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
def leaf(x, y, ang, n=26, cls='c'): return f'<path class="{cls}" transform="translate({x} {y}) rotate({ang})" d="M0 0C{n*.3} {-n*.2} {n*.7} {-n*.18} {n} 0C{n*.7} {n*.18} {n*.3} {n*.2} 0 0Z"/>'

# ---- sheviis: what holds the kedushah after every purchase
def chain(lang):
    he = lang == 'he'; W, cw = 400, 76; items = [('פרי', 'fruit'), ('בשר', 'meat'), ('דגים', 'fish'), ('יין', 'wine'), ('שמן', 'oil')]
    steps = [('בתחילה', 'At the start'), ('לקח בפרי בשר', 'He bought meat for the fruit'), ('לקח בבשר דגים', 'He bought fish for the meat'), ('לקח בדגים יין', 'He bought wine for the fish'), ('לקח ביין שמן', 'He bought oil for the wine')]
    x = lambda i: (W - 14 - (i + 1) * cw) if he else 10 + i * cw; b = ''
    b += R(x(0) + 26, 8, 20, 16, 'bx sa', 3, 4) + X(284 if he else 122, 22, 'קדושת שביעית', 'kedushas sheviis', 14)
    b += R(x(0) + 26, 32, 20, 16, 'bx', 1, 4) + X(306 if he else 90, 46, 'חולין', 'chullin', 14)
    for k, s in enumerate(steps):
        y = 74 + k * 82; b += X(200, y, s[0], s[1], 15, 'm', 'middle', 700)
        for i in range(k + 1):
            on = i in (0, k); b += R(x(i) + 4, y + 12, cw - 8, 36, 'bx sa' if on else 'bx', 3 if on else 1) + X(x(i) + cw / 2, y + 36, *items[i], 16, 'a' if on else 'm', 'middle', 700 if on else 400)
    return svg(f'suk-sheviis-{lang}.svg', W, 74 + 5 * 82 - 10, b)
CHAIN = {'he': chain('he'), 'en': chain('en')}

# ---- the altar in section; unit = one amah (Rashi) or one tefach (Rambam)
def altar(name, u, steps, horn, top, texts, branch=None, extra=''):
    """steps: (height, setback) from below"""
    x0, H = 132, int(top * u + 62); gy = H - 34; px = lambda a: round(x0 + a * u, 1); py = lambda a: round(gy - a * u, 1); right = 392; x = y = 0; d = f'M{px(0)} {py(0)}'
    for h, s in steps: y += h; d += f'V{py(y)}'; x += s; d += f'H{px(x)}'
    d += f'H{right}V{py(0)}Z'; b = f'<path class="bx" stroke-width="2" d="{d}"/>' + P(f'M4 {gy}H396', 'ln', 2)
    b += f'<rect class="bx" stroke-width="1.5" stroke-dasharray="5 4" x="{px(x)}" y="{py(y + horn[1])}" width="{horn[0] * u}" height="{horn[1] * u}"/>'
    for a, he, en, cls in texts: b += X((px(x) + right) / 2 + 14, py(a) + 5, he, en, 13.5, cls)
    if branch:
        foot, bend, tip = branch; b += P(f'M{px(foot[0])} {py(foot[1])}L{px(bend[0])} {py(bend[1])}Q{px(bend[0] + .15)} {py(bend[1] + .45)} {px(tip[0])} {py(tip[1])}', 'sc', 4)
        for k in range(1, 12):
            t = k / 12; lx, ly = foot[0] + (bend[0] - foot[0]) * t, foot[1] + (bend[1] - foot[1]) * t; b += leaf(px(lx), py(ly), -115 if k % 2 else -50, 20)
        b += leaf(px(tip[0]), py(tip[1]), 25, 18)
    return svg(name, 400, H, b + extra(px, py) if extra else b)
T3 = [(.5, 'יסוד: עולה 1, כונס 1', 'yesod: up 1, in 1', 'b'), (3.5, 'סובב: עולה 5, כונס 1', 'sovev: up 5, in 1', 'b'), (7.5, 'עולה 3, עד גג המזבח', 'up 3, to the top', 'b'), (9.6, 'קרן: 1', 'horn: 1', 'm')]
S3 = [(1, 1), (5, 1), (3, 0)]
def lab1(px, py): return X(66, py(9.9), 'למעלה מן הגג', 'above the top', 13, 'c') + X(66, py(9.3), 'יותר מ־2 אמות', 'over 2 amos', 13, 'c', 'middle', 700) + X(66, py(5.2), 'ערבה 11 אמה', 'aravah, 11 amos', 14, 'c', 'middle', 700) + X(66, py(1.2), 'עומדת על היסוד', 'stands on the yesod', 13, 'm') + X(200, py(-.9), 'רצפת העזרה', 'floor of the Azarah', 13, 'm')
def lab2(px, py): return X(62, py(9.9), 'למעלה מן הגג', 'above the top', 13, 'e') + X(62, py(9.3), 'פחות מ־2 אמות', 'under 2 amos', 13, 'e', 'middle', 700) + X(62, py(5.2), 'ערבה 11 אמה', 'aravah, 11 amos', 14, 'c', 'middle', 700) + X(62, py(1.2), 'עומדת על הארץ', 'stands on the floor', 13, 'm') + X(200, py(-.9), 'רצפת העזרה', 'floor of the Azarah', 13, 'm')
# the length of the drawn branch is 11 in both: foot -> bend -> tip
ALTAR1 = altar('suk-mizbeach-yesod.svg', 27, S3, (1, 1), 11.4, T3, ((0.05, 1), (1.93, 10.7), (2.95, 10.5)), lab1)
ALTAR2 = altar('suk-mizbeach-aretz.svg', 27, S3, (1, 1), 11.4, T3, ((-0.2, 0), (1.75, 9.85), (2.7, 9.12)), lab2)
def lab3(px, py): return X(64, py(29), 'הכול 58 טפח', '58 tefachim in all', 14, '', 'middle', 700) + X(64, py(24.5), 'עם הקרנות', 'with the horns', 13, 'm') + X(200, py(-4.4), 'רצפת העזרה', 'floor of the Azarah', 13, 'm')
ALTAR3 = altar('suk-mizbeach-rambam.svg', 5.3, [(5, 5), (30, 5), (18, 0)], (6, 5), 60, [(2.5, 'יסוד: עולה 5, כונס 5', 'yesod: up 5, in 5', 'b'), (20, 'סובב: עולה 30, כונס 5', 'sovev: up 30, in 5', 'b'), (44, 'עולה 18, מקום המערכה', 'up 18, place of the fire', 'b'), (55.5, 'קרן: 5', 'horn: 5', 'm')], None, lab3)

# ---- plan: the way round the altar
b = R(60, 10, 280, 54, 'bx', 2, 2) + X(200, 43, 'האולם', 'the Ulam', 17, '', 'middle', 700)
b += '<rect x="60" y="66" width="280" height="92" class="e" opacity=".16"/>' + X(200, 92, 'בין האולם ולמזבח', 'between the Ulam and the altar', 14, 'e', 'middle', 700) + X(200, 111, 'ישראל אינו נכנס לכאן', 'a Yisrael does not go in here', 13, 'e')
b += R(130, 160, 140, 140, 'bx', 2, 2) + X(200, 236, 'המזבח', 'the altar', 17, '', 'middle', 700) + f'<rect x="100" y="128" width="200" height="200" rx="26" class="sc" fill="none" stroke-width="4" stroke-dasharray="10 7"/>'
b += X(200, 352, 'דרך ההקפה', 'the way round', 15, 'c', 'middle', 700) + X(200, 376, 'בלי מידות; הכבש לא צויר', 'no measures; the ramp is not drawn', 13, 'm')
PLAN = svg('suk-hakafos.svg', 400, 388, b)

# ---- shiur of the aravah
def twig(x, y0, y1, leaves, tilt=0):
    b = P(f'M{x} {y0}L{x + tilt} {y1}', 'sb', 4); n = len(leaves)
    for k, s in enumerate(leaves):
        if not s: continue
        t = (k + 1) / (n + .6); b += leaf(round(x + tilt * t, 1), round(y0 + (y1 - y0) * t, 1), -40 if s > 0 else -140, 34)
    return b
L7 = [1, -1, 1, -1, 1]
A1 = svg('suk-aravah-rashi.svg', 300, 210, twig(60, 195, 30, L7) + twig(150, 195, 30, L7) + twig(240, 195, 30, L7))
A2 = svg('suk-aravah-tosafos.svg', 300, 210, P('M150 200V140', 'sb', 6) + twig(150, 142, 20, L7) + twig(150, 142, 40, L7, -85) + twig(150, 142, 40, L7, 85))
A3 = svg('suk-aravah-echad.svg', 300, 210, twig(150, 195, 30, [0, 1]))

# ---- two kinds of digging under an olive tree
def tree(x, gy):
    return f'<path class="b" d="M{x-9} {gy}C{x-5} {gy-40} {x-8} {gy-60} {x-6} {gy-84}H{x+6}C{x+8} {gy-60} {x+5} {gy-40} {x+9} {gy}Z"/>' + ''.join(f'<ellipse class="c" cx="{x+dx}" cy="{gy-dy}" rx="{rx}" ry="{ry}" opacity=".85"/>' for dx, dy, rx, ry in ((-30, 98, 34, 22), (30, 98, 34, 22), (0, 118, 40, 26)))
def roots(x, gy): return ''.join(P(f'M{x} {gy-4}Q{x+dx*.4} {gy+dy*.3} {x+dx} {gy+dy}', 'sb', 5) for dx, dy in ((-52, 34), (-26, 52), (4, 60), (30, 50), (54, 32)))
def panel(y, kind):
    x, gy = 200, y + 172; b = tree(x, gy)
    if kind == 1:
        b += P(f'M10 {gy}H120Q{x} {gy+92} 280 {gy}H390', 'ln', 3) + roots(x, gy)
        for sx in (128, 272): b += P(f'M{sx} {gy-44}V{gy-6}M{sx-8} {gy-16}L{sx} {gy-5}L{sx+8} {gy-16}', 'sa', 3)
        b += X(62, gy - 46, 'עפר לכיסוי', 'earth to cover', 13, 'a') + X(62, gy + 24, 'שורשים גלויים', 'bare roots', 13, 'm')
    else:
        b += P(f'M10 {gy}H390', 'ln', 3) + roots(x, gy)
        for k in range(46): b += f'<circle class="m" cx="{118 + (k * 37) % 166}" cy="{gy + 5 + (k * 13) % 22}" r="2"/>'
        b += P(f'M330 {gy-70}L286 {gy-6}', 'sb', 5) + P(f'M286 {gy-6}L268 {gy+10}M286 {gy-6}L280 {gy+16}', 'se', 5) + X(62, gy + 24, 'עפר תחוח', 'loose earth', 13, 'm')
    return b
D1 = svg('suk-kishkush-stimah.svg', 400, 244, panel(0, 1)); D2 = svg('suk-kishkush-ibuy.svg', 400, 244, panel(0, 2))
if __name__ == '__main__':
    from math import hypot
    for f, bd, t in (((0.05, 1), (1.93, 10.7), (2.95, 10.5)), ((-0.2, 0), (1.75, 9.85), (2.7, 9.12))): print('length', round(hypot(bd[0]-f[0], bd[1]-f[1]) + hypot(t[0]-bd[0], t[1]-bd[1]), 2), 'x at 6:', round(f[0] + (bd[0]-f[0]) * (6-f[1]) / (bd[1]-f[1]), 2))
