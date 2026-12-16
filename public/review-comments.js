/* Point-comment overlay for design review. Loaded only by review.html (never by index.html).
   Click "Comment" -> click any element -> write a note. Notes live in this browser (localStorage).
   "Export" copies all notes as Markdown (and downloads JSON) so they can be pasted back to Claude. */
(function () {
  'use strict';
  var KEY = 'tw-review-comments-v1';
  var comments = load();
  var mode = false, hoverEl = null, draft = null, panelOpen = false;

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(comments)); } catch (e) {} }
  function route() { return location.hash || '#/'; }

  /* ---------- UI (shadow DOM so site CSS cannot affect it) ---------- */
  var host = document.createElement('div');
  host.id = 'rv-host';
  host.style.cssText = 'all:initial;position:fixed;inset:0;z-index:2147483647;pointer-events:none';
  var sh = host.attachShadow({ mode: 'open' });
  sh.innerHTML =
    '<style>' +
    ':host{font:14px/1.4 system-ui,sans-serif}*{box-sizing:border-box}' +
    '.hl{position:fixed;border:2px solid #e8336d;background:rgba(232,51,109,.12);pointer-events:none;display:none;border-radius:3px}' +
    '.tag{position:fixed;background:#e8336d;color:#fff;font:11px/1 monospace;padding:3px 5px;border-radius:3px;display:none;pointer-events:none;max-width:60vw;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.pin{position:fixed;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:#e8336d;color:#fff;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.4);pointer-events:auto;cursor:pointer;display:flex;align-items:center;justify-content:center}' +
    '.pin b{transform:rotate(45deg);font:700 12px system-ui}.pin.done{background:#6b7280}' +
    '.bar{position:fixed;left:12px;bottom:12px;display:flex;gap:6px;pointer-events:auto}' +
    'button{font:600 13px system-ui;border:0;border-radius:8px;padding:9px 12px;cursor:pointer;background:#111827;color:#fff;box-shadow:0 2px 8px rgba(0,0,0,.35)}' +
    'button.on{background:#e8336d}button.sec{background:#fff;color:#111827;border:1px solid #d1d5db}' +
    '.box{position:fixed;width:300px;background:#fff;color:#111827;border-radius:10px;box-shadow:0 8px 30px rgba(0,0,0,.4);padding:12px;pointer-events:auto;display:none}' +
    '.box small{display:block;color:#6b7280;font:11px monospace;margin-bottom:6px;word-break:break-all;max-height:3.6em;overflow:hidden}' +
    'textarea{width:100%;height:84px;font:14px system-ui;padding:8px;border:1px solid #d1d5db;border-radius:6px;resize:vertical;color:#111827;background:#fff}' +
    '.row{display:flex;gap:6px;justify-content:flex-end;margin-top:8px}' +
    '.panel{position:fixed;right:12px;bottom:60px;width:min(380px,calc(100vw - 24px));max-height:60vh;overflow:auto;background:#fff;color:#111827;border-radius:10px;box-shadow:0 8px 30px rgba(0,0,0,.4);padding:10px;pointer-events:auto;display:none}' +
    '.it{border-bottom:1px solid #e5e7eb;padding:8px 2px}.it:last-child{border:0}' +
    '.it .m{color:#6b7280;font:11px monospace;word-break:break-all}.it p{margin:4px 0;white-space:pre-wrap}.it.done p{text-decoration:line-through;opacity:.6}' +
    '.it .a{display:flex;gap:10px;font-size:12px}.it .a span{color:#2563eb;cursor:pointer}' +
    '.empty{color:#6b7280;padding:8px}' +
    '.note{position:fixed;left:50%;top:12px;transform:translateX(-50%);background:#111827;color:#fff;padding:8px 12px;border-radius:8px;pointer-events:none;display:none;font-size:13px}' +
    '</style>' +
    '<div class="hl"></div><div class="tag"></div><div id="pins"></div>' +
    '<div class="box"><small></small><textarea placeholder="What should change here?"></textarea>' +
    '<div class="row"><button class="sec" data-a="cancel">Cancel</button><button data-a="save">Save</button></div></div>' +
    '<div class="panel"></div><div class="note"></div>' +
    '<div class="bar"><button data-a="mode">💬 Comment</button><button class="sec" data-a="list">List (0)</button></div>';
  var $ = function (s) { return sh.querySelector(s); };
  var hl = $('.hl'), tag = $('.tag'), pinsEl = $('#pins'), box = $('.box'), ta = $('textarea'),
      panel = $('.panel'), note = $('.note'), modeBtn = sh.querySelector('[data-a=mode]'), listBtn = sh.querySelector('[data-a=list]');

  function mount() { if (!host.isConnected) document.documentElement.appendChild(host); }
  function toast(t) { note.textContent = t; note.style.display = 'block'; clearTimeout(toast.t); toast.t = setTimeout(function () { note.style.display = 'none'; }, 2200); }

  /* ---------- selector + anchoring ---------- */
  function esc(s) { return (window.CSS && CSS.escape) ? CSS.escape(s) : String(s).replace(/[^\w-]/g, '\\$&'); }
  function selectorFor(el) {
    var parts = [];
    while (el && el.nodeType === 1 && el !== document.body && parts.length < 8) {
      if (el.id && document.querySelectorAll('#' + esc(el.id)).length === 1) { parts.unshift('#' + esc(el.id)); break; }
      var s = el.tagName.toLowerCase();
      var cls = Array.prototype.filter.call(el.classList, function (c) { return /^[A-Za-z][\w-]{0,30}$/.test(c); }).slice(0, 2);
      if (cls.length) s += '.' + cls.map(esc).join('.');
      var p = el.parentElement;
      if (p) {
        var same = Array.prototype.filter.call(p.children, function (c) { return c.tagName === el.tagName; });
        if (same.length > 1) s += ':nth-of-type(' + (same.indexOf(el) + 1) + ')';
      }
      parts.unshift(s);
      el = p;
    }
    return parts.join(' > ');
  }
  function findEl(c) { try { return document.querySelector(c.selector); } catch (e) { return null; } }
  function pinPos(c) {
    var el = findEl(c); if (!el) return null;
    var r = el.getBoundingClientRect(); if (!r.width && !r.height) return null;
    return { x: r.left + r.width * c.fx, y: r.top + r.height * c.fy };
  }
  function inHost(t) { return t === host || (t && host.contains && host.contains(t)); }

  /* ---------- pins ---------- */
  var raf = 0;
  function schedule() { if (!raf) raf = requestAnimationFrame(function () { raf = 0; render(); }); }
  function render() {
    mount();
    var cur = comments.filter(function (c) { return c.route === route(); });
    pinsEl.innerHTML = '';
    cur.forEach(function (c) {
      var pos = pinPos(c); if (!pos) return;
      if (pos.x < -20 || pos.y < -20 || pos.x > innerWidth + 20 || pos.y > innerHeight + 20) return;
      var d = document.createElement('div');
      d.className = 'pin' + (c.done ? ' done' : '');
      d.style.left = pos.x + 'px'; d.style.top = pos.y + 'px';
      d.innerHTML = '<b>' + (comments.indexOf(c) + 1) + '</b>'; d.title = c.text;
      d.onclick = function (e) { e.stopPropagation(); panelOpen = true; renderPanel(); };
      pinsEl.appendChild(d);
    });
    listBtn.textContent = 'List (' + comments.length + ')';
    modeBtn.className = mode ? 'on' : '';
    modeBtn.textContent = mode ? '✕ Stop commenting' : '💬 Comment';
  }
  function renderPanel() {
    panel.style.display = panelOpen ? 'block' : 'none';
    if (!panelOpen) return;
    var h = '<div class="row" style="margin:0 0 6px;justify-content:flex-start"><button data-a="copy">Copy for Claude</button><button class="sec" data-a="json">Download JSON</button><button class="sec" data-a="clear">Clear all</button></div>';
    if (!comments.length) h += '<div class="empty">No comments yet. Click “Comment”, then click anything on the page.</div>';
    comments.forEach(function (c, i) {
      h += '<div class="it' + (c.done ? ' done' : '') + '"><div class="m">#' + (i + 1) + ' · ' + c.route + ' · ' + escHtml(c.selector) + '</div><p>' + escHtml(c.text) + '</p>' +
        '<div class="a"><span data-a="go" data-i="' + i + '">Show</span><span data-a="done" data-i="' + i + '">' + (c.done ? 'Reopen' : 'Done') + '</span><span data-a="del" data-i="' + i + '">Delete</span></div></div>';
    });
    panel.innerHTML = h;
  }
  function escHtml(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* ---------- selecting ---------- */
  function setMode(on) {
    mode = on; if (!on) { hoverEl = null; hl.style.display = tag.style.display = 'none'; }
    document.documentElement.style.cursor = on ? 'crosshair' : '';
    render();
  }
  document.addEventListener('mousemove', function (e) {
    if (!mode || draft) return;
    var el = document.elementFromPoint(e.clientX, e.clientY);
    if (!el || inHost(el)) { hl.style.display = tag.style.display = 'none'; hoverEl = null; return; }
    hoverEl = el; var r = el.getBoundingClientRect();
    hl.style.cssText = 'display:block;left:' + r.left + 'px;top:' + r.top + 'px;width:' + r.width + 'px;height:' + r.height + 'px';
    tag.textContent = selectorFor(el).split(' > ').slice(-2).join(' > ');
    tag.style.cssText = 'display:block;left:' + Math.max(0, r.left) + 'px;top:' + Math.max(0, r.top - 18) + 'px';
  }, true);
  function swallow(e) { if (mode && !inHost(e.target)) { e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation(); return true; } return false; }
  ['mousedown', 'mouseup', 'pointerdown', 'pointerup', 'touchstart', 'touchend', 'dblclick', 'contextmenu', 'submit'].forEach(function (t) { document.addEventListener(t, swallow, true); });
  document.addEventListener('click', function (e) {
    if (!mode || inHost(e.target)) return;
    e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
    if (draft) return;
    var el = document.elementFromPoint(e.clientX, e.clientY); if (!el || inHost(el)) return;
    var r = el.getBoundingClientRect();
    var sel = (window.getSelection && String(getSelection())) || '';
    draft = {
      selector: selectorFor(el),
      fx: r.width ? (e.clientX - r.left) / r.width : .5, fy: r.height ? (e.clientY - r.top) / r.height : .5,
      tagName: el.tagName.toLowerCase(),
      elText: (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 120),
      selectedText: sel.trim().slice(0, 200),
      route: route(), x: e.clientX, y: e.clientY
    };
    box.querySelector('small').textContent = draft.selector + (draft.selectedText ? '  “' + draft.selectedText + '”' : '');
    ta.value = '';
    box.style.display = 'block';
    box.style.left = Math.min(Math.max(8, e.clientX + 12), innerWidth - 316) + 'px';
    box.style.top = Math.min(Math.max(8, e.clientY + 12), innerHeight - 190) + 'px';
    hl.style.display = tag.style.display = 'none';
    setTimeout(function () { ta.focus(); }, 0);
  }, true);

  function closeBox() { draft = null; box.style.display = 'none'; }
  function saveDraft() {
    var t = ta.value.trim(); if (!t || !draft) { closeBox(); return; }
    comments.push({
      id: Date.now().toString(36), route: draft.route, selector: draft.selector, fx: draft.fx, fy: draft.fy,
      tag: draft.tagName, elText: draft.elText, selectedText: draft.selectedText, text: t, done: false,
      theme: document.documentElement.dataset.theme || '', scheme: document.documentElement.dataset.scheme || '',
      lang: document.documentElement.lang, dir: document.documentElement.dir,
      viewport: innerWidth + 'x' + innerHeight, ua: /Mobi|Android/i.test(navigator.userAgent) ? 'mobile' : 'desktop', time: new Date().toISOString()
    });
    save(); closeBox(); render(); if (panelOpen) renderPanel(); toast('Saved comment #' + comments.length);
  }

  /* ---------- export ---------- */
  function toMarkdown() {
    var out = ['# Torah World review comments', 'Page: ' + location.origin + '/review.html', 'Exported: ' + new Date().toISOString(), ''];
    comments.forEach(function (c, i) {
      out.push('## #' + (i + 1) + (c.done ? ' (marked done)' : ''));
      out.push('- Route: `' + c.route + '`');
      out.push('- Element: `' + c.selector + '`' + (c.elText ? ' — text: “' + c.elText + '”' : ''));
      if (c.selectedText) out.push('- Selected text: “' + c.selectedText + '”');
      out.push('- Context: ' + [c.viewport, c.ua, c.scheme && ('scheme=' + c.scheme), c.theme && ('theme=' + c.theme), c.dir, c.lang].filter(Boolean).join(', '));
      out.push('- Comment: ' + c.text.replace(/\n/g, '\n  '));
      out.push('');
    });
    return out.join('\n');
  }
  function copy(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(text);
    var t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); return Promise.resolve();
  }

  /* ---------- events ---------- */
  sh.addEventListener('click', function (e) {
    var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
    var i = +e.target.getAttribute('data-i');
    if (a === 'mode') { setMode(!mode); }
    else if (a === 'list') { panelOpen = !panelOpen; renderPanel(); }
    else if (a === 'cancel') closeBox();
    else if (a === 'save') saveDraft();
    else if (a === 'copy') { if (!comments.length) return toast('Nothing to copy'); copy(toMarkdown()).then(function () { toast('Copied. Paste it into the chat.'); }); }
    else if (a === 'json') {
      var b = new Blob([JSON.stringify(comments, null, 2)], { type: 'application/json' }), l = document.createElement('a');
      l.href = URL.createObjectURL(b); l.download = 'torah-world-review-comments.json'; l.click();
    }
    else if (a === 'clear') { if (comments.length && confirm('Delete all ' + comments.length + ' comments?')) { comments = []; save(); render(); renderPanel(); } }
    else if (a === 'del') { comments.splice(i, 1); save(); render(); renderPanel(); }
    else if (a === 'done') { comments[i].done = !comments[i].done; save(); render(); renderPanel(); }
    else if (a === 'go') {
      var c = comments[i];
      if (c.route !== route()) { location.hash = c.route; setTimeout(function () { var el = findEl(c); if (el) el.scrollIntoView({ block: 'center' }); schedule(); }, 400); }
      else { var el = findEl(c); if (el) el.scrollIntoView({ block: 'center' }); else toast('Element no longer on this page'); schedule(); }
    }
  });
  addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { if (draft) closeBox(); else if (mode) setMode(false); }
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey) && draft) saveDraft();
  }, true);
  addEventListener('scroll', schedule, true);
  addEventListener('resize', schedule);
  addEventListener('hashchange', function () { setTimeout(schedule, 300); schedule(); });
  new MutationObserver(function (m) {
    if (m.every(function (r) { return inHost(r.target); })) return; schedule();
  }).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['class', 'style', 'hidden', 'data-theme', 'data-scheme'] });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', render); else render();
  setTimeout(render, 800);
})();
