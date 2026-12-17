// SocialNinja server — zero dependencies (Node 20.12+).
// Serves the marketing website at /, the web app at /app/ and the JSON API at /api/.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
try { process.loadEnvFile(path.join(ROOT, '.env')); } catch { /* no .env yet */ }

const PORT = +process.env.PORT || 3000;
const HF_TOKEN = process.env.HF_TOKEN || '';
const CHAT_MODEL = process.env.HF_CHAT_MODEL || 'meta-llama/Llama-3.1-8B-Instruct';
const SENTIMENT_MODEL = process.env.HF_SENTIMENT_MODEL || 'cardiffnlp/twitter-roberta-base-sentiment-latest';
const IMAGE_MODEL = process.env.HF_IMAGE_MODEL || 'black-forest-labs/FLUX.1-schnell';
const TRUST_PROXY = process.env.TRUST_PROXY === '1';
const COOKIE_SECURE = process.env.COOKIE_SECURE === '1';
const DATA = path.resolve(ROOT, process.env.DATA_DIR || 'data');
const IMG_DIR = path.join(DATA, 'images');
const PUBLIC = path.join(ROOT, 'public');
const SITE = path.resolve(ROOT, process.env.SITE_DIR || '../website');
const HAS_SITE = fs.existsSync(path.join(SITE, 'index.html'));
fs.mkdirSync(IMG_DIR, { recursive: true });

/* ---------- tiny JSON database ---------- */
const DB_FILE = path.join(DATA, 'db.json');
const EMPTY_DB = { users: [], sessions: {}, brands: [], posts: [], inbox: [], contacts: [] };
const db = { ...EMPTY_DB, ...(fs.existsSync(DB_FILE) ? JSON.parse(fs.readFileSync(DB_FILE, 'utf8')) : {}) };
let saveTimer;
const writeDb = () => {
  clearTimeout(saveTimer); saveTimer = null;
  fs.writeFileSync(DB_FILE + '.tmp', JSON.stringify(db, null, 2));
  fs.renameSync(DB_FILE + '.tmp', DB_FILE);
};
const persist = () => { clearTimeout(saveTimer); saveTimer = setTimeout(writeDb, 100); };
const id = () => crypto.randomUUID();
const now = () => new Date().toISOString();

/* ---------- auth ---------- */
const hash = (pw, salt = crypto.randomBytes(16).toString('hex')) =>
  salt + ':' + crypto.scryptSync(pw, salt, 64).toString('hex');
const verify = (pw, stored) => {
  const [salt, h] = stored.split(':');
  const a = Buffer.from(h, 'hex'), b = crypto.scryptSync(pw, salt, 64);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
};
const DUMMY_HASH = hash(crypto.randomBytes(8).toString('hex')); // keeps login timing equal for unknown emails
function cookies(req) {
  const out = {};
  for (const part of (req.headers.cookie || '').split(';')) {
    const i = part.indexOf('=');
    if (i < 1) continue;
    try { out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim()); } catch { /* skip malformed */ }
  }
  return out;
}
const SESSION_DAYS = 30;
const cookieFlags = req => `HttpOnly; SameSite=Lax; Path=/${COOKIE_SECURE || (TRUST_PROXY && req.headers['x-forwarded-proto'] === 'https') ? '; Secure' : ''}`;
function currentUser(req) {
  const sid = cookies(req).sn_sid;
  const s = sid && Object.hasOwn(db.sessions, sid) && db.sessions[sid];
  if (!s || Date.parse(s.expires) < Date.now()) return null;
  return db.users.find(u => u.id === s.userId) || null;
}
function startSession(req, res, userId) {
  const sid = crypto.randomBytes(32).toString('hex');
  db.sessions[sid] = { userId, expires: new Date(Date.now() + SESSION_DAYS * 864e5).toISOString() };
  persist();
  res.setHeader('Set-Cookie', `sn_sid=${sid}; ${cookieFlags(req)}; Max-Age=${SESSION_DAYS * 86400}`);
}

