// SocialNinja extension: runs on every page.
// Draws its own UI inside a shadow root so page styles never clash with it.
(() => {
  if (window.__socialNinja) return;
  window.__socialNinja = true;

  const send = (msg) => new Promise((res) => {
    try { chrome.runtime.sendMessage(msg, (r) => { void chrome.runtime.lastError; res(r); }); } catch { res(null); }
  });

  const host = document.createElement('div');
  host.id = 'socialninja-root';
  host.style.cssText = 'all:initial;position:fixed;inset:0;pointer-events:none;z-index:2147483646';
  const root = host.attachShadow({ mode: 'open' });
  root.innerHTML = `<style>
    :host{all:initial}
    *{box-sizing:border-box;font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif}
    button{font:inherit;cursor:pointer;border:0}
    .bubble{position:fixed;display:none;gap:2px;padding:4px;background:#17123A;border-radius:12px;box-shadow:0 12px 30px -8px rgba(0,0,0,.45);pointer-events:auto;animation:pop .18s ease-out}
    .bubble.on{display:flex}
    .bubble button{display:flex;align-items:center;gap:6px;background:none;color:#fff;font-size:13px;font-weight:600;padding:7px 10px;border-radius:9px}
    .bubble button:hover{background:rgba(255,255,255,.12)}
    .bubble svg{width:15px;height:15px}
    .bubble .lg{width:18px;height:18px;margin:0 4px 0 6px}
    @keyframes pop{from{opacity:0;transform:translateY(4px) scale(.96)}}
    .toast{position:fixed;right:20px;bottom:20px;display:flex;align-items:center;gap:10px;background:#17123A;color:#fff;font-size:14px;font-weight:600;padding:12px 16px;border-radius:14px;box-shadow:0 16px 40px -10px rgba(0,0,0,.5);transform:translateY(20px);opacity:0;transition:.3s cubic-bezier(.22,1,.36,1);pointer-events:none}
    .toast.on{transform:none;opacity:1}
    .toast i{width:8px;height:8px;border-radius:50%;background:#12C99B;flex:none}
    .card{position:fixed;right:20px;top:20px;width:320px;max-width:calc(100vw - 40px);background:#fff;color:#17123A;border-radius:18px;box-shadow:0 24px 60px -16px rgba(23,18,58,.5),0 0 0 1px rgba(23,18,58,.08);pointer-events:auto;overflow:hidden;animation:slide .4s cubic-bezier(.22,1,.36,1)}
    @keyframes slide{from{opacity:0;transform:translateX(30px)}}
    .card header{display:flex;align-items:center;gap:10px;padding:12px 14px;background:#17123A;color:#fff}
    .card header b{font-size:13.5px;flex:1}
    .card header button{background:none;color:#BDB8E0;font-size:18px;line-height:1;padding:2px 6px;border-radius:6px}
    .card header button:hover{color:#fff}
    .stripe{display:flex;height:4px}.stripe i{flex:1}
    .card ul{list-style:none;margin:0;padding:6px 14px 4px;max-height:260px;overflow:auto}
    .card li{display:flex;gap:10px;align-items:flex-start;padding:10px 0;border-bottom:1px solid #EEECF6;font-size:14px;line-height:1.45}
    .card li:last-child{border:0}
    .card li p{margin:0;flex:1;white-space:pre-wrap;word-break:break-word}
    .card li button{background:#F1EFF8;color:#17123A;font-size:12px;font-weight:700;padding:5px 9px;border-radius:8px;flex:none}
    .card li button:hover{background:#12C99B;color:#fff}
    .card textarea{display:block;width:calc(100% - 28px);margin:12px 14px 0;min-height:90px;resize:vertical;border:1.5px solid #E3E0F2;border-radius:12px;padding:10px 12px;font-size:14px;color:#17123A;outline:none}
    .card textarea:focus{border-color:#3B5BFF}
    .row{display:flex;gap:8px;align-items:center;padding:12px 14px 14px;flex-wrap:wrap}
    .row label{display:flex;align-items:center;gap:6px;font-size:12.5px;color:#5A557E;font-weight:600}
    .row select{font:inherit;font-size:12.5px;border:1.5px solid #E3E0F2;border-radius:8px;padding:5px 6px;color:#17123A}
    .row .sp{flex:1}
    .go{background:#FFC53D;color:#17123A;font-weight:800;font-size:13.5px;padding:9px 14px;border-radius:999px;box-shadow:0 3px 0 #FF4365}
    .ghost{background:none;color:#5A557E;font-weight:700;font-size:13px;padding:9px 10px}
    .imgbtn{position:fixed;display:none;align-items:center;gap:6px;background:#17123A;color:#fff;font-size:12.5px;font-weight:700;padding:7px 11px;border-radius:999px;pointer-events:auto;box-shadow:0 8px 20px -6px rgba(0,0,0,.5)}
    .imgbtn.on{display:flex}
    .imgbtn svg{width:14px;height:14px}
  </style>
  <div class="bubble" part="bubble">
    <svg class="lg" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="#fff"/><rect x="3" y="11" width="42" height="4" fill="#FF4365"/><rect x="3" y="15" width="42" height="4" fill="#FFC53D"/><rect x="3" y="19" width="42" height="4" fill="#12C99B"/><rect x="9" y="25" width="30" height="10" rx="5" fill="#17123A"/></svg>
    <button data-a="save" title="Save this text"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h12v18l-6-4-6 4z"/></svg>Save</button>
    <button data-a="post" title="Write a post from this text"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h4L19 9l-4-4L4 16z"/></svg>Post</button>
    <button data-a="note" title="Add a note for this site"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 3h10l4 4v14H5z"/><path d="M9 12h6M9 16h4"/></svg>Note</button>
  </div>
  <button class="imgbtn" title="Save this image to SocialNinja"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h12v18l-6-4-6 4z"/></svg>Save</button>
  <div class="toast" role="status"><i></i><span></span></div>`;

  const mount = () => { if (!host.isConnected) (document.body || document.documentElement).appendChild(host); };
  mount();

  const $ = (s) => root.querySelector(s);
  const bubble = $('.bubble'), toastEl = $('.toast'), imgBtn = $('.imgbtn');
  let selText = '';
  let settings = { bubble: true, imageSave: true, siteReminder: true };
  send({ type: 'sn:settings' }).then((s) => { if (s) settings = s; });
  chrome.storage?.onChanged.addListener((c) => { if (c.settings) settings = c.settings.newValue; });

  function toast(text) {
    mount();
    toastEl.querySelector('span').textContent = text;
    toastEl.classList.add('on');
    clearTimeout(toast.t);
    toast.t = setTimeout(() => toastEl.classList.remove('on'), 2400);
  }

  /* ---------- selection bubble ---------- */
  const inOurUi = (e) => e.composedPath().includes(host);
  document.addEventListener('mouseup', (e) => {
    if (inOurUi(e) || !settings.bubble) return;
    setTimeout(() => {
      const sel = window.getSelection();
      const text = sel ? sel.toString().trim() : '';
      if (text.length < 3 || !sel.rangeCount) { bubble.classList.remove('on'); return; }
      const r = sel.getRangeAt(0).getBoundingClientRect();
      if (!r.width && !r.height) return;
      selText = text;
      mount();
      bubble.classList.add('on');
      const w = bubble.offsetWidth;
      const x = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), innerWidth - w - 8);
      const y = r.top > 60 ? r.top - 48 : r.bottom + 10;
      bubble.style.left = x + 'px';
      bubble.style.top = y + 'px';
    }, 10);
  });
  document.addEventListener('mousedown', (e) => { if (!inOurUi(e)) bubble.classList.remove('on'); });
  document.addEventListener('scroll', () => bubble.classList.remove('on'), { passive: true });

  bubble.addEventListener('click', async (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    const a = b.dataset.a;
    bubble.classList.remove('on');
    if (a === 'save') { await send({ type: 'sn:save', item: { type: 'text', content: selText, url: location.href, title: document.title } }); toast('Text saved to SocialNinja'); }
    if (a === 'post') { const r = await send({ type: 'sn:compose', text: selText, url: location.href }); if (r && !r.opened) toast('Added to your post. Click the SocialNinja icon to finish it.'); }
    if (a === 'note') noteBox(selText);
  });

  /* ---------- image hover save ---------- */
  let hoverImg = null;
  document.addEventListener('mouseover', (e) => {
    if (!settings.imageSave) return;
    const img = e.target.closest && e.target.closest('img');
    if (!img || inOurUi(e)) return;
    const r = img.getBoundingClientRect();
    if (r.width < 160 || r.height < 120) return;
    hoverImg = img;
    mount();
    imgBtn.style.left = Math.max(8, r.right - 80) + 'px';
    imgBtn.style.top = Math.max(8, r.top + 10) + 'px';
    imgBtn.classList.add('on');
  });
  document.addEventListener('mouseout', (e) => {
    if (e.relatedTarget && (e.relatedTarget === host || e.relatedTarget === hoverImg)) return;
    if (e.target === hoverImg) setTimeout(() => { if (!imgBtn.matches(':hover')) imgBtn.classList.remove('on'); }, 120);
  });
  imgBtn.addEventListener('mouseleave', () => imgBtn.classList.remove('on'));
  imgBtn.addEventListener('click', async () => {
    if (!hoverImg) return;
    const src = hoverImg.currentSrc || hoverImg.src;
    await send({ type: 'sn:save', item: { type: 'image', content: src, url: location.href, title: hoverImg.alt || document.title } });
    imgBtn.classList.remove('on');
    toast('Image saved to SocialNinja');
  });

  /* ---------- note box: "remember for next time" ---------- */
  function noteBox(prefill = '') {
    mount();
    root.querySelector('.card.note')?.remove();
    const card = document.createElement('div');
    card.className = 'card note';
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-label', 'Add a note');
    card.innerHTML = `<header><b>Note for next time on ${location.hostname.replace(/^www\./, '')}</b><button aria-label="Close">×</button></header>
      <div class="stripe"><i style="background:#FF4365"></i><i style="background:#FFC53D"></i><i style="background:#12C99B"></i><i style="background:#3B5BFF"></i></div>
      <textarea placeholder="What should you remember when you come back here?"></textarea>
      <div class="row">
        <label>Remind me <select>
          <option value="">Next visit only</option><option value="60">In 1 hour</option><option value="tonight">Tonight, 8 pm</option>
          <option value="tomorrow">Tomorrow, 9 am</option><option value="week">In 1 week</option></select></label>
        <span class="sp"></span>
        <button class="ghost" data-x>Cancel</button><button class="go" data-ok>Save note</button>
      </div>`;
    root.appendChild(card);
    const ta = card.querySelector('textarea');
    ta.value = prefill ? `"${prefill}"\n\n` : '';
    ta.focus();
    ta.setSelectionRange(ta.value.length, ta.value.length);
    const close = () => card.remove();
    card.querySelector('header button').onclick = close;
    card.querySelector('[data-x]').onclick = close;
    card.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Escape') close(); if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) card.querySelector('[data-ok]').click(); });
    card.querySelector('[data-ok]').onclick = async () => {
      const text = ta.value.trim();
      if (!text) { ta.focus(); return; }
      const v = card.querySelector('select').value, d = new Date();
      let remindAt = null;
      if (v === '60') remindAt = Date.now() + 3600e3;
      if (v === 'tonight') { d.setHours(20, 0, 0, 0); if (d < new Date()) d.setDate(d.getDate() + 1); remindAt = +d; }
      if (v === 'tomorrow') { d.setDate(d.getDate() + 1); d.setHours(9, 0, 0, 0); remindAt = +d; }
      if (v === 'week') remindAt = Date.now() + 7 * 864e5;
      await send({ type: 'sn:note', text, url: location.href, title: document.title, remindAt });
      close();
      toast(remindAt ? 'Note saved. We will remind you.' : 'Note saved. You will see it next time you are here.');
    };
  }

  /* ---------- notes waiting for this site ---------- */
  async function showSiteNotes() {
    const r = await send({ type: 'sn:siteNotes', url: location.href });
    if (!r || !r.show || !r.notes?.length) return;
    const key = 'sn-seen-' + location.hostname;
    if (sessionStorage.getItem(key)) return;
    sessionStorage.setItem(key, '1');
    mount();
    const card = document.createElement('div');
    card.className = 'card';
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-label', 'Your notes for this site');
    const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    card.innerHTML = `<header><b>You left ${r.notes.length === 1 ? 'a note' : r.notes.length + ' notes'} for this site</b><button aria-label="Close">×</button></header>
      <div class="stripe"><i style="background:#FF4365"></i><i style="background:#FFC53D"></i><i style="background:#12C99B"></i><i style="background:#3B5BFF"></i></div>
      <ul>${r.notes.slice(0, 6).map((n) => `<li><p>${esc(n.text)}</p><button data-id="${n.id}">Done</button></li>`).join('')}</ul>`;
    root.appendChild(card);
    card.querySelector('header button').onclick = () => card.remove();
    card.addEventListener('click', async (e) => {
      const b = e.target.closest('button[data-id]');
      if (!b) return;
      const { notes = [] } = await chrome.storage.local.get('notes');
      const n = notes.find((x) => x.id === b.dataset.id);
      if (n) { n.done = true; await chrome.storage.local.set({ notes }); }
      b.closest('li').remove();
      if (!card.querySelector('li')) card.remove();
    });
    setTimeout(() => card.isConnected && !card.matches(':hover') && card.remove(), 20000);
  }
  if (document.readyState === 'complete') setTimeout(showSiteNotes, 800);
  else addEventListener('load', () => setTimeout(showSiteNotes, 800));

  /* ---------- messages from the service worker ---------- */
  chrome.runtime.onMessage.addListener((msg, _s, reply) => {
    if (msg.type === 'sn:toast') toast(msg.text);
    if (msg.type === 'sn:noteBox') noteBox(msg.text);
    if (msg.type === 'sn:getSelection') reply({ text: String(window.getSelection() || '').trim() });
  });
})();
