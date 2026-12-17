importScripts('post.js');

// SocialNinja extension: service worker.
// Everything is stored locally in chrome.storage.local. Nothing is sent to any server.

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const host = (u) => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };
const get = async (k, d) => (await chrome.storage.local.get(k))[k] ?? d;
const set = (k, v) => chrome.storage.local.set({ [k]: v });

const DEFAULT_SETTINGS = { bubble: true, imageSave: true, siteReminder: true };
const DEFAULT_HASHTAGS = [
  { id: 'h1', name: 'Small business', tags: '#smallbusiness #shoplocal #supportsmallbusiness' },
  { id: 'h2', name: 'Social media tips', tags: '#socialmediatips #contentmarketing #instagramtips' }
];
const DEFAULT_TEMPLATES = [
  { id: 't1', name: 'Tip post', text: 'Quick tip for {who}:\n\n{tip}\n\nSave this for later. 🔖' },
  { id: 't2', name: 'Question post', text: '{question}\n\nTell us in the comments 👇' },
  { id: 't3', name: 'Behind the scenes', text: 'Behind the scenes at {business} this week:\n\n{story}' }
];

async function addItem(item) {
  const items = await get('items', []);
  const full = { id: uid(), createdAt: Date.now(), pinned: false, tags: [], ...item, site: host(item.url) };
  items.unshift(full);
  await set('items', items);
  return full;
}

async function addNote(note) {
  const notes = await get('notes', []);
  const full = { id: uid(), createdAt: Date.now(), done: false, scope: 'site', ...note, site: host(note.url) };
  notes.unshift(full);
  await set('notes', notes);
  if (full.remindAt) chrome.alarms.create('note:' + full.id, { when: full.remindAt });
  return full;
}

function toast(tabId, text) {
  if (tabId) chrome.tabs.sendMessage(tabId, { type: 'sn:toast', text }).catch(() => {});
}

async function openCompose(text, url, tab) {
  await set('pendingCompose', { text, url, at: Date.now() });
  try { await chrome.sidePanel.open({ tabId: tab.id }); return true; }
  catch { toast(tab?.id, 'Saved as a draft. Open SocialNinja to finish your post.'); return false; }
}

