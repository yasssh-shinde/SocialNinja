const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const toast = m => { const t = $('#toast'); t.textContent = m; t.classList.add('show'); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('show'), 2600); };

async function api(path, opts = {}) {
  const r = await fetch('/api' + path, { method: opts.method || (opts.body ? 'POST' : 'GET'), headers: { 'Content-Type': 'application/json' }, body: opts.body ? JSON.stringify(opts.body) : undefined });
  const data = await r.json().catch(() => ({}));
  if (r.status === 401 && path !== '/login') { showAuth(); }
  if (!r.ok) throw new Error(data.error || 'Request failed');
  return data;
}
async function busy(btn, fn) {
  const html = btn.innerHTML; btn.disabled = true; btn.innerHTML = '<span class="spin"></span> Working…';
  try { return await fn(); } catch (e) { toast(e.message); } finally { btn.disabled = false; btn.innerHTML = html; }
}

let S = { user: null, ai: {}, limits: {}, brands: [], posts: [], inbox: [], editId: null, cal: new Date() };

/* ---------- auth ---------- */
let signup = false;
function showAuth() { $('#shell').classList.add('hidden'); $('#auth').classList.remove('hidden'); }
$('#authSwitch').onclick = () => {
  signup = !signup;
  $('.nameRow').classList.toggle('hidden', !signup);
  $('#authForm [name=name]').required = signup;
  $('#authTitle').textContent = signup ? 'Create your account' : 'Welcome back';
  $('#authBtn').textContent = signup ? 'Create account' : 'Log in';
  $('#authSwitchText').textContent = signup ? 'Have an account?' : 'New here?';
  $('#authSwitch').textContent = signup ? 'Log in' : 'Create an account';
  $('#authForm [name=password]').autocomplete = signup ? 'new-password' : 'current-password';
};
$('#authForm').onsubmit = async e => {
  e.preventDefault(); $('#authErr').textContent = '';
  const body = Object.fromEntries(new FormData(e.target));
  if (!signup) delete body.name;
  try { await api(signup ? '/signup' : '/login', { body }); e.target.reset(); boot(); }
  catch (err) { $('#authErr').textContent = err.message; }
};
$('#logout').onclick = async () => { await api('/logout', { body: {} }).catch(() => {}); location.reload(); };

/* ---------- navigation ---------- */
function show(v) {
  $$('[data-view]').forEach(s => s.classList.toggle('hidden', s.dataset.view !== v));
  $$('#nav button').forEach(b => { b.classList.toggle('on', b.dataset.v === v); if (b.dataset.v === v) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); });
  history.replaceState(null, '', '#' + v);
  if (v === 'dashboard') renderDashboard();
  if (v === 'calendar') renderCal();
  if (v === 'posts') renderPosts();
  if (v === 'inbox') renderInbox();
  if (v === 'brands') renderBrands();
  if (v === 'settings') renderSettings();
  $('#main').focus({ preventScroll: true }); scrollTo(0, 0);
}
const currentView = () => $$('[data-view]').find(s => !s.classList.contains('hidden'))?.dataset.view;
$('#nav').onclick = e => { const b = e.target.closest('button'); if (b) show(b.dataset.v); };