/* ---------- Hugging Face ---------- */
class HttpError extends Error { constructor(status, msg) { super(msg); this.status = status; } }
async function hf(url, body, { raw = false } = {}) {
  if (!HF_TOKEN) throw new HttpError(503, 'Add your Hugging Face token (HF_TOKEN) to app/.env and restart the server.');
  let r;
  try {
    r = await fetch(url, {
      method: 'POST',
      headers: { Authorization: `Bearer ${HF_TOKEN}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(90_000),
    });
  } catch (e) {
    throw new HttpError(504, e.name === 'TimeoutError' ? 'The AI took too long to answer. Please try again.' : 'Could not reach Hugging Face. Check your internet connection.');
  }
  if (!r.ok) {
    const t = await r.text();
    const hint = r.status === 401 || r.status === 403 ? ' Check that HF_TOKEN is valid and allows Inference Providers.' : r.status === 429 ? ' You hit the Hugging Face usage limit; wait a little.' : '';
    throw new HttpError(502, `Hugging Face error (${r.status}).${hint} ${t.slice(0, 200)}`.trim());
  }
  return raw ? { buf: Buffer.from(await r.arrayBuffer()), type: r.headers.get('content-type') || '' } : r.json();
}
async function chat(system, user, { json = false, maxTokens = 700, temperature = 0.8 } = {}) {
  const out = await hf('https://router.huggingface.co/v1/chat/completions', {
    model: CHAT_MODEL,
    messages: [{ role: 'system', content: system }, ...(Array.isArray(user) ? user : [{ role: 'user', content: user }])],
    max_tokens: maxTokens, temperature,
  });
  const text = out.choices?.[0]?.message?.content?.trim() || '';
  if (!json) return text;
  const m = text.match(/[\[{][\s\S]*[\]}]/);
  try { return JSON.parse(m ? m[0] : text); }
  catch { throw new HttpError(502, 'The AI model returned an unreadable answer. Please try again.'); }
}
async function sentiment(text) {
  const out = await hf(`https://router.huggingface.co/hf-inference/models/${SENTIMENT_MODEL}`, { inputs: text.slice(0, 500) });
  const list = Array.isArray(out[0]) ? out[0] : out;
  if (!Array.isArray(list) || !list.length) throw new Error('No sentiment result');
  const top = [...list].sort((a, b) => b.score - a.score)[0];
  return { label: String(top.label).toLowerCase(), score: +(+top.score).toFixed(3) };
}
const brandContext = b => b
  ? `Brand: ${b.name}. Industry: ${b.industry || 'n/a'}. Audience: ${b.audience || 'n/a'}. Tone of voice: ${b.tone || 'friendly'}. Location: ${b.location || 'n/a'}.`
  : 'No brand profile given; write for a small business.';
const LIMITS = { Instagram: 2200, Facebook: 63206, LinkedIn: 3000, X: 280, Threads: 500, YouTube: 5000, Pinterest: 500, 'Google Business': 1500 };

/* Local, explainable features for the post score */
function postFeatures(text, platform) {
  const len = [...text].length, tags = (text.match(/#[\p{L}\p{N}_]+/gu) || []).length;
  const emoji = (text.match(/\p{Extended_Pictographic}/gu) || []).length;
  const ideal = { Instagram: [80, 300], X: [70, 250], LinkedIn: [150, 1300], Facebook: [40, 250], Threads: [60, 400] }[platform] || [60, 400];
  let s = 50;
  s += len >= ideal[0] && len <= ideal[1] ? 12 : -6;
  s += /\?/.test(text) ? 6 : 0;                                  // invites replies
  s += /(comment|share|save|tag|dm|click|book|call|link in bio|follow)/i.test(text) ? 8 : -4; // call to action
  s += tags >= 1 && tags <= (platform === 'Instagram' ? 12 : 3) ? 6 : tags ? -6 : 0;
  s += emoji >= 1 && emoji <= 5 ? 4 : 0;
  s += /^.{0,80}(\n|[.!?])/.test(text) ? 5 : 0;                // short first line hook
  s -= len > (LIMITS[platform] || 3000) ? 30 : 0;
  return { score: Math.max(5, Math.min(95, s)), len, tags, emoji };
}

/* ---------- HTTP helpers ---------- */
const send = (res, status, data) => {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(JSON.stringify(data));
};
async function readBody(req) {
  let size = 0; const chunks = [];
  for await (const c of req) { size += c.length; if (size > 1e6) throw new HttpError(413, 'Request too large'); chunks.push(c); }
  if (!chunks.length) return {};
  let body;
  try { body = JSON.parse(Buffer.concat(chunks).toString()); } catch { throw new HttpError(400, 'Invalid JSON'); }
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new HttpError(400, 'Expected a JSON object');
  return body;
}
const str = (v, max = 2000) => String(v ?? '').trim().slice(0, max);
const need = (obj, ...keys) => { for (const k of keys) if (!String(obj[k] ?? '').trim()) throw new HttpError(400, `${k} is required`); };
const hits = new Map();
function rateLimit(key, max, windowMs) {
  const t = Date.now(), arr = (hits.get(key) || []).filter(x => t - x < windowMs);
  if (arr.length >= max) throw new HttpError(429, 'Too many requests. Wait a minute and try again.');
  arr.push(t); hits.set(key, arr);
}
const MIME = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ico': 'image/x-icon',
  '.txt': 'text/plain; charset=utf-8', '.xml': 'application/xml; charset=utf-8', '.woff2': 'font/woff2',
};
function serveFile(res, base, rel, { status = 200, headers = {} } = {}) {
  let decoded;
  try { decoded = decodeURIComponent(rel); } catch { return false; }
  if (decoded.includes('\0') || /(^|[\/\\])\.(?!well-known)/.test(decoded)) return false; // no dotfiles (.env, .git)
  const file = path.resolve(base, '.' + path.posix.normalize('/' + decoded.replace(/\\/g, '/')));
  if (file !== base && !file.startsWith(base + path.sep)) return false;
  let stat;
  try { stat = fs.statSync(file); } catch { return false; }
  if (stat.isDirectory()) return serveFile(res, base, path.posix.join(rel, 'index.html'), { status, headers });
  const ext = path.extname(file).toLowerCase();
  // File names are not versioned, so browsers must re-check every time ("no-cache");
  // unchanged files are answered with a tiny 304, so repeat visits stay fast.
  const lastModified = new Date(Math.floor(stat.mtimeMs / 1000) * 1000).toUTCString();
  const common = { 'Last-Modified': lastModified, 'Cache-Control': 'no-cache', ...headers };
  const since = Date.parse(res.req?.headers['if-modified-since'] || '');
  if (status === 200 && !Number.isNaN(since) && Math.floor(stat.mtimeMs / 1000) * 1000 <= since) {
    res.writeHead(304, common); res.end(); return true;
  }
  res.writeHead(status, { 'Content-Type': MIME[ext] || 'application/octet-stream', 'Content-Length': stat.size, ...common });
  if (res.req?.method === 'HEAD') { res.end(); return true; }
  fs.createReadStream(file).pipe(res);
  return true;
}
const own = (list, user, itemId) => {
  const item = db[list].find(x => x.id === itemId && x.userId === user.id);
  if (!item) throw new HttpError(404, 'Not found');
  return item;
};
const pub = u => ({ id: u.id, name: u.name, email: u.email, createdAt: u.createdAt });
const imageExt = buf =>
  buf[0] === 0x89 && buf[1] === 0x50 ? '.png'
  : buf[0] === 0xff && buf[1] === 0xd8 ? '.jpg'
  : buf.slice(0, 4).toString() === 'RIFF' && buf.slice(8, 12).toString() === 'WEBP' ? '.webp'
  : null;

/* ---------- routes ---------- */
const routes = [];
const route = (method, pattern, handler, { auth = true } = {}) =>
  routes.push({ method, re: new RegExp('^' + pattern.replace(/:(\w+)/g, '(?<$1>[^/]+)') + '$'), handler, auth });

route('GET', '/api/health', async (req, res) => send(res, 200, { ok: true, ai: !!HF_TOKEN }), { auth: false });

route('POST', '/api/signup', async (req, res, { body, ip }) => {
  rateLimit('auth:' + ip, 10, 60_000);
  need(body, 'name', 'email', 'password');
  const email = str(body.email, 254).toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new HttpError(400, 'Enter a valid email');
  if (String(body.password).length < 8) throw new HttpError(400, 'Password must be at least 8 characters');
  if (String(body.password).length > 200) throw new HttpError(400, 'Password is too long');
  if (db.users.some(u => u.email === email)) throw new HttpError(409, 'An account with this email already exists');
  const user = { id: id(), name: str(body.name, 100), email, password: hash(String(body.password)), createdAt: now() };
  db.users.push(user);
  startSession(req, res, user.id);
  send(res, 201, pub(user));
}, { auth: false });

route('POST', '/api/login', async (req, res, { body, ip }) => {
  rateLimit('auth:' + ip, 10, 60_000);
  const user = db.users.find(u => u.email === str(body.email, 254).toLowerCase());
  const ok = verify(String(body.password || ''), user ? user.password : DUMMY_HASH);
  if (!user || !ok) throw new HttpError(401, 'Wrong email or password');
  startSession(req, res, user.id);
  send(res, 200, pub(user));
}, { auth: false });

route('POST', '/api/logout', async (req, res) => {
  const sid = cookies(req).sn_sid;
  if (sid && Object.hasOwn(db.sessions, sid)) { delete db.sessions[sid]; persist(); }
  res.setHeader('Set-Cookie', `sn_sid=; ${cookieFlags(req)}; Max-Age=0`);
  send(res, 200, { ok: true });
}, { auth: false });

route('GET', '/api/me', async (req, res, { user }) =>
  send(res, 200, { user: pub(user), ai: { connected: !!HF_TOKEN, chatModel: CHAT_MODEL, imageModel: IMAGE_MODEL, sentimentModel: SENTIMENT_MODEL }, limits: LIMITS }));

route('PUT', '/api/me', async (req, res, { user, body }) => {
  if ('name' in body) { need(body, 'name'); user.name = str(body.name, 100); }
  if ('newPassword' in body) {
    if (!verify(String(body.password || ''), user.password)) throw new HttpError(400, 'Your current password is wrong');
    if (String(body.newPassword).length < 8) throw new HttpError(400, 'New password must be at least 8 characters');
    user.password = hash(String(body.newPassword));
    const keep = cookies(req).sn_sid; // log out every other device
    for (const [sid, s] of Object.entries(db.sessions)) if (s.userId === user.id && sid !== keep) delete db.sessions[sid];
  }
  persist(); send(res, 200, pub(user));
});

/* public contact form on the website */
route('POST', '/api/contact', async (req, res, { body, ip }) => {
  rateLimit('contact:' + ip, 5, 10 * 60_000);
  need(body, 'name', 'email', 'message');
  const email = str(body.email, 254);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new HttpError(400, 'Enter a valid email');
  db.contacts.push({ id: id(), name: str(body.name, 100), email, topic: str(body.topic, 100), message: str(body.message, 5000), createdAt: now() });
  persist(); send(res, 201, { ok: true });
}, { auth: false });

/* brands */
const BRAND_FIELDS = ['name', 'industry', 'audience', 'tone', 'location'];
route('GET', '/api/brands', async (req, res, { user }) => send(res, 200, db.brands.filter(b => b.userId === user.id)));
route('POST', '/api/brands', async (req, res, { user, body }) => {
  need(body, 'name');
  const b = { id: id(), userId: user.id, tone: 'friendly', createdAt: now() };
  for (const k of BRAND_FIELDS) b[k] = str(body[k], 300) || b[k] || '';
  db.brands.push(b); persist(); send(res, 201, b);
});
route('PUT', '/api/brands/:id', async (req, res, { user, body, params }) => {
  const b = own('brands', user, params.id);
  if ('name' in body) need(body, 'name');
  for (const k of BRAND_FIELDS) if (k in body) b[k] = str(body[k], 300);
  persist(); send(res, 200, b);
});
route('DELETE', '/api/brands/:id', async (req, res, { user, params }) => {
  own('brands', user, params.id);
  db.brands = db.brands.filter(b => b.id !== params.id);
  for (const list of [db.posts, db.inbox]) for (const x of list) if (x.brandId === params.id) x.brandId = null;
  persist(); send(res, 200, { ok: true });
});

/* posts */
const STATUSES = ['draft', 'scheduled', 'ready', 'published'];
function applyPost(p, body, user) {
  if ('text' in body) p.text = String(body.text ?? '').slice(0, 70000);
  if ('platforms' in body) p.platforms = [...new Set((Array.isArray(body.platforms) ? body.platforms : []).filter(x => Object.hasOwn(LIMITS, x)))];
  if ('brandId' in body) p.brandId = body.brandId && db.brands.some(b => b.id === body.brandId && b.userId === user.id) ? body.brandId : null;
  if ('scheduledAt' in body) {
    if (!body.scheduledAt) p.scheduledAt = null;
    else {
      const t = Date.parse(body.scheduledAt);
      if (Number.isNaN(t)) throw new HttpError(400, 'Invalid date');
      p.scheduledAt = new Date(t).toISOString();
    }
  }
  if ('imageUrl' in body) {
    const u = body.imageUrl || null;
    if (u && !(typeof u === 'string' && /^\/images\/[\w-]+\.(jpg|png|webp)$/.test(u))) throw new HttpError(400, 'Invalid image');
    p.imageUrl = u;
  }
  if ('imageIdea' in body) p.imageIdea = str(body.imageIdea, 500);
  if ('status' in body && STATUSES.includes(body.status)) p.status = body.status;
  if ('score' in body) p.score = body.score == null || Number.isNaN(+body.score) ? null : Math.max(0, Math.min(100, Math.round(+body.score)));
  if (p.status === 'scheduled' && !p.scheduledAt) throw new HttpError(400, 'Pick a date and time to schedule');
  const tooLong = p.platforms.filter(x => [...p.text].length > LIMITS[x]);
  if (tooLong.length) throw new HttpError(400, `Caption is too long for ${tooLong.join(', ')}`);
  if (p.status === 'published' && !p.publishedAt) p.publishedAt = now();
  if (p.status !== 'published') delete p.publishedAt;
  p.updatedAt = now();
}
route('GET', '/api/posts', async (req, res, { user }) => send(res, 200, db.posts.filter(p => p.userId === user.id)));
route('POST', '/api/posts', async (req, res, { user, body }) => {
  need(body, 'text');
  const p = { id: id(), userId: user.id, text: '', platforms: [], brandId: null, scheduledAt: null, status: 'draft', createdAt: now() };
  applyPost(p, body, user); db.posts.push(p); persist(); send(res, 201, p);
});
route('PUT', '/api/posts/:id', async (req, res, { user, body, params }) => {
  const p = own('posts', user, params.id);
  const draft = structuredClone(p);
  applyPost(draft, body, user);           // validate on a copy so a failed edit changes nothing
  Object.assign(p, draft); if (!draft.publishedAt) delete p.publishedAt;
  persist(); send(res, 200, p);
});
route('DELETE', '/api/posts/:id', async (req, res, { user, params }) => {
  own('posts', user, params.id); db.posts = db.posts.filter(p => p.id !== params.id); persist(); send(res, 200, { ok: true });
});

/* inbox: comments / DMs / reviews pasted or imported by the user */
route('GET', '/api/inbox', async (req, res, { user }) => send(res, 200, db.inbox.filter(m => m.userId === user.id)));
route('POST', '/api/inbox', async (req, res, { user, body }) => {
  need(body, 'text');
  const brandId = body.brandId && db.brands.some(b => b.id === body.brandId && b.userId === user.id) ? body.brandId : null;
  const m = { id: id(), userId: user.id, author: str(body.author, 100) || 'Someone', platform: Object.hasOwn(LIMITS, body.platform) ? body.platform : 'Instagram', text: str(body.text, 2000), brandId, done: false, createdAt: now() };
  try { m.sentiment = await sentiment(m.text); } catch (e) { m.sentiment = null; m.sentimentError = e.message; }
  db.inbox.push(m); persist(); send(res, 201, m);
});
route('PUT', '/api/inbox/:id', async (req, res, { user, body, params }) => {
  const m = own('inbox', user, params.id);
  if ('done' in body) m.done = !!body.done;
  if ('reply' in body) m.reply = str(body.reply, 5000);
  persist(); send(res, 200, m);
});
route('DELETE', '/api/inbox/:id', async (req, res, { user, params }) => {
  own('inbox', user, params.id); db.inbox = db.inbox.filter(m => m.id !== params.id); persist(); send(res, 200, { ok: true });
});
route('POST', '/api/inbox/:id/reply', async (req, res, { user, params }) => {
  aiGuard(user);
  const m = own('inbox', user, params.id);
  const brand = getBrand(user, m.brandId);
  m.reply = await chat(
    `You reply to social media comments, DMs and reviews for a business. ${brandContext(brand)} Be warm, short (1-3 sentences), human and specific. If the message is a complaint, apologise and offer to fix it privately. Never invent prices, facts or promises. Reply in the same language as the message. Output only the reply text.`,
    `${m.platform} message from ${m.author}: "${m.text}"`, { maxTokens: 200, temperature: 0.6 });
  persist(); send(res, 200, m);
});

/* AI tools */
function aiGuard(user) { rateLimit('ai:' + user.id, 30, 60_000); }
const getBrand = (user, brandId) => brandId ? db.brands.find(b => b.id === brandId && b.userId === user.id) : undefined;

route('POST', '/api/ai/caption', async (req, res, { user, body }) => {
  aiGuard(user); need(body, 'topic');
  const platform = Object.hasOwn(LIMITS, body.platform) ? body.platform : 'Instagram';
  const out = await chat(
    `You are SocialNinja, an expert social media copywriter. ${brandContext(getBrand(user, body.brandId))} Write for ${platform} (max ${LIMITS[platform]} characters). Strong first-line hook, plain human language, a clear call to action. No made-up facts or prices.`,
    `Write 3 different caption options about: ${str(body.topic, 500)}. Tone: ${str(body.tone, 50) || 'brand default'}. ${body.language ? 'Language: ' + str(body.language, 30) + '.' : ''} Include fitting hashtags at the end of each. Return JSON only: {"captions":["...","...","..."]}`,
    { json: true, maxTokens: 900 });
  const captions = (Array.isArray(out.captions) ? out.captions : []).map(String).filter(Boolean).slice(0, 3);
  if (!captions.length) throw new HttpError(502, 'The AI did not return any captions. Please try again.');
  send(res, 200, { captions });
});

route('POST', '/api/ai/hashtags', async (req, res, { user, body }) => {
  aiGuard(user); need(body, 'text');
  const out = await chat(
    `You pick hashtags for social posts. ${brandContext(getBrand(user, body.brandId))} Mix 3 broad, 5 niche and 2 local tags when a location is known. No banned or spammy tags.`,
    `Post (${Object.hasOwn(LIMITS, body.platform) ? body.platform : 'Instagram'}): """${str(body.text, 3000)}"""\nReturn JSON only: {"hashtags":["#tag", ...]} with 10 tags.`,
    { json: true, maxTokens: 300, temperature: 0.5 });
  const tags = (Array.isArray(out.hashtags) ? out.hashtags : []).map(t => '#' + String(t).replace(/^#+/, '').replace(/\s+/g, '')).filter(t => t.length > 1);
  send(res, 200, { hashtags: [...new Set(tags)].slice(0, 15) });
});

route('POST', '/api/ai/predict', async (req, res, { user, body }) => {
  aiGuard(user); need(body, 'text');
  const platform = Object.hasOwn(LIMITS, body.platform) ? body.platform : 'Instagram';
  const text = String(body.text).slice(0, 5000);
  const f = postFeatures(text, platform);
  const ai = await chat(
    `You are a strict social media performance analyst. ${brandContext(getBrand(user, body.brandId))} Judge the hook, clarity, value, emotion, call to action and fit for ${platform}.`,
    `Post: """${text}"""\nReturn JSON only: {"score": 0-100, "verdict": "one short sentence", "working": ["max 3 short points"], "improve": ["max 3 short, concrete fixes"], "bestTime": "best day and time to post this on ${platform}"}`,
    { json: true, maxTokens: 500, temperature: 0.3 });
  const aiScore = Math.max(0, Math.min(100, Math.round(+ai.score) || 50));
  const score = Math.round(aiScore * 0.65 + f.score * 0.35);
  const list = v => (Array.isArray(v) ? v : []).map(String).slice(0, 3);
  send(res, 200, { score, aiScore, ruleScore: f.score, features: f, verdict: String(ai.verdict || ''), working: list(ai.working), improve: list(ai.improve), bestTime: String(ai.bestTime || '') });
});

route('POST', '/api/ai/image', async (req, res, { user, body }) => {
  rateLimit('img:' + user.id, 6, 60_000); need(body, 'prompt');
  const { buf } = await hf(`https://router.huggingface.co/hf-inference/models/${IMAGE_MODEL}`,
    { inputs: `${str(body.prompt, 1000)}. High quality social media photo, clean composition, no text.` }, { raw: true });
  const ext = imageExt(buf);
  if (!ext) throw new HttpError(502, 'The image model did not return a picture. Please try again.');
  const name = `${user.id.slice(0, 8)}-${Date.now()}${ext}`;
  fs.writeFileSync(path.join(IMG_DIR, name), buf);
  send(res, 200, { url: `/images/${name}` });
});

route('POST', '/api/ai/plan', async (req, res, { user, body }) => {
  aiGuard(user);
  const brand = getBrand(user, body.brandId);
  if (!brand) throw new HttpError(400, 'Pick a brand first (add one under Brands)');
  const weeks = Math.min(4, Math.max(1, +body.weeks || 2)), perWeek = Math.min(7, Math.max(1, +body.perWeek || 3));
  let platforms = (Array.isArray(body.platforms) ? body.platforms : []).filter(p => Object.hasOwn(LIMITS, p));
  if (!platforms.length) platforms = ['Instagram'];
  const start = /^\d{4}-\d{2}-\d{2}$/.test(body.startDate || '') ? new Date(body.startDate + 'T00:00:00') : new Date(Date.now() + 864e5);
  if (Number.isNaN(start.getTime())) throw new HttpError(400, 'Invalid start date');
  const out = await chat(
    `You are a social media strategist. ${brandContext(brand)} Plan a varied content mix: tips, behind the scenes, customer stories, offers, questions, local/seasonal moments. Captions ready to post with hashtags.`,
    `Create ${weeks * perWeek} posts for ${platforms.join(', ')}. ${body.goal ? 'Goal: ' + str(body.goal, 300) + '.' : ''} Return JSON only: {"posts":[{"day": 0-${weeks * 7 - 1} (days from start), "time":"HH:MM", "caption":"...", "imageIdea":"..."}]}`,
    { json: true, maxTokens: 3500, temperature: 0.8 });
  const created = [];
  const limit = Math.min(...platforms.map(p => LIMITS[p]));
  for (const it of (Array.isArray(out.posts) ? out.posts : []).slice(0, weeks * perWeek)) {
    const d = new Date(start); d.setDate(d.getDate() + Math.max(0, Math.min(weeks * 7 - 1, Math.floor(+it.day) || 0)));
    const [hh, mm] = String(it.time || '10:00').split(':').map(Number);
    d.setHours(hh >= 0 && hh < 24 ? hh : 10, mm >= 0 && mm < 60 ? mm : 0, 0, 0);
    const p = { id: id(), userId: user.id, brandId: brand.id, text: [...String(it.caption || '')].slice(0, limit).join('').trim(), imageIdea: str(it.imageIdea, 500), platforms, status: 'draft', scheduledAt: d.toISOString(), createdAt: now(), updatedAt: now() };
    if (p.text) { db.posts.push(p); created.push(p); }
  }
  if (!created.length) throw new HttpError(502, 'The AI did not return a usable plan. Please try again.');
  persist(); send(res, 201, { created });
});

route('POST', '/api/ai/assistant', async (req, res, { user, body }) => {
  aiGuard(user);
  const msgs = (Array.isArray(body.messages) ? body.messages : []).slice(-12).map(m => ({ role: m?.role === 'assistant' ? 'assistant' : 'user', content: String(m?.content ?? '').slice(0, 4000) })).filter(m => m.content);
  if (!msgs.length) throw new HttpError(400, 'Say something first');
  const mine = db.posts.filter(p => p.userId === user.id);
  const summary = `User has ${mine.length} posts: ${STATUSES.map(s => `${mine.filter(p => p.status === s).length} ${s}`).join(', ')}. Brands: ${db.brands.filter(b => b.userId === user.id).map(b => b.name).join(', ') || 'none'}. Next scheduled: ${mine.filter(p => p.scheduledAt && p.status !== 'published').sort((a, b) => a.scheduledAt.localeCompare(b.scheduledAt)).slice(0, 5).map(p => `${p.scheduledAt.slice(0, 16)} "${p.text.slice(0, 60)}"`).join('; ') || 'none'}.`;
  const reply = await chat(`You are SocialNinja's assistant for small businesses and agencies. Give short, practical social media advice in plain words. Account context: ${summary}`, msgs, { maxTokens: 700, temperature: 0.7 });
  send(res, 200, { reply });
});

route('GET', '/api/stats', async (req, res, { user }) => {
  const posts = db.posts.filter(p => p.userId === user.id), inbox = db.inbox.filter(m => m.userId === user.id);
  const by = s => posts.filter(p => p.status === s).length;
  const scored = posts.filter(p => typeof p.score === 'number');
  send(res, 200, {
    total: posts.length, draft: by('draft'), scheduled: by('scheduled'), ready: by('ready'), published: by('published'),
    avgScore: scored.length ? Math.round(scored.reduce((a, p) => a + p.score, 0) / scored.length) : null,
    inboxOpen: inbox.filter(m => !m.done).length,
    negative: inbox.filter(m => !m.done && m.sentiment?.label === 'negative').length,
  });
});

/* ---------- housekeeping: flag due posts, drop old sessions and rate-limit entries ---------- */
function tick() {
  let changed = false;
  const t = Date.now();
  for (const p of db.posts) if (p.status === 'scheduled' && p.scheduledAt && Date.parse(p.scheduledAt) <= t) { p.status = 'ready'; p.updatedAt = now(); changed = true; }
  for (const [sid, s] of Object.entries(db.sessions)) if (Date.parse(s.expires) < t) { delete db.sessions[sid]; changed = true; }
  for (const [k, arr] of hits) if (!arr.length || t - arr[arr.length - 1] > 15 * 60_000) hits.delete(k);
  if (changed) persist();
}
tick();
setInterval(tick, 30_000).unref();

/* ---------- server ---------- */
const APP_CSP = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'";
const clientIp = req => (TRUST_PROXY && String(req.headers['x-forwarded-for'] || '').split(',')[0].trim()) || req.socket.remoteAddress || '';

const server = http.createServer(async (req, res) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('X-Frame-Options', 'DENY');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  let url;
  try { url = new URL(req.url, 'http://x'); } catch { return send(res, 400, { error: 'Bad request' }); }
  try {
    if (url.pathname.startsWith('/api/')) {
      if (req.method !== 'GET' && req.headers.origin) {
        let host = null;
        try { host = new URL(req.headers.origin).host; } catch { /* "null" or junk origin */ }
        if (host !== req.headers.host) throw new HttpError(403, 'Bad origin');
      }
      for (const r of routes) {
        const m = r.method === req.method && url.pathname.match(r.re);
        if (!m) continue;
        const user = currentUser(req);
        if (r.auth && !user) throw new HttpError(401, 'Please log in');
        const body = ['POST', 'PUT'].includes(req.method) ? await readBody(req) : {};
        return await r.handler(req, res, { user, body, params: m.groups || {}, ip: clientIp(req) });
      }
      throw new HttpError(404, 'Not found');
    }
    if (req.method !== 'GET' && req.method !== 'HEAD') throw new HttpError(405, 'Method not allowed');
    if (url.pathname.startsWith('/images/')) {
      const user = currentUser(req);
      if (!user) throw new HttpError(401, 'Please log in');
      const name = path.basename(url.pathname);
      if (name.startsWith(user.id.slice(0, 8) + '-') && serveFile(res, IMG_DIR, name, { headers: { 'Cache-Control': 'private, max-age=86400' } })) return;
      throw new HttpError(404, 'Not found');
    }
    // the web app (single-page app with hash routing)
    if (url.pathname === '/app') { res.writeHead(301, { Location: '/app/' }); return res.end(); }
    if (url.pathname.startsWith('/app/')) {
      res.setHeader('Content-Security-Policy', APP_CSP);
      const rel = url.pathname.slice(5) || 'index.html';
      if (serveFile(res, PUBLIC, rel)) return;
      if (!path.extname(rel)) return void serveFile(res, PUBLIC, 'index.html');
      throw new HttpError(404, 'Not found');
    }
    // the marketing website
    if (!HAS_SITE) { res.writeHead(302, { Location: '/app/' }); return res.end(); }
    if (serveFile(res, SITE, url.pathname)) return;
    if (serveFile(res, SITE, '404.html', { status: 404 })) return;
    throw new HttpError(404, 'Not found');
  } catch (e) {
    if (!(e instanceof HttpError)) console.error(e);
    if (!res.headersSent) send(res, e.status || 500, { error: e instanceof HttpError ? e.message : 'Something went wrong' });
    else res.destroy();
  }
});
server.listen(PORT, () => {
  console.log(`SocialNinja running at http://localhost:${PORT}  (website: /  app: /app/)`);
  if (!HF_TOKEN) console.log('⚠  HF_TOKEN is not set — AI features are off. Copy .env.example to .env and add your token.');
});

/* save pending changes before exit */
for (const sig of ['SIGINT', 'SIGTERM']) process.on(sig, () => {
  if (saveTimer) writeDb();
  server.close(); process.exit(0);
});
