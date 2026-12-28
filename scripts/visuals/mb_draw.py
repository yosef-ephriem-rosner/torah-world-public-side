"""Drawings for Mishnah Berurah 453-455 (own work, CC0). No measures: the sources give none."""
from vlib import *
def P(d, cls='ln', w=2, extra=''): return f'<path class="{cls}" stroke-width="{w}" fill="none" d="{d}" {extra}/>'
def water(x, y, w, h): return f'<rect class="a" opacity=".35" x="{x}" y="{y}" width="{w}" height="{h}"/>' + P(f'M{x} {y}H{x+w}', 'sa', 2)
def sun(x, y, r=17):
    from math import cos, sin, pi
    return f'<circle class="b" cx="{x}" cy="{y}" r="{r}"/>' + ''.join(P(f'M{x+(r+4)*cos(k*pi/4):.1f} {y+(r+4)*sin(k*pi/4):.1f}L{x+(r+11)*cos(k*pi/4):.1f} {y+(r+11)*sin(k*pi/4):.1f}', 'sb', 3) for k in range(8))
def heat(x1, y1, x2, y2): return P(f'M{x1} {y1}L{x2} {y2}', 'se', 3, 'stroke-dasharray="6 5"')
def well(x, gy, h=80, w=44): return P(f'M{x} {gy-14}V{gy+h}M{x+w} {gy-14}V{gy+h}', 'ln', 4) + water(x + 2, gy + h * .45, w - 4, h * .55)
def ground(gy, W, gaps):
    d, x = '', 6
    for a, b in gaps: d += f'M{x} {gy}H{a}'; x = b
    return P(d + f'M{x} {gy}H{W-6}', 'ln', 3)
# ---- why the wells are warm in Nisan
g = 170
SUN1 = svg('mb-shemesh-rashi.svg', 400, 290, P(f'M30 {g-6}Q200 60 370 {g-6}', 'sb', 2, 'stroke-dasharray="3 6"') + sun(318, 128) + ground(g, 400, [(178, 222)]) + well(178, g) + heat(296, 146, 228, 196) + X(110, 60, 'דרך החמה בימות הגשמים', 'the way of the sun in the rainy season', 14, 'b') + X(110, 80, 'בשיפולי הרקיע, סמוך לארץ', 'low in the sky, near the earth', 14, 'b') + X(200, 278, 'מעיין או באר', 'spring or well', 14, 'a'))
g2 = 70
SUN2 = svg('mb-shemesh-reem.svg', 400, 290, f'<rect class="m" opacity=".1" x="0" y="0" width="400" height="{g2}"/>' + ground(g2, 400, [(178, 222)]) + well(178, g2) + sun(200, 226) + heat(200, 194, 200, 158) + X(80, 36, 'לילה', 'night', 16, '', 'middle', 700) + X(84, 222, 'החמה מהלכת', 'the sun goes', 14, 'b') + X(84, 241, 'למטה מן הקרקע', 'below the earth', 14, 'b') + X(300, 130, 'מעיין או באר', 'spring or well', 14, 'a'))
# ---- well, cistern and the others
def pit(name, body): return svg(name, 300, 200, ground(52, 300, [(90, 210)]) + body)
wall = lambda bottom=True, top=True: P('M90 40V' + ('166H210' if bottom else '166M210 166') + 'V40', 'ln', 9) + (P('M82 40H218', 'ln', 9) if top else '')
arrows = ''.join(P(f'M{x} 194V172M{x-5} 178L{x} 171L{x+5} 178', 'sa', 3) for x in (120, 150, 180))
side = P('M60 120H86M80 115L87 120L80 125M240 120H214M220 115L213 120L220 125', 'sa', 3)
BOR = {'beer': pit('mb-bor-beer.svg', P('M90 40V166M210 40V166', 'ln', 3) + water(92, 104, 116, 62) + arrows + side),
 'cistern': pit('mb-bor-cisterna.svg', wall() + water(95, 104, 110, 57)),
 'maayan': pit('mb-bor-nove.svg', P('M90 40V166H112M128 166H142M158 166H172M188 166H210V40M82 40H218', 'ln', 9) + water(95, 104, 110, 57) + arrows + P('M8 84H100V100', 'sa', 6)),
 'pump': pit('mb-bor-pump.svg', wall(False) + water(95, 104, 110, 62) + arrows + P('M150 140V14H186V24', 'ln', 6)),
 'geshem': svg('mb-bor-geshem.svg', 300, 200, P('M90 96L104 176H196L210 96', 'ln', 5) + water(100, 134, 100, 38) + ''.join(P(f'M{x} {y}L{x-5} {y+18}', 'sa', 3) for x, y in ((100, 14), (130, 34), (160, 12), (190, 36), (218, 16), (115, 62), (150, 66), (182, 72))))}
