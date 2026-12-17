// End-to-end tests for the SocialNinja server. Run with: npm test
// Starts the real server on a free port with an empty, temporary data folder and AI switched off.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import net from 'node:net';
import { fileURLToPath } from 'node:url';

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DATA = fs.mkdtempSync(path.join(os.tmpdir(), 'sn-test-'));
let proc, BASE;

const freePort = () => new Promise(res => { const s = net.createServer().listen(0, () => { const p = s.address().port; s.close(() => res(p)); }); });

before(async () => {
  const port = await freePort();
  BASE = `http://127.0.0.1:${port}`;
  proc = spawn(process.execPath, ['server.js'], { cwd: APP, env: { ...process.env, PORT: String(port), DATA_DIR: DATA, HF_TOKEN: '' }, stdio: 'pipe' });
  await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('server did not start')), 10_000);
    proc.stdout.on('data', d => { if (String(d).includes('running at')) { clearTimeout(t); resolve(); } });
    proc.on('exit', code => reject(new Error('server exited ' + code)));
  });
});
after(() => { proc?.kill(); fs.rmSync(DATA, { recursive: true, force: true }); });

/* a tiny client that keeps its own session cookie */
function client() {
  let cookie = '';
  return async (method, p, body, headers = {}) => {
    const r = await fetch(BASE + p, {
      method, redirect: 'manual',
      headers: { ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}), ...(cookie ? { Cookie: cookie } : {}), ...headers },
      body: body === undefined ? undefined : typeof body === 'string' ? body : JSON.stringify(body),
    });
    const sc = r.headers.get('set-cookie');
    if (sc) cookie = sc.split(';')[0].endsWith('=') ? '' : sc.split(';')[0];
    const type = r.headers.get('content-type') || '';
    return { status: r.status, headers: r.headers, data: type.includes('json') ? await r.json() : await r.text() };
  };
}
const ana = client(), ben = client(), anon = client();

test('health check reports AI off without a token', async () => {
  const r = await anon('GET', '/api/health');
  assert.equal(r.status, 200);
  assert.deepEqual(r.data, { ok: true, ai: false });
});

test('serves the website, robots, sitemap and a real 404', async () => {
  const home = await anon('GET', '/');
  assert.equal(home.status, 200);
  assert.match(home.data, /<title>SocialNinja/);
  assert.equal((await anon('GET', '/pricing.html')).status, 200);
  assert.match((await anon('GET', '/robots.txt')).data, /Sitemap:/);
  assert.match((await anon('GET', '/sitemap.xml')).headers.get('content-type'), /xml/);
  const missing = await anon('GET', '/no-such-page');
  assert.equal(missing.status, 404);
  assert.match(missing.data, /Page not found/);
});

test('serves the app under /app/ with a CSP', async () => {
  const r = await anon('GET', '/app/');
  assert.equal(r.status, 200);
  assert.match(r.data, /SocialNinja App/);
  assert.match(r.headers.get('content-security-policy'), /default-src 'self'/);
  assert.equal((await anon('GET', '/app')).status, 301);
  assert.equal((await anon('GET', '/app/app.js')).status, 200);
});

test('blocks path traversal and dotfiles', async () => {
  assert.equal((await anon('GET', '/.env')).status, 404);
  assert.equal((await anon('GET', '/css/.hidden')).status, 404);
  for (const p of ['/app/..%2Fserver.js', '/..%2Fapp%2Fserver.js', '/app/..%5Cserver.js', '/%2e%2e/app/.env', '/app/%E0%A4%A']) {
    const r = await anon('GET', p);
    assert.doesNotMatch(typeof r.data === 'string' ? r.data : JSON.stringify(r.data), /HF_TOKEN=|createServer/, p);
  }
});

test('rejects junk requests without crashing', async () => {
  assert.equal((await anon('POST', '/api/login', '{bad json')).status, 400);
  assert.equal((await anon('POST', '/api/login', 'null')).status, 400);
  assert.equal((await anon('POST', '/api/login', { email: 'a@b.co', password: 'x' }, { Origin: 'null' })).status, 403);
  assert.equal((await anon('POST', '/api/login', { email: 'a@b.co', password: 'x' }, { Origin: 'https://evil.example' })).status, 403);
  assert.equal((await anon('GET', '/api/me', undefined, { Cookie: 'sn_sid=%E0%A4%A' })).status, 401);
  assert.equal((await anon('GET', '/api/posts')).status, 401);
});

test('signup, login and session', async () => {
  let r = await ana('POST', '/api/signup', { name: 'Ana', email: 'Ana@Example.com', password: 'short' });
  assert.equal(r.status, 400);
  r = await ana('POST', '/api/signup', { name: 'Ana', email: 'Ana@Example.com', password: 'correct horse' });
  assert.equal(r.status, 201);
  assert.equal(r.data.email, 'ana@example.com');
  assert.equal(r.data.password, undefined);
  assert.equal((await anon('POST', '/api/signup', { name: 'X', email: 'ana@example.com', password: 'whatever1' })).status, 409);
  assert.equal((await anon('POST', '/api/login', { email: 'ana@example.com', password: 'wrong pass' })).status, 401);
  r = await ana('GET', '/api/me');
  assert.equal(r.status, 200);
  assert.equal(r.data.ai.connected, false);
  r = await ben('POST', '/api/signup', { name: 'Ben', email: 'ben@example.com', password: 'another one' });
  assert.equal(r.status, 201);
});

