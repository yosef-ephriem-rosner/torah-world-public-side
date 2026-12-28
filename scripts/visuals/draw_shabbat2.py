"""Draws the diagrams and the overview chart of Bameh Madlikin as SVG. Own drawings, no outside material."""
import os, html
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'public/visuals/img/')
F = 'font-family="\'Frank Ruhl Libre\',\'Noto Serif Hebrew\',\'David\',\'Times New Roman\',serif"'
def T(x, y, s, size=22, anchor='middle', fill='#2b2118', weight='400', rtl=None):
    if rtl is None: rtl = any('\u0590' <= c <= '\u05ff' for c in s)
    # with direction rtl, "start" is the right side
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}"' + (' direction="rtl"' if rtl else '') + f'>{html.escape(s)}</text>'
def svg(name, w, h, body, title):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" {F}><title>{html.escape(title)}</title><rect width="{w}" height="{h}" fill="#fbf7ee"/>{body}</svg>'
    open(OUT + name, 'w', encoding='utf8').write(s); print(name, len(s.encode()))
CLAY, CLAYD, OIL, WICK = '#c98f5f', '#8a5a34', '#e3b532', '#f4efe2'
FL = lambda x, y, k=1: f'<path d="M{x} {y} c{-13*k} {-14*k} {-6*k} {-26*k} 0 {-42*k} c{6*k} {16*k} {13*k} {28*k} 0 {42*k}z" fill="#f08a24"/><path d="M{x} {y} c{-6*k} {-8*k} {-3*k} {-14*k} 0 {-22*k} c{3*k} {8*k} {6*k} {14*k} 0 {22*k}z" fill="#ffe27a"/>'
def lamp(x, y, oil=True, flame=True):
    """cut-open clay lamp, mouth on the right; x,y = left end of the body on the table"""
    s = f'<path d="M{x} {y-60} Q{x+4} {y} {x+60} {y} L{x+150} {y} Q{x+185} {y-4} {x+235} {y-52} L{x+215} {y-62} Q{x+180} {y-34} {x+150} {y-34} Q{x+140} {y-34} {x+140} {y-62} L{x+124} {y-62} Q{x+120} {y-16} {x+70} {y-16} Q{x+20} {y-16} {x+18} {y-60}z" fill="{CLAY}" stroke="{CLAYD}" stroke-width="3"/>'
    return s
def simple_lamp(x, y, oil=None, wick=True):
    """section of an open clay lamp with a spout on the right"""
    s = f'<path d="M{x} {y-62} Q{x} {y} {x+60} {y} H{x+130} Q{x+185} {y} {x+222} {y-66} L{x+204} {y-74} Q{x+168} {y-18} {x+128} {y-18} H{x+64} Q{x+20} {y-18} {x+20} {y-62} Z" fill="{CLAY}" stroke="{CLAYD}" stroke-width="3" stroke-linejoin="round"/>'
    if oil: s = f'<path d="M{x+21} {y-oil} Q{x+24} {y-18} {x+64} {y-18} H{x+128} Q{x+160} {y-18} {x+128+oil} {y-oil} Z" fill="{OIL}"/>' + s
    return s
AR = '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="#5a4632"/></marker></defs>'
def line(x1, y1, x2, y2): return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#5a4632" stroke-width="2" fill="none" marker-end="url(#a)"/>'
def label(x, y, he, en, size=24):
    return T(x, y, he, size, weight='700') + T(x, y + 22, en, 17, fill='#5a4632')