/* ---------- shared UI ---------- */
function platChips(el, selected = ['Instagram']) {
  el.innerHTML = Object.keys(S.limits).map(p => `<button type="button" class="chip ${selected.includes(p) ? 'on' : ''}" data-p="${p}" aria-pressed="${selected.includes(p)}">${p}</button>`).join('');
  el.onclick = e => { const b = e.target.closest('.chip'); if (!b) return; b.classList.toggle('on'); b.setAttribute('aria-pressed', b.classList.contains('on')); el.dispatchEvent(new Event('change')); };
}
const chosen = el => $$(`#${el.id} .chip.on`).map(b => b.dataset.p);
function fillBrandSelects() {
  $$('.brandSelect').forEach(s => {
    const v = s.value, any = s.id === 'fBrand';
    s.innerHTML = (any ? '<option value="">All brands</option>' : '<option value="">No brand</option>') + S.brands.map(b => `<option value="${b.id}">${esc(b.name)}</option>`).join('');
    s.value = S.brands.some(b => b.id === v) ? v : (any ? '' : S.brands[0]?.id || '');
  });
}
const brandName = id => S.brands.find(b => b.id === id)?.name || '';
const fmt = iso => iso ? new Date(iso).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }) : 'No date';
const toLocalInput = iso => { if (!iso) return ''; const d = new Date(iso); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 16); };
const clip = (t, n) => t.length > n ? t.slice(0, n).trimEnd() + '…' : t;
const highlight = t => esc(t).replace(/(#[\p{L}\p{N}_]+|@\w+)/gu, '<span class="hl">$1</span>');

async function loadAll() {
  [S.brands, S.posts, S.inbox] = await Promise.all([api('/brands'), api('/posts'), api('/inbox')]);
  fillBrandSelects();
}

/* ---------- dashboard ---------- */
async function renderDashboard() {
  const s = await api('/stats').catch(e => { toast(e.message); return null; });
  if (!s) return;
  $('#hello').textContent = `Hello, ${S.user.name.split(' ')[0]} 👋`;
  $('#stats').innerHTML = [['Scheduled', s.scheduled], ['Ready to publish', s.ready], ['Drafts', s.draft], ['Published', s.published], ['Avg. post score', s.avgScore ?? '–'], ['Open messages', s.inboxOpen]]
    .map(([l, v]) => `<div class="stat"><b>${v}</b><span>${l}</span></div>`).join('');
  const up = S.posts.filter(p => p.status === 'scheduled').sort((a, b) => a.scheduledAt.localeCompare(b.scheduledAt)).slice(0, 6);
  $('#upcoming').innerHTML = up.length ? up.map(p => `<div class="mini"><b>${fmt(p.scheduledAt)}</b> · ${esc(p.platforms.join(', '))}<br>${esc(clip(p.text, 90))}</div>`).join('') : '<p class="muted">Nothing scheduled. <button class="link" data-go="compose">Create a post</button> or <button class="link" data-go="planner">let AI plan your month</button>.</p>';
  const att = [];
  if (s.ready) att.push(`🔔 <b>${s.ready}</b> post(s) are due. Publish them and mark as published. <button class="link" data-go="posts" data-status="ready">See them</button>`);
  if (s.negative) att.push(`😟 <b>${s.negative}</b> unhappy message(s) waiting for a reply. <button class="link" data-go="inbox">Open inbox</button>`);
  if (!S.brands.length) att.push(`🏷️ Add your first brand so the AI writes in your voice. <button class="link" data-go="brands">Add brand</button>`);
  if (!S.ai.connected) att.push('🔌 AI is off: add <code>HF_TOKEN</code> to <code>app/.env</code> and restart the server.');
  $('#attention').innerHTML = att.length ? att.map(a => `<div class="mini">${a}</div>`).join('') : '<p class="muted">All good. Nothing needs you right now ✅</p>';
}
document.addEventListener('click', e => {
  const g = e.target.closest('[data-go]'); if (!g) return;
  if (g.dataset.status) $('#fStatus').value = g.dataset.status;
  show(g.dataset.go);
});

/* ---------- compose ---------- */
function updateCompose() {
  const t = $('#cText').value, n = [...t].length, ps = chosen($('#cPlats'));
  $('#cCounts').innerHTML = (ps.length ? ps : ['Instagram']).map(p => `<span>${p}: <b class="${n > S.limits[p] ? 'bad' : 'ok'}">${n}/${S.limits[p]}</b></span>`).join('');
  const img = $('#imgOut img')?.getAttribute('src');
  $('#preview').innerHTML = `<div class="hd"><div class="av"></div><div><b>${esc(brandName($('#cBrand').value) || 'Your brand')}</b><div class="muted small">${$('#cWhen').value ? fmt($('#cWhen').value) : 'Just now'}</div></div></div>${t ? highlight(t) : '<span class="muted">Your post preview shows here.</span>'}${img ? `<img src="${esc(img)}" alt="Post image">` : ''}`;
}
['#cText', '#cWhen', '#cBrand'].forEach(s => $(s).addEventListener('input', updateCompose));
$('#cPlats').addEventListener('change', updateCompose);

$('#genCaption').onclick = e => busy(e.currentTarget, async () => {
  if (!$('#cTopic').value.trim()) throw new Error('Tell the AI what the post is about');
  const { captions } = await api('/ai/caption', { body: { topic: $('#cTopic').value, platform: chosen($('#cPlats'))[0] || 'Instagram', tone: $('#cTone').value, language: $('#cLang').value, brandId: $('#cBrand').value } });
  $('#captionOpts').innerHTML = '<p class="muted small" style="margin-top:10px">Click an option to use it:</p>' + captions.map((c, i) => `<button class="opt" data-i="${i}">${esc(c)}</button>`).join('');
  $('#captionOpts').onclick = ev => { const b = ev.target.closest('.opt'); if (!b) return; $('#cText').value = captions[b.dataset.i]; updateCompose(); toast('Caption added'); };
});
$('#genTags').onclick = e => busy(e.currentTarget, async () => {
  if (!$('#cText').value.trim()) throw new Error('Write a caption first');
  const { hashtags } = await api('/ai/hashtags', { body: { text: $('#cText').value, platform: chosen($('#cPlats'))[0], brandId: $('#cBrand').value } });
  $('#tagOut').innerHTML = hashtags.map(h => `<button type="button" class="tagchip">${esc(h)}</button>`).join('') + ' <button type="button" class="link small" id="addAllTags">Add all</button>';
  $('#tagOut').onclick = ev => {
    const add = ev.target.id === 'addAllTags' ? hashtags.join(' ') : ev.target.classList.contains('tagchip') ? ev.target.textContent : '';
    if (!add) return; const ta = $('#cText'); ta.value = ta.value.trimEnd() + (ta.value.includes('#') ? ' ' : '\n\n') + add; updateCompose();
  };
});
let lastScore = null;
$('#genScore').onclick = e => busy(e.currentTarget, async () => {
  if (!$('#cText').value.trim()) throw new Error('Write a caption first');
  const r = await api('/ai/predict', { body: { text: $('#cText').value, platform: chosen($('#cPlats'))[0] || 'Instagram', brandId: $('#cBrand').value } });
  lastScore = r.score;
  const col = r.score >= 70 ? 'var(--jade)' : r.score >= 50 ? 'var(--yellow)' : 'var(--red)';
  $('#scoreCard').classList.remove('hidden');
  $('#scoreCard').innerHTML = `<h2>Predicted performance</h2><div class="scorebox"><div class="ring" style="background:conic-gradient(${col} ${r.score}%,var(--soft) 0)"><span style="background:#fff;border-radius:50%;width:84px;height:84px;display:grid;place-items:center">${r.score}</span></div>
    <div><b>${esc(r.verdict)}</b><p class="muted small">AI review ${r.aiScore}/100 · Post checks ${r.ruleScore}/100</p>${r.bestTime ? `<p class="small">⏰ Best time: ${esc(r.bestTime)}</p>` : ''}</div></div>
    <div class="scorecols"><div><h3>What's working</h3><ul>${r.working.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div><div><h3>Make it better</h3><ul>${r.improve.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div></div>`;
});
$('#genImg').onclick = e => busy(e.currentTarget, async () => {
  const prompt = $('#cImgPrompt').value.trim() || $('#cTopic').value.trim();
  if (!prompt) throw new Error('Describe the image you want');
  toast('Creating image… this can take up to a minute');
  const { url } = await api('/ai/image', { body: { prompt } });
  $('#imgOut').innerHTML = `<img src="${esc(url)}" alt="${esc(prompt)}"><div class="row" style="margin-top:6px"><a class="btn ghost sm" href="${esc(url)}" download>Download</a><button type="button" class="btn ghost sm danger" id="rmImg">Remove</button></div>`;
  $('#rmImg').onclick = () => { $('#imgOut').innerHTML = ''; updateCompose(); };
  updateCompose();
});
$('#copyText').onclick = () => navigator.clipboard.writeText($('#cText').value).then(() => toast('Caption copied'), () => toast('Could not copy. Select the text and copy it.'));

function resetCompose() {
  S.editId = null; lastScore = null;
  ['#cText', '#cTopic', '#cImgPrompt', '#cWhen'].forEach(s => $(s).value = '');
  ['#captionOpts', '#tagOut', '#imgOut', '#cErr'].forEach(s => $(s).innerHTML = '');
  $('#scoreCard').classList.add('hidden'); $('#composeTitle').textContent = 'Create post'; $('#cancelEdit').classList.add('hidden');
  platChips($('#cPlats')); updateCompose();
}
async function savePost(status) {
  $('#cErr').textContent = '';
  const body = { text: $('#cText').value.trim(), platforms: chosen($('#cPlats')), brandId: $('#cBrand').value || null, status, imageUrl: $('#imgOut img')?.getAttribute('src') || null, imageIdea: $('#cImgPrompt').value.trim(),
    scheduledAt: $('#cWhen').value ? new Date($('#cWhen').value).toISOString() : null, ...(lastScore != null ? { score: lastScore } : {}) };
  if (!body.text) return $('#cErr').textContent = 'Write a caption first';
  if (!body.platforms.length) return $('#cErr').textContent = 'Pick at least one platform';
  if (status === 'scheduled' && body.scheduledAt && Date.parse(body.scheduledAt) < Date.now()) return $('#cErr').textContent = 'Pick a time in the future';
  try {
    const p = await api(S.editId ? '/posts/' + S.editId : '/posts', { method: S.editId ? 'PUT' : 'POST', body });
    S.posts = S.editId ? S.posts.map(x => x.id === p.id ? p : x) : [...S.posts, p];
    toast(status === 'scheduled' ? 'Scheduled ✅' : 'Draft saved'); resetCompose();
  } catch (e) { $('#cErr').textContent = e.message; }
}
$('#schedule').onclick = () => savePost('scheduled');
$('#saveDraft').onclick = () => savePost('draft');
$('#cancelEdit').onclick = resetCompose;
function editPost(id) {
  const p = S.posts.find(x => x.id === id); if (!p) return;
  resetCompose(); S.editId = id; lastScore = p.score ?? null;
  $('#cText').value = p.text; $('#cBrand').value = p.brandId || ''; $('#cWhen').value = toLocalInput(p.scheduledAt);
  if (p.imageIdea) $('#cImgPrompt').value = p.imageIdea;
  if (p.imageUrl) { $('#imgOut').innerHTML = `<img src="${esc(p.imageUrl)}" alt=""><div class="row" style="margin-top:6px"><button type="button" class="btn ghost sm danger" id="rmImg">Remove</button></div>`; $('#rmImg').onclick = () => { $('#imgOut').innerHTML = ''; updateCompose(); }; }
  platChips($('#cPlats'), p.platforms);
  $('#composeTitle').textContent = 'Edit post'; $('#cancelEdit').classList.remove('hidden');
  show('compose'); updateCompose();
}

/* ---------- posts ---------- */
const STATUS_LABEL = { draft: 'Draft', scheduled: 'Scheduled', ready: 'Ready to publish', published: 'Published' };
function postCard(p) {
  return `<div class="post"><div>
    <span class="badge ${p.status}">${STATUS_LABEL[p.status]}</span>${p.platforms.map(x => `<span class="badge">${esc(x)}</span>`).join('')}${p.score != null ? `<span class="badge">Score ${p.score}</span>` : ''}
    <div class="muted small">${esc(brandName(p.brandId) || 'No brand')} · ${fmt(p.scheduledAt)}</div>
    <p>${highlight(p.text)}</p>${p.imageUrl ? `<img src="${esc(p.imageUrl)}" alt="" loading="lazy">` : ''}${p.imageIdea && !p.imageUrl ? `<div class="muted small">🖼️ Image idea: ${esc(p.imageIdea)}</div>` : ''}</div>
    <div class="acts">
      <button class="btn ghost sm" data-a="edit" data-id="${p.id}">Edit</button>
      <button class="btn ghost sm" data-a="copy" data-id="${p.id}">Copy</button>
      ${p.status !== 'published' ? `<button class="btn ghost sm" data-a="pub" data-id="${p.id}">Mark published</button>` : ''}
      ${p.status === 'draft' && p.scheduledAt ? `<button class="btn ghost sm" data-a="sched" data-id="${p.id}">Schedule</button>` : ''}
      <button class="btn ghost sm" data-a="dup" data-id="${p.id}">Duplicate</button>
      <button class="btn ghost sm danger" data-a="del" data-id="${p.id}">Delete</button></div></div>`;
}
function renderPosts() {
  const st = $('#fStatus').value, b = $('#fBrand').value, q = $('#fSearch').value.toLowerCase();
  const list = S.posts.filter(p => (!st || p.status === st) && (!b || p.brandId === b) && (!q || p.text.toLowerCase().includes(q)))
    .sort((a, c) => (a.scheduledAt || 'z').localeCompare(c.scheduledAt || 'z'));
  $('#postList').innerHTML = list.length ? list.map(postCard).join('') : '<p class="muted" style="margin-top:14px">No posts match.</p>';
}
['#fStatus', '#fBrand', '#fSearch'].forEach(s => $(s).addEventListener('input', renderPosts));
async function postAction(e) {
  const btn = e.target.closest('button[data-a]'); if (!btn) return;
  const id = btn.dataset.id, p = S.posts.find(x => x.id === id);
  try {
    if (btn.dataset.a === 'edit') return editPost(id);
    if (btn.dataset.a === 'copy') { await navigator.clipboard.writeText(p.text); return toast('Copied. Paste it into the app'); }
    if (btn.dataset.a === 'del') { if (!confirm('Delete this post?')) return; await api('/posts/' + id, { method: 'DELETE' }); S.posts = S.posts.filter(x => x.id !== id); toast('Deleted'); }
    if (btn.dataset.a === 'dup') { const n = await api('/posts', { body: { text: p.text, platforms: p.platforms, brandId: p.brandId, imageUrl: p.imageUrl, status: 'draft' } }); S.posts.push(n); toast('Duplicated as draft'); }
    if (btn.dataset.a === 'pub' || btn.dataset.a === 'sched') {
      const n = await api('/posts/' + id, { method: 'PUT', body: { status: btn.dataset.a === 'pub' ? 'published' : 'scheduled' } });
      S.posts = S.posts.map(x => x.id === id ? n : x); toast(btn.dataset.a === 'pub' ? 'Marked published 🎉' : 'Scheduled');
    }
    renderPosts(); if (!$('[data-view=planner]').classList.contains('hidden')) renderPlanOut(planIds);
  } catch (err) { toast(err.message); }
}
$('#postList').onclick = postAction;
$('#exportCsv').onclick = () => {
  const rows = [['Brand', 'Platforms', 'When', 'Status', 'Score', 'Caption'], ...S.posts.map(p => [brandName(p.brandId), p.platforms.join(' | '), p.scheduledAt || '', p.status, p.score ?? '', p.text])];
  const csv = rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(',')).join('\n');
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv' })), download: 'socialninja-posts.csv' }); a.click();
};

/* ---------- calendar ---------- */
function renderCal() {
  const y = S.cal.getFullYear(), m = S.cal.getMonth(), first = new Date(y, m, 1), start = new Date(y, m, 1 - first.getDay());
  $('#calTitle').textContent = first.toLocaleString([], { month: 'long', year: 'numeric' });
  const key = d => d.toDateString(), today = key(new Date());
  let h = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(d => `<div class="hdr">${d}</div>`).join('');
  for (let i = 0; i < 42; i++) {
    const d = new Date(start); d.setDate(start.getDate() + i);
    const ev = S.posts.filter(p => p.scheduledAt && key(new Date(p.scheduledAt)) === key(d)).sort((a, b) => a.scheduledAt.localeCompare(b.scheduledAt))
      .map(p => `<button class="ev ${p.status}" data-id="${p.id}" title="${esc(p.text)}">${new Date(p.scheduledAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} ${esc(p.text.slice(0, 40))}</button>`).join('');
    const past = d < new Date(new Date().toDateString());
    h += `<div class="d ${d.getMonth() !== m ? 'out' : ''} ${key(d) === today ? 'today' : ''} ${past ? 'past' : ''}" data-day="${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}"><b>${d.getDate()}</b>${ev}</div>`;
  }
  $('#cal').innerHTML = h;
}
$('#cal').onclick = e => {
  const b = e.target.closest('.ev'); if (b) return editPost(b.dataset.id);
  const d = e.target.closest('.d[data-day]'); if (!d || d.classList.contains('past')) return;
  resetCompose(); $('#cWhen').value = d.dataset.day + 'T10:00'; show('compose'); updateCompose(); $('#cTopic').focus();
};
$('#calToday').onclick = () => { S.cal = new Date(); renderCal(); };
$('#calPrev').onclick = () => { S.cal = new Date(S.cal.getFullYear(), S.cal.getMonth() - 1, 1); renderCal(); };
$('#calNext').onclick = () => { S.cal = new Date(S.cal.getFullYear(), S.cal.getMonth() + 1, 1); renderCal(); };

/* ---------- planner ---------- */
let planIds = [];
function renderPlanOut(ids) {
  const ps = S.posts.filter(p => ids.includes(p.id));
  $('#planOut').innerHTML = ps.length ? `<div class="row between" style="margin-top:18px"><h2>${ps.length} posts drafted</h2><button class="btn main sm" id="schedAll">Schedule all</button></div>` + ps.map(postCard).join('') : '';
  $('#schedAll')?.addEventListener('click', async e => busy(e.currentTarget, async () => {
    for (const p of ps.filter(p => p.status === 'draft')) { const n = await api('/posts/' + p.id, { method: 'PUT', body: { status: 'scheduled' } }); S.posts = S.posts.map(x => x.id === n.id ? n : x); }
    toast('All scheduled ✅'); renderPlanOut(ids);
  }));
}
$('#planOut').onclick = postAction;
$('#runPlan').onclick = e => busy(e.currentTarget, async () => {
  $('#pErr').textContent = '';
  if (!$('#pBrand').value) { $('#pErr').textContent = 'Add a brand first (Brands page)'; return; }
  toast('Planning your posts… this takes about 30–60 seconds');
  const { created } = await api('/ai/plan', { body: { brandId: $('#pBrand').value, platforms: chosen($('#pPlats')), goal: $('#pGoal').value, startDate: $('#pStart').value, weeks: $('#pWeeks').value, perWeek: $('#pPer').value } });
  S.posts.push(...created); planIds = created.map(p => p.id); renderPlanOut(planIds);
});

/* ---------- inbox ---------- */
function renderInbox() {
  const f = $('#iFilter').value, rank = m => ({ negative: 0, neutral: 1, positive: 2 }[m.sentiment?.label] ?? 1);
  let list = S.inbox.filter(m => f === 'all' || !m.done);
  list = f === 'negative' ? list.sort((a, b) => rank(a) - rank(b)) : list.sort((a, b) => b.createdAt.localeCompare(a.createdAt));
  $('#inboxList').innerHTML = list.length ? list.map(m => `<div class="post"><div>
    ${m.sentiment ? `<span class="badge ${m.sentiment.label}">${m.sentiment.label} ${Math.round(m.sentiment.score * 100)}%</span>` : ''}<span class="badge">${esc(m.platform)}</span>${m.done ? '<span class="badge published">Done</span>' : ''}
    <div class="muted small">${esc(m.author)} · ${fmt(m.createdAt)}</div><p>${esc(m.text)}</p>
    ${m.reply ? `<div class="reply">${esc(m.reply)}</div>` : ''}</div>
    <div class="acts"><button class="btn ai sm" data-a="reply" data-id="${m.id}">✨ ${m.reply ? 'New reply' : 'Write reply'}</button>
      ${m.reply ? `<button class="btn ghost sm" data-a="copy" data-id="${m.id}">Copy reply</button>` : ''}
      <button class="btn ghost sm" data-a="done" data-id="${m.id}">${m.done ? 'Reopen' : 'Mark done'}</button>
      <button class="btn ghost sm danger" data-a="del" data-id="${m.id}">Delete</button></div></div>`).join('') : '<p class="muted">Inbox is empty 🎉</p>';
}
$('#iFilter').onchange = renderInbox;
$('#iAdd').onclick = e => busy(e.currentTarget, async () => {
  $('#iErr').textContent = '';
  if (!$('#iText').value.trim()) { $('#iErr').textContent = 'Paste the message'; return; }
  const m = await api('/inbox', { body: { author: $('#iAuthor').value, platform: $('#iPlat').value, text: $('#iText').value, brandId: $('#iBrand').value } });
  S.inbox.push(m); $('#iText').value = ''; $('#iAuthor').value = ''; renderInbox();
  toast(m.sentiment ? `Added · mood: ${m.sentiment.label}` : 'Added (mood check unavailable)');
});
$('#inboxList').onclick = async e => {
  const btn = e.target.closest('button[data-a]'); if (!btn) return;
  const id = btn.dataset.id, m = S.inbox.find(x => x.id === id);
  const upd = n => { S.inbox = S.inbox.map(x => x.id === id ? n : x); renderInbox(); };
  try {
    if (btn.dataset.a === 'reply') await busy(btn, async () => upd(await api(`/inbox/${id}/reply`, { body: {} })));
    if (btn.dataset.a === 'copy') await navigator.clipboard.writeText(m.reply).then(() => toast('Reply copied'));
    if (btn.dataset.a === 'done') upd(await api('/inbox/' + id, { method: 'PUT', body: { done: !m.done } }));
    if (btn.dataset.a === 'del') { if (!confirm('Delete this message?')) return; await api('/inbox/' + id, { method: 'DELETE' }); S.inbox = S.inbox.filter(x => x.id !== id); renderInbox(); }
  } catch (err) { toast(err.message); }
};

/* ---------- assistant ---------- */
const chatHist = [];
$('#chatForm').onsubmit = async e => {
  e.preventDefault();
  const q = $('#chatIn').value.trim(); if (!q) return;
  $('#chatIn').value = ''; chatHist.push({ role: 'user', content: q });
  const log = $('#chatLog');
  log.insertAdjacentHTML('beforeend', `<div class="msg me">${esc(q)}</div><div class="msg bot" id="typing"><span class="spin"></span></div>`); log.scrollTop = log.scrollHeight;
  try { const { reply } = await api('/ai/assistant', { body: { messages: chatHist } }); chatHist.push({ role: 'assistant', content: reply }); $('#typing').outerHTML = `<div class="msg bot">${esc(reply)}</div>`; }
  catch (err) { chatHist.pop(); $('#typing').outerHTML = `<div class="msg bot" style="color:var(--red)">${esc(err.message)}</div>`; }
  log.scrollTop = log.scrollHeight;
};

/* ---------- brands ---------- */
let brandEdit = null;
function renderBrands() {
  $('#brandList').innerHTML = S.brands.length ? S.brands.map(b => `<div class="mini"><b>${esc(b.name)}</b> <span class="muted small">${esc(b.industry)}</span><br><span class="small">${esc(b.audience)}${b.tone ? ' · ' + esc(b.tone) : ''}${b.location ? ' · 📍' + esc(b.location) : ''}</span><br>
    <button class="link small" data-a="edit" data-id="${b.id}">Edit</button> · <button class="link small" data-a="del" data-id="${b.id}">Delete</button></div>`).join('') : '<p class="muted">No brands yet.</p>';
}
$('#brandList').onclick = async e => {
  const btn = e.target.closest('button[data-a]'); if (!btn) return;
  const b = S.brands.find(x => x.id === btn.dataset.id);
  if (btn.dataset.a === 'edit') { brandEdit = b.id; for (const k of ['name', 'industry', 'audience', 'tone', 'location']) $('#brandForm').elements[k].value = b[k] || ''; $('#bTitle').textContent = 'Edit brand'; $('#bCancel').classList.remove('hidden'); $('#brandForm').elements.name.focus(); }
  if (btn.dataset.a === 'del' && confirm(`Delete ${b.name}? Its posts are kept.`)) {
    try { await api('/brands/' + b.id, { method: 'DELETE' }); } catch (err) { return toast(err.message); }
    S.brands = S.brands.filter(x => x.id !== b.id);
    S.posts.forEach(p => { if (p.brandId === b.id) p.brandId = null; }); S.inbox.forEach(m => { if (m.brandId === b.id) m.brandId = null; });
    fillBrandSelects(); renderBrands();
  }
};
const resetBrand = () => { brandEdit = null; $('#brandForm').reset(); $('#bTitle').textContent = 'Add a brand'; $('#bCancel').classList.add('hidden'); };
$('#bCancel').onclick = resetBrand;
$('#brandForm').onsubmit = async e => {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  try {
    const b = await api(brandEdit ? '/brands/' + brandEdit : '/brands', { method: brandEdit ? 'PUT' : 'POST', body });
    S.brands = brandEdit ? S.brands.map(x => x.id === b.id ? b : x) : [...S.brands, b];
    fillBrandSelects(); renderBrands(); resetBrand(); toast('Brand saved');
  } catch (err) { toast(err.message); }
};

/* ---------- settings ---------- */
function renderSettings() {
  $('#profileForm').elements.name.value = S.user.name; $('#sEmail').value = S.user.email;
  $('#aiInfo').innerHTML = S.ai.connected
    ? `<p class="ok">● Connected to Hugging Face</p><p>Text: <code>${esc(S.ai.chatModel)}</code></p><p>Images: <code>${esc(S.ai.imageModel)}</code></p><p>Mood: <code>${esc(S.ai.sentimentModel)}</code></p>`
    : '<p class="bad">● AI is off.</p><p>Add <code>HF_TOKEN</code> to <code>app/.env</code> and restart the server.</p>';
}
$('#profileForm').onsubmit = async e => {
  e.preventDefault();
  try { S.user = await api('/me', { method: 'PUT', body: { name: e.target.elements.name.value } }); toast('Profile saved'); }
  catch (err) { toast(err.message); }
};
$('#pwForm').onsubmit = async e => {
  e.preventDefault(); $('#pwErr').textContent = '';
  try { await api('/me', { method: 'PUT', body: Object.fromEntries(new FormData(e.target)) }); e.target.reset(); toast('Password changed'); }
  catch (err) { $('#pwErr').textContent = err.message; }
};

/* ---------- boot ---------- */
let booted = false;
async function boot() {
  try { const me = await api('/me'); S.user = me.user; S.ai = me.ai; S.limits = me.limits; } catch { return showAuth(); }
  $('#auth').classList.add('hidden'); $('#shell').classList.remove('hidden');
  $('#who').textContent = S.user.email;
  $('#aiStatus').className = 'pill ' + (S.ai.connected ? 'ok' : 'off');
  $('#aiStatus').textContent = S.ai.connected ? '● AI connected' : '● AI off — add HF_TOKEN';
  $('#aiStatus').title = S.ai.connected ? `Text: ${S.ai.chatModel}\nImages: ${S.ai.imageModel}\nMood: ${S.ai.sentimentModel}` : '';
  $('#iPlat').innerHTML = Object.keys(S.limits).map(p => `<option>${p}</option>`).join('');
  platChips($('#cPlats')); platChips($('#pPlats'));
  $('#pStart').value = new Date(Date.now() + 864e5).toISOString().slice(0, 10);
  await loadAll(); renderBrands(); updateCompose();
  show(location.hash.slice(1) && $(`[data-view="${location.hash.slice(1)}"]`) ? location.hash.slice(1) : 'dashboard');
  if (!booted) {
    booted = true;
    // pick up posts the scheduler flagged as "ready to publish"
    setInterval(async () => {
      if (document.hidden || !S.user) return;
      const fresh = await api('/posts').catch(() => null); if (!fresh) return;
      const changed = JSON.stringify(fresh.map(p => p.status)) !== JSON.stringify(S.posts.map(p => p.status));
      S.posts = fresh;
      if (changed) { const v = currentView(); if (v === 'dashboard') renderDashboard(); if (v === 'posts') renderPosts(); if (v === 'calendar') renderCal(); }
    }, 60_000);
  }
}
boot();
