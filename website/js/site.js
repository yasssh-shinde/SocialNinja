/* SocialNinja website — shared behaviour for every page */

/* Performance predictor (demo model, shared by the website and the dashboard).
   Scores a post 0–100 from simple signals and returns an estimated reach range plus tips. */
window.SNPredict = (() => {
  const FORMAT = { reel: ['Reel', 44], short: ['YouTube Short', 41], carousel: ['Carousel', 40], photo: ['Photo', 32], story: ['Story', 28], linkedin: ['LinkedIn post', 36] };
  const isVideo = f => ['reel', 'short', 'story'].includes(f);
  function score(i) {
    const tips = [], good = [];
    let s = (FORMAT[i.format] || FORMAT.photo)[1];
    if (isVideo(i.format)) {
      const L = +i.length || 0;
      if (L >= 7 && L <= 30) { s += 10; good.push('Short and snappy length'); }
      else if (L > 30 && L <= 60) { s += 4; tips.push('Trim it under 30 seconds. Shorter videos get watched to the end more often.'); }
      else if (L > 60) { s -= 6; tips.push('Over a minute is long for a Reel. Cut it to the best 15 to 30 seconds.'); }
      else { s -= 2; tips.push('Very short clips feel unfinished. Aim for 7 to 30 seconds.'); }
      if (i.hook) { s += 10; good.push('Strong first 3 seconds'); } else tips.push('Show the most exciting moment in the first 3 seconds.');
      if (i.subtitles) { s += 5; good.push('Subtitles for silent viewing'); } else tips.push('Add subtitles. Many people watch with the sound off.');
      if (i.sound) { s += 6; good.push('Uses a trending sound'); } else tips.push('Try a trending sound. It helps new people find your video.');
    }
    // best posting window depends on the platform: LinkedIn is a work-hours network
    const h = +i.hour, work = i.format === 'linkedin';
    const [b0, b1, label] = work ? [8, 10, '8 to 10 am'] : [19, 21, '7 to 9 pm'];
    if (h >= b0 && h <= b1) { s += 10; good.push('Posting at your best time'); }
    else if (h >= 12 && h <= 14) { s += 4; tips.push(`Lunchtime is OK, but your followers are most active ${label}.`); }
    else { s -= 2; tips.push(`Move it to ${label}, when most of your followers are online.`); }
    const c = (i.caption || '').trim();
    const maxLen = work ? 1300 : 220; // LinkedIn rewards longer, useful posts
    if (c.length >= 40 && c.length <= maxLen) { s += 5; good.push('Caption length is just right'); }
    else if (c.length) tips.push(c.length < 40 ? 'Write a little more in the caption. Tell people why to watch.' : 'Shorten the caption. Put the main point in the first line.');
    else tips.push('Add a caption with one clear line about the post.');
    if (/\?/.test(c)) { s += 4; good.push('Asks a question'); } else tips.push('End with a question to get more comments.');
    if (!isVideo(i.format) && c) { // text and photo posts live or die by the first line and the ask
      if (c.split('\n')[0].length <= 90) { s += 8; good.push('Short, clear first line'); } else tips.push('Make the first line short and clear. It is all most people see.');
      if (/(comment|book|demo|link|join|follow|share|save|sign up|try|tag|register)/i.test(c)) { s += 8; good.push('Clear call to action'); } else tips.push('Tell people what to do next: comment, book, join or share.');
    }
    const tags = (c.match(/#\w+/g) || []).length;
    if (tags >= 3 && tags <= 8) { s += 3; good.push('Good number of hashtags'); } else tips.push(tags > 8 ? 'Use 3 to 8 hashtags. Too many looks like spam.' : 'Add 3 to 8 hashtags about your topic and city.');
    s = Math.max(5, Math.min(97, Math.round(s)));
    const followers = +i.followers || 4200;
    const est = followers * (0.35 + s / 38);
    const fmt = n => n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1) + 'k' : Math.round(n / 10) * 10 + '';
    return {
      score: s, label: s >= 75 ? 'Great' : s >= 55 ? 'Good' : 'Needs work', color: s >= 75 ? '#12C99B' : s >= 55 ? '#FFC53D' : '#FF4365',
      low: fmt(est * .8), high: fmt(est * 1.25), eng: (2.2 + s / 18).toFixed(1) + '%', tips: tips.slice(0, 3), good: good.slice(0, 3),
    };
  }
  function gauge(svg, s, color) {
    const L = 251.3; // half circle r=80
    svg.innerHTML = `<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#EEEBF8" stroke-width="18" stroke-linecap="round"/>
      <path class="g-arc" d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="${color}" stroke-width="18" stroke-linecap="round" stroke-dasharray="${L}" stroke-dashoffset="${L}" style="transition:stroke-dashoffset 1.1s cubic-bezier(.2,1,.3,1)"/>
      <text x="100" y="88" text-anchor="middle" font-family="Bricolage Grotesque, Inter, sans-serif" font-weight="800" font-size="42" fill="#17123A">${s}</text>
      <text x="100" y="108" text-anchor="middle" font-family="Inter, sans-serif" font-weight="600" font-size="12" fill="#55507A">out of 100</text>`;
    const arc = svg.querySelector('.g-arc'); arc.getBoundingClientRect();
    requestAnimationFrame(() => arc.style.strokeDashoffset = L * (1 - s / 100));
  }
  return { score, gauge, FORMAT, isVideo };
})();

(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* nav: shadow on scroll + mobile menu */
  const nav = $('#nav');
  if (nav) {
    addEventListener('scroll', () => nav.classList.toggle('scrolled', scrollY > 8), { passive: true });
    const btn = $('.menu-btn', nav);
    if (btn) btn.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open);
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
    addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); btn && btn.setAttribute('aria-expanded', 'false'); btn && btn.focus(); } });
  }

  /* reveal on scroll */
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .12 });
    $$('.rv').forEach(el => io.observe(el));
  } else $$('.rv').forEach(el => el.classList.add('in'));

  /* home: app preview tabs */
  const tabs = $$('.tab[role="tab"]');
  if (tabs.length) {
    const toast = $('#toast'), toastText = $('#toast-text');
    const msgs = { 'p-plan': 'Reel published to Instagram', 'p-stats': 'Weekly summary is ready', 'p-inbox': '3 new messages answered', 'p-comp': 'Cafe Bloom posted a new Reel' };
    let idx = 0, timer = null, userTook = false;
    const show = (i, focus) => {
      idx = i;
      tabs.forEach((t, j) => {
        const on = j === i, p = document.getElementById(t.getAttribute('aria-controls'));
        t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; p.classList.toggle('on', on);
        if (on && p.id === 'p-comp') $$('.fill', p).forEach(f => { f.style.width = '0'; requestAnimationFrame(() => requestAnimationFrame(() => f.style.width = f.dataset.w + '%')); });
        if (on && toast) { toastText.textContent = msgs[p.id]; toast.classList.remove('show'); void toast.offsetWidth; if (!reduce) toast.classList.add('show'); }
      });
      if (focus) tabs[i].focus();
    };
    const stop = () => clearInterval(timer);
    const start = () => { if (reduce || userTook) return; stop(); timer = setInterval(() => show((idx + 1) % tabs.length), 4800); };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => { userTook = true; stop(); show(i); });
      t.addEventListener('keydown', e => {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); userTook = true; stop(); show((i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length, true); }
      });
    });
    const app = $('#app');
    if (app) { app.addEventListener('mouseenter', stop); app.addEventListener('mouseleave', start); }
    if (toast) setTimeout(() => { if (!reduce) toast.classList.add('show'); }, 1400);
    start();
  }

  /* switching tools: importer bars */
  const imp = $('#importer');
  if (imp) new IntersectionObserver((es, o) => es.forEach(e => {
    if (e.isIntersecting) { $$('i[data-w]', imp).forEach((b, k) => setTimeout(() => b.style.width = b.dataset.w + '%', k * 250)); o.disconnect(); }
  }), { threshold: .4 }).observe(imp);

  /* caption typing */
  const typed = $('#typed');
  if (typed && !reduce) {
    const lines = ['Weekend plans? Our brunch has you covered', 'Sunday = paneer rolls. No arguments 😄', 'Fresh batch just out of the oven. Come early!'];
    let li = 0;
    setInterval(() => { li = (li + 1) % lines.length; const s = lines[li]; let k = 0; typed.textContent = ''; const t = setInterval(() => { typed.textContent = s.slice(0, ++k); if (k >= s.length) clearInterval(t); }, 38); }, 4200);
  }

  /* pricing: currency (USD, EUR, INR, JPY) x billing period (monthly / yearly).
     Prices are set per currency (not live exchange rates); yearly = 2 months free, shown per month. */
  const PRICES = {
    USD: { locale: 'en-US', free: 0, green: [12, 10], black: [35, 29], tax: 'Plus local sales tax where it applies.' },
    EUR: { locale: 'en-IE', free: 0, green: [11, 9], black: [32, 27], tax: 'VAT is added at checkout where it applies.' },
    INR: { locale: 'en-IN', free: 0, green: [799, 666], black: [2499, 2083], tax: 'Prices include GST.' },
    JPY: { locale: 'en-US', free: 0, green: [1800, 1500], black: [5200, 4300], tax: 'Prices include consumption tax.' },
  };
  if ($('[data-plan]')) {
    const guessCurrency = () => {
      const tz = (Intl.DateTimeFormat().resolvedOptions().timeZone || ''), lang = (navigator.language || '').toLowerCase();
      if (/Asia\/(Kolkata|Calcutta)/.test(tz) || lang.endsWith('-in')) return 'INR';
      if (tz === 'Asia/Tokyo' || lang.startsWith('ja')) return 'JPY';
      if (/^Europe\//.test(tz) && !/London|Belfast|Guernsey|Isle_of_Man|Jersey|Zurich|Oslo|Stockholm|Copenhagen|Warsaw|Prague|Budapest|Bucharest|Sofia|Istanbul|Moscow|Kiev|Kyiv|Minsk/.test(tz)) return 'EUR';
      return 'USD';
    };
    const fromUrl = (new URLSearchParams(location.search).get('currency') || '').toUpperCase();
    let saved = null; try { saved = localStorage.getItem('sn-cur'); } catch (_) {}
    let cur = PRICES[fromUrl] ? fromUrl : PRICES[saved] ? saved : guessCurrency(), yearly = false;
    const money = (n, c) => new Intl.NumberFormat(PRICES[c].locale, { style: 'currency', currency: c, maximumFractionDigits: 0, minimumFractionDigits: 0 }).format(n);
    const render = () => {
      const P = PRICES[cur];
      $$('[data-plan]').forEach(el => { const v = P[el.dataset.plan]; el.textContent = money(Array.isArray(v) ? v[yearly ? 1 : 0] : v, cur); });
      $$('[data-taxnote]').forEach(el => el.textContent = P.tax);
      $$('[data-cur]').forEach(x => x.setAttribute('aria-pressed', x.dataset.cur === cur));
      $$('[data-bill]').forEach(x => x.setAttribute('aria-pressed', (x.dataset.bill === 'y') === yearly));
    };
    $$('[data-cur]').forEach(b => b.addEventListener('click', () => { cur = b.dataset.cur; try { localStorage.setItem('sn-cur', cur); } catch (_) {} render(); }));
    $$('[data-bill]').forEach(b => b.addEventListener('click', () => { yearly = b.dataset.bill === 'y'; render(); }));
    render();
  }

  /* blog filter */
  const posts = $('#posts');
  if (posts) $$('[data-filter]').forEach(b => b.addEventListener('click', () => {
    const f = b.dataset.filter;
    $$('[data-filter]').forEach(x => x.setAttribute('aria-pressed', x === b));
    $$('.post', posts).forEach(p => { p.hidden = !(f === 'All' || p.dataset.cat === f); });
  }));

  /* copy buttons */
  $$('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const t = $(b.dataset.copy).textContent.trim(), label = $('span', b);
    try { await navigator.clipboard.writeText(t); label.textContent = 'Copied!'; }
    catch (_) { const r = document.createRange(); r.selectNodeContents($(b.dataset.copy)); getSelection().removeAllRanges(); getSelection().addRange(r); label.textContent = 'Press Ctrl+C'; }
    setTimeout(() => label.textContent = 'Copy', 1800);
  }));

  /* AI assistant chat demo */
  const cd = $('#chat-demo');
  if (cd) {
    const body = $('#cd-body'), ph = $('#cd-placeholder'), tabs2 = $$('[data-asst]', cd);
    const scripts = {
      chatgpt: { name: 'ChatGPT', bg: '#fff', q: 'Schedule a Reel for Friday 8 pm on Instagram and Facebook about our winter menu.', tool: 'Using SocialNinja · schedule_post',
        a: 'Done! Your Reel is scheduled for <b>Friday, 8:00 pm</b> on Instagram and Facebook. I wrote this caption: <i>"Winter menu is here ❄️ Which one are you trying first?"</i>',
        card: ['Reel: winter menu', 'Fri 8:00 pm · Instagram, Facebook · Scheduled ✓'] },
      claude: { name: 'Claude', bg: '#FBF7F4', q: 'How did my posts do last week? What should I post more of?', tool: 'Using SocialNinja · get_results',
        a: 'Your reach went <b>up 18%</b> to 12,400 people. Reels did 2× better than photos, and posts after 8 pm did best. I suggest two Reels next week, on Wednesday and Friday evening. Want me to add drafts?',
        card: ['Last 7 days', 'Reach 12.4k ▲18% · Best: Friday Reel'] },
      gemini: { name: 'Gemini', bg: '#F7F8FF', q: 'Show me unanswered DMs and draft friendly replies.', tool: 'Using SocialNinja · list_messages',
        a: 'You have <b>3 unanswered messages</b>. I drafted replies for each, saved for you to check:<br>• Priya: "Yes! We can seat 8 at 11 am on Sunday."<br>• Neha: "We do cater office lunches. Can I have your number?"',
        card: ['3 reply drafts', 'Waiting for your OK in the inbox'] },
      whatsapp: { name: 'WhatsApp', bg: '#EFE7DD', q: 'post this tomorrow 7pm on insta 📸', tool: 'SocialNinja is scheduling…',
        a: 'Done ✅ Scheduled for <b>tomorrow, 7:00 pm</b> on Instagram. Reply <b>caption</b> if you want me to write one.',
        card: ['Photo post', 'Tomorrow 7:00 pm · Instagram · Scheduled ✓'] },
    };
    let run = 0, auto = null, chosen = false;
    const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));
    async function play(k) {
      const id = ++run, s = scripts[k];
      cd.style.setProperty('--cd-bg', s.bg); body.style.background = s.bg;
      ph.textContent = k === 'whatsapp' ? 'Message SocialNinja…' : `Ask ${s.name}…`;
      body.innerHTML = '';
      const add = html => { if (id !== run) return null; body.insertAdjacentHTML('beforeend', html); return body.lastElementChild; };
      await wait(300); add(`<div class="cd-msg user">${s.q}</div>`);
      await wait(700); const ty = add('<div class="typing" aria-hidden="true"><i></i><i></i><i></i></div>');
      await wait(700); if (id !== run) return; ty && ty.remove(); add(`<div class="cd-tool"><i></i>${s.tool}</div>`);
      await wait(900); add(`<div class="cd-msg bot">${s.a}<div class="cd-card"><span class="th"></span><span><b>${s.card[0]}</b><small>${s.card[1]}</small></span></div></div>`);
    }
    const select = (b, user) => {
      tabs2.forEach(t => t.setAttribute('aria-selected', t === b));
      if (user) { chosen = true; clearInterval(auto); }
      play(b.dataset.asst);
    };
    tabs2.forEach((b, i) => {
      b.addEventListener('click', () => select(b, true));
      b.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); const n = tabs2[(i + (e.key === 'ArrowRight' ? 1 : tabs2.length - 1)) % tabs2.length]; n.focus(); select(n, true); } });
    });
    play('chatgpt');
    if (!reduce) auto = setInterval(() => { if (chosen) return; const cur = tabs2.findIndex(t => t.getAttribute('aria-selected') === 'true'); select(tabs2[(cur + 1) % tabs2.length]); }, 7000);
  }

  /* ---------- predictions page ---------- */
  const pf = $('#pred-form');
  if (pf) {
    const g = $('#pred-gauge'), lenRow = $('#pred-len-row'), lenOut = $('#pred-len-out');
    const read = () => ({
      format: $('#pred-format').value, length: $('#pred-len').value, hour: $('#pred-hour').value, caption: $('#pred-cap').value,
      hook: $('#pred-hook').checked, subtitles: $('#pred-subs').checked, sound: $('#pred-sound').checked,
    });
    const render = () => {
      const r = SNPredict.score(read());
      SNPredict.gauge(g, r.score, r.color);
      $('#pred-label').textContent = r.label; $('#pred-label').style.background = r.color;
      $('#pred-range').textContent = `${r.low} to ${r.high}`; $('#pred-eng').textContent = r.eng;
      $('#pred-good').innerHTML = r.good.map(x => `<li>${x}</li>`).join('') || '<li>Add more details to see what is working</li>';
      $('#pred-tips').innerHTML = r.tips.map(x => `<li>${x}</li>`).join('') || '<li>Looks great. Post it!</li>';
    };
    const syncLen = () => { lenOut.textContent = $('#pred-len').value + ' sec'; lenRow.hidden = !SNPredict.isVideo($('#pred-format').value); };
    pf.addEventListener('input', () => { syncLen(); });
    pf.addEventListener('submit', e => { e.preventDefault(); render(); $('#pred-result').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest' }); });
    syncLen(); render();
  }

  // idea generator
  const ideaBox = $('#ideas-out');
  if (ideaBox) {
    const IDEAS = {
      Cafe: [['Reel', 'Make our best-selling drink in 15 seconds'], ['Carousel', '5 things you did not know about our coffee beans'], ['Reel', 'Staff pick of the week, with their reason'], ['Photo', 'Rainy day special, with a question: hot chocolate or chai?'], ['Story', 'Poll: which new dish should we add?']],
      Salon: [['Reel', 'Before and after of a winter hair makeover'], ['Carousel', '4 hairstyles for wedding season'], ['Reel', 'A day in the life of our senior stylist'], ['Photo', 'Product of the month and why we love it'], ['Story', 'Quiz: guess the hair colour']],
      Clinic: [['Reel', '3 myths about dental cleaning, busted'], ['Carousel', 'What happens at your first visit'], ['Reel', 'Meet the doctor in 20 seconds'], ['Photo', 'Health tip of the week'], ['Story', 'Ask us anything: answers on Friday']],
      Gym: [['Reel', 'A 10-minute workout you can do at home'], ['Carousel', 'Member transformation story (with permission)'], ['Reel', 'Trainer reacts to common gym mistakes'], ['Photo', 'New class timetable'], ['Story', 'Poll: morning or evening workouts?']],
      Boutique: [['Reel', 'Three ways to style one kurta'], ['Carousel', 'New arrivals for the festive season'], ['Reel', 'Packing an order, start to finish'], ['Photo', 'Customer spotted wearing our outfit'], ['Story', 'This or that: pick the colour']],
      Agency: [['Carousel', 'Before and after: a client page we grew'], ['Reel', 'One quick tip for better Reels'], ['LinkedIn', 'What we learned from 100 client reports'], ['Photo', 'Meet the team'], ['Story', 'Free audit: reply with your page link']],
    };
    const COLORS = { Reel: '#FF4365', Carousel: '#3B5BFF', Photo: '#FFC53D', Story: '#8A4DFF', LinkedIn: '#0A66C2' };
    const show = k => {
      $$('[data-idea]').forEach(b => b.setAttribute('aria-pressed', b.dataset.idea === k));
      ideaBox.innerHTML = IDEAS[k].map(([f, t], n) => `<li style="animation-delay:${n * 70}ms"><span class="fmt" style="background:${COLORS[f]}">${f}</span>${t}</li>`).join('');
    };
    $$('[data-idea]').forEach(b => b.addEventListener('click', () => show(b.dataset.idea)));
    show('Cafe');
  }

  // history chart
  const hist = $('#hist-chart');
  if (hist) {
    const Y = { 2025: [3.1, 3.4, 3.2, 3.9, 4.4, 4.1, 4.8, 5.2, 5.0, 5.9, 6.4, 7.1], 2026: [6.8, 7.4, 8.1, 7.9, 9.2, 10.4, 11.1, 12.6, 12.0, 13.8, 15.2, 16.4] };
    const M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const draw = cmp => {
      const W = 720, H = 260, P = 34, max = 18, bw = (W - P * 2) / 12;
      let g = '';
      for (let v = 0; v <= max; v += 6) { const y = H - 30 - v / max * (H - 60); g += `<line x1="${P}" x2="${W - 10}" y1="${y}" y2="${y}" stroke="#EEEBF8"/><text x="${P - 6}" y="${y + 4}" text-anchor="end" font-size="11" fill="#55507A" font-family="Inter">${v}k</text>`; }
      M.forEach((m, i) => {
        const x = P + i * bw, h26 = Y[2026][i] / max * (H - 60), h25 = Y[2025][i] / max * (H - 60);
        if (cmp) g += `<rect x="${x + bw * .14}" y="${H - 30 - h25}" width="${bw * .32}" height="${h25}" rx="5" fill="#D6D2EC" class="hb2" style="animation-delay:${i * 40}ms"><title>${m} 2025: ${Y[2025][i]}k</title></rect>`;
        g += `<rect x="${x + (cmp ? bw * .5 : bw * .2)}" y="${H - 30 - h26}" width="${cmp ? bw * .32 : bw * .6}" height="${h26}" rx="5" fill="${i === 11 ? '#FF4365' : '#3B5BFF'}" class="hb2" style="animation-delay:${i * 40}ms"><title>${m} 2026: ${Y[2026][i]}k</title></rect>`;
        g += `<text x="${x + bw / 2}" y="${H - 10}" text-anchor="middle" font-size="11" fill="#55507A" font-family="Inter">${m}</text>`;
      });
      hist.innerHTML = g;
    };
    $$('[data-hist]').forEach(b => b.addEventListener('click', () => { $$('[data-hist]').forEach(x => x.setAttribute('aria-pressed', x === b)); draw(b.dataset.hist === 'cmp'); }));
    draw(false);
  }

  /* ---------- forms ---------- */
  const emailOk = v => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim());
  const setErr = (input, msg) => {
    const e = document.getElementById(input.id + '-err');
    input.setAttribute('aria-invalid', msg ? 'true' : 'false');
    if (e) { e.textContent = msg || ''; if (msg) input.setAttribute('aria-describedby', e.id); }
    return !msg;
  };
  const check = (input, rules) => {
    for (const [ok, msg] of rules) if (!ok(input.value)) return setErr(input, msg);
    return setErr(input, '');
  };
  const required = label => [v => v.trim().length > 0, `Enter ${label}.`];
  const email = [v => emailOk(v), 'Enter an email like name@business.com.'];
  const focusFirstError = form => { const bad = $('[aria-invalid="true"]', form); if (bad) bad.focus(); };
  const busy = (btn, text) => { btn.disabled = true; btn.dataset.label = btn.textContent; btn.textContent = text; };
  const unbusy = btn => { btn.disabled = false; btn.textContent = btn.dataset.label || btn.textContent; };
  /* Talks to the SocialNinja server when the site is served by it.
     Returns null when there is no API (site opened as plain files), so pages fall back to the demo. */
  const api = async (path, body) => {
    if (location.protocol === 'file:') return null;
    try {
      const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), credentials: 'same-origin' });
      if (!(r.headers.get('content-type') || '').includes('application/json')) return null;
      return { ok: r.ok, status: r.status, data: await r.json() };
    } catch (_) { return null; }
  };

  // The web app at /app/ reads the same login token, so logging in here logs you in there.
  const TOKEN = 'sn_token';
  const keepLogin = t => { try { localStorage.setItem(TOKEN, t); } catch (_) {} };
  let loggedIn = false;
  try { loggedIn = !!localStorage.getItem(TOKEN); } catch (_) {}
  if (loggedIn && location.protocol !== 'file:') {
    $$('a[href="login.html"]').forEach(a => { a.href = '/app/'; a.textContent = 'Open app'; });
    if (document.getElementById('login-form')) location.replace('/app/');
  }

  // show / hide password
  $$('.show-pw').forEach(b => b.addEventListener('click', () => {
    const i = document.getElementById(b.getAttribute('aria-controls'));
    const show = i.type === 'password';
    i.type = show ? 'text' : 'password'; b.textContent = show ? 'Hide' : 'Show'; b.setAttribute('aria-pressed', show);
  }));

  // Sign in with Google: opens Google's account chooser, then logs in (or creates the account) through the API.
  // Without a server behind the site (opened as files / plain static host) the button keeps the old demo behaviour.
  const gBtns = $$('[data-google]');
  if (gBtns.length) {
    const errBox = $('#social-err');
    const say = msg => { if (errBox) errBox.textContent = msg || ''; };
    let gClient = null, gProblem = null, noServer = false;
    const reset = b => { b.disabled = false; b.removeAttribute('aria-busy'); };
    const finish = (b, resp) => {
      if (!resp || resp.error || !resp.access_token) { reset(b); if (resp && resp.error && resp.error !== 'access_denied') say('Google sign-in did not finish. Please try again.'); return; }
      api('/api/auth/google', { accessToken: resp.access_token }).then(r => {
        if (r && r.ok) { keepLogin(r.data.token); return location.href = r.data.isNew ? '/app/#/brands' : '/app/'; }
        reset(b); say((r && r.data && r.data.error) || 'Could not sign in with Google. Please try again.');
      });
    };
    let current = null;
    const loadScript = () => new Promise((ok, fail) => {
      if (window.google && google.accounts && google.accounts.oauth2) return ok();
      const s = document.createElement('script');
      s.src = 'https://accounts.google.com/gsi/client'; s.async = true; s.onload = ok;
      s.onerror = () => fail(new Error('Could not load Google sign-in. Check your connection.'));
      document.head.appendChild(s);
    });
    // Get ready on page load: the popup must open straight from the click or browsers block it.
    (location.protocol === 'file:' ? Promise.resolve(null) : fetch('/api/config').then(r => (r.headers.get('content-type') || '').includes('json') ? r.json() : null).catch(() => null))
      .then(cfg => {
        if (!cfg) { noServer = true; return; }
        if (!cfg.googleClientId) { gProblem = 'Google sign-in is not switched on for this site yet. Use your email for now.'; return; }
        return loadScript().then(() => {
          gClient = google.accounts.oauth2.initTokenClient({
            client_id: cfg.googleClientId, scope: 'openid email profile', prompt: 'select_account',
            callback: resp => finish(current, resp),
            error_callback: () => { reset(current); },
          });
        }).catch(e => { gProblem = e.message; });
      });
    gBtns.forEach(b => b.addEventListener('click', () => {
      say('');
      if (noServer) { b.textContent = 'Connecting…'; return setTimeout(() => location.href = 'dashboard.html', 700); } // static demo
      if (gProblem) return say(gProblem);
      if (!gClient) return say('Google sign-in is still loading. Try again in a second.');
      current = b; b.disabled = true; b.setAttribute('aria-busy', 'true');
      gClient.requestAccessToken();
    }));
  }

  // other social sign-in buttons (demo: go straight to the dashboard)
  $$('[data-demo]').forEach(b => b.addEventListener('click', () => { b.textContent = 'Connecting…'; setTimeout(() => location.href = 'dashboard.html', 700); }));

  // login
  const login = $('#login-form');
  if (login) {
    const em = $('#l-email'), pw = $('#l-pw');
    em.addEventListener('blur', () => em.value && check(em, [email]));
    login.addEventListener('submit', e => {
      e.preventDefault();
      const ok = [check(em, [required('your email'), email]), check(pw, [required('your password')])].every(Boolean);
      if (!ok) return focusFirstError(login);
      const btn = $('button[type="submit"]', login);
      busy(btn, 'Logging in…');
      api('/api/auth/login', { email: em.value.trim(), password: pw.value }).then(r => {
        if (!r) return setTimeout(() => location.href = 'dashboard.html', 700); // static demo
        if (r.ok) { keepLogin(r.data.token); return location.href = '/app/'; }
        unbusy(btn); setErr(pw, r.data.error || 'Could not log in. Try again.'); pw.focus();
      });
    });
  }

  // signup
  const signup = $('#signup-form');
  if (signup) {
    const nm = $('#s-name'), em = $('#s-email'), pw = $('#s-pw'), terms = $('#s-terms');
    const plan = new URLSearchParams(location.search).get('plan');
    const plans = { green: ['Start my Green belt trial', '14 days free on Green belt. No card needed.'], black: ['Start my Black belt trial', '14 days free on Black belt. No card needed.'] };
    if (plans[plan]) { $('#s-submit').textContent = plans[plan][0]; $('#plan-note').textContent = plans[plan][1]; if (plan === 'black') { const a = $('input[value="agency"]'); if (a) a.checked = true; } }
    const bars = $$('.meter i'), cols = ['#FF4365', '#FFC53D', '#3B5BFF', '#12C99B'];
    pw.addEventListener('input', () => {
      const v = pw.value; let s = 0;
      if (v.length >= 8) s++; if (/\d/.test(v)) s++; if (/[^A-Za-z0-9]/.test(v)) s++; if (v.length >= 12 && /[A-Z]/.test(v)) s++;
      bars.forEach((b, i) => b.style.background = i < s ? cols[s - 1] : '');
    });
    em.addEventListener('blur', () => em.value && check(em, [email]));
    signup.addEventListener('submit', e => {
      e.preventDefault();
      const ok = [
        check(nm, [required('your name')]),
        check(em, [required('your email'), email]),
        check(pw, [required('a password'), [v => v.length >= 8, 'Use at least 8 characters.']]),
      ];
      const tErr = $('#s-terms-err');
      tErr.textContent = terms.checked ? '' : 'Tick the box to agree to the terms.';
      ok.push(terms.checked);
      if (!ok.every(Boolean)) { const bad = $('[aria-invalid="true"]', signup); (bad || terms).focus(); return; }
      busy($('#s-submit'), 'Creating your account…');
      try { sessionStorage.setItem('sn-name', nm.value.trim().split(' ')[0]); } catch (_) {}
      api('/api/auth/signup', { name: nm.value.trim(), email: em.value.trim(), password: pw.value }).then(r => {
        if (!r) return setTimeout(() => location.href = 'dashboard.html?welcome=1', 800); // static demo
        if (r.ok) { keepLogin(r.data.token); return location.href = '/app/#/brands'; }
        unbusy($('#s-submit'));
        const msg = r.data.error || 'Could not create your account. Try again.';
        const field = /email/i.test(msg) ? em : /password/i.test(msg) ? pw : nm;
        setErr(field, msg); field.focus();
      });
    });
  }

  // forgot password
  const forgot = $('#forgot-form');
  if (forgot) forgot.addEventListener('submit', e => {
    e.preventDefault();
    const em = $('#f-email');
    if (!check(em, [required('your email'), email])) return em.focus();
    $('#f-sent').textContent = em.value.trim();
    forgot.hidden = true; $('#forgot-ok').classList.add('show');
  });

  // contact
  const contact = $('#contact-form');
  if (contact) contact.addEventListener('submit', e => {
    e.preventDefault();
    const ok = [check($('#c-name'), [required('your name')]), check($('#c-email'), [required('your email'), email]), check($('#c-msg'), [required('a message')])].every(Boolean);
    if (!ok) return focusFirstError(contact);
    const btn = $('button[type="submit"]', contact);
    busy(btn, 'Sending…');
    api('/api/contact', { name: $('#c-name').value, email: $('#c-email').value, topic: $('#c-topic') ? $('#c-topic').value : '', message: $('#c-msg').value }).then(r => {
      if (r && !r.ok) { unbusy(btn); setErr($('#c-msg'), r.data.error || 'Could not send. Please email us instead.'); return $('#c-msg').focus(); }
      if (!r) { // no server behind this copy of the site: hand the message to the visitor's email app
        const subject = encodeURIComponent(($('#c-topic') ? $('#c-topic').value : 'Hello') + ' (from ' + $('#c-name').value.trim() + ')');
        location.href = `mailto:hello@socialninja.app?subject=${subject}&body=${encodeURIComponent($('#c-msg').value)}`;
      }
      contact.hidden = true; $('#contact-ok').classList.add('show');
    });
  });
})();
