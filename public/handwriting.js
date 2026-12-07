/* Handwriting -> text: upload photos, an AI agent transcribes (iterating on unclear parts), result appears here. API: worker/hw.js */
(function () {
  const H = () => document.documentElement.lang === 'he', T = (en, he) => H() ? he : en;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const ST = { queued: ['Waiting for the transcriber', 'ממתין לתמלול'], working: ['Being transcribed…', 'בתהליך תמלול…'], review: ['Done - some words unclear', 'הושלם - יש מילים לא ברורות'], done: ['Done', 'הושלם'], failed: ['Failed - try again', 'נכשל - נסו שוב'] };
  const row = j => `<a class="card" href="#/handwriting/${j.id}"><b>${esc(j.title)}</b> <span class="mut">· ${j.pages} ${T('page(s)', 'עמודים')} · ${esc(ST[j.status][H() ? 1 : 0])}</span></a>`;
  window.handwritingPage = async function (id) {
    const app = document.getElementById('app');
    if (id) return view(app, id);
    app.innerHTML = `<div class="card"><h2 style="margin:0 0 4px">${T('Handwriting to text', 'כתב יד לטקסט')}</h2>
      <p class="mut">${T('Upload clear photos of handwritten pages (Hebrew, Aramaic or English). An AI transcriber types them up and re-checks unclear words, then the text appears here. Photos stay private and are only used for this. Usually takes from a few minutes to a few hours.', 'העלו תמונות ברורות של דפים בכתב יד (עברית, ארמית או אנגלית). מתמלל בינה מלאכותית מקליד אותם ובודק שוב מילים לא ברורות, והטקסט יופיע כאן. התמונות פרטיות ומשמשות רק לכך. לרוב לוקח מכמה דקות עד כמה שעות.')}</p>
      <input id="hw-t" placeholder="${T('Title (optional)', 'כותרת (לא חובה)')}" style="width:100%" maxlength="120">
      <select id="hw-l" style="margin-top:6px"><option value="he">${T('Hebrew / Aramaic', 'עברית / ארמית')}</option><option value="en">English</option><option value="mix">${T('Mixed', 'מעורב')}</option></select>
      <input id="hw-h" placeholder="${T('Hints (optional): topic, abbreviations, names, style…', 'רמזים (לא חובה): נושא, ראשי תיבות, שמות, סגנון…')}" style="width:100%;margin-top:6px" maxlength="600">
      <input id="hw-f" type="file" accept="image/*" multiple style="margin-top:8px">
      <label style="display:block;margin-top:6px"><input type="checkbox" id="hw-r"> ${T('These pages are mine, or I may have them transcribed.', 'הדפים שלי, או שמותר לי לתמלל אותם.')}</label>
      <label style="display:block;margin-top:6px"><input type="checkbox" id="hw-tr"> ${T('Optional: let my pages and the final text be used to train our Hebrew handwriting reader (default: no, stays private).', 'לא חובה: מאשר/ת להשתמש בדפים ובטקסט הסופי לאימון קורא כתב היד שלנו (ברירת מחדל: לא, נשאר פרטי).')}</label>
      <div class="row" style="margin-top:8px"><button id="hw-g">${T('Upload', 'העלאה')}</button></div></div><div id="hw-l2"></div>`;
    document.getElementById('hw-g').onclick = async () => {
      if (!(await window.needLogin())) return; const f = document.getElementById('hw-f').files; if (!f.length) return window.toast(T('Choose photos first', 'בחרו תמונות קודם'));
      const fd = new FormData(); fd.append('title', document.getElementById('hw-t').value); fd.append('lang', document.getElementById('hw-l').value); fd.append('hint', document.getElementById('hw-h').value);
      fd.append('rights', document.getElementById('hw-r').checked ? 'yes' : 'no'); fd.append('train', document.getElementById('hw-tr').checked ? 'yes' : 'no'); for (const x of f) fd.append('files', x);
      const b = document.getElementById('hw-g'); b.disabled = true; b.textContent = '…';
      try { const r = await fetch('/api/hw', { method: 'POST', body: fd }); const j = await r.json(); if (!r.ok) throw new Error(j.error || 'failed'); location.hash = '#/handwriting/' + j.id; }
      catch (e) { window.toast(e.message); b.disabled = false; b.textContent = T('Upload', 'העלאה'); }
    };
    if (window.ME) { try { const r = await window.api('/hw'); document.getElementById('hw-l2').innerHTML = '<h3>' + T('My uploads', 'ההעלאות שלי') + '</h3>' + (r.jobs.map(row).join('') || '<p class="mut">' + T('Nothing yet.', 'עדיין כלום.') + '</p>'); } catch (e) { } }
  };
  async function view(app, id) {
    app.innerHTML = '…';
    try {
      const j = await window.api('/hw/' + id), busy = j.status === 'queued' || j.status === 'working';
      app.innerHTML = `<div class="card"><p><a href="#/handwriting">← ${T('Handwriting to text', 'כתב יד לטקסט')}</a></p><h2 style="margin:0">${esc(j.title)}</h2>
        <p class="mut">${esc(ST[j.status][H() ? 1 : 0])} · ${T('round', 'סבב')} ${j.round}${busy ? ' · ' + T('this page refreshes by itself', 'הדף מתרענן לבד') : ''}</p>
        ${j.agent_note ? `<p class="mut">${esc(j.agent_note)}</p>` : ''}
        ${j.text ? `<div class="he" id="hw-x" style="white-space:pre-wrap;line-height:1.9;user-select:text">${esc(j.text)}</div>
          <div class="row" style="margin-top:8px"><button id="hw-cp">${T('Copy', 'העתקה')}</button><button class="ghost" id="hw-nt">${T('Save to my notes (private)', 'שמירה בהערות שלי (פרטי)')}</button></div>` : ''}
        ${j.unclear.length ? `<h3>${T('Unclear parts', 'חלקים לא ברורים')}</h3><ul>${j.unclear.map(u => `<li>${T('page', 'עמוד')} ${u.page}${u.line ? ', ' + T('line', 'שורה') + ' ' + esc(u.line) : ''}: <b class="he">${esc(u.text)}</b> <span class="mut">${esc(u.note)}</span></li>`).join('')}</ul>` : ''}
        ${!busy ? `<h3>${T('Fix or re-check', 'תיקון או בדיקה חוזרת')}</h3><input id="hw-rh" style="width:100%" placeholder="${T('e.g. page 2 line 5 should be “ברכות”; re-check the margin notes', 'למשל: בעמוד 2 שורה 5 צריך להיות “ברכות”; בדקו שוב את ההערות בשוליים')}"><div class="row" style="margin-top:6px"><button id="hw-rt">${T('Send for another round', 'שליחה לסבב נוסף')}</button></div>` : ''}
        <h3>${T('Original pages', 'הדפים המקוריים')}</h3><div>${Array.from({ length: j.pages }, (_, i) => `<img src="/api/hw/${id}/img/${i}" alt="page ${i + 1}" loading="lazy" style="max-width:100%;max-height:320px;margin:4px;border:1px solid var(--line)">`).join('')}</div>
        <div class="row" style="margin-top:10px"><button class="ghost" id="hw-del">${T('Delete this upload and its photos', 'מחיקת ההעלאה והתמונות')}</button></div></div>`;
      const q = i => document.getElementById(i);
      if (q('hw-cp')) q('hw-cp').onclick = () => navigator.clipboard.writeText(j.text).then(() => window.toast(T('Copied', 'הועתק')));
      if (q('hw-nt')) q('hw-nt').onclick = async () => { try { await window.api('/hw/' + id + '/note', { body: {} }); window.toast(T('Saved to your private notes', 'נשמר בהערות הפרטיות')); } catch (e) { window.toast(e.message); } };
      if (q('hw-rt')) q('hw-rt').onclick = async () => { try { await window.api('/hw/' + id + '/retry', { body: { hint: q('hw-rh').value } }); view(app, id); } catch (e) { window.toast(e.message); } };
      q('hw-del').onclick = async () => { if (!confirm(T('Delete?', 'למחוק?'))) return; await window.api('/hw/' + id + '/delete', { body: {} }); location.hash = '#/handwriting'; };
      if (busy) setTimeout(() => { if (location.hash === '#/handwriting/' + id) view(app, id); }, 30000);
    } catch (e) { app.innerHTML = `<p class="err">${esc(e.message)}</p>`; }
  }
})();
