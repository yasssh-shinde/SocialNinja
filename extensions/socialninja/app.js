// SocialNinja extension: popup and side panel app.
// All data lives in chrome.storage.local. Nothing is sent to any server.
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const store = chrome.storage.local;
  const get = async (k, d) => (await store.get(k))[k] ?? d;
  const set = (k, v) => store.set({ [k]: v });
  const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  const host = (u) => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };
  const esc = (s = '') => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const day = (t) => new Date(t).toDateString();
  const ago = (t) => {
    const s = (Date.now() - t) / 1000;
    if (s < 60) return 'just now';
    if (s < 3600) return Math.floor(s / 60) + ' min ago';
    if (s < 86400) return Math.floor(s / 3600) + ' h ago';
    if (s < 7 * 86400) return Math.floor(s / 86400) + ' d ago';
    return new Date(t).toLocaleDateString(undefined, { day: 'numeric', month: 'short' });
  };
  const when = (t) => new Date(t).toLocaleString(undefined, { weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' });

  const isPanel = new URLSearchParams(location.search).has('panel') || window.innerWidth > 460 || window.innerHeight > 620;
  if (isPanel) document.body.classList.add('panel');

  const toastEl = $('#toast');
  let undoFn = null;
  function toast(text, undo) {
    toastEl.innerHTML = esc(text) + (undo ? ' <u style="cursor:pointer;color:#FFC53D;margin-left:6px">Undo</u>' : '');
    toastEl.style.pointerEvents = undo ? 'auto' : 'none';
    undoFn = undo || null;
    toastEl.classList.add('on');
    clearTimeout(toast.t);
    toast.t = setTimeout(() => { toastEl.classList.remove('on'); undoFn = null; }, undo ? 4500 : 2200);
  }
  toastEl.addEventListener('click', () => { if (undoFn) { undoFn(); undoFn = null; toastEl.classList.remove('on'); } });

  /* ---------------- current tab ---------------- */
  let tab = null;
  async function loadTab() {
    try { [tab] = await chrome.tabs.query({ active: true, lastFocusedWindow: true }); } catch { tab = null; }
    const ok = tab && /^https?:/.test(tab.url || '');
    $('#here').hidden = !ok;
    if (ok) { $('#here-title').textContent = tab.title || tab.url; $('#here-site').textContent = host(tab.url); }
    renderNotes();
  }

  /* ---------------- navigation ---------------- */
  const views = ['saved', 'compose', 'notes', 'drafts', 'settings'];
  let curView = null;
  function go(v) {
    const prev = curView; curView = v;
    views.forEach((x) => { $('#v-' + x).hidden = x !== v; });
    window.snFx?.view(v, prev);
    $$('.tabs [role=tab]').forEach((b) => b.setAttribute('aria-selected', b.dataset.go === v));
    if (v === 'compose') setTimeout(() => $('#text').focus(), 30);
    sessionStorage.setItem('sn-view', v);
  }
  $$('[data-go]').forEach((b) => b.addEventListener('click', () => go(b.dataset.go)));
  $('#open-panel').addEventListener('click', async () => {
    try { const w = await chrome.windows.getCurrent(); await chrome.sidePanel.open({ windowId: w.id }); window.close(); }
    catch { toast('Side panel needs Chrome 116 or newer'); }
  });

  /* ================= SAVED ================= */
  const TYPE = { text: ['Text', '#3B5BFF'], image: ['Image', '#FF4365'], link: ['Link', '#12C99B'], page: ['Page', '#FFC53D'] };
  let filter = 'all';
  async function renderSaved() {
    const items = await get('items', []);
    const q = $('#q').value.trim().toLowerCase();
    let list = items.filter((it) =>
      (filter === 'all' || (filter === 'pinned' ? it.pinned : it.type === filter)) &&
      (!q || [it.content, it.title, it.site, (it.tags || []).join(' ')].join(' ').toLowerCase().includes(q)));
    list.sort((a, b) => (b.pinned - a.pinned) || (b.createdAt - a.createdAt));
    $('#saved-list').innerHTML = list.map((it) => {
      const [label, c] = TYPE[it.type] || TYPE.text;
      let body = '';
      if (it.type === 'image') body = `<img class="th" src="${esc(it.content)}" alt="${esc(it.title || 'Saved image')}" loading="lazy">`;
      else if (it.type === 'text') body = `<p class="body">${esc(it.content)}</p>`;
      else body = `<p class="body"><b>${esc(it.title || it.content)}</b>${it.title && it.type !== 'page' ? '' : ''}</p>`;
      return `<li class="card" style="--c:${c}" data-id="${it.id}">
        ${it.pinned ? '<span class="pin" aria-label="Pinned">●</span>' : ''}
        <div class="meta"><span class="ty">${label}</span>·<a href="${esc(it.url)}" target="_blank" title="${esc(it.url)}">${esc(it.site || 'source')}</a>·<span>${ago(it.createdAt)}</span></div>
        ${body}
        ${it.tags?.length ? `<div class="tagrow">${it.tags.map((t) => `<span>#${esc(t)}</span>`).join('')}</div>` : ''}
        <div class="acts">
          <button data-a="post">Write post</button><button data-a="copy">Copy</button>
          <button data-a="pin" class="${it.pinned ? 'on' : ''}">${it.pinned ? 'Unpin' : 'Pin'}</button>
          <button data-a="tag">Tag</button><button data-a="open">Open</button><button data-a="del" class="del">Delete</button>
        </div></li>`;
    }).join('');
    $('#saved-empty').hidden = list.length > 0;
    if (!list.length && items.length) $('#saved-empty').innerHTML = '<p class="e-t">No matches</p><p>Try another word or filter.</p>';
  }
  $('#q').addEventListener('input', renderSaved);
  $('#filters').addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    filter = b.dataset.f;
    $$('#filters button').forEach((x) => x.setAttribute('aria-pressed', x === b));
    renderSaved();
  });
  $('#saved-list').addEventListener('click', async (e) => {
    const card = e.target.closest('.card'); if (!card) return;
    const b = e.target.closest('button[data-a]');
    if (!b) { if (e.target.classList.contains('body')) card.classList.toggle('open'); return; }
    const items = await get('items', []);
    const i = items.findIndex((x) => x.id === card.dataset.id), it = items[i];
    if (!it) return;
    const a = b.dataset.a;
    if (a === 'copy') { await navigator.clipboard.writeText(it.type === 'text' ? it.content : it.content || it.url); toast('Copied'); }
    if (a === 'open') chrome.tabs.create({ url: it.type === 'image' || it.type === 'link' ? it.content : it.url });
    if (a === 'pin') { it.pinned = !it.pinned; await set('items', items); }
    if (a === 'del') {
      items.splice(i, 1); await set('items', items);
      toast('Deleted', async () => { const now = await get('items', []); now.splice(i, 0, it); await set('items', now); });
    }
    if (a === 'post') {
      const text = it.type === 'text' ? `"${it.content}"\n\n` : it.type === 'image' ? '' : `${it.title || ''}\n${it.content}\n\n`;
      loadCompose({ text, url: it.url, image: it.type === 'image' ? it.content : null });
    }
    if (a === 'tag') {
      if (card.querySelector('.tag-in')) return;
      const inp = document.createElement('input');
      inp.className = 'tag-in'; inp.placeholder = 'Tags, separated by commas, then Enter';
      inp.value = (it.tags || []).join(', ');
      inp.style.cssText = 'width:100%;margin-top:8px;font-size:12.5px';
      card.appendChild(inp); inp.focus();
      inp.addEventListener('keydown', async (ev) => {
        if (ev.key === 'Escape') inp.remove();
        if (ev.key !== 'Enter') return;
        const now = await get('items', []), t = now.find((x) => x.id === it.id);
        t.tags = inp.value.split(',').map((s) => s.trim().replace(/^#/, '')).filter(Boolean);
        await set('items', now);
      });
    }
  });

  $('#save-page').addEventListener('click', async () => {
    if (!tab) return;
    await chrome.runtime.sendMessage({ type: 'sn:save', item: { type: 'page', content: tab.url, url: tab.url, title: tab.title } });
    toast('Page saved');
  });
  $('#note-page').addEventListener('click', () => { go('notes'); $('#note-scope').value = 'site'; $('#note-text').focus(); });
  $('#post-page').addEventListener('click', () => { if (tab) loadCompose({ text: `${tab.title}\n${tab.url}\n\n`, url: tab.url }); });

  /* ================= COMPOSE ================= */
  const text = $('#text');
  let draftId = null, composeUrl = '';
  const LIMITS = [['X', 280], ['Threads', 500], ['Instagram', 2200], ['LinkedIn', 3000]];
  const xLen = (s) => s.replace(/https?:\/\/\S+/g, 'x'.repeat(23)).length; // X counts every link as 23
  function meters() {
    const v = text.value;
    $('#meters').innerHTML = LIMITS.map(([n, max]) => {
      const len = n === 'X' ? xLen(v) : [...v].length, p = Math.min(100, (len / max) * 100);
      const cls = len > max ? 'over' : p > 85 ? 'warn' : '';
      return `<div class="meter ${cls}">${n} ${len > max ? `${len - max} over` : `${max - len} left`}<div class="mb"><i style="width:${p}%"></i></div></div>`;
    }).join('');
    autosave();
  }
  text.addEventListener('input', meters);
  const autosave = (() => { let t; return () => { clearTimeout(t); t = setTimeout(() => set('composeNow', { text: text.value, draftId, url: composeUrl }), 300); }; })();

  function insert(str) {
    const s = text.selectionStart ?? text.value.length, e = text.selectionEnd ?? s;
    text.setRangeText(str, s, e, 'end');
    text.focus(); meters();
  }
  function selectBlank() {
    const m = /\{[^}]+\}/.exec(text.value);
    if (m) { text.focus(); text.setSelectionRange(m.index, m.index + m[0].length); }
  }
  function loadCompose({ text: t = '', url = '', image = null, id = null } = {}) {
    text.value = t + (image ? `\n${image}` : '');
    draftId = id; composeUrl = url;
    go('compose'); meters();
    text.setSelectionRange(0, 0);
  }

  const EMOJI = ['🔥', '✨', '🚀', '👇', '💡', '✅', '📌', '🎉', '❤️', '👀', '💬', '📣', '🙌', '⭐', '📈', '🧵'];
  $('#emojis').innerHTML = EMOJI.map((e) => `<button type="button" aria-label="Insert ${e}">${e}</button>`).join('');
  $('#emojis').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) insert(b.textContent); });

  async function fillPickers() {
    const tpls = await get('templates', []), sets = await get('hashtagSets', []);
    $('#tpl').innerHTML = '<option value="">Templates</option>' + tpls.map((t) => `<option value="${t.id}">${esc(t.name)}</option>`).join('');
    $('#tags').innerHTML = '<option value="">Hashtags</option>' + sets.map((t) => `<option value="${t.id}">${esc(t.name)}</option>`).join('');
    $('#tpl-list').innerHTML = tpls.map((t) => `<li class="card" data-id="${t.id}"><div class="meta"><span class="ty">${esc(t.name)}</span><span class="sp"></span><button class="chip-btn" data-del="templates">Delete</button></div><p class="body">${esc(t.text)}</p></li>`).join('');
    $('#tagset-list').innerHTML = sets.map((t) => `<li class="card" data-id="${t.id}"><div class="meta"><span class="ty">${esc(t.name)}</span><span class="sp"></span><button class="chip-btn" data-del="hashtagSets">Delete</button></div><p class="body">${esc(t.tags)}</p></li>`).join('');
  }
  $('#tpl').addEventListener('change', async (e) => {
    const t = (await get('templates', [])).find((x) => x.id === e.target.value);
    e.target.value = '';
    if (!t) return;
    text.value = text.value.trim() ? text.value.trimEnd() + '\n\n' + t.text : t.text;
    meters(); selectBlank();
    toast('Fill in the {blanks}');
  });
  $('#tags').addEventListener('change', async (e) => {
    const t = (await get('hashtagSets', [])).find((x) => x.id === e.target.value);
    e.target.value = '';
    if (t) { text.setSelectionRange(text.value.length, text.value.length); insert((text.value.trim() ? '\n\n' : '') + t.tags); }
  });

  const IDEAS = [
    'Share one mistake you made this year and what it taught you.',
    'Show a before and after of something you worked on.',
    'Answer the question customers ask you most often.',
    'Post a 3-step tip your followers can use today.',
    'Introduce a person on your team and what they love about the job.',
    'Share a customer review and say thank you to them by name.',
    'Ask your followers to choose between two options.',
    'Show what your workspace looks like this morning.',
    'Bust one common myth in your industry.',
    'Tell the story of how your business started, in five sentences.',
    'Share a tool or app you could not work without.',
    'Post a behind-the-scenes look at how something is made.',
    'Count down to a launch or event with one teaser.',
    'Share a number you are proud of this month.',
    'Post a checklist people can save for later.',
    'Ask a question your audience will want to argue about, kindly.',
    'Repost something you saved this week and add your opinion.',
    'Tell people what you are working on this week.',
    'Share a quick win a customer had because of you.',
    'Explain one word or term from your industry in plain English.'
  ];
  $('#idea').addEventListener('click', async () => {
    const saved = (await get('items', [])).filter((x) => x.type === 'text');
    const useSaved = saved.length && Math.random() < .35;
    const idea = useSaved ? `Write about something you saved: "${saved[Math.floor(Math.random() * saved.length)].content.slice(0, 120)}"` : IDEAS[Math.floor(Math.random() * IDEAS.length)];
    if (!text.value.trim()) { text.value = ''; text.placeholder = '💡 ' + idea; }
    toast('💡 ' + (idea.length > 46 ? idea.slice(0, 44) + '…' : idea));
    text.placeholder = '💡 ' + idea;
    text.focus();
  });

  /* ---- post to ---- */
  const enc = encodeURIComponent;
  const firstLink = (s) => (s.match(/https?:\/\/\S+/) || [composeUrl || ''])[0];
  const SVG = {
    x: '<svg viewBox="0 0 24 24" style="stroke-width:2.6"><path d="M4 4l16 16M20 4L4 20"/></svg>',
    in: '<b style="font-size:13px">in</b>', fb: '<b style="font-size:15px">f</b>',
    ig: '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="5"/><circle cx="12" cy="12" r="3.6"/></svg>',
    th: '<b style="font-size:15px">@</b>',
    wa: '<svg viewBox="0 0 24 24"><path d="M4 20l1.4-4A8 8 0 1112 20a8 8 0 01-3.8-1z"/></svg>',
    tg: '<svg viewBox="0 0 24 24"><path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/></svg>',
    rd: '<svg viewBox="0 0 24 24"><circle cx="12" cy="14" r="6"/><circle cx="17" cy="5" r="1.5"/><path d="M12 8l1-4 4 1"/></svg>'
  };
  const TARGETS = [
    { id: 'x', name: 'X', c: '#111', url: (t) => `https://x.com/intent/post?text=${enc(t)}` },
    { id: 'in', name: 'LinkedIn', c: '#0A66C2', url: (t) => `https://www.linkedin.com/feed/?shareActive=true&text=${enc(t)}` },
    { id: 'fb', name: 'Facebook', c: '#1877F2', copy: true, url: (t) => firstLink(t) ? `https://www.facebook.com/sharer/sharer.php?u=${enc(firstLink(t))}` : 'https://www.facebook.com/' },
    { id: 'ig', name: 'Instagram', c: '#E1306C', copy: true, url: () => 'https://www.instagram.com/' },
    { id: 'th', name: 'Threads', c: '#000', url: (t) => `https://www.threads.net/intent/post?text=${enc(t)}` },
    { id: 'wa', name: 'WhatsApp', c: '#25D366', url: (t) => `https://wa.me/?text=${enc(t)}` },
    { id: 'tg', name: 'Telegram', c: '#229ED9', url: (t) => `https://t.me/share/url?url=${enc(firstLink(t))}&text=${enc(t)}` },
    { id: 'rd', name: 'Reddit', c: '#FF4500', url: (t) => { const [h, ...r] = t.split('\n'); return `https://www.reddit.com/submit?title=${enc(h.slice(0, 300))}&text=${enc(r.join('\n').trim())}`; } }
  ];
  $('#share').innerHTML = TARGETS.map((t) => `<button type="button" data-t="${t.id}" style="--c:${t.c}"><i>${SVG[t.id]}</i>${t.name}</button>`).join('');
  $('#share').addEventListener('click', async (e) => {
    const b = e.target.closest('button'); if (!b) return;
    const t = TARGETS.find((x) => x.id === b.dataset.t), v = text.value.trim();
    if (!v) { toast('Write something first'); text.focus(); return; }
    if (t.copy) { await navigator.clipboard.writeText(v); toast(`Text copied. Paste it into ${t.name}.`); }
    chrome.tabs.create({ url: t.url(v) });
    const posts = await get('posts', []);
    posts.unshift({ id: uid(), platform: t.name, text: v, at: Date.now() });
    await set('posts', posts.slice(0, 300));
    if (draftId) { const d = await get('drafts', []); await set('drafts', d.filter((x) => x.id !== draftId)); chrome.runtime.sendMessage({ type: 'sn:unremind', kind: 'draft', id: draftId }); draftId = null; }
  });

  $('#copy').addEventListener('click', async () => { if (text.value) { await navigator.clipboard.writeText(text.value); toast('Copied'); } });
  $('#clear').addEventListener('click', () => {
    const old = { t: text.value, id: draftId };
    text.value = ''; draftId = null; meters();
    if (old.t) toast('Cleared', () => { text.value = old.t; draftId = old.id; meters(); });
  });
  async function saveDraft(remindAt) {
    const v = text.value.trim();
    if (!v) { toast('Write something first'); return null; }
    const drafts = await get('drafts', []);
    let d = draftId && drafts.find((x) => x.id === draftId);
    if (d) { d.text = v; d.updatedAt = Date.now(); if (remindAt) d.remindAt = remindAt; }
    else { d = { id: uid(), text: v, url: composeUrl, createdAt: Date.now(), updatedAt: Date.now(), remindAt: remindAt || null }; drafts.unshift(d); draftId = d.id; }
    await set('drafts', drafts);
    return d;
  }
  $('#save-draft').addEventListener('click', async (e) => { if (await saveDraft()) { toast('Draft saved'); window.snFx?.morph(e.currentTarget, 'Saved ✓'); } });
  $('#schedule').addEventListener('click', async () => {
    const t = new Date($('#when').value).getTime();
    if (!t || t < Date.now()) { toast('Pick a time in the future'); return; }
    const auto = $('#auto-post').checked ? pickedIds() : [];
    if ($('#auto-post').checked && !auto.length) { toast('Tick the accounts to post to first'); return; }
    const d = await saveDraft(t);
    if (!d) return;
    const all = await get('drafts', []), dd = all.find((x) => x.id === d.id);
    dd.autoPost = auto; await set('drafts', all);
    await chrome.runtime.sendMessage({ type: 'sn:remind', kind: 'draft', id: d.id, when: t });
    toast((auto.length ? 'Will post ' : 'We will remind you ') + when(t));
    $('.sched').open = false;
  });

  /* ================= NOTES ================= */
  let nFilter = 'here';
  async function renderNotes() {
    const notes = await get('notes', []), site = tab ? host(tab.url) : '';
    const list = notes.filter((n) => nFilter === 'done' ? n.done : !n.done && (nFilter === 'all' || n.scope === 'global' || n.site === site));
    $('#note-list').innerHTML = list.map((n) => `<li class="card ${n.done ? 'done' : ''}" style="--c:${n.scope === 'global' ? '#8A4DFF' : '#12C99B'}" data-id="${n.id}">
      <div class="meta"><span class="ty">${n.scope === 'global' ? 'General' : esc(n.site || 'site')}</span>·<span>${ago(n.createdAt)}</span>
      ${n.remindAt && !n.done ? `<span class="sp"></span><span class="remind">⏰ ${when(n.remindAt)}</span>` : ''}</div>
      <p class="body">${esc(n.text)}</p>
      <div class="acts"><button data-a="done">${n.done ? 'Bring back' : 'Done'}</button>${n.url ? '<button data-a="open">Open site</button>' : ''}<button data-a="copy">Copy</button><button data-a="del" class="del">Delete</button></div></li>`).join('');
    $('#note-empty').hidden = list.length > 0;
    const hereCount = notes.filter((n) => !n.done && n.scope === 'site' && n.site === site && site).length;
    $('#notes-dot').hidden = !hereCount;
  }
  $('#note-filters').addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    nFilter = b.dataset.n;
    $$('#note-filters button').forEach((x) => x.setAttribute('aria-pressed', x === b));
    renderNotes();
  });
  const remindFrom = (v) => {
    const d = new Date();
    if (v === '60') return Date.now() + 3600e3;
    if (v === 'tonight') { d.setHours(20, 0, 0, 0); if (d < new Date()) d.setDate(d.getDate() + 1); return +d; }
    if (v === 'tomorrow') { d.setDate(d.getDate() + 1); d.setHours(9, 0, 0, 0); return +d; }
    if (v === 'week') return Date.now() + 7 * 864e5;
    return null;
  };
  $('#note-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const t = $('#note-text').value.trim();
    if (!t) return;
    const scope = $('#note-scope').value;
    if (scope === 'site' && !tab?.url?.startsWith('http')) { toast('Open a website first, or choose General note'); return; }
    await chrome.runtime.sendMessage({ type: 'sn:note', text: t, scope, url: scope === 'site' ? tab.url : '', title: tab?.title, remindAt: remindFrom($('#note-when').value) });
    $('#note-text').value = ''; $('#note-when').value = '';
    toast(scope === 'site' ? `Note saved for ${host(tab.url)}` : 'Note saved');
  });
  $('#note-text').addEventListener('keydown', (e) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) $('#note-form').requestSubmit(); });
  $('#note-list').addEventListener('click', async (e) => {
    const b = e.target.closest('button[data-a]'); if (!b) return;
    const notes = await get('notes', []), i = notes.findIndex((x) => x.id === b.closest('.card').dataset.id), n = notes[i];
    if (!n) return;
    const a = b.dataset.a;
    if (a === 'done') { n.done = !n.done; await set('notes', notes); if (n.done) chrome.runtime.sendMessage({ type: 'sn:unremind', kind: 'note', id: n.id }); }
    if (a === 'open') chrome.tabs.create({ url: n.url });
    if (a === 'copy') { await navigator.clipboard.writeText(n.text); toast('Copied'); }
    if (a === 'del') {
      notes.splice(i, 1); await set('notes', notes);
      chrome.runtime.sendMessage({ type: 'sn:unremind', kind: 'note', id: n.id });
      toast('Note deleted', async () => { const now = await get('notes', []); now.splice(i, 0, n); await set('notes', now); });
    }
  });

  /* ================= DRAFTS + STATS ================= */
  async function renderDrafts() {
    const drafts = await get('drafts', []), posts = await get('posts', []), items = await get('items', []);
    $('#draft-list').innerHTML = drafts.map((d) => `<li class="card" style="--c:#FFC53D" data-id="${d.id}">
      <div class="meta"><span class="ty">Draft</span>·<span>${ago(d.updatedAt)}</span>${d.remindAt ? `<span class="sp"></span><span class="remind">${d.autoPost?.length ? '🚀 Posts' : '⏰'} ${when(d.remindAt)}</span>` : ''}</div>
      <p class="body">${esc(d.text)}</p>
      <div class="acts"><button data-a="edit">Edit and post</button><button data-a="copy">Copy</button><button data-a="del" class="del">Delete</button></div></li>`).join('');
    $('#draft-empty').hidden = drafts.length > 0;
    $('#posted-list').innerHTML = posts.slice(0, 15).map((p) => `<li class="card" style="--c:#12C99B"><div class="meta"><span class="ty">${esc(p.platform)}</span>·<span>${ago(p.at)}</span>${p.link ? `<span class="sp"></span><a href="${esc(p.link)}" target="_blank">View</a>` : ''}</div><p class="body">${esc(p.text)}</p></li>`).join('') || '<li class="hint">Posts you send from the Write tab show up here.</li>';

    // streak = consecutive days with a post, ending today or yesterday
    const days = new Set(posts.map((p) => day(p.at)));
    let streak = 0; const d = new Date();
    if (!days.has(d.toDateString())) d.setDate(d.getDate() - 1);
    while (days.has(d.toDateString())) { streak++; d.setDate(d.getDate() - 1); }
    $('#streak').textContent = streak ? `🔥 ${streak} day${streak > 1 ? 's' : ''}` : '';
    const weekAgo = Date.now() - 7 * 864e5;
    const week = [...Array(7)].map((_, i) => { const x = new Date(); x.setDate(x.getDate() - 6 + i); return { l: x.toLocaleDateString(undefined, { weekday: 'narrow' }), n: posts.filter((p) => day(p.at) === x.toDateString()).length }; });
    const max = Math.max(1, ...week.map((w) => w.n));
    $('#stats').innerHTML = `
      <div class="stat"><b>${posts.filter((p) => p.at > weekAgo).length}</b><span>posts this week</span></div>
      <div class="stat"><b>${items.filter((i) => i.createdAt > weekAgo).length}</b><span>saved this week</span></div>
      <div class="stat"><b>${streak}</b><span>day streak</span></div>
      <div class="week" role="img" aria-label="Posts per day, last 7 days: ${week.map((w) => w.n).join(', ')}">${week.map((w) => `<div><i class="${w.n ? 'has' : ''}" style="height:${4 + (w.n / max) * 36}px" title="${w.n} posts"></i>${w.l}</div>`).join('')}</div>`;
  }
  $('#draft-list').addEventListener('click', async (e) => {
    const b = e.target.closest('button[data-a]'); if (!b) return;
    const drafts = await get('drafts', []), i = drafts.findIndex((x) => x.id === b.closest('.card').dataset.id), d = drafts[i];
    if (!d) return;
    if (b.dataset.a === 'edit') loadCompose({ text: d.text, url: d.url, id: d.id });
    if (b.dataset.a === 'copy') { await navigator.clipboard.writeText(d.text); toast('Copied'); }
    if (b.dataset.a === 'del') {
      drafts.splice(i, 1); await set('drafts', drafts);
      chrome.runtime.sendMessage({ type: 'sn:unremind', kind: 'draft', id: d.id });
      toast('Draft deleted', async () => { const now = await get('drafts', []); now.splice(i, 0, d); await set('drafts', now); });
    }
  });

  /* ================= SETTINGS ================= */
  async function renderSettings() {
    const s = await get('settings', { bubble: true, imageSave: true, siteReminder: true });
    $$('[data-s]').forEach((c) => { c.checked = !!s[c.dataset.s]; });
  }
  $$('[data-s]').forEach((c) => c.addEventListener('change', async () => {
    const s = await get('settings', {}); s[c.dataset.s] = c.checked; await set('settings', s); toast('Saved');
  }));
  $('#tagset-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const sets = await get('hashtagSets', []);
    const tags = $('#ts-tags').value.split(/[\s,]+/).filter(Boolean).map((t) => t.startsWith('#') ? t : '#' + t).join(' ');
    sets.push({ id: uid(), name: $('#ts-name').value.trim(), tags });
    await set('hashtagSets', sets); e.target.reset(); toast('Hashtag set added');
  });
  $('#tpl-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const t = await get('templates', []);
    t.push({ id: uid(), name: $('#tp-name').value.trim(), text: $('#tp-text').value });
    await set('templates', t); e.target.reset(); toast('Template added');
  });
  document.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-del]'); if (!b) return;
    const k = b.dataset.del, list = await get(k, []);
    await set(k, list.filter((x) => x.id !== b.closest('.card').dataset.id));
  });
  $('#export').addEventListener('click', async () => {
    const all = await store.get(null);
    delete all.composeNow; delete all.pendingCompose;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(all, null, 2)], { type: 'application/json' }));
    a.download = `socialninja-backup-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
  });
  $('#import').addEventListener('change', async (e) => {
    const f = e.target.files[0]; if (!f) return;
    try {
      const data = JSON.parse(await f.text());
      const keys = ['items', 'notes', 'drafts', 'posts', 'templates', 'hashtagSets', 'settings'];
      const clean = Object.fromEntries(keys.filter((k) => k in data).map((k) => [k, data[k]]));
      if (!Object.keys(clean).length) throw new Error();
      await store.set(clean); toast('Backup restored');
    } catch { toast('That file is not a SocialNinja backup'); }
    e.target.value = '';
  });

  /* ================= AI WRITER ================= */
  const aiBox = $('#ai'), aiMsg = $('#ai-msg');
  $('#ai-acts').innerHTML = Object.entries(SN_AI_ACTIONS).filter(([k]) => k !== 'write')
    .map(([k, a]) => `<button type="button" data-ai="${k}">${a.label}</button>`).join('');
  $('#ai-model').innerHTML = SN_AI_MODELS.map(([id, n]) => `<option value="${id}">${n}</option>`).join('');
  function aiStatus(t, err) {
    aiMsg.hidden = !t;
    aiMsg.className = 'ai-msg' + (err ? ' err' : '');
    aiMsg.innerHTML = t === 'busy' ? '<span class="spin"></span>Claude is writing…' : esc(t || '');
  }
  aiBox.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-ai]'); if (!b) return;
    const act = b.dataset.ai, a = SN_AI_ACTIONS[act], cur = text.value.trim(), topic = $('#ai-topic').value.trim();
    if (a.needsText === false ? !(topic || cur) : !cur) {
      aiStatus(a.needsText === false ? 'Type what the post should be about, then click Write.' : 'Write or generate a post first, then use this.', true);
      (a.needsText === false ? $('#ai-topic') : text).focus();
      return;
    }
    aiBox.classList.add('busy'); aiStatus('busy');
    try {
      const r = await snAsk(act, cur, topic);
      const before = text.value;
      aiStatus('');
      if (window.snFx) await snFx.type(text, r.append ? cur + '\n\n' + r.text : r.text, r.append ? cur.length : 0);
      else text.value = r.append ? cur + '\n\n' + r.text : r.text;
      meters();
      $('.editor').classList.add('glow'); setTimeout(() => $('.editor').classList.remove('glow'), 900);
      toast('Done', () => { text.value = before; meters(); });
    } catch (err) { aiStatus(err.message, true); }
    finally { aiBox.classList.remove('busy'); }
  });
  $('#ai-topic').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); $('[data-ai="write"]').click(); } });

  async function renderAiSettings() {
    const ai = await get('ai', {});
    $('#ai-key').value = ai.key || ''; $('#ai-model').value = ai.model || 'claude-opus-5-5'; $('#ai-voice').value = ai.voice || '';
  }
  $('#ai-save').addEventListener('click', async () => {
    await set('ai', { key: $('#ai-key').value.trim(), model: $('#ai-model').value, voice: $('#ai-voice').value.trim() });
    toast('AI settings saved');
  });
  $('#ai-test').addEventListener('click', async () => {
    await set('ai', { key: $('#ai-key').value.trim(), model: $('#ai-model').value, voice: $('#ai-voice').value.trim() });
    toast('Testing…');
    try { const r = await snAsk('hooks', '', 'opening day of a small coffee shop'); toast('It works ✓'); console.log(r.text); }
    catch (err) { toast(err.message.slice(0, 60)); }
  });

  /* ================= DIRECT POSTING ================= */
  const HELP = {
    bluesky: 'Use an app password, not your main password: Bluesky → Settings → Privacy and security → App passwords.',
    mastodon: 'On your server: Preferences → Development → New application, tick write:statuses, then copy the access token.',
    telegram: 'Create a bot with @BotFather, add it to your channel as an admin, then enter the channel name.',
    discord: 'Discord channel → Edit channel → Integrations → Webhooks → New webhook → Copy URL.',
    webhook: 'For LinkedIn, Facebook, Instagram or X: in Make, Zapier or n8n, start a scenario with a "Custom webhook" trigger, add a "Create post" step for that network, and paste the webhook URL here. The post text arrives as "text".'
  };
  $('#acc-net').innerHTML = Object.entries(SN_NETWORKS).map(([k, n]) => `<option value="${k}">${k === 'webhook' ? 'Webhook (LinkedIn, Facebook, Instagram, X via Make or Zapier)' : n.name}</option>`).join('');
  function accFields() {
    const k = $('#acc-net').value;
    $('#acc-fields').innerHTML = SN_NETWORKS[k].fields.map(([f, label, type]) => `<label class="fld">${esc(label)}<input name="${f}" type="${type || 'text'}" required autocomplete="off"></label>`).join('');
    $('#acc-help').textContent = HELP[k];
  }
  $('#acc-net').addEventListener('change', accFields);
  $('#acc-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const network = $('#acc-net').value, acc = { id: uid(), network };
    $$('#acc-fields input').forEach((i) => { acc[i.name] = i.value.trim(); });
    if (network === 'bluesky') acc.label = 'Bluesky @' + acc.handle.replace(/^@/, '');
    if (network === 'mastodon') acc.label = 'Mastodon ' + acc.instance.replace(/^https?:\/\//, '');
    if (network === 'telegram') acc.label = 'Telegram ' + acc.chatId;
    if (network === 'discord') acc.label = 'Discord channel';
    const accounts = await get('accounts', []);
    accounts.push(acc); await set('accounts', accounts);
    accFields(); toast(acc.label + ' connected');
  });
  async function renderAccounts() {
    const accounts = await get('accounts', []), picked = await get('pickedAccounts', []);
    $('#acc-list').innerHTML = accounts.map((a) => `<li class="card" style="--c:${SN_NETWORKS[a.network].color}" data-id="${a.id}"><div class="meta"><span class="ty">${esc(a.label || SN_NETWORKS[a.network].name)}</span><span class="sp"></span><button class="chip-btn" data-del="accounts">Remove</button></div></li>`).join('') || '<li class="hint">No accounts yet.</li>';
    $('#acc-pick').innerHTML = accounts.map((a) => `<label style="--c:${SN_NETWORKS[a.network].color}"><input type="checkbox" value="${a.id}" ${picked.includes(a.id) ? 'checked' : ''}><i></i>${esc(a.label || SN_NETWORKS[a.network].name)}</label>`).join('');
    $('#acc-pick').hidden = $('#post-now').hidden = !accounts.length;
    $('#direct-empty').hidden = accounts.length > 0;
  }
  const pickedIds = () => $$('#acc-pick input:checked').map((i) => i.value);
  $('#acc-pick').addEventListener('change', () => set('pickedAccounts', pickedIds()));
  $('#post-now').addEventListener('click', async () => {
    const v = text.value.trim(), ids = pickedIds();
    if (!v) { toast('Write something first'); text.focus(); return; }
    if (!ids.length) { toast('Tick at least one account'); return; }
    const btn = $('#post-now'); btn.disabled = true; btn.textContent = 'Posting…';
    const res = await snPostTo(ids, v, { url: composeUrl });
    btn.disabled = false; btn.textContent = 'Post now';
    $('#results').innerHTML = res.map((r) => r.ok
      ? `<li>✓ Posted to ${esc(r.name)}${r.link ? ` · <a href="${esc(r.link)}" target="_blank">View post</a>` : ''}</li>`
      : `<li class="bad">✗ ${esc(r.name)}: ${esc(r.error)}</li>`).join('');
    const ok = res.filter((r) => r.ok);
    if (ok.length) {
      const posts = await get('posts', []);
      ok.forEach((r) => posts.unshift({ id: uid(), platform: r.name, text: v, at: Date.now(), link: r.link }));
      await set('posts', posts.slice(0, 300));
      if (draftId) { const d = await get('drafts', []); await set('drafts', d.filter((x) => x.id !== draftId)); draftId = null; }
      toast(`Posted to ${ok.length} account${ok.length > 1 ? 's' : ''} 🎉`);
      window.snFx?.confetti(btn); window.snFx?.morph(btn, 'Posted ✓');
    }
  });

  /* ================= live updates ================= */
  chrome.storage.onChanged.addListener((ch) => {
    if (ch.items) renderSaved();
    if (ch.notes) renderNotes();
    if (ch.drafts || ch.posts || ch.items) renderDrafts();
    if (ch.templates || ch.hashtagSets) fillPickers();
    if (ch.settings) renderSettings();
    if (ch.accounts) renderAccounts();
    if (ch.pendingCompose?.newValue) takePending();
  });
  if (isPanel) {
    chrome.tabs.onActivated?.addListener(loadTab);
    chrome.tabs.onUpdated?.addListener((_id, info) => { if (info.status === 'complete' || info.title) loadTab(); });
  }

  async function takePending() {
    const p = await get('pendingCompose');
    if (!p || Date.now() - p.at > 10 * 60e3) return false;
    await store.remove('pendingCompose');
    if (p.draftId) { const d = (await get('drafts', [])).find((x) => x.id === p.draftId); if (d) { loadCompose({ text: d.text, url: d.url, id: d.id }); return true; } }
    const cur = text.value.trim();
    loadCompose({ text: (cur ? cur + '\n\n' : '') + `"${p.text}"\n\n`, url: p.url });
    return true;
  }

  (async () => {
    await loadTab();
    await Promise.all([renderSaved(), renderDrafts(), renderSettings(), fillPickers(), renderAccounts(), renderAiSettings()]);
    accFields();
    const now = await get('composeNow');
    if (now?.text) { text.value = now.text; draftId = now.draftId; composeUrl = now.url || ''; }
    meters();
    if (!(await takePending())) go(sessionStorage.getItem('sn-view') || 'saved');
  })();
})();