/* ---------- install: menus and defaults ---------- */
chrome.runtime.onInstalled.addListener(async () => {
  if (!(await get('settings'))) await set('settings', DEFAULT_SETTINGS);
  if (!(await get('hashtagSets'))) await set('hashtagSets', DEFAULT_HASHTAGS);
  if (!(await get('templates'))) await set('templates', DEFAULT_TEMPLATES);
  chrome.contextMenus.removeAll(() => {
    const m = (id, title, contexts) => chrome.contextMenus.create({ id, title, contexts });
    m('sn-save-sel', 'Save text to SocialNinja', ['selection']);
    m('sn-post-sel', 'Write a post from this text', ['selection']);
    m('sn-save-img', 'Save image to SocialNinja', ['image']);
    m('sn-save-link', 'Save link to SocialNinja', ['link']);
    m('sn-save-page', 'Save this page to SocialNinja', ['page']);
    m('sn-note-site', 'Add a note for this site', ['page', 'selection']);
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  const base = { url: tab?.url || info.pageUrl, title: tab?.title || '' };
  switch (info.menuItemId) {
    case 'sn-save-sel':
      await addItem({ ...base, type: 'text', content: info.selectionText });
      toast(tab.id, 'Text saved to SocialNinja');
      break;
    case 'sn-post-sel':
      await openCompose(info.selectionText, base.url, tab);
      break;
    case 'sn-save-img':
      await addItem({ ...base, type: 'image', content: info.srcUrl });
      toast(tab.id, 'Image saved to SocialNinja');
      break;
    case 'sn-save-link':
      await addItem({ ...base, type: 'link', content: info.linkUrl, title: info.selectionText || info.linkUrl });
      toast(tab.id, 'Link saved to SocialNinja');
      break;
    case 'sn-save-page':
      await addItem({ ...base, type: 'page', content: base.url });
      toast(tab.id, 'Page saved to SocialNinja');
      break;
    case 'sn-note-site':
      chrome.tabs.sendMessage(tab.id, { type: 'sn:noteBox', text: info.selectionText || '' }).catch(() => {});
      break;
  }
});

/* ---------- keyboard shortcuts ---------- */
chrome.commands.onCommand.addListener(async (cmd, tab) => {
  if (!tab?.id) [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id) return;
  if (cmd === 'save-selection') {
    let sel = '';
    try { sel = (await chrome.tabs.sendMessage(tab.id, { type: 'sn:getSelection' }))?.text || ''; } catch {}
    if (sel) { await addItem({ url: tab.url, title: tab.title, type: 'text', content: sel }); toast(tab.id, 'Text saved to SocialNinja'); }
    else { await addItem({ url: tab.url, title: tab.title, type: 'page', content: tab.url }); toast(tab.id, 'Page saved to SocialNinja'); }
  }
  if (cmd === 'quick-note') chrome.tabs.sendMessage(tab.id, { type: 'sn:noteBox', text: '' }).catch(() => {});
});

/* ---------- messages from the page and the app ---------- */
chrome.runtime.onMessage.addListener((msg, sender, reply) => {
  (async () => {
    const tab = sender.tab;
    if (msg.type === 'sn:save') { const it = await addItem({ ...msg.item, url: msg.item.url || tab?.url, title: msg.item.title || tab?.title }); reply({ ok: true, item: it }); }
    else if (msg.type === 'sn:note') { const n = await addNote({ text: msg.text, url: msg.url || tab?.url, title: msg.title || tab?.title, remindAt: msg.remindAt || null, scope: msg.scope || 'site' }); reply({ ok: true, note: n }); }
    else if (msg.type === 'sn:compose') { const opened = await openCompose(msg.text, msg.url || tab?.url, tab); reply({ ok: true, opened }); }
    else if (msg.type === 'sn:siteNotes') {
      const s = host(msg.url || tab?.url), notes = await get('notes', []), settings = await get('settings', DEFAULT_SETTINGS);
      reply({ notes: notes.filter(n => !n.done && n.scope === 'site' && n.site === s), show: settings.siteReminder });
    }
    else if (msg.type === 'sn:settings') reply(await get('settings', DEFAULT_SETTINGS));
    else if (msg.type === 'sn:remind') { chrome.alarms.create(msg.kind + ':' + msg.id, { when: msg.when }); reply({ ok: true }); }
    else if (msg.type === 'sn:unremind') { chrome.alarms.clear(msg.kind + ':' + msg.id); reply({ ok: true }); }
    else if (msg.type === 'sn:openPanel') { try { await chrome.sidePanel.open({ windowId: msg.windowId }); reply({ ok: true }); } catch (e) { reply({ ok: false }); } }
    else reply(null);
  })();
  return true;
});

/* ---------- reminders ---------- */
chrome.alarms.onAlarm.addListener(async (alarm) => {
  const [kind, id] = alarm.name.split(':');
  if (kind === 'note') {
    const notes = await get('notes', []), n = notes.find(x => x.id === id);
    if (!n || n.done) return;
    chrome.notifications.create('note:' + id, { type: 'basic', iconUrl: 'icons/128.png', title: 'SocialNinja reminder', message: n.text.slice(0, 180), contextMessage: n.site || 'Your note', priority: 2 });
  }
  if (kind === 'draft') {
    const drafts = await get('drafts', []), d = drafts.find(x => x.id === id);
    if (!d) return;
    if (d.autoPost?.length) {
      const res = await snPostTo(d.autoPost, d.text, { url: d.url });
      const ok = res.filter(r => r.ok), bad = res.filter(r => !r.ok);
      const posts = await get('posts', []);
      ok.forEach(r => posts.unshift({ id: uid(), platform: r.name, text: d.text, at: Date.now(), link: r.link }));
      await set('posts', posts.slice(0, 300));
      if (!bad.length) await set('drafts', drafts.filter(x => x.id !== id));
      chrome.notifications.create('posted:' + id, { type: 'basic', iconUrl: 'icons/128.png', priority: 2,
        title: bad.length ? 'Some scheduled posts failed' : 'Scheduled post published',
        message: [ok.length ? 'Posted to ' + ok.map(r => r.name).join(', ') : '', ...bad.map(r => r.name + ': ' + r.error)].filter(Boolean).join('\n').slice(0, 250) });
      return;
    }
    chrome.notifications.create('draft:' + id, { type: 'basic', iconUrl: 'icons/128.png', title: 'Time to post', message: d.text.slice(0, 180), contextMessage: 'Open SocialNinja to post it', priority: 2 });
  }
});

chrome.notifications.onClicked.addListener(async (nid) => {
  const [kind, id] = nid.split(':');
  if (kind === 'note') {
    const n = (await get('notes', [])).find(x => x.id === id);
    if (n?.url) chrome.tabs.create({ url: n.url });
  }
  if (kind === 'draft') {
    const d = (await get('drafts', [])).find(x => x.id === id);
    if (d) await set('pendingCompose', { text: d.text, draftId: d.id, at: Date.now() });
    chrome.action.openPopup?.().catch(() => {});
  }
  chrome.notifications.clear(nid);
});

/* ---------- badge: notes waiting for this site ---------- */
async function badge(tabId, url) {
  const s = host(url);
  const count = s ? (await get('notes', [])).filter(n => !n.done && n.scope === 'site' && n.site === s).length : 0;
  chrome.action.setBadgeBackgroundColor({ tabId, color: '#FF4365' });
  chrome.action.setBadgeText({ tabId, text: count ? String(count) : '' });
}
chrome.tabs.onUpdated.addListener((tabId, info, tab) => { if (info.status === 'complete') badge(tabId, tab.url); });
chrome.tabs.onActivated.addListener(async ({ tabId }) => { const t = await chrome.tabs.get(tabId); badge(tabId, t.url); });
chrome.storage.onChanged.addListener(async (ch) => {
  if (!ch.notes) return;
  const [t] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (t) badge(t.id, t.url);
});
