// "A hope": small page about the Hizma idea (the owner, 27 December 2026). Text must stay true: concept only, no approval, no land.
(function () {
  const L = () => document.documentElement.lang === 'he';
  const PICS = [
    ['cave', 'A gentle river that passes through a cave, with a dry path beside it', 'נחל רגוע שעובר דרך מערה, ולצידו שביל יבש'],
    ['bake', 'A baking workshop for families in the community house', 'סדנת אפייה למשפחות בבית הקהילה'],
    ['room', 'A simple guest room that looks at the trees', 'חדר אירוח פשוט שמשקיף אל העצים'],
    ['hall', 'A hall for simchas', 'אולם לשמחות']];
  window.hizmaPage = function () {
    const he = L(), T = (e, h) => he ? h : e;
    document.title = T('A hope: Hizma — Torah World', 'תקווה: חיזמא — עולם התורה');
    document.getElementById('app').innerHTML = `<article class="hizma"><h1>${T('A hope: Hizma', 'תקווה: חיזמא')}</h1>
      <p class="hzlead">${T('One day we hope to build a place where families can rest, learn and be together: a forest under glass, a quiet river, rooms for guests, and room for learning and workshops.', 'אנחנו מקווים לבנות יום אחד מקום שבו משפחות יוכלו לנוח, ללמוד ולהיות יחד: יער תחת גג זכוכית, נחל שקט, חדרי אירוח, ומקום ללימוד ולסדנאות.')}</p>
      <p class="hznote"><b>${T('This is only an idea.', 'זהו רעיון בלבד.')}</b> ${T('The place we drew it for is a valley beside Pisgat Ze\'ev in Jerusalem. That land is not ours, and by law it is a nature park today. Nothing is approved, nothing is being built, and we do not collect money for it here.', 'המקום שעבורו ציירנו את הרעיון הוא עמק ליד פסגת זאב בירושלים. הקרקע אינה שלנו, ולפי החוק היא היום פארק טבע. שום דבר לא אושר, שום דבר לא נבנה, ואיננו אוספים כאן כסף למטרה זו.')}</p>
      <div class="hzpics">${PICS.map(p => `<figure><img src="/hizma/${p[0]}.webp" width="1200" height="675" loading="lazy" alt="${T(p[1], p[2])}"><figcaption>${T(p[1], p[2])}</figcaption></figure>`).join('')}</div>
      <p class="mut">${T('Computer drawings of the idea, not photos of a real place. Made in Blender with free CC0 models and surfaces from Poly Haven.', 'הדמיות מחשב של הרעיון, לא צילומים של מקום אמיתי. נעשו בתוכנת Blender עם דגמים ומרקמים חופשיים (CC0) מאתר Poly Haven.')}</p>
      <p><a href="#/">${T('Back to the library', 'חזרה לספרייה')}</a></p></article>`;
  };
})();