# 1. the eggshell over the mouth of the lamp
b = AR + '<path d="M40 430 H680" stroke="#8a7a63" stroke-width="3"/>'
b += simple_lamp(190, 428, 44)
b += f'<path d="M300 408 Q350 402 392 362" stroke="{WICK}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M300 408 Q350 402 392 362" stroke="#b8ab90" stroke-width="1.5" fill="none" stroke-dasharray="4 5"/>' + FL(405, 354)
b += '<ellipse cx="356" cy="212" rx="50" ry="66" fill="#fdf8ec" stroke="#a08c6c" stroke-width="3"/><path d="M309 196 Q356 206 403 196 Q408 236 392 254 Q372 278 356 278 Q340 278 320 254 Q304 236 309 196z" fill="' + OIL + '" opacity=".85"/>'
b += '<circle cx="356" cy="278" r="4" fill="#2b2118"/>' + ''.join(f'<path d="M356 {y} q-6 10 0 14 q6 -4 0 -14z" fill="{OIL}" stroke="#a07c14" stroke-width="1"/>' for y in (292, 320, 348))
b += label(560, 200, 'שפופרת של ביצה', 'eggshell full of oil') + line(470, 200, 412, 205)
b += label(560, 300, 'שמן מנטף', 'oil drips, drop by drop') + line(468, 298, 370, 322)
b += label(92, 320, 'הנר', 'the clay lamp') + line(112, 350, 190, 380)
b += label(565, 395, 'פי הנר והפתילה', 'mouth of the lamp, wick') + line(475, 385, 424, 366)
b += T(360, 48, 'שפופרת של ביצה על פי הנר', 32, weight='700') + T(360, 78, 'The eggshell over the mouth of the lamp (Mishnah Shabbos 2:4)', 19, fill='#5a4632')
b += T(360, 480, 'במשנה לא נאמר כיצד היא מוחזקת; לפי התפארת ישראל תולים אותה', 19, fill='#7a3b1e') + T(360, 504, 'The Mishnah does not say how it is held; Tiferes Yisrael: it is hung', 16, fill='#7a3b1e')
svg('ner-shefoferet.svg', 720, 520, b, 'שפופרת של ביצה על פי הנר')

# 2. the bowl beside the lamp
b = AR + '<path d="M40 380 H680" stroke="#8a7a63" stroke-width="3"/>'
b += simple_lamp(400, 378, 30)
b += f'<path d="M92 318 H290 Q276 366 238 372 H144 Q106 366 92 318z" fill="{OIL}"/><path d="M70 292 Q86 378 144 378 H238 Q296 378 312 292 L292 292 Q280 360 236 360 H146 Q102 360 90 292z" fill="{CLAY}" stroke="{CLAYD}" stroke-width="3" stroke-linejoin="round"/>'
b += f'<path d="M190 346 Q250 338 292 284 Q330 262 380 292 Q430 352 520 354 Q570 350 604 312" stroke="{WICK}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M190 346 Q250 338 292 284 Q330 262 380 292 Q430 352 520 354 Q570 350 604 312" stroke="#b8ab90" stroke-width="1.5" fill="none" stroke-dasharray="4 5"/>' + FL(616, 304)
b += label(150, 216, 'קערה מלאה שמן', 'bowl full of oil') + line(160, 246, 176, 286)
b += label(440, 160, 'ראש הפתילה בתוך הקערה, שואבת', 'the end of the wick in the bowl draws oil') + line(400, 192, 338, 264)
b += label(480, 424, 'הנר', 'the lamp') + label(180, 424, 'בצד הנר', 'beside the lamp')
b += T(360, 48, 'קערה בצד הנר', 32, weight='700') + T(360, 78, 'The bowl beside the lamp (Mishnah Shabbos 2:4)', 19, fill='#5a4632')
svg('ner-keara.svg', 720, 470, b, 'קערה בצד הנר')

