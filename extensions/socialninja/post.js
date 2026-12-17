// SocialNinja extension: direct posting to connected accounts.
// Used by the app (script tag) and the service worker (importScripts) for scheduled posts.
// Account keys live only in chrome.storage.local in this browser.

const SN_NETWORKS = {
  bluesky: {
    name: 'Bluesky', color: '#1185FE', limit: 300,
    fields: [['handle', 'Handle, e.g. you.bsky.social'], ['appPassword', 'App password (Settings → App passwords)', 'password']],
    async post(acc, text) {
      const base = 'https://bsky.social/xrpc/';
      const s = await snJson(base + 'com.atproto.server.createSession', { identifier: acc.handle.replace(/^@/, ''), password: acc.appPassword });
      // make links clickable: Bluesky needs byte offsets ("facets")
      const enc = new TextEncoder(), facets = [];
      for (const m of text.matchAll(/https?:\/\/[^\s]+/g)) {
        const start = enc.encode(text.slice(0, m.index)).length;
        facets.push({ index: { byteStart: start, byteEnd: start + enc.encode(m[0]).length }, features: [{ $type: 'app.bsky.richtext.facet#link', uri: m[0] }] });
      }
      const record = { $type: 'app.bsky.feed.post', text, createdAt: new Date().toISOString(), ...(facets.length && { facets }) };
      const r = await snJson(base + 'com.atproto.repo.createRecord', { repo: s.did, collection: 'app.bsky.feed.post', record }, { Authorization: 'Bearer ' + s.accessJwt });
      const id = r.uri.split('/').pop();
      return `https://bsky.app/profile/${s.handle}/post/${id}`;
    }
  },
  mastodon: {
    name: 'Mastodon', color: '#6364FF', limit: 500,
    fields: [['instance', 'Server, e.g. mastodon.social'], ['token', 'Access token (Preferences → Development)', 'password']],
    async post(acc, text) {
      const host = acc.instance.replace(/^https?:\/\//, '').replace(/\/.*$/, '');
      const r = await snJson(`https://${host}/api/v1/statuses`, { status: text }, { Authorization: 'Bearer ' + acc.token });
      return r.url;
    }
  },
  telegram: {
    name: 'Telegram', color: '#229ED9', limit: 4096,
    fields: [['botToken', 'Bot token from @BotFather', 'password'], ['chatId', 'Channel, e.g. @mychannel or a chat id']],
    async post(acc, text) {
      const r = await snJson(`https://api.telegram.org/bot${acc.botToken}/sendMessage`, { chat_id: acc.chatId, text });
      if (!r.ok) throw new Error(r.description || 'Telegram refused the post');
      const ch = String(acc.chatId).replace(/^@/, '');
      return /^-?\d+$/.test(ch) ? '' : `https://t.me/${ch}/${r.result.message_id}`;
    }
  },
  discord: {
    name: 'Discord', color: '#5865F2', limit: 2000,
    fields: [['webhook', 'Channel webhook URL (Channel settings → Integrations)', 'password']],
    async post(acc, text) { await snJson(acc.webhook, { content: text }, {}, true); return ''; }
  },
  webhook: {
    name: 'Webhook', color: '#FF4365', limit: 0,
    fields: [['label', 'Name, e.g. LinkedIn via Make'], ['url', 'Webhook URL from Make, Zapier or n8n', 'password']],
    async post(acc, text, extra = {}) {
      await snJson(acc.url, { text, source: 'SocialNinja extension', link: extra.url || '', postedAt: new Date().toISOString() }, {}, true);
      return '';
    }
  }
};

async function snJson(url, body, headers = {}, allowEmpty = false) {
  const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(body) });
  const raw = await res.text();
  let data = null;
  try { data = raw ? JSON.parse(raw) : null; } catch { data = null; }
  if (!res.ok) {
    const msg = data && (data.message || data.error_description || data.description || data.error) || raw.slice(0, 160) || res.statusText;
    throw new Error(`${res.status}: ${typeof msg === 'string' ? msg : JSON.stringify(msg)}`);
  }
  if (!data && !allowEmpty) throw new Error('Unexpected reply from the server');
  return data || {};
}

// Post to several accounts; returns [{id, name, ok, link, error}]
async function snPostTo(accountIds, text, extra) {
  const { accounts = [] } = await chrome.storage.local.get('accounts');
  const chosen = accounts.filter((a) => accountIds.includes(a.id));
  return Promise.all(chosen.map(async (a) => {
    const net = SN_NETWORKS[a.network];
    const name = a.label || net.name;
    try {
      if (net.limit && [...text].length > net.limit) throw new Error(`Too long for ${net.name} (${net.limit} characters max)`);
      const link = await net.post(a, text, extra);
      return { id: a.id, name, ok: true, link };
    } catch (e) {
      return { id: a.id, name, ok: false, error: e.message || String(e) };
    }
  }));
}
