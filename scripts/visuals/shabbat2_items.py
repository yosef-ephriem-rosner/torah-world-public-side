"""The items of Mishnah Shabbat chapter 2. Facts and quotations only from the sources named in each view."""
def items():
    from __main__ import Q, G, R, T, M, Y, A, RMB, SA, B, RM, YK, MS, view, item
    L = []
    ELB = 'ח"צ אלבוים, מסורת צמחי המשנה, דיסרטציה, בר אילן תשע"ג'
    # ---------------------------------------------------------------- shemen kik
    L.append(item('sh-2-1-kik', '2:1', 'photo', ('שמן קיק', 'Shemen kik (kik oil)'),
        ('השמן נאסר לנר שבת מפני שאינו נמשך יפה אחר הפתילה (שבת כא ע"א); הרמב"ם: "השמן הזה הוא עב ביותר". מאיזה דבר הוא נעשה: מחלוקת בגמרא, וכל דעה כאן לבדה.',
         'An oil that may not be used for the Shabbos lamp, because it is not drawn well after the wick (Shabbos 21a); the Rambam: it is very thick. What it is made of is disputed in the Gemara. Each opinion stands here by itself.'),
        [
         view(('ריש לקיש; הרמב"ם', 'Resh Lakish; Rambam'), 'Shabbat 21a', Q(G('21a'), 'רֵישׁ לָקִישׁ אָמַר: קִיקָיוֹן דְּיוֹנָה'), 'qiq-castor-plant.jpg',
              ('שמן מזרעי הקיקיון (Ricinus communis). רבה בר בר חנה ראה את הצמח: גדל בביצות, עולה על פתחי החנויות, ומגרעיניו עושים שמן. הרמב"ם קורא לו בערבית כרוע, והוא שם הקיקיון המצוי. כל החוקרים שבדק אלבוים מסכימים לזיהוי הזה (לעף, פלדמן, פליקס). זהו השמן הנקרא היום שמן קיק.',
               'Oil from the seeds of the castor plant (Ricinus communis). Rabbah bar bar Chanah saw the plant: it grows in swamps, is trained over the doors of shops, and oil is made from its seeds. The Rambam gives its Arabic name, khirwa, which is the castor plant. All researchers listed by Elbaum agree (Löw, Feldman, Feliks). It is the castor oil of today.'),
              more=[('qiq-castor-capsules.jpg', 'הפירות הקוצניים; בתוכם הזרעים', 'The spiny fruits; the seeds are inside'),
                    ('qiq-castor-seeds.jpg', 'זרעי הקיקיון, שמהם סוחטים את השמן', 'Castor seeds, from which the oil is pressed')],
              also=[('רבה בר בר חנה', 'Rabbah bar bar Chanah', 'Shabbat 21a', Q(G('21a'), 'לְדִידִי חֲזִי לִי קִיקָיוֹן דְּיוֹנָה, וְלִצְלוּלִיבָא דָּמֵי וּמִדֻּפְשְׁקֵי רָבֵי, וְעַל פּוּם חַנְוָתָא מַדְלָן יָתֵיהּ, וּמִפַּרְצִידוֹהִי עָבְדִי מִשְׁחָא')),
                    ('רש"י', 'Rashi', 'Rashi, Shabbat 21a', Q(R('21a'), 'ומדפשקי רבי - בבצעי המים הוא גדל')),
                    ('רמב"ם', 'Rambam', 'Rambam, commentary on Mishnah Shabbat 2:1', Q(RM, 'שמן קיק הם זרועי עשב שמנים ונקראים בערבי כרו"ע והשמן הזה הוא עב ביותר')),
                    ('ברטנורא, פירוש שני', 'Bartenura, second explanation', 'Bartenura, Shabbat 2:1', Q(B, 'ויש מפרשים קיקיון דיונה והוא עשב שעליו גדולים ונקרא בערבי כרו״ע, והשמן היוצא ממנו עב ביותר')),
                    ('ערוך', 'Aruch', 'Aruch, s.v. קק', Q(A('0298'), 'ריש לקיש אמר קיקיון דיונה פי\' יש לו פרי שעושין ממנו שמן')),
                    ('חוקרים', 'Researchers', 'I. Löw, Aramäische Pflanzennamen (1881), no. 298; M. Jastrow, Dictionary, s.v. קיקיון; ' + 'H. Z. Elbaum, Masoret Tzimchei HaMishnah (Bar-Ilan 2013), no. 118', '')],
              status='probable'),
         view(('רב יצחק בריה דרב יהודה; רש"י', 'Rav Yitzchak son of Rav Yehudah; Rashi'), 'Shabbat 21a', Q(G('21a'), 'רַב יִצְחָק בְּרֵיהּ דְּרַב יְהוּדָה אָמַר: מִשְׁחָא דְּקָאזָא'), 'qiq-cotton.jpg',
              ('שמן מגרעיני הצמר גפן (כותנה). כך פירש רש"י את "משחא דקאזא", וכן הפירוש הראשון בברטנורא, התפארת ישראל ולשון השולחן ערוך.',
               'Oil from cotton seeds. So Rashi explains "mishcha d\'kaza"; it is the first explanation of the Bartenura, the explanation of the Tiferes Yisrael, and the wording of the Shulchan Aruch.'),
              more=[('qiq-cotton-plate.jpg', 'ציור ישן של הכותנה; למטה (a) הגרעין', 'Old plate of the cotton plant; below (a) the seed')],
              also=[('רש"י', 'Rashi', 'Rashi, Shabbat 21a', Q(R('21a'), 'משחא דקאזא - שמן שעושין מגרעיני צמר גפן שקורין קוטו"ן')),
                    ('ערוך', 'Aruch', 'Aruch, s.v. קזא', Q(A('0283'), 'הוא שמן של גרעינין שיש בצמר גפן שעושים בגדים ממנו')),
                    ('ברטנורא, פירוש ראשון', 'Bartenura, first explanation', 'Bartenura, Shabbat 2:1', Q(B, 'שמן היוצא מגרעינים שבתוך הצמר גפן שקורין קוטו״ן')),
                    ('תפארת ישראל', 'Tiferes Yisrael', 'Yachin, Shabbat 2:1', Q(YK, 'שמן שמוציאין מהגרגרים של צמר גפן')),
                    ('שולחן ערוך', 'Shulchan Aruch', 'Orach Chayim 264:3', Q(SA, 'ולא בשמן העשוי מצמר גפן'))],
              status='disputed'),
         view(('שמואל; ירושלמי', 'Shmuel; Yerushalmi'), 'Shabbat 21a', Q(G('21a'), 'עוֹף אֶחָד יֵשׁ בִּכְרַכֵּי הַיָּם וְקִיק שְׁמוֹ'), 'qiq-pelican.jpg',
              ('שמן של עוף הנמצא בכרכי הים. בירושלמי: הוא הקאת האמורה בתורה. איזה עוף הוא: לא נאמר בגמרא וברש"י. בתמונה שקנאי, כדעת יאסטרוב במילונו; זיהוי זה אינו ודאי.',
               'Oil of a bird found in the cities of the sea. The Yerushalmi: it is the kaas of the Torah. Which bird this is, the Gemara and Rashi do not say. The picture shows a pelican, the identification of Jastrow\'s dictionary; it is not certain.'),
              also=[('רש"י', 'Rashi', 'Rashi, Shabbat 21a', Q(R('21a'), 'בשמן קיק - שמן של עוף אחד נותנין בנר ודולק')),
                    ('ירושלמי', 'Yerushalmi', 'Yerushalmi Shabbat 2:1', Q(Y('2.1'), 'עוֹף הוּא וּשְׁמוֹ קִיק. תָּנֵּי רִבִּי יִשְׁמָעֵאל. וְאֶת הַקָּאָת זֶה קִיק')),
                    ('יאסטרוב', 'Jastrow', 'M. Jastrow, Dictionary, s.v. קיק I ("pelican")', '')],
              status='unknown'),
         view(('רבי יוסה בשם רבי אילא, ירושלמי', 'Rabbi Yosa in the name of Rabbi Ila, Yerushalmi'), 'Yerushalmi Shabbat 2:1', Q(Y('2.1'), 'רִבִּי יוֹסֵה בְשֵׁם רִבִּי לִיָיא. קִיסּוֹסָא'), 'qiq-ivy.jpg',
              ('"קיסוסא". יאסטרוב מפרש, בסימן שאלה, שמן מזרעי קיסוס; אלבוים: המילה היוונית לקיסוס (Hedera helix, בתמונה). לדברי ז\' עמר לא ידוע על שמן שנעשה מן הקיסוס, ואולי זה שיבוש של "קיקוסא", כלומר קיקיון. הפני משה מפרש אחרת: שמן מגרעיני צמר גפן.',
               '"Kisosa". Jastrow explains, with a question mark, oil of ivy seeds; Elbaum: the Greek word for ivy (Hedera helix, in the picture). Z. Amar notes that no oil made from ivy is known, and that the word may be a mistake for "kikosa", castor. The Pnei Moshe explains differently: cotton seed oil.'),
              also=[('פני משה', 'Pnei Moshe', 'Pnei Moshe, Yerushalmi Shabbat 2:1', Q(Y('2.1', 'Penei Moshe'), 'קיסיסא הוא שמן הנעשה מגרעיני צמר גפן שקורין קוטין')),
                    ('חוקרים', 'Researchers', 'M. Jastrow, Dictionary, s.v. קיסוסא; H. Z. Elbaum, Masoret Tzimchei HaMishnah (Bar-Ilan 2013), no. 118 and note 1284 (there also Z. Amar)', '')],
              status='disputed'),
        ], 'disputed'))
    from shabbat2_rest import rest
    return rest(L)