# 3. the potter joined them
b = AR + '<path d="M40 430 H680" stroke="#8a7a63" stroke-width="3"/>'
b += simple_lamp(190, 428, 44)
b += f'<path d="M300 408 Q350 402 392 362" stroke="{WICK}" stroke-width="9" fill="none" stroke-linecap="round"/>' + FL(405, 354)
b += f'<path d="M318 206 H394 Q398 262 356 278 Q314 262 318 206z" fill="{OIL}"/><path d="M302 176 Q298 268 350 290 L362 290 Q414 268 410 176 L396 176 Q398 256 356 274 Q314 256 316 176z" fill="{CLAY}" stroke="{CLAYD}" stroke-width="3" stroke-linejoin="round"/>'
b += f'<path d="M306 236 Q214 250 190 372 L208 372 Q228 268 312 252z" fill="{CLAY}" stroke="{CLAYD}" stroke-width="3" stroke-linejoin="round"/>'
b += ''.join(f'<path d="M356 {y} q-6 10 0 14 q6 -4 0 -14z" fill="{OIL}" stroke="#a07c14" stroke-width="1"/>' for y in (300, 326, 350))
b += label(130, 230, 'מחובר', 'joined') + line(150, 262, 208, 290) + label(560, 220, 'שפופרת של חרס', 'vessel of clay') + line(478, 220, 418, 222)
b += T(360, 48, 'חברה היוצר מתחילה: כלי אחד', 32, weight='700') + T(360, 78, 'Joined by the potter from the start: one vessel, permitted (Mishnah Shabbos 2:4)', 18, fill='#5a4632')
b += T(360, 480, 'צורת החיבור לא נאמרה במשנה; כאן דוגמה אחת', 19, fill='#7a3b1e') + T(360, 504, 'The form of the joint is not stated; this is one example', 16, fill='#7a3b1e')
svg('ner-yotzer.svg', 720, 520, b, 'חברה היוצר מתחילה')

# 4. the wick made of a piece of cloth
def cloth(x, y, w):
    g = ''.join(f'<path d="M{x+i*w/12:.1f} {y} v{w} M{x} {y+i*w/12:.1f} h{w}" stroke="#cbbf9f" stroke-width="1.4"/>' for i in range(1, 12))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{w}" fill="#f7f1df" stroke="#9c8a66" stroke-width="3"/>' + g
def roll(x, y, burnt):
    s = f'<rect x="{x}" y="{y}" width="34" height="170" rx="16" fill="#f2ead3" stroke="#9c8a66" stroke-width="3"/>' + ''.join(f'<path d="M{x+3} {y+14+i*20} l28 14" stroke="#b9aa84" stroke-width="2.5"/>' for i in range(8))
    if burnt: s += f'<path d="M{x} {y+46} V{y+16} Q{x} {y} {x+17} {y} Q{x+34} {y} {x+34} {y+16} V{y+40} q-9 10 -17 2 q-9 12 -17 4z" fill="#3a2c22"/>'
    return s
b = AR + cloth(70, 150, 150) + T(145, 138, 'ג\' אצבעות', 20) + T(145, 332, 'ג\' על ג\' מצומצמות', 23, weight='700') + T(145, 356, 'exactly 3 × 3 fingers', 17, fill='#5a4632')
b += line(236, 226, 300, 226) + roll(335, 130, False) + T(352, 332, 'קיפלה', 26, weight='700') + T(352, 356, 'twisted into a wick (Rashi)', 17, fill='#5a4632')
b += line(410, 226, 500, 226) + roll(560, 130, True) + T(577, 332, 'הבהבה', 26, weight='700') + T(577, 356, 'singed in a flame (Rashi)', 17, fill='#5a4632')
b += '<rect x="250" y="376" width="205" height="80" rx="10" fill="#fff" stroke="#9c8a66"/>' + T(352, 404, 'כאן נחלקו', 22, weight='700', fill='#7a3b1e') + T(352, 426, 'רבי אליעזר ורבי עקיבא', 19) + T(352, 447, 'the dispute is about this one', 15, fill='#5a4632')
b += T(360, 48, 'פתילת הבגד', 32, weight='700') + T(360, 78, 'A wick made of cloth (Mishnah Shabbos 2:3)', 19, fill='#5a4632')
svg('ptilat-habeged.svg', 720, 480, b, 'פתילת הבגד שקיפלה ולא הבהבה')

