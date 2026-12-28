def lines(c):
    """a line of the drawing that begins a new opinion ("Rashi: ...") begins a new line in the table too; the others are only wrapped"""
    out = c[0] if c else ''
    for x in c[1:]: out += ('\n' if ':' in x.split('(')[0] and not out.endswith((',', ':')) else ' ') + x
    return out
"""Mishnah Shabbat chapter 2, all items after shemen kik."""
JB = 'Rambam, commentary on Mishnah Shabbat '
ELB = 'H. Z. Elbaum, Masoret Tzimchei HaMishnah (dissertation, Bar-Ilan 2013), '
def rest(L):
    from __main__ import Q, G, R, T, M, Y, A, RMB, SA, B, RM, YK, MS, view, item, O, credit
    BA = lambda m, q: ('ברטנורא', 'Bartenura', f'Bartenura, Shabbat {m}', Q(B, q))
    RA = lambda m, q: ('רמב"ם', 'Rambam', JB + m, Q(RM, q))
    YA = lambda m, q: ('תפארת ישראל', 'Tiferes Yisrael', f'Yachin, Shabbat {m}', Q(YK, q))
    RS = lambda d, q: ('רש"י', 'Rashi', f'Rashi, Shabbat {d}', Q(R(d), q))
    AR = lambda s, w, q: ('ערוך', 'Aruch', f'Aruch, s.v. {w}', Q(A(s), q))
    RES = lambda src: ('חוקרים', 'Researchers', src, '')
    kik = L.pop()
    # ------------------------------------------------ overview chart
    from draw_shabbat2 import TABLE
    ch = item('sh-2-chart', '2:1', 'chart', ('במה מדליקין: מה מותר ומה אסור, והטעם', 'Bameh Madlikin: what is permitted, what is forbidden, and why'),
        ('כל הפתילות והשמנים של הפרק בטבלה אחת, עם הטעם שנותנת הגמרא ועם הדעות החולקות. טעם האיסור הכללי ברש"י: "ואתי להטות", שמא יטה את הנר בשבת, וכן ברמב"ם בהלכות שבת ה, ח; בפירוש המשנה כתב הרמב"ם: שמא יניח את הנר ויצא.',
         'All wicks and oils of the chapter in one table, with the reason given by the Gemara and with the opinions that differ. The general reason, in Rashi: he may come to tilt the lamp on Shabbos, and so the Rambam in Hilchos Shabbos 5:8; in his commentary on the Mishnah the Rambam writes: he may leave the lamp and go out.'),
        [view(('רבה', 'Rabbah'), 'Shabbat 21a', Q(G('21a'), 'פְּתִילוֹת שֶׁאָמְרוּ חֲכָמִים אֵין מַדְלִיקִין בָּהֶן בְּשַׁבָּת, מִפְּנֵי שֶׁהָאוּר מְסַכְסֶכֶת בָּהֶן. שְׁמָנִים שֶׁאָמְרוּ חֲכָמִים אֵין מַדְלִיקִין בָּהֶן, מִפְּנֵי שֶׁאֵין נִמְשָׁכִין אַחַר הַפְּתִילָה'),
              'madlikin-chart-he.svg', ('הטבלה בעברית.', 'The chart in Hebrew.'), more=[('madlikin-chart-en.svg', 'הטבלה באנגלית', 'The chart in English')],
              also=[RS('21a', 'שאין נמשכין - ואתי להטות'), RS('21a', 'שאין אורו זקוף ונוח במקום אחד אלא נדעך וקופץ'), RA('2:1', 'ובכן יהיה אור הנר חלוש וחשוך ויניחנו ויצא'), ('רמב"ם', 'Rambam', 'Rambam, Hilchot Shabbat 5:8', Q(RMB, 'גְּזֵרָה שֶׁמָּא יִהְיֶה אוֹר הַנֵּר אָפֵל וְיַטֶּה אוֹתָהּ')),
                    ('שולחן ערוך', 'Shulchan Aruch', 'Orach Chayim 264:1', Q(SA, 'אלא מדבר שהאור נתלה בו כגון פשתה נפוצה ובגד שש וצמר גפן וקנבוס וכיוצא בהן'))])], None)
    ch['table'] = {k: {'title': v[0], 'sub': v[1], 'head': list(v[2]), 'rows': [r[1] if r[0] == 'H' else [lines(c) for c in r[1:]] for r in v[3]]} for k, v in TABLE.items()}
    L.append(ch)
    # ------------------------------------------------ the lamp
    L.append(item('sh-2-1-ner', '2:1', 'photo', ('הנר של ימי המשנה', 'The lamp in the time of the Mishnah'),
        ('נר הוא כלי של חרס ובו שמן ופתילה, לא נר שעווה. רש"י מתאר נרות מכוסים: נקב בצד הכיסוי לפתילה, והוא "הפה", ונקב למעלה שממלאים בו שמן.',
         'A "ner" is a clay vessel with oil and a wick, not a candle. Rashi describes closed lamps: a hole at the side of the cover for the wick, which is the "mouth", and a hole above through which the oil is filled in.'),
        [view(('רש"י', 'Rashi'), 'Rashi, Shabbat 23b', Q(R('23b'), 'שהנרות שלהם של חרס הן ומכוסין ועושים לו נקב בצדי כסויו להכניס לו הפתילה והוא הפה ולמעלה בכיסויו יש נקב קטן'), O('ner-lamp.jpg'),
              ('נר חרס רומי מן המאה הראשונה, מוזיאון מטרופוליטן. משמאל פי הנר ובו מקום הפתילה; באמצע השקע נקב השמן; מימין ידית. מקום מציאתו לא נרשם כארץ ישראל.',
               'A Roman clay lamp of the first century CE, Metropolitan Museum. Left: the mouth, for the wick; in the middle of the hollow: the filling hole; right: a handle. The museum does not record it as found in Eretz Yisrael.'))], 'certain'))
    # ------------------------------------------------ lechesh
    L.append(item('sh-2-1-lekhesh', '2:1', 'photo', ('לכש', 'Lechesh'),
        ('פתילה פסולה. הגמרא: "שוכא דארזא", ולא העץ עצמו אלא הצמר שבו. העץ: ארז. איזה חלק הוא ה"צמר": יש בזה כמה פירושים. צילום פתוח של הסיב עצמו לא נמצא.',
         'A forbidden wick. The Gemara: a branch of the cedar, and not the wood but the "wool" on it. The tree is the cedar. What the "wool" is, is explained in more than one way. No open photo of the fibre itself was found.'),
        [view(('גמרא; רש"י, ברטנורא', 'Gemara; Rashi, Bartenura'), 'Shabbat 20b', Q(G('20b'), 'לֶכֶשׁ — שׂוֹכָא דְאַרְזָא. שׂוֹכָא דְאַרְזָא עֵץ בְּעָלְמָא הוּא! בְּעַמְרָנִיתָא דְּאִית בֵּיהּ'), O('lekhesh-cedar.jpg'),
              ('כמין צמר שבין הקליפה לעץ של הארז. הרמב"ם כותב "הצמר המתהוה באילן הארז" ואינו אומר היכן. בתמונה ארז הלבנון.',
               'A kind of wool between the bark and the wood of the cedar. The Rambam writes "the wool that forms in the cedar tree" and does not say where. The picture: a cedar of Lebanon.'),
              also=[RS('20b', 'עמרניתא - כמין צמר יש בין קליפתו לעצו'), BA('2:1', 'כמין צמר יש בארז בין הקליפה לעץ וקרוי לכש'), RA('2:1', 'לכש הצמר המתהוה באילן הארז'),
                    AR('0163', 'לגש', 'קליפה של עץ ארז דבר רך כעין צמר רך'), ('ירושלמי', 'Yerushalmi', 'Yerushalmi Shabbat 2:1', Q(Y('2.1'), 'לוּגְשָׁא')),
                    RES('M. Jastrow, Dictionary, s.v. לכש; on the tree: ' + ELB + 'no. 16')], status='probable'),
         view(('רבי ברוך יצחק, בן בעל תפארת ישראל', 'Rabbi Baruch Yitzchak, son of the Tiferes Yisrael'), 'Yachin, Shabbat 2:1', Q(YK, 'לולא מסתפינא נ"ל שהוא הצמר שעל הארז מבחוץ. שכן בלשון יון נקרא הצמר שעל האילנות לייכען'), O('lekhesh-lichen.jpg'),
              ('חזזית (ליכן) הגדלה על הקליפה מבחוץ. בתמונה חזזית מן הסוג Usnea על גזע עץ, כדוגמה; המין לא נאמר.',
               'Lichen that grows on the outside of the bark. The picture: a lichen of the genus Usnea on a trunk, as an example; he does not name a species.'), status='disputed'),
         view(('רבי בנימין מוספיא, מוסף הערוך', 'Rabbi Binyamin Mussafia, Musaf HaAruch'), 'Aruch, s.v. לגש, addition', Q(A('0163'), 'פירוש בלשון יון מין עץ אשר עלהו דומה לערבה ומקליו נכפפים כאגמון ובנבול הפרח יצא כמו צמר'), None,
              ('עץ אחר, לא ארז: עלהו כעלה ערבה, ענפיו נכפפים, וכשהפרח נובל יוצא ממנו כעין צמר. שם העץ לא נאמר, ולכן אין תמונה.',
               'Another tree, not a cedar: leaves like a willow, shoots that bend, and when the flower withers something like wool comes out. He does not name it, so there is no picture.'), status='unknown')], 'disputed'))
    # ------------------------------------------------ chosen
    L.append(item('sh-2-1-chosen', '2:1', 'photo', ('חוסן', 'Chosen'),
        ('פשתן שנכתש ועדיין לא נופץ: לא הוציאו ממנו את הנעורת, ולכן השמן אינו נמשך אחריו. מפשתן מנופץ מותר לעשות פתילה (משנה ג).',
         'Flax that was crushed but not yet hackled: the tow was not taken out, so the oil is not drawn after it. A wick of hackled flax is permitted (mishnah 3).'),
        [view(('אביי; רש"י, רמב"ם, ברטנורא', 'Abaye; Rashi, Rambam, Bartenura'), 'Shabbat 20b', Q(G('20b'), 'אָמַר אַבָּיֵי: כִּיתָּנָא דִּדְיִיק וְלָא נְפִיץ'), O('chosen-flax.jpg'),
              ('בתמונה סיבי פשתן מעובדים בצורות שונות. חוסן הוא השלב שלפני הניפוץ, והוא עצמו אינו בתמונה.', 'The picture: worked flax fibre in different forms. Chosen is the stage before the hackling, and is itself not in the picture.'),
              more=[(O('chosen-stalks.jpg'), 'גבעולי פשתן בשרייה בשדה, לפני הכתישה', 'Flax stalks retting in the field, before crushing')],
              also=[RS('20b', 'כיתנא דדייק ולא נפיץ - דכיון דלא נפיץ אין שמן נמשך אחריו'), BA('2:1', 'פשתן שאינו מנופץ'), RA('2:1', 'חוסן הפשתן שאינו מנופץ'),
                    ('ירושלמי', 'Yerushalmi', 'Yerushalmi Shabbat 2:1', Q(Y('2.1'), 'פִּשְׁתָּן שֶׁלֹּא נִנְעָרָה'))], status='certain'),
         view(('רב יוסף (נדחה בגמרא)', 'Rav Yosef (refuted in the Gemara)'), 'Shabbat 20b', Q(G('20b'), 'אָמַר רַב יוֹסֵף: נְעוֹרֶת שֶׁל פִּשְׁתָּן'), None,
              ('הפסולת הננערת מן הפשתן. אביי הקשה מן הפסוק "והיה החסון לנעורת": משמע שחוסן אינו נעורת.', 'The waste shaken out of the flax (tow). Abaye asks from the verse "and the chason shall become tow": so chosen is not tow.'))], 'certain'))
    # ------------------------------------------------ kalach
    L.append(item('sh-2-1-kalach', '2:1', 'photo', ('כלך', 'Kalach'),
        ('מין משי. בגמרא עצמה נחלקו מהו, והמפרשים נחלקו אם הוא פסולת המשי או המשי עצמו.', 'A kind of silk. The Gemara itself brings several names, and the mefarshim differ whether it is the waste of silk or silk itself.'),
        [view(('רש"י, ברטנורא, תפארת ישראל', 'Rashi, Bartenura, Tiferes Yisrael'), 'Rashi, Shabbat 20b', Q(R('20b'), 'פסולת של משי העשוי ככובעים והוא בית התולעת'), O('kalach-cocoon.jpg'),
              ('פסולת המשי, העשויה ככובעים: בית התולעת (פקעת). בתמונה פקעות של טוואי המשי, וסביבן החוטים הפרועים.', 'Silk waste, shaped like caps: the house of the worm, the cocoon. The picture: cocoons of the silkworm, with the loose threads around them.'),
              also=[BA('2:1', 'בכלך. פסולת של משי'), YA('2:1', 'ולא בכלך פסולת משי'), AR('0149', 'כלך', 'ויש מפרשים כלך פסולת של משי אותן קליפות שנשארו מן המשי שמוציאין התולעין'),
                    ('פני משה', 'Pnei Moshe', 'Pnei Moshe, Yerushalmi Shabbat 2:1', Q(Y('2.1', 'Penei Moshe'), 'הנשאר בבית התולעת קוקאנ"י בלע"ז'))], status='disputed'),
         view(('רמב"ם', 'Rambam'), JB + '2:1', Q(RM, 'וכלך הוא המשי'), O('kalach-silk.jpg'),
              ('המשי עצמו. כך גם בהלכות שבת ה, ה: "צמר ושער ומשי". בתמונה פקעת משי שלמה, שממנה מוציאים את החוט.', 'Silk itself. So also in Hilchos Shabbos 5:5: "wool, hair and silk". The picture: a whole silk cocoon, from which the thread is drawn.'),
              also=[('רמב"ם', 'Rambam', 'Rambam, Hilchot Shabbat 5:5', Q(RMB, 'כְּגוֹן צֶמֶר וְשֵׂעָר וּמֶשִׁי וְצֶמֶר הָאֶרֶז'))], status='disputed'),
         view(('שמות בגמרא ובירושלמי', 'Names in the Gemara and the Yerushalmi'), 'Shabbat 20b', Q(G('20b'), 'כּוּלְכָא שְׁמֵיהּ. רַב יִצְחָק בַּר זְעֵירָא אָמַר: גּוּשְׁקְרָא'), None,
              ('שמואל: "כולכא"; רב יצחק בר זעירא: "גושקרא"; רבין: "מטכסא", והגמרא מקשה עליו מברייתא ("תיובתא"), ומתרצת: "שירא לחוד, ושירא פרנדא לחוד"; אביי קורא לאותו בגד "שירא פרנדא". בירושלמי "אגבין קיסריי". מינים אלה אינם מזוהים כאן במין מסוים של טוואי.',
               'Shmuel: "kulcha"; Rav Yitzchak bar Zeira: "gushkera"; Ravin: "metachsa", which the Gemara refutes from a baraisa, and then answers: "shira is one thing and shira peranda another"; Abaye calls the same garment "shira peranda". The Yerushalmi: "agvin of Caesarea". Which silk moth each name means is not settled here.'),
              also=[('ערוך', 'Aruch', 'Aruch, s.v. כלך', Q(A('0149'), 'כולן ממין שירא פרדנא הן אלא משונין באריגתן'))], status='unknown')], 'disputed'))
    # ------------------------------------------------ idan
    L.append(item('sh-2-1-idan', '2:1', 'photo', ('פתילת האידן', 'The wick of idan'),
        ('הגמרא מזהה את האידן עם הערבה: רבין הראה לאביי ערבות, קילף והראה לו צמר "דביני ביני". החוקרים מסכימים על הערבה, אך נחלקו איזה חלק ממנה.',
         'The Gemara identifies idan with the willow: Ravin showed Abaye willows, peeled one and showed him the "wool in between". Researchers agree on the willow, but they differ about the part of it.'),
        [view(('גמרא; רש"י, ברטנורא, תפארת ישראל', 'Gemara; Rashi, Bartenura, Tiferes Yisrael'), 'Shabbat 20b', Q(G('20b'), 'קְלַף וְאַחְוִי לֵיהּ עַמְרָנִיתָא דְּבֵינֵי בֵּינֵי'), O('idan-willow.jpg'),
              ('כמין צמר בין הקליפה לעץ של הערבה. בתמונה ענפי ערבה (Salix alba); הסיב שמתחת לקליפה אינו נראה בה.', 'A kind of wool between the bark and the wood of the willow. The picture: willow branches (Salix alba); the fibre under the bark is not seen in it.'),
              also=[RS('20b', 'ערבה ויש כמין צמר בין קליפה לעץ'), BA('2:1', 'בין הקליפה לעץ'), YA('2:1', 'אידן הוא ערבה'), RES('S. Krauss, Talmudische Archäologie I (1910), p. 142 ("willow bast"); ' + ELB + 'no. 88 (there also Chizhik)')], status='probable'),
         view(('לעף, פליקס (חוקרים)', 'Löw, Feliks (researchers)'), ELB + 'no. 88', '', O('idan-fluff.jpg'),
              ('הציציות הלבנות של זרעי הערבה, היוצאות מן הפרי. אלבוים מעיר שמתחת לקליפת הערבה אין סיבים הראויים לפתילה. בתמונה ערבה ממין אחר (Salix nigra).',
               'The white tufts on the seeds of the willow, which come out of the fruit. Elbaum remarks that under the bark of the willow there are no fibres fit for a wick. The picture: another willow species (Salix nigra).'), status='disputed'),
         view(('רבי נתן אב הישיבה, דעה שנייה', 'Rabbi Nassan Av HaYeshivah, second opinion'), ELB + 'no. 88', '', O('midbar-calotropis-open.jpg'),
              ('"ויש אומרים אלעשר": פתילת המדבר הגדולה (Calotropis procera), הצמח שהחוקרים מזהים עם "פתילת המדבר" שבאותה משנה. מובא לפי אלבוים; הספר עצמו אינו באתר.', '"Some say al-ushar": Calotropis procera, the plant that researchers identify with the "wick of the desert" in the same mishnah. Given after Elbaum; the sefer itself is not on our site.'), status='disputed'),
         view(('רמב"ם; ערוך', 'Rambam; Aruch'), JB + '2:1', Q(RM, 'פתילת האידן כמין צמר המתהוה במין ממיני העץ'), None,
              ('צמר של מין עץ, בלי שם. אין תמונה, כי המין לא נאמר. ברמב"ם יש נוסח אחר, "במין ממיני העשבים", ולפיו הוא צמר של עשב (אלבוים).', 'Wool of a kind of tree, not named. No picture, because the kind is not stated. The Rambam has another text, "a kind of herbs", and by it this is the wool of a herb (Elbaum).'),
              also=[AR('0007', 'אידן', 'פירוש כמין צמר המתהוה במין ממיני העץ')], status='unknown')], 'disputed'))
    # ------------------------------------------------ midbar
    L.append(item('sh-2-1-midbar', '2:1', 'photo', ('פתילת המדבר', 'The wick of the desert'),
        ('הגמרא: "שברא". זהו הצמח שנחלקו בו ביותר: חמישה זיהויים, וכל אחד כאן לבדו. ברטנורא ורמב"ם אומרים רק: עלי עשב (ברטנורא: "ארוך") שגודלים אותם לפתילה.',
         'The Gemara: "shavra". The most disputed plant of the chapter: five identifications, each by itself. The Bartenura and the Rambam say only: leaves of a herb (Bartenura: "long") that are twisted into a wick.'),
        [view(('רש"י, תפארת ישראל', 'Rashi, Tiferes Yisrael'), 'Rashi, Shabbat 20b', Q(R('20b'), 'שברא - מין עשב ארוך וקורין אותו אורטי"א'), O('midbar-nettle.jpg'),
              ('סרפד (Urtica): "אורטיא" היא ortie בצרפתית. גם התפארת ישראל כותב "נעססעלקרויט", צמח סרפד.', 'Nettle (Urtica): Rashi\'s word is the French "ortie". The Tiferes Yisrael too writes the German word for nettle.'),
              also=[YA('2:1', 'ולא בפתילת המדבר (נעססעלקרויט)'), BA('2:1', 'עלי עשב ארוך שגודלין אותם ומדליקין בהן'), RA('2:1', 'פתילת המדבר עלי עשב שגודלין אותן ומדליקין בהם'), RES(ELB + 'no. 106')], status='disputed'),
         view(('תשובת הגאונים, ערוך', 'Responsum of the Geonim, Aruch'), 'Aruch, s.v. שברא', Q(A('0319'), 'ושמו בלשון ערבי חרמל ומירק שלו עושין פתילה'), O('midbar-harmala.jpg'),
              ('חרמל, שבר לבן (Peganum harmala). בסורית "שברא" הוא שמו של צמח זה (אלבוים). הערוך עצמו מוסיף ששמע פירוש אחר.', 'Harmal (Peganum harmala). In Syriac, "shavra" is the name of this plant (Elbaum). The Aruch adds that he himself heard another explanation.'),
              more=[(O('midbar-harmala-seeds.jpg'), 'הפרי של החרמל, פתוח', 'The fruit of harmal, open')], also=[RES(ELB + 'no. 106')], status='disputed'),
         view(('לעף, פלדמן, פליקס (חוקרים)', 'Löw, Feldman, Feliks (researchers)'), ELB + 'no. 106', '', O('midbar-calotropis.jpg'),
              ('פתילת המדבר הגדולה, "תפוח סדום" (Calotropis procera): בפרי שערות לבנות שאפשר לעשות מהן פתילה.', '"Apple of Sodom" (Calotropis procera): in the fruit are white hairs from which a wick can be made.'),
              more=[(O('midbar-calotropis-open.jpg'), 'הפרי נפתח', 'The fruit opening')], status='disputed'),
         view(('לעף 1881, יאסטרוב, הראובני (חוקרים)', 'Löw 1881, Jastrow, Hareuveni (researchers)'), 'I. Löw, Aramäische Pflanzennamen (1881), no. 41; M. Jastrow, Dictionary, s.v. שברא; Hareuveni: ' + ELB + 'no. 106', '', O('midbar-mullein.jpg'),
              ('בוצין (Verbascum): עלים צמריים שבימי קדם עשו מהם פתילות. הראובני: בוצין סיני, והוא בתמונה.', 'Mullein (Verbascum): woolly leaves, used for wicks in antiquity. Hareuveni: Sinai mullein, which is in the picture.'),
              more=[(O('midbar-mullein-leaves.jpg'), 'עלי הבוצין', 'The leaves of the mullein')], status='disputed'),
         view(('צ\'יז\'יק (חוקר)', 'Chizhik (researcher)'), ELB + 'no. 106', '', O('midbar-gomphocarpus.jpg'),
              ('מסמור שיחי (Gomphocarpus fruticosus).', 'Gomphocarpus fruticosus, a shrub with bladder-like fruits.'), status='disputed')], 'disputed'))
    # ------------------------------------------------ yeroka
    L.append(item('sh-2-1-yeroka', '2:1', 'photo', ('ירוקה שעל פני המים', 'The green growth on the water'),
        ('צמיחה ירוקה וצמרית הגדלה על דפנות ספינה העומדת זמן רב במים. הירוקה של שלוליות נדחתה בגמרא, כי היא מתפוררת.', 'A green, woolly growth on the sides of a ship that stands long in the water. The green of standing pools is rejected by the Gemara, because it crumbles.'),
        [view(('רב פפא; רש"י, רמב"ם, ברטנורא', 'Rav Pappa; Rashi, Rambam, Bartenura'), 'Shabbat 20b', Q(G('20b'), 'אֶלָּא אָמַר רַב פָּפָּא: אוּכַּמְתָּא דְּאַרְבָּא'), O('yeroka-hull.jpg') or O('yeroka-algae.jpg'),
              ('אצות ירוקות חוטיות, כדוגמה לצמיחה כזו. המין לא נאמר במפרשים.', 'Thread-like green algae, as an example of such growth. The mefarshim do not name a species.'),
              more=[(O('yeroka-algae.jpg') if O('yeroka-hull.jpg') else None, 'אצה חוטית במים', 'Thread-like alga in water')],
              also=[RS('20b', 'ספינה המתעכבת במקום אחד במים גדל ירקרוקת סביב שוליה מבחוץ'), RA('2:1', 'כמין צמר המתהוה בצידי הספינות כשמאריכין ימים במים'), BA('2:1', 'כמין צמר שגדל בדופני הספינה ששהתה זמן מרובה במים')], status='probable'),
         view(('הצעה שנדחתה בגמרא', 'A suggestion rejected in the Gemara'), 'Shabbat 20b', Q(G('20b'), 'אִילֵימָא אוּכַּמְתָּא דַחֲרִיצֵי — אִיפָּרוֹכֵי מִפָּרְכָן'), O('yeroka-pond.jpg'),
              ('הירוקת של מים עומדים. היא מתפוררת ואי אפשר לעשות ממנה פתילה. התפארת ישראל מעיר שאולי אפשר כשהיא יבשה.', 'The green of standing water. It crumbles, and no wick can be made of it. The Tiferes Yisrael remarks that perhaps it can when dry.'),
              also=[RS('20b', 'מקום כנוס מים גדל עליהם כמין ירקרוקת'), YA('2:1', 'אפשר שכשיתיבש יקחוהו לפתילה')]),
         view(('ירושלמי', 'Yerushalmi'), 'Yerushalmi Shabbat 2:1', Q(Y('2.1'), 'כִּיתָּן דְּמַיֵּי'), None,
              ('"פשתן של מים". קרבן העדה: פשתן הגדל על מים; פני משה: כמין פשתן הגדל במים סביבות הספינה. הצמח לא נאמר.', '"Flax of water". Korban HaEidah: flax that grows on water; Pnei Moshe: a kind of flax that grows in the water around the ship. The plant is not named.'),
              also=[('קרבן העדה', 'Korban HaEidah', 'Korban HaEidah, Yerushalmi Shabbat 2:1', Q(Y('2.1', 'Korban HaEdah'), 'פשתן הגדל על מים')), ('פני משה', 'Pnei Moshe', 'Pnei Moshe, Yerushalmi Shabbat 2:1', Q(Y('2.1', 'Penei Moshe'), 'כמין פשתן הגדל במים סביבות הספינה'))], status='unknown'),
         view(('ג\' בר (חוקר)', 'G. Beer (researcher)'), 'S. Krauss, Talmudische Archäologie I (1910), p. 403, quoting Beer 1908 ("Wasserlinse")', '', O('yeroka-duckweed.jpg'),
              ('עדשת המים (Lemna), צמח קטן הצף על פני המים. הגמרא מדברת בצמיחה שעל הספינה.', 'Duckweed (Lemna), a small plant that floats on the water. The Gemara speaks of a growth on a ship.'), status='disputed')], 'probable'))
    # ------------------------------------------------ pitch, wax
    L.append(item('sh-2-1-zefet', '2:1', 'photo', ('זפת', 'Pitch'),
        ('"זפת, זיפתא". חומר שחור ודביק היוצא מן העץ; מה שזב אחריו על ידי האש הוא העטרן (רש"י). מכאן מתחילים השמנים הפסולים: אסור לשים חתיכת זפת בנר במקום שמן.', '"Zefes, zifta". A black, sticky material that comes out of wood; what drips out after it through fire is itran (Rashi). Here the list of forbidden oils begins: a piece of pitch may not be put in the lamp in place of oil.'),
        [view(('גמרא; רש"י', 'Gemara; Rashi'), 'Rashi, Shabbat 20b', Q(R('20b'), 'שלא יתן חתיכה זפת או שעוה בנר במקום שמן'), O('zefet-pitch.jpg'), ('בתמונה דלי של זפת במספנה (התמונה חתוכה).', 'The picture: a bucket of pitch in a dockyard (cropped).'),
              also=[('גמרא', 'Gemara', 'Shabbat 20b', Q(G('20b'), 'זֶפֶת — זִיפְתָּא')), RS('20b', 'לאחר שיוצא הזפת מן העץ זב ממנו על ידי האור פסולת צלול כשמן והוא עיטרן'), RA('2:1', 'זפת ידוע'), YA('2:1', 'ולא בזפת (פעך)')], status='certain')], 'certain'))
    L.append(item('sh-2-1-shaava', '2:1', 'photo', ('שעווה', 'Wax'),
        ('שעוות דבורים. אסור להתיך אותה ולתת אותה בנר במקום שמן; נר ארוך של שעווה ופתילה בתוכו מותר, וכן כתבו רש"י, ברטנורא ושולחן ערוך רסד, ז.', 'Beeswax. It may not be put, melted, in the lamp in place of oil; a long wax candle with a wick inside is permitted: Rashi, Bartenura and Shulchan Aruch 264:7.'),
        [view(('רמי בר אבין', 'Rami bar Avin'), 'Shabbat 20b', Q(G('20b'), 'שַׁעֲוָה — פְּסוּלְתָּא דְּדוּבְשָׁא'), O('shaava-wax.jpg'), ('מה שנשאר מן הדבש. בתמונה גושי שעוות דבורים.', 'What is left of the honey. The picture: blocks of beeswax.'),
              also=[('גמרא', 'Gemara', 'Shabbat 20b', Q(G('20b'), 'שַׁעֲוָה — קִירוּתָא')), RA('2:1', 'שעוה ג"כ ידוע והוא הדונג'), BA('2:1', 'אבל לעשות כמין פתילה ארוכה שרגילין לעשות משעוה שרי'),
                    ('שולחן ערוך', 'Shulchan Aruch', 'Orach Chayim 264:7', Q(SA, 'כרך זפת או שעוה או חלב סביב הפתילה מדליקים בהם')), ('תוספות, מביאים ודוחים', 'Tosafos, quoted and refuted', 'Tosafot, Shabbat 20b', Q(T('20b'), 'בני נרבונא אוסרין נר שעוה שלנו'))], status='certain')], 'certain'))
    L.append(kik)
    # ------------------------------------------------ serefah
    L.append(item('sh-2-1-serefah', '2:1', 'photo', ('שמן שריפה', 'Oil that must be burned'),
        ('לא מין שמן אלא דין: שמן של תרומה שנטמאה. אסור לאכלו ומצוה לשרפו. למראה הוא שמן רגיל. בטעם האיסור נחלקו רבה ורב חסדא.', 'Not a kind of oil but a law: terumah oil that became impure. It may not be eaten and must be burned. It looks like any oil. Rabbah and Rav Chisda differ about the reason of the prohibition.'),
        [view(('רבה', 'Rabbah'), 'Shabbat 23b', Q(G('23b'), 'מִתּוֹךְ שֶׁמִּצְוָה עָלָיו לְבַעֲרוֹ, גְּזֵרָה שֶׁמָּא יַטֶּה'), O('oil-olive.jpg') or O('zayit-olives.jpg'),
              ('בכל שבת: מפני שמצוה לשרוף אותו, שמא יטה את הנר כדי שיתבער מהר.' + ('' if O('oil-olive.jpg') else ' בתמונה זיתים.'), 'On every Shabbos: since burning it is a mitzvah, he may tilt the lamp so that it burns up quickly.' + ('' if O('oil-olive.jpg') else ' The picture: olives.')),
              also=[('רבה', 'Rabbah', 'Shabbat 23b', Q(G('23b'), 'שֶׁמֶן שֶׁל תְּרוּמָה שֶׁנִּטְמְאָה')), RS('23b', 'שמא יטה - כדי שיתבער מהר')], status='disputed'),
         view(('רב חסדא; רמב"ם, ברטנורא', 'Rav Chisda; Rambam, Bartenura'), 'Shabbat 23b', Q(G('23b'), 'הָכָא בְּיוֹם טוֹב שֶׁחָל לִהְיוֹת עֶרֶב שַׁבָּת עָסְקִינַן — לְפִי שֶׁאֵין שׂוֹרְפִין קׇדָשִׁים בְּיוֹם טוֹב'), None,
              ('רק ביום טוב שחל בערב שבת: מדליקים מבעוד יום, ונמצא שורף קדשים ביום טוב.', 'Only when Yom Tov falls on Friday: the lamp is lit while it is still day, so he burns kodashim on Yom Tov.'),
              also=[BA('2:1', 'שמן של תרומה שנטמא'), RA('2:1', 'שמן שריפה הוא שמן תרומה שנטמאת')], status='disputed')], 'certain'))
    # ------------------------------------------------ alyah, cheilev
    L.append(item('sh-2-1-alya', '2:1', 'photo', ('אליה', 'Tail fat'),
        ('השומן שבזנב הרחב של הכבש. בארץ ישראל ובמזרח מגדלים עד היום כבשים בעלי אליה גדולה.', 'The fat in the broad tail of the sheep. In Eretz Yisrael and the East, sheep with a large fat tail are kept to this day.'),
        [view(('משנה; פני משה, תפארת ישראל', 'Mishnah; Pnei Moshe, Tiferes Yisrael'), 'Pnei Moshe, Yerushalmi Shabbat 2:1', Q(Y('2.1', 'Penei Moshe'), 'לא באליה. בשומן שלו'), O('alya-sheep.jpg'),
              ('השומן של האליה, שאינו נמשך אחר הפתילה. ציור ישן ממצרים של איל בעל אליה; הזנב הרחב נראה מימין.', 'The fat of the tail, which is not drawn after the wick. An old drawing from Egypt of a ram with a fat tail; the broad tail is seen at the right.'), more=[(O('alya-fat.jpg'), 'שומן האליה', 'The fat of the tail')],
              also=[YA('2:1', 'ולא באליה שכשנתיבש מדליקו כאבוקה'), RES('M. Jastrow, Dictionary, s.v. אליה ("fat-tail")')], status='certain')], 'certain'))
    L.append(item('sh-2-1-chelev', '2:1', 'photo', ('חלב', 'Cheilev (hard fat)'),
        ('השומן הקשה של הבהמה. מהותך הוא נמשך אחר הפתילה, וחכמים גזרו עליו משום חלב שאינו מהותך.', 'The hard fat of the animal. Melted, it is drawn after the wick, and the Sages forbade it because of cheilev that is not melted.'),
        [view(('תנא קמא וחכמים', 'The first Tanna and the Sages'), 'Shabbat 21a', Q(G('21a'), 'וּגְזַרוּ רַבָּנַן עַל חֵלֶב מְהוּתָּךְ מִשּׁוּם חֵלֶב שֶׁאֵינוֹ מְהוּתָּךְ'), O('chelev-suet.jpg'),
              ('אסור, מבושל או שאינו מבושל. מה בין תנא קמא לחכמים: אם מותר בתערובת מעט שמן, והגמרא אומרת שלא ידוע מי מתיר ומי אוסר. בתמונה חלב הכליות של עגל.', 'Forbidden, cooked or not. The difference between the first Tanna and the Sages is whether a little oil mixed in permits it; the Gemara says it is not known who permits and who forbids. The picture: the fat around the kidneys of a calf.'),
              also=[('גמרא', 'Gemara', 'Shabbat 24b', Q(G('24b'), 'אִיכָּא בֵינַיְיהוּ דְּרַב בְּרוֹנָא אָמַר רַב. וְלָא מְסַיְּימִי'))], status='certain'),
         view(('נחום המדי', 'Nachum HaMadi'), 'Rashi, Shabbat 20b', Q(R('20b'), 'נחום אומר מדליקין בחלב מבושל - והוא מהותך'), None, ('מותר כשהוא מבושל, כלומר מהותך.', 'Permitted when cooked, that is, melted.')),
         view(('רב ברונא בשם רב; שולחן ערוך', 'Rav Beruna in the name of Rav; Shulchan Aruch'), 'Shabbat 21a', Q(G('21a'), 'חֵלֶב מְהוּתָּךְ וְקִרְבֵי דָגִים שֶׁנִּמּוֹחוּ, אָדָם נוֹתֵן לְתוֹכָן שֶׁמֶן כׇּל שֶׁהוּא וּמַדְלִיק'), None,
              ('מהותך ומעורב במעט שמן: מותר.', 'Melted and mixed with a little oil: permitted.'), also=[('שולחן ערוך', 'Shulchan Aruch', 'Orach Chayim 264:5', Q(SA, 'חלב מהותך וקרבי דגים אין מדליקין בהם ואם נתן בהם מעט מאחת מהשמנים שמדליקין בהם מותר להדליק בהם'))])], 'certain'))
    # ------------------------------------------------ mishnah 2
    L.append(item('sh-2-2-itran', '2:2', 'photo', ('עטרן', 'Itran (tar)'),
        ('הנוזל היוצא מעץ הזפת אחרי הזפת. הוא דק מן הזפת ונמשך אחר הפתילה, אבל ריחו רע מאוד. רבי ישמעאל אוסר מפני כבוד השבת, חכמים מתירים; הרמב"ם בהלכות שבת ה, י והשולחן ערוך אוסרים. בפירוש המשנה כתב הרמב"ם שהלכה כחכמים.',
         'The liquid that comes out of the pitch wood after the pitch. It is thinner than pitch and is drawn after the wick, but smells very bad. Rabbi Yishmael forbids it for the honour of Shabbos, the Sages permit it; the Rambam in Hilchos Shabbos 5:10 and the Shulchan Aruch forbid it. In his commentary on the Mishnah the Rambam writes that the halachah follows the Sages.'),
        [view(('רש"י, ברטנורא', 'Rashi, Bartenura'), 'Rashi, Shabbat 20b', Q(R('20b'), 'לאחר שיוצא הזפת מן העץ זב ממנו על ידי האור פסולת צלול כשמן והוא עיטרן'), O('itran-tar.jpg'),
              ('פסולת הזפת, צלולה כשמן. בתמונה עטרן עץ (wood tar) בבקבוק; התמונה חתוכה.', 'The refuse of the pitch, liquid like oil. The picture: wood tar in a bottle (cropped).'),
              also=[('רמי בר אבין', 'Rami bar Avin', 'Shabbat 20b', Q(G('20b'), 'עִטְרָנָא — פְּסוּלְתָּא דְזִיפְתָּא')), BA('2:2', 'פסולת של זפת וריחו רע ביותר, ומיהו נמשך אחר הפתילה יותר מן הזפת מפני שהוא רך'), RA('2:2', 'עטרן ידוע והוא יוצא מן העץ שיוצא ממנו הזפת'), ('רמב"ם', 'Rambam', 'Rambam, Hilchot Shabbat 5:10', Q(RMB, 'אֵין מַדְלִיקִין בְּעִטְרָן מִפְּנֵי שֶׁרֵיחוֹ רַע שֶׁמָּא יַנִּיחֶנּוּ וְיֵצֵא')), RA('2:2', 'והלכה כחכמים אלא בשני שמנים שאסור להדליק בהם בשבת'),
                    ('רבא', 'Rava', 'Shabbat 25b', Q(G('25b'), 'מִתּוֹךְ שֶׁרֵיחוֹ רַע גְּזֵרָה שֶׁמָּא יַנִּיחֶנָּה וְיֵצֵא')), ('שולחן ערוך', 'Shulchan Aruch', 'Orach Chayim 264:3', Q(SA, 'וכן אין מדליקין בעטרן מפני שריחו רע ויניחנו ויצא'))], status='probable')], 'probable'))
    L.append(item('sh-2-2-neft', '2:2', 'photo', ('נפט', 'Naphtha (petroleum)'),
        ('שמן הנוטף מן הסלעים. אנשי קפוטקיא לא היה להם שמן אחר. נפט לבן אסור גם בחול, "מפני שהוא עף".', 'Oil that drips from the rocks. The people of Cappadocia had no other oil. White naphtha is forbidden even on weekdays, "because it flies up".'),
        [view(('ערוך, תפארת ישראל, רש"י', 'Aruch, Tiferes Yisrael, Rashi'), 'Aruch, s.v. נפט', Q(A('0205'), 'ובלע"ז פיטרולי"או'), O('neft-crude.jpg'),
              ('נפט גולמי, "פטרוליאו". מוסף הערוך: שמן הנוטף מבין הסלעים. בירושלמי: השחור מותר והלבן סכנה.', 'Crude oil, "petroleo". Musaf HaAruch: oil that drips from between the rocks. The Yerushalmi: the black is permitted, the white is dangerous.'),
              also=[('מוסף הערוך', 'Musaf HaAruch', 'Aruch, s.v. נפט, addition', Q(A('0205'), 'שמן הנוטף מבין הסלעים')), RS('24b', 'נפט - מין שמן שריחו רע'), YA('2:2', 'שטיין עהל'),
                    ('ירושלמי', 'Yerushalmi', 'Yerushalmi Shabbat 2:1', Q(Y('2.1'), 'מַדְלִיקִין. בָּהָהֵן אִיכּוֹמָא … אֵין מַדְלִיקִין. בָּהָהֵן חִיוְרָא דְּהוּא סַכָּנָה'))], status='certain'),
         view(('רמב"ם, ברטנורא', 'Rambam, Bartenura'), JB + '2:2', Q(RM, 'נפט הוא ממין זפת אלא שהוא לבן'), None,
              ('מין זפת לבן. ובכל זאת הנפט הלבן המסוכן אסור להדלקה גם לשיטתם.', 'A kind of white pitch. Even so, the dangerous white naphtha may not be lit according to them either.'),
              also=[('ברייתא', 'Baraisa', 'Shabbat 26a', Q(G('26a'), 'אֵין מַדְלִיקִין בְּנֵפְטְ לָבָן בַּחוֹל, וְאֵין צָרִיךְ לוֹמַר בְּשַׁבָּת')), RS('26a', 'שהוא עף - ונדבק בכותלי הבית ומדליק את הבית')], status='disputed')], 'probable'))
    L.append(item('sh-2-2-shumshemin', '2:2', 'photo', ('שמן שומשמין', 'Sesame oil'),
        ('שמן מזרעי השומשום. "מה יעשו אנשי בבל שאין להם אלא שמן שומשמין?"', 'Oil of sesame seeds. "What shall the people of Bavel do, who have only sesame oil?"'),
        [view(('ברטנורא, רמב"ם, ערוך; החוקרים', 'Bartenura, Rambam, Aruch; the researchers'), 'Bartenura, Shabbat 2:2', Q(B, 'שומשמין. כך שמו בערבי והוא זרע דק מתוק, ובארץ ישראל ממנו הרבה'), O('sumsum-plant.jpg'),
              ('שומשום (Sesamum indicum), והתמונה מראה את הצמח בפריחתו. כל החוקרים מסכימים.', 'Sesame (Sesamum indicum); the picture shows the plant in flower. All researchers agree.'),
              also=[AR('0328', 'שמשם', 'פי\' בלשון ישמעאל שמשם'), ('רבי יוחנן בן נורי', 'Rabbi Yochanan ben Nuri', 'Shabbat 26a', Q(G('26a'), 'מַה יַּעֲשׂוּ אַנְשֵׁי בָבֶל שֶׁאֵין לָהֶם אֶלָּא שֶׁמֶן שׁוּמְשְׁמִין')), RES(ELB + 'no. 142')], status='certain'),
         view(('תפארת ישראל', 'Tiferes Yisrael'), 'Yachin, Shabbat 2:2', Q(YK, 'בשמן שומשמין (ליינזאמען)'), None,
              ('זרע פשתן. בנו, רבי ברוך יצחק, חולק שם ומפרש שומשום.', 'Linseed. His son, Rabbi Baruch Yitzchak, disagrees in the same place and explains sesame.'),
              also=[('רבי ברוך יצחק', 'Rabbi Baruch Yitzchak', 'Yachin, Shabbat 2:2', Q(YK, 'מין צמח הנקרא בל"י זעזאמאן'))], status='disputed')], 'certain'))
    L.append(item('sh-2-2-egozim', '2:2', 'photo', ('שמן אגוזים', 'Nut oil'),
        ('שמן אגוזים. "מה יעשו אנשי מדי שאין להם אלא שמן אגוזים?" המפרשים כאן אינם מפרטים את המין; לעף מזהה "אגוז" עם אגוז המלך.', 'Oil of nuts. "What shall the people of Madai do, who have only nut oil?" The mefarshim here do not say which nut; Löw identifies "egoz" as the walnut.'),
        [view(('משנה; רמב"ם', 'Mishnah; Rambam'), JB + '2:2', Q(RM, 'ושמן אגוזים ג"כ ידוע'), O('egoz-kernels.jpg') or O('egoz-nut.jpg'), ('אגוז המלך (Juglans regia).', 'Walnut (Juglans regia).'),
              more=[(O('egoz-tree.jpg'), 'האגוז על העץ, בקליפתו הירוקה', 'The nut on the tree, in its green husk')],
              also=[('רבי יוחנן בן נורי', 'Rabbi Yochanan ben Nuri', 'Shabbat 26a', Q(G('26a'), 'וּמַה יַּעֲשׂוּ אַנְשֵׁי מָדַי שֶׁאֵין לָהֶם אֶלָּא שֶׁמֶן אֱגוֹזִים')), RES('I. Löw, Aramäische Pflanzennamen (1881), p. 84')], status='probable')], 'probable'))
    L.append(item('sh-2-2-tznonot', '2:2', 'photo', ('שמן צנונות', 'Radish oil'),
        ('שמן מזרעי הצנון, לא מן השורש. "מה יעשו אנשי אלכסנדריא שאין להם אלא שמן צנונות?"', 'Oil from the seeds of the radish, not from the root. "What shall the people of Alexandria do, who have only radish oil?"'),
        [view(('ברטנורא, תפארת ישראל, רש"י', 'Bartenura, Tiferes Yisrael, Rashi'), 'Bartenura, Shabbat 2:2', Q(B, 'שמן צנונות. שמן היוצא מזרע צנון'), O('tznon-pods.jpg'),
              ('תרמילי הצנון (Raphanus sativus), ובהם הזרעים.', 'The pods of the radish (Raphanus sativus), with the seeds inside.'), more=[(O('tznon-root.jpg'), 'צנון, השורש הנאכל', 'Radish, the root that is eaten')],
              also=[YA('2:2', 'שמן הנעצר מזרע צנון'), RS('24b', 'צנונות - צנון'), AR('0275', 'צנון', 'ובלשון ישמעאל שמו פוגל'), ('רבי יוחנן בן נורי', 'Rabbi Yochanan ben Nuri', 'Shabbat 26a', Q(G('26a'), 'וּמַה יַּעֲשׂוּ אַנְשֵׁי אֲלֶכְּסַנְדְּרִיָּא שֶׁאֵין לָהֶם אֶלָּא שֶׁמֶן צְנוֹנוֹת')), RES('M. Jastrow, Dictionary, s.v. צנון ("radish")')], status='certain')], 'certain'))
    L.append(item('sh-2-2-dagim', '2:2', 'photo', ('שמן דגים', 'Fish oil'),
        ('שמן מן הדג. רש"י ורבנו תם נחלקו מאיזה חלק של הדג.', 'Oil from fish. Rashi and Rabbeinu Tam differ from which part of the fish.'),
        [view(('רש"י', 'Rashi'), 'Rashi, Shabbat 24b', Q(R('24b'), 'שמן דגים - מקרבי דגים שנימוחו'), O('dagim-oil.jpg'), ('שמן מקרבי הדגים שנמסו. בתמונה שמן כבד דגים של ימינו, כדוגמה.' if O('dagim-oil.jpg') else 'שמן מקרבי הדגים שנמסו.', 'Oil from the melted innards of fish. The picture: cod liver oil of today, as an example.' if O('dagim-oil.jpg') else 'Oil from the melted innards of fish.'),
              also=[YA('2:2', 'בשמן דגים (טראהן)')], status='disputed'),
         view(('רבנו תם, תוספות', 'Rabbeinu Tam, Tosafos'), 'Tosafot, Shabbat 26a', Q(T('26a'), 'ונראה לר"ת דשמן דגים היינו שמן שבא מעינו של דג'), None,
              ('שמן הבא מעינו של הדג. קרבי דגים שנימוחו הם דבר אחר, שאינו מותר אלא בתערובת שמן.', 'Oil that comes from the eye of the fish. Melted innards are something else, permitted only when mixed with oil.'),
              also=[('תוספות', 'Tosafos', 'Tosafot, Shabbat 21a', Q(T('21a'), 'קרבי דגים לאו היינו שמן דגים'))], status='disputed')], 'disputed'))
    L.append(item('sh-2-2-pakuot', '2:2', 'photo', ('שמן פקועות', 'Oil of pakuos'),
        ('שמן מזרעי דלעת בר מרה. נחלקו איזו.', 'Oil from the seeds of a bitter wild gourd. Which one is disputed.'),
        [view(('ערוך, פירוש ראשון; פלדמן, פליקס, עמר ושוויקי', 'Aruch, first explanation; Feldman, Feliks, Amar and Shwiky'), 'Aruch, s.v. פקועות', Q(A('0258'), 'פי\' הן כגון אבטיחין קטנים והן מרין ועושין מהן שמן'), O('pakua-colocynth.jpg'),
              ('אבטיח הפקועה (Citrullus colocynthis), צמח מדבר מר ורעיל. עמר ושוויקי הגיעו לזיהוי זה גם בניסוי של הדלקת השמן. התמונה מחבל אילות.', 'Colocynth (Citrullus colocynthis), a bitter, poisonous desert plant. Amar and Shwiky reached this identification also by an experiment of burning the oil. The picture was taken near Eilat.'),
              more=[(O('pakua-colocynth-open.jpg'), 'הפרי היבש, פתוח', 'The dry fruit, open')], also=[RES(ELB + 'no. 101')], status='probable'),
         view(('רמב"ם, לפי השם הערבי; רבי ברוך יצחק בפירוש הערוך; לעף (חוקר)', 'Rambam, by the Arabic name; Rabbi Baruch Yitzchak explaining the Aruch; Löw (researcher)'), 'Yachin, Shabbat 2:2', Q(YK, 'ועל שם שפוקעין בנגיעה קטנה. ומשליכין גרעיני הזרע שבתוכן. נקראו פקועות'), O('pakua-squirting.jpg'),
              ('ירוקת החמור (Ecballium elaterium): הפרי מתפקע במגע וזורק את זרעיו. אלבוים מעיר שמצמח זה אין מפיקים שמן. השם הערבי שכתב הרמב"ם, עלקם, מזוהה בדרך כלל עם צמח זה, וכך מונה אותו אלבוים.', 'Squirting cucumber (Ecballium elaterium): the fruit bursts when touched and shoots out its seeds. Elbaum remarks that no oil is made from this plant. The Arabic name written by the Rambam, alqam, is usually this plant, and so Elbaum counts him.'),
              also=[RA('2:2', 'פקועות בלשון ערבי עלק"ס'), RES(ELB + 'no. 101')], status='disputed'),
         view(('רש"י, ברטנורא; ערוך, פירוש שני', 'Rashi, Bartenura; Aruch, second explanation'), 'Rashi, Shabbat 24b', Q(R('24b'), 'פקועות - דלעת מדברי'), None, ('דלעת מדברית, בלי סימן נוסף. אין תמונה, כי המין לא נאמר.', 'A wild gourd, with no further sign. No picture, because the kind is not stated.'),
              also=[BA('2:2', 'פקועות. דלעת מדברית'), AR('0258', 'פקועות', 'ויש מפרשים דילועי מדבריות')], status='unknown')], 'disputed'))
    L.append(item('sh-2-2-zayit', '2:2', 'photo', ('שמן זית', 'Olive oil'),
        ('לרבי טרפון זהו השמן היחיד המותר. להלכה מותרים שאר השמנים, חוץ מאלה שנאסרו, ושמן זית מצוה מן המובחר.', 'For Rabbi Tarfon it is the only permitted oil. In practice the other oils are permitted, except those that were forbidden, and olive oil is the best way of the mitzvah.'),
        [view(('רבי טרפון; שולחן ערוך', 'Rabbi Tarfon; Shulchan Aruch'), 'Shabbat 24b', Q(G('24b'), 'רַבִּי טַרְפוֹן אוֹמֵר: אֵין מַדְלִיקִין אֶלָּא בְּשֶׁמֶן זַיִת בִּלְבַד'), O('zayit-olives.jpg'), ('זיתים על העץ (Olea europaea).', 'Olives on the tree (Olea europaea).'), more=[(O('oil-olive.jpg'), 'שמן זית', 'Olive oil')],
              also=[('שולחן ערוך', 'Shulchan Aruch', 'Orach Chayim 264:6', Q(SA, 'ומכל מקום שמן זית מצוה מן המובחר')), YA('2:2', 'דהוא הדולק יותר יפה ובהיר')], status='certain')], 'certain'))
    L.append(item('sh-2-2-tzori', '2:2', 'photo', ('צרי (אפרסמון)', 'Tzori (balsam)'),
        ('לא במשנה אלא בברייתא: שמן בושם יקר. אסור מפני שריחו נודף ויסתפק ממנו, ועוד מפני שהוא עף ודולק.', 'Not in the Mishnah but in a baraisa: a costly perfume oil. Forbidden because its scent spreads and he may use some of it, and also because it flies up and burns.'),
        [view(('רבי שמעון בן אלעזר', 'Rabbi Shimon ben Elazar'), 'Shabbat 26a', Q(G('26a'), 'צֳרִי אֵינוֹ אֶלָּא שְׂרָף מֵעֲצֵי הַקְּטָף'), O('tzori-balsam.jpg'),
              ('שרף של עץ הקטף. זיהוי עמר ושוויקי: Commiphora gileadensis; התמונה מן הגן הבוטני בעין גדי. רב יוסף מזכיר מלקטי אפרסמון מעין גדי עד רמתא.', 'The resin of the ketaf tree. Amar and Shwiky identify it as Commiphora gileadensis; the picture is from the botanical garden of Ein Gedi. Rav Yosef speaks of gatherers of balsam from Ein Gedi to Ramsa.'),
              also=[('רבה', 'Rabbah', 'Shabbat 25b', Q(G('25b'), 'מִתּוֹךְ שֶׁרֵיחוֹ נוֹדֵף גְּזֵרָה שֶׁמָּא יִסְתַּפֵּק מִמֶּנּוּ')), ('רב יוסף', 'Rav Yosef', 'Shabbat 26a', Q(G('26a'), 'אֵלּוּ מְלַקְּטֵי אֲפַרְסְמוֹן מֵעֵין גֶּדִי וְעַד רָמְתָא')), AR('0278', 'צרי', 'שרף היוצא מן העץ'),
                    RES('Z. Amar and A. Shwiky, Bameh Madlikin (Elkana 2003), introduction')], status='probable')], 'probable'))
    # ------------------------------------------------ mishnah 3
    L.append(item('sh-2-3-pishtan', '2:3', 'photo', ('כל היוצא מן העץ, חוץ מפשתן', 'Whatever comes from a tree, except flax'),
        ('פשתן נקרא עץ בפסוק "ותטמנם בפשתי העץ", ובכל זאת מותר לפתילה. נחלקו מה דין צמר גפן וקנבוס.', 'Flax is called a tree in the verse "and hid them in the flax of the tree", and still it is permitted for a wick. The dispute: cotton and hemp.'),
        [view(('רש"י', 'Rashi'), 'Rashi, Shabbat 27b', Q(R('27b'), 'אין מדליקין בו - לעשות פתילה מקנבוס ובגד קנבוס מצמר גפן'), O('qiq-cotton.jpg'), ('צמר גפן (בתמונה) וקנבוס הם "יוצא מן העץ" ואסורים.', 'Cotton (in the picture) and hemp are "coming from a tree" and forbidden.'),
              also=[RS('26a', 'יוצא מן העץ - כמו קנבוס וצמר גפן')], status='disputed'),
         view(('תוספות, ברטנורא, שולחן ערוך', 'Tosafos, Bartenura, Shulchan Aruch'), 'Tosafot, Shabbat 27b', Q(T('27b'), 'ודאי מותר להדליק בקנבוס וצמר גפן דאינם יוצאים מן העץ אלא זרע הוא'), O('chosen-flax.jpg'),
              ('צמר גפן וקנבוס הם מיני זרע ומותרים. גם הפשתן (בתמונה) הוא זרע, והוצרך להיאמר רק מפני שהפסוק קורא לו עץ.', 'Cotton and hemp are kinds of seed and permitted. Flax (in the picture) too is a seed; it had to be mentioned only because the verse calls it a tree.'),
              also=[BA('2:3', 'וקנבוס וצמר גפן לאו יוצאין מן העץ נינהו, אלא מיני זרע הן הילכך מדליקין בהן'), ('רמב"ם', 'Rambam', 'Rambam, Hilchot Shabbat 5:5', Q(RMB, 'כְּגוֹן פִּשְׁתָּה נְפוּצָה וּבִגְדֵי שֵׁשׁ וְצֶמֶר גֶּפֶן'))], status='disputed')], 'disputed'))
    L.append(item('sh-2-3-beged', '2:3', 'drawing', ('פתילת הבגד שקיפלה ולא הבהבה', 'A wick of cloth, twisted and not singed'),
        ('חתיכת בגד של ג\' על ג\' אצבעות בדיוק, שגדלו אותה לפתילה ולא חרכו אותה באש. האם היא עדיין "בגד"? השיעור הזה הוא לפי רב אושעיא ורב אדא בר אהבה (כח ע"ב); רב המנונא (כט ע"א): המחלוקת היא בפחות משלושה על שלושה, ורש"י: טפחים, ולענין טומאה.', 'A piece of cloth of exactly 3 by 3 fingers, twisted into a wick and not singed in fire. Is it still a "garment"? This measure is that of Rav Oshaya and Rav Ada bar Ahavah (28b); Rav Hamnuna (29a): the dispute is about less than three by three, and Rashi: handbreadths, and about impurity.'),
        [view(('רבי אליעזר', 'Rabbi Eliezer'), 'Shabbat 28b', Q(G('28b'), 'קִיפּוּל אֵינוֹ מוֹעִיל, וּבְמִילְּתַיהּ קַמָּיְיתָא קָיְימָא'), 'ptilat-habeged.svg',
              ('עדיין בגד: מקבל טומאה ואין מדליקים בו. הגמרא מפרשת ביום טוב שחל בערב שבת, משום שבר כלי. רבא: מפני שפתילה שאינה מחורכת אינה דולקת יפה.', 'Still a garment: it can become impure and is not lit. The Gemara explains this for Yom Tov on a Friday, because of a broken vessel. Rava: because a wick that is not singed does not burn well.'),
              also=[RS('28b', 'שקיפלה - כמו שגודלין פתילות'), RS('28b', 'הבהבה - על השלהבת כדי שתהא מחורכת ותדליק יפה'), ('רבא', 'Rava', 'Shabbat 29a', Q(G('29a'), 'לְפִי שֶׁאֵין מַדְלִיקִין בִּפְתִילָה שֶׁאֵינָהּ מְחוֹרֶכֶת')), RA('2:3', 'היא ג\' אצבעות על ג\' אצבעות מצומצמות'), ('רב המנונא', 'Rav Hamnuna', 'Shabbat 29a', Q(G('29a'), 'הָכָא בְּפָחוֹת מִשְּׁלֹשָׁה עַל שְׁלֹשָׁה עָסְקִינַן'))]),
         view(('רבי עקיבא (וכן ההלכה)', 'Rabbi Akiva (and so is the halachah)'), 'Shabbat 28b', Q(G('28b'), 'קִיפּוּל מוֹעִיל, וּבַטּוֹלֵי בַּטְּלַהּ'), None,
              ('הקיפול ביטל אותה מתורת בגד: טהורה ומדליקים בה.', 'The twisting ended its state as a garment: it stays pure and may be lit.'), also=[BA('2:3', 'והלכה כר׳ עקיבא')])], None))
    # ------------------------------------------------ mishnah 4
    L.append(item('sh-2-4-shefoferet', '2:4', 'drawing', ('שפופרת של ביצה, וחרס', 'The eggshell, and the clay vessel'),
        ('קליפת ביצה נקובה, מלאה שמן, מעל פי הנר, כדי שהשמן ינטוף והנר ידלק זמן רב. אסור שמא יסתפק מן השמן, והמסתפק חייב משום מכבה.', 'A pierced eggshell full of oil above the mouth of the lamp, so that oil drips and the lamp burns long. Forbidden, because he may use some of the oil, and one who does so is liable for extinguishing.'),
        [view(('תנא קמא; רש"י, ברטנורא', 'The first Tanna; Rashi, Bartenura'), 'Rashi, Shabbat 29b', Q(R('29b'), 'ויתקיים הנר שתהא השמן מטפטף כל שעה לתוך הנר וטעמא משום גזרה שמא יסתפק הימנו'), 'ner-shefoferet.svg',
              ('אסור, גם בשפופרת של חרס המאוסה. הקליפה היא הקליפה הקשה העליונה. התפארת ישראל: תולים אותה מעל פי הנר.', 'Forbidden, also with a vessel of clay, which is repulsive. The shell is the hard outer shell. Tiferes Yisrael: it is hung above the mouth of the lamp.'),
              also=[BA('2:4', 'הקליפה הקשה העליונה שהביצה מונחת בתוכה'), RA('2:4', 'הקליפה העליונה הקשה'), YA('2:4', 'ותולה קליפת ביצה מנוקבת מלאה שמן ממעל לפיו'), ('מלאכת שלמה', 'Meleches Shlomo', 'Melechet Shlomo, Shabbat 2:4', Q(MS, 'לאו דוקא על פי הנר סמוך לפה אשר שם הפתילה'))]),
         view(('רבי יהודה', 'Rabbi Yehudah'), 'Shabbat 29b', Q(G('29b'), 'וְרַבִּי יְהוּדָה מַתִּיר'), None, ('מותר, ואינו גוזר.', 'Permitted; he does not make this decree.')),
         view(('חברה היוצר מתחילה', 'Joined by the potter'), 'Shabbat 29b', Q(G('29b'), 'אֲבָל אִם חִבְּרָהּ הַיּוֹצֵר מִתְּחִלָּה — מוּתָּר, מִפְּנֵי שֶׁהוּא כְּלִי אֶחָד'), 'ner-yotzer.svg',
              ('כלי אחד עם הנר: מותר לכל הדעות. גם בעל הבית שחיברו בסיד או בחרסית מבעוד יום.', 'One vessel with the lamp: permitted by all. Also when the owner joined it with plaster or clay before Shabbos.'), also=[('ברייתא', 'Baraisa', 'Shabbat 29b', Q(G('29b'), 'אִם חִבְּרָהּ בְּסִיד וּבְחַרְסִית מוּתָּר'))])], None))
    L.append(item('sh-2-4-keara', '2:4', 'drawing', ('הקערה בצד הנר', 'The bowl beside the lamp'),
        ('קערה מלאה שמן ליד הנר, וקצה הפתילה בתוכה כדי שתשאב. גם כאן חכמים אוסרים ורבי יהודה מתיר. הגמרא מבארת למה נשנו שלושת המקרים.', 'A bowl full of oil beside the lamp, with the end of the wick in it to draw the oil. Here too the Sages forbid and Rabbi Yehudah permits. The Gemara explains why all three cases are taught.'),
        [view(('משנה; ברטנורא, תפארת ישראל', 'Mishnah; Bartenura, Tiferes Yisrael'), 'Shabbat 29b', Q(G('29b'), 'וְיִתֵּן רֹאשׁ הַפְּתִילָה בְּתוֹכָהּ בִּשְׁבִיל שֶׁתְּהֵא שׁוֹאֶבֶת'), 'ner-keara.svg',
              ('הקצה שאינו דולק מונח בקערה, והשמן נמשך דרך הפתילה לראש הדולק.', 'The end that does not burn lies in the bowl, and the oil is drawn through the wick to the burning end.'),
              also=[BA('2:4', 'שהוא יוצא מן הצד לשאוב השמן ונמשך דרך הפתילה לראש הדולק'), YA('2:4', 'קצה השני שאינו דולק')])], None))
    return L