let brandId, postId;
test('brands and posts CRUD with validation', async () => {
  let r = await ana('POST', '/api/brands', { name: 'Umrah Cabs', industry: 'Taxi', location: 'Jeddah' });
  assert.equal(r.status, 201); brandId = r.data.id;

  r = await ana('POST', '/api/posts', { text: 'Hello pilgrims! Book now 🚕 #umrah', platforms: ['Instagram', 'Nope'], brandId });
  assert.equal(r.status, 201); postId = r.data.id;
  assert.deepEqual(r.data.platforms, ['Instagram']);
  assert.equal(r.data.brandId, brandId);

  assert.equal((await ana('POST', '/api/posts', { text: 'x', imageUrl: 'javascript:alert(1)' })).status, 400);
  assert.equal((await ana('POST', '/api/posts', { text: 'x', imageUrl: '"><script>' })).status, 400);
  assert.equal((await ana('POST', '/api/posts', { text: 'x'.repeat(300), platforms: ['X'] })).status, 400);
  assert.equal((await ana('POST', '/api/posts', { text: 'x', status: 'scheduled' })).status, 400);
  assert.equal((await ana('POST', '/api/posts', { text: 'x', scheduledAt: 'not a date' })).status, 400);

  // a failed edit leaves the post unchanged
  r = await ana('PUT', '/api/posts/' + postId, { text: 'y'.repeat(300), platforms: ['X'] });
  assert.equal(r.status, 400);
  r = await ana('GET', '/api/posts');
  assert.equal(r.data.find(p => p.id === postId).text, 'Hello pilgrims! Book now 🚕 #umrah');

  const when = new Date(Date.now() + 864e5).toISOString();
  r = await ana('PUT', '/api/posts/' + postId, { status: 'scheduled', scheduledAt: when, score: 250 });
  assert.equal(r.status, 200);
  assert.equal(r.data.status, 'scheduled');
  assert.equal(r.data.score, 100);

  r = await ana('GET', '/api/stats');
  assert.equal(r.data.scheduled, 1);
  assert.equal(r.data.avgScore, 100);
});

test('users cannot see or change each other\'s data', async () => {
  assert.equal((await ben('GET', '/api/posts')).data.length, 0);
  assert.equal((await ben('PUT', '/api/posts/' + postId, { text: 'hacked' })).status, 404);
  assert.equal((await ben('DELETE', '/api/posts/' + postId)).status, 404);
  assert.equal((await ben('DELETE', '/api/brands/' + brandId)).status, 404);
  // Ben cannot attach Ana's brand to his own post
  const r = await ben('POST', '/api/posts', { text: 'mine', brandId });
  assert.equal(r.data.brandId, null);
});

test('deleting a brand keeps its posts', async () => {
  assert.equal((await ana('DELETE', '/api/brands/' + brandId)).status, 200);
  const r = await ana('GET', '/api/posts');
  assert.equal(r.data.find(p => p.id === postId).brandId, null);
});

test('AI endpoints explain that the token is missing', async () => {
  const r = await ana('POST', '/api/ai/caption', { topic: 'Ramadan offer' });
  assert.equal(r.status, 503);
  assert.match(r.data.error, /HF_TOKEN/);
  const m = await ana('POST', '/api/inbox', { text: 'Driver was late', author: 'Sara', platform: 'Instagram' });
  assert.equal(m.status, 201);
  assert.equal(m.data.sentiment, null);
});

test('images need a login and belong to their owner', async () => {
  assert.equal((await anon('GET', '/images/whatever.jpg')).status, 401);
  assert.equal((await ben('GET', '/images/00000000-1.jpg')).status, 404);
});

test('contact form stores messages', async () => {
  assert.equal((await anon('POST', '/api/contact', { name: 'Zed', email: 'bad', message: 'hi' })).status, 400);
  assert.equal((await anon('POST', '/api/contact', { name: 'Zed', email: 'zed@example.com', topic: 'Demo', message: 'Hi there' })).status, 201);
});

test('password change logs out other sessions', async () => {
  const other = client();
  assert.equal((await other('POST', '/api/login', { email: 'ana@example.com', password: 'correct horse' })).status, 200);
  assert.equal((await ana('PUT', '/api/me', { password: 'nope nope', newPassword: 'battery staple' })).status, 400);
  assert.equal((await ana('PUT', '/api/me', { password: 'correct horse', newPassword: 'battery staple' })).status, 200);
  assert.equal((await ana('GET', '/api/me')).status, 200);
  assert.equal((await other('GET', '/api/me')).status, 401);
  assert.equal((await anon('POST', '/api/login', { email: 'ana@example.com', password: 'battery staple' })).status, 200);
});

test('logout ends the session', async () => {
  assert.equal((await ben('POST', '/api/logout', {})).status, 200);
  assert.equal((await ben('GET', '/api/me')).status, 401);
});

test('static files are revalidated (no stale JS after an update)', async () => {
  const first = await anon('GET', '/js/site.js');
  assert.equal(first.status, 200);
  assert.equal(first.headers.get('cache-control'), 'no-cache');
  const lm = first.headers.get('last-modified');
  assert.ok(lm);
  assert.equal((await anon('GET', '/js/site.js', undefined, { 'If-Modified-Since': lm })).status, 304);
  assert.equal((await anon('GET', '/js/site.js', undefined, { 'If-Modified-Since': 'Thu, 01 Jan 1970 00:00:00 GMT' })).status, 200);
});