# 5. overview chart, one file for each language. rows: (what, who / place, reason)
RED, GRN, YEL, HEAD = '#f8ddd3', '#dcebd2', '#f8edc6', '#4a3626'
HE = ('במה מדליקין: פתילות ושמנים לנר שבת', 'משנה שבת פרק ב, לפי הגמרא כ ע"ב - כט ע"ב', ('הדבר', 'הדין ומי אמרו', 'הטעם'), [
 ('H', 'פתילות'),
 (RED, ['לכש, חוסן, כלך,', 'פתילת האידן, פתילת המדבר,', 'ירוקה שעל פני המים'], ['אסור', '(משנה א)'], ['האור מסכסכת בהן:', 'האש קופצת ואינה נאחזת', '(רבה, כא ע"א)']),
 (RED, ['צמר, שער'], ['אסור', '(ברייתא, כ ע"ב)'], ['צמר מתכווץ,', 'שער נחרך']),
 (GRN, ['פשתן'], ['מותר', '(משנה ג)'], ['—']),
 (YEL, ['צמר גפן, קנבוס'], ['רש"י: אסור', 'תוספות: מותר (כז ע"ב)', 'שו"ע רסד, א: מותר'], ['רש"י: יוצאים מן העץ', 'תוספות: מיני זרע, לא עץ']),
 (YEL, ['פתילת הבגד', 'שקיפלה ולא הבהבה'], ['רבי אליעזר: אסור', 'רבי עקיבא: מותר (משנה ג)'], ['האם הקיפול מבטל', 'מתורת בגד (כח ע"ב);', 'רבא: אינה מחורכת (כט ע"א)']),
 ('H', 'שמנים'),
 (RED, ['זפת, שעווה, שמן קיק,', 'אליה'], ['אסור', '(משנה א)'], ['אינם נמשכים אחר הפתילה', '(רבה, כא ע"א)']),
 (YEL, ['חלב'], ['תנא קמא וחכמים: אסור', 'נחום המדי: מבושל מותר', 'רב: מהותך עם מעט שמן, מותר'], ['אינו נמשך; מהותך נמשך,', 'ואסרו משום שאינו מהותך', '(כא ע"א)']),
 (RED, ['שמן שריפה'], ['אסור', '(משנה א, ב)'], ['רבה: שמא יטה', 'רב חסדא: רק ביו"ט בערב שבת,', 'אין שורפין קדשים (כג ע"ב)']),
 (YEL, ['עטרן'], ['רבי ישמעאל: אסור', 'חכמים: מותר (משנה ב)', 'רמב"ם, שו"ע: אסור'], ['ריחו רע, שמא יניחנה ויצא', '(רבא, כה ע"ב)']),
 (YEL, ['שומשמין, אגוזים, צנונות,', 'דגים, פקועות, נפט'], ['חכמים: מותר', 'רבי טרפון: אסור (משנה ב)'], ['רבי טרפון:', 'רק שמן זית']),
 (GRN, ['שמן זית'], ['מותר לדברי הכל', 'שו"ע רסד, ו: מצוה מן המובחר'], ['—']),
 (RED, ['צרי (אפרסמון)'], ['רבי שמעון בן אלעזר: אסור', '(ברייתא, כה ע"ב)'], ['ריחו נודף, שמא יסתפק ממנו;', 'ועוד: הוא עף']),
 (RED, ['נפט לבן'], ['אסור גם בחול', '(ברייתא, כו ע"א)'], ['הוא עף: נדלק ומסוכן']),
])
EN = ('Bameh Madlikin: wicks and oils for the Shabbos lamp', 'Mishnah Shabbos chapter 2, as the Gemara explains it, 20b-29b', ('Material', 'Ruling, and whose', 'Reason'), [
 ('H', 'Wicks'),
 (RED, ['lechesh, chosen, kalach,', 'wick of idan, wick of the desert,', 'green growth on the water'], ['forbidden', '(mishnah 1)'], ['the fire jumps about on them', 'and does not take hold', '(Rabbah, 21a)']),
 (RED, ['wool, hair'], ['forbidden', '(baraisa, 20b)'], ['wool shrinks,', 'hair gets scorched']),
 (GRN, ['flax'], ['permitted', '(mishnah 3)'], ['—']),
 (YEL, ['cotton, hemp'], ['Rashi: forbidden', 'Tosafos: permitted (27b)', 'Shulchan Aruch 264:1: permitted'], ['Rashi: they come from a tree', 'Tosafos: kinds of seed, no tree']),
 (YEL, ['wick of cloth, twisted', 'and not singed'], ['Rabbi Eliezer: forbidden', 'Rabbi Akiva: permitted (mishnah 3)'], ['does twisting end its state', 'as a garment? (28b)', 'Rava: it is not singed (29a)']),
 ('H', 'Oils'),
 (RED, ['pitch, wax, kik oil,', 'tail fat'], ['forbidden', '(mishnah 1)'], ['not drawn after the wick', '(Rabbah, 21a)']),
 (YEL, ['cheilev (hard fat)'], ['first Tanna, Sages: forbidden', 'Nachum HaMadi: cooked permitted', 'Rav: melted with some oil permitted'], ['not drawn; melted is drawn,', 'forbidden because of unmelted', '(21a)']),
 (RED, ['oil that must be burned', '(terumah made impure)'], ['forbidden', '(mishnah 1, 2)'], ['Rabbah: he may tilt the lamp', 'Rav Chisda: only Yom Tov Friday,', 'no burning of kodashim (23b)']),
 (YEL, ['itran (tar)'], ['Rabbi Yishmael: forbidden', 'Sages: permitted (mishnah 2)', 'Rambam, Sh. Aruch: forbidden'], ['bad smell, he may leave it', 'and go out (Rava, 25b)']),
 (YEL, ['sesame, nut, radish, fish,', 'pakuos, naphtha'], ['Sages: permitted', 'Rabbi Tarfon: forbidden (mishnah 2)'], ['Rabbi Tarfon:', 'only olive oil']),
 (GRN, ['olive oil'], ['permitted by all', 'Sh. Aruch 264:6: the best mitzvah'], ['—']),
 (RED, ['tzori (balsam)'], ['Rabbi Shimon ben Elazar: forbidden', '(baraisa, 25b)'], ['its scent spreads, he may use it;', 'also: it flies up']),
 (RED, ['white naphtha'], ['forbidden also on weekdays', '(baraisa, 26a)'], ['it flies up: dangerous']),
])
def chart(name, L, rtl):
    W = 760; cols = [250, 262, 248]; y = 104; b = T(W/2, 44, L[0], 30 if rtl else 26, weight='700') + T(W/2, 74, L[1], 19 if rtl else 17, fill='#5a4632')
    xs = [0, cols[0], cols[0] + cols[1]]
    def cx(i): c = xs[i] + cols[i] / 2; return W - c if rtl else c
    def rx(i): return W - xs[i] - cols[i] if rtl else xs[i]
    fs, lh = (20, 25) if rtl else (15.5, 21)
    b += f'<rect x="0" y="{y-14}" width="{W}" height="36" fill="{HEAD}"/>' + ''.join(T(cx(i), y + 11, h, 21 if rtl else 18, fill='#fff', weight='700') for i, h in enumerate(L[2])); y += 22
    for r in L[3]:
        if r[0] == 'H':
            b += f'<rect x="0" y="{y}" width="{W}" height="34" fill="#cbb48c"/>' + T(W/2, y + 25, r[1], 23, weight='700'); y += 34; continue
        n = max(len(c) for c in r[1:]); h = n * lh + 16
        b += f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="{r[0]}" stroke="#a48d66" stroke-width="1"/>'
        for i, c in enumerate(r[1:]):
            y0 = y + (h - len(c) * lh) / 2 + lh * .76
            for k, t in enumerate(c): b += T(cx(i), round(y0 + k * lh, 1), t, fs, weight='700' if i == 0 else '400')
            if i: b += f'<path d="M{rx(i) + (cols[i] if rtl else 0)} {y} v{h}" stroke="#a48d66" stroke-width="1"/>'
        y += h
    k = [(GRN, 'מותר', 'permitted'), (RED, 'אסור', 'forbidden'), (YEL, 'מחלוקת', 'disputed')]
    for i, (c, he, en) in enumerate(k):
        x = 130 + i * 200; b += f'<rect x="{x}" y="{y+16}" width="26" height="22" fill="{c}" stroke="#a48d66"/>' + T(x + 36, y + 33, he if rtl else en, 18, anchor='end' if rtl else 'start')
    svg(name, W, y + 54, b, L[0])
TABLE = {'he': HE, 'en': EN}
if __name__ == '__main__':
    chart('madlikin-chart-he.svg', HE, True); chart('madlikin-chart-en.svg', EN, False)
