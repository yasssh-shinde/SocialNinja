import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
if 'v-predict' in s:
    sys.exit('already patched')

def R(a, b):
    global s
    assert a in s, 'missing: ' + a[:80]
    s = s.replace(a, b, 1)

CSS = r'''
/* predictions view */
.g-pred{grid-template-columns:1.1fr 1fr}
.pred-panel .gauge{width:100%;max-width:240px;margin:0 auto;display:block}
.m-score{display:grid;grid-template-columns:auto 1fr;gap:12px;align-items:center;background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:10px 12px}
.m-score .num{width:52px;height:52px;border-radius:16px;display:grid;place-items:center;font:800 22px var(--display);color:var(--ink)}
.m-score b{font-size:13.5px;display:block}.m-score small{font-size:12.5px;color:var(--ink-2);display:block;line-height:1.35}
.sugg{display:grid;gap:10px}
.sg{display:grid;grid-template-columns:52px 1fr auto;gap:12px;align-items:center;padding:10px;border-radius:16px;border:1.5px solid var(--line)}
.sg .th{width:52px;height:52px;border-radius:14px;display:grid;place-items:center;font:800 17px var(--display);color:#fff}
.sg b{font-size:14.5px;display:block}.sg small{font-size:12.5px;color:var(--ink-2)}
.sg .btn{padding:8px 12px;font-size:13px}
.sg.added{background:#F1FCF8;border-color:#BFEBDD}
.idea-form{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}
.idea-form .input{flex:1;min-width:180px;padding:10px 14px;font-size:15px}
.idea-list{list-style:none;display:grid;gap:8px}
.idea-list li{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:14px;background:var(--soft);font-size:14px;animation:fade .35s ease both}
.idea-list .fmt{font-size:11.5px;font-weight:700;color:#fff;border-radius:999px;padding:3px 9px;flex:none}
.idea-list button{margin-left:auto;font-size:12.5px;font-weight:700;color:var(--blue);white-space:nowrap}
.idea-list button:disabled{color:#0B8A69}
@media (max-width:1180px){.g-pred{grid-template-columns:1fr}}
'''
R('@media (max-width:1180px){.g-4', CSS + '@media (max-width:1180px){.g-4')

NAVBTN = '''      <button type="button" data-view="predict"><span class="ic" style="background:linear-gradient(135deg,#FFC53D,#FF4365)"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l6-6 4 4 8-8M15 7h6v6"/></svg></span>Predictions<span class="badge-n" style="background:var(--yellow);color:var(--ink)">New</span></button>
'''
i = s.index('      <button type="button" data-view="results">'); j = s.index('</button>', i) + len('</button>\n')
s = s[:j] + NAVBTN + s[j:]

VIEW = '''    <section class="view" id="v-predict" aria-label="Predictions">
      <div class="grid g-pred" style="margin-bottom:18px">
        <div class="panel-c">
          <h2>Predict how a post will do</h2>
          <form id="dp-form" novalidate>
            <div class="two">
              <div class="field"><label for="dp-format">Type of post</label><select class="input" id="dp-format"><option value="reel">Instagram Reel</option><option value="short">YouTube Short</option><option value="carousel">Carousel</option><option value="photo">Photo</option><option value="story">Story</option><option value="linkedin">LinkedIn post</option></select></div>
              <div class="field"><label for="dp-hour">Posting time</label><select class="input" id="dp-hour"><option value="9">9 am</option><option value="13">1 pm</option><option value="18">6 pm</option><option value="20" selected>8 pm</option><option value="23">11 pm</option></select></div>
            </div>
            <div class="field" id="dp-len-row"><label for="dp-len">Video length</label><div style="display:flex;gap:12px;align-items:center"><input type="range" id="dp-len" min="3" max="120" value="24" style="flex:1;accent-color:var(--red)"><output id="dp-len-out" for="dp-len" style="font-weight:700;min-width:56px;text-align:right">24 sec</output></div></div>
            <div class="field"><label for="dp-cap">Caption</label><textarea class="input" id="dp-cap" style="min-height:90px">Baking starts at 6 am 🥐 Which one should we make next? #BloomCafe #MumbaiCafe #FreshBakes</textarea></div>
            <div style="display:grid;gap:2px;margin-bottom:14px">
              <label class="check" style="margin:4px 0"><input type="checkbox" id="dp-hook" checked> The best moment is in the first 3 seconds</label>
              <label class="check" style="margin:4px 0"><input type="checkbox" id="dp-subs" checked> Has subtitles</label>
              <label class="check" style="margin:4px 0"><input type="checkbox" id="dp-sound"> Uses a trending sound</label>
            </div>
            <p style="font-size:13px;color:var(--ink-2)">The score updates as you change things.</p>
          </form>
        </div>
        <div class="panel-c pred-panel" aria-live="polite">
          <h2>Prediction <span id="dp-label" style="margin-left:auto;font:700 13px var(--body);padding:4px 12px;border-radius:999px">Good</span></h2>
          <svg class="gauge" id="dp-gauge" viewBox="0 0 200 116" role="img" aria-label="Predicted score"></svg>
          <div class="grid" style="grid-template-columns:1fr 1fr;gap:10px;margin:12px 0">
            <div style="background:var(--soft);border-radius:14px;padding:12px"><small style="color:var(--ink-2);font-weight:600;font-size:12.5px">Likely reach</small><b style="display:block;font:800 22px var(--display)" id="dp-range">–</b></div>
            <div style="background:var(--soft);border-radius:14px;padding:12px"><small style="color:var(--ink-2);font-weight:600;font-size:12.5px">Likely engagement</small><b style="display:block;font:800 22px var(--display)" id="dp-eng">–</b></div>
          </div>
          <b style="font-size:14px">Make it better</b>
          <ul id="dp-tips" style="list-style:none;display:grid;gap:6px;margin:6px 0 14px;font-size:14px"></ul>
          <button class="btn btn-main btn-block" type="button" id="dp-schedule">Schedule this post</button>
          <p style="font-size:12.5px;color:var(--ink-2);margin-top:10px">An estimate from your last 412 posts and similar cafes nearby. Not a promise.</p>
        </div>
      </div>
      <div class="grid g-main" style="margin-bottom:18px">
        <div class="panel-c"><h2>What to post next <small style="font:500 13px var(--body);color:var(--ink-2)">· updated Monday</small></h2>
          <div class="sugg" id="sugg"></div>
        </div>
        <div class="panel-c"><h2>Idea generator</h2>
          <form class="idea-form" id="idea-form"><label class="skip" for="idea-topic">Topic</label><input class="input" id="idea-topic" placeholder="e.g. Christmas, new menu, hiring" value="Christmas"><button class="btn btn-main btn-sm" type="submit">Get ideas</button></form>
          <ul class="idea-list" id="idea-list" aria-live="polite"></ul>
        </div>
      </div>
      <div class="grid g-main">
        <div class="panel-c"><h2>Your history <span class="chart-tabs" role="group" aria-label="Year"><button type="button" aria-pressed="true" data-yr="2026">2026</button><button type="button" aria-pressed="false" data-yr="2025">2025</button><button type="button" aria-pressed="false" data-yr="cmp">Compare</button></span></h2>
          <svg id="dh-chart" viewBox="0 0 640 240" width="100%" role="img" aria-label="Monthly reach history"></svg>
        </div>
        <div class="panel-c"><h2>All-time bests</h2>
          <div class="hist-stats" id="dh-stats">
            <div style="background:#FFE3E9"><small>Best month</small><b id="dh-best">Dec 2026</b><span id="dh-best-n">16.4k reached</span></div>
            <div style="background:#D5F7EC"><small>Total this year</small><b id="dh-total">131k</b><span id="dh-total-n">+131% vs 2025</span></div>
            <div style="background:#FFF1C7"><small>Best time</small><b>Fri 8 pm</b><span>Across 412 posts</span></div>
            <div style="background:#E2E7FF"><small>Best format</small><b>Reels</b><span>2.4× average reach</span></div>
          </div>
        </div>
      </div>
    </section>
'''
R('    <section class="view" id="v-competitors"', VIEW + '    <section class="view" id="v-competitors"')
R("connect: 'AI and WhatsApp' };", "connect: 'AI and WhatsApp', predict: 'Predictions' };")

# composer: live prediction under the preview
R('''      <p style="font-size:13px;color:var(--ink-2)">We'll resize the image for each channel automatically.</p>''',
  '''      <div class="m-score" id="m-score" aria-live="polite"><span class="num" id="m-score-n">–</span><span><b id="m-score-l">Predicted score</b><small id="m-score-t">Write a caption to see how it might do.</small></span></div>
      <p style="font-size:13px;color:var(--ink-2)">We'll resize the image for each channel automatically.</p>''')
R("  cap.addEventListener('input', updCount); $('#chans').addEventListener('change', updCount);",
  """  function updScore() {
    const ch = chosen(), r = SNPredict.score({ format: ch.includes('yt') ? 'short' : ch.includes('ig') ? 'reel' : ch.includes('li') ? 'linkedin' : 'photo', length: 20, hook: true, subtitles: true, sound: false, hour: ($('#m-time').value || '20:00').split(':')[0], caption: cap.value });
    $('#m-score-n').textContent = r.score; $('#m-score-n').style.background = r.color;
    $('#m-score-l').textContent = `Predicted: ${r.label} · ${r.low} to ${r.high} reach`;
    $('#m-score-t').textContent = r.tips[0] || 'Looks great. Post it!';
  }
  cap.addEventListener('input', updCount); $('#chans').addEventListener('change', updCount);
  cap.addEventListener('input', updScore); $('#chans').addEventListener('change', updScore); $('#m-time').addEventListener('input', updScore);""")
R("    scrim.classList.add('open'); scrim.setAttribute('aria-hidden', 'false'); updCount();",
  "    scrim.classList.add('open'); scrim.setAttribute('aria-hidden', 'false'); updCount(); updScore();")

JS = r'''
  /* predictions */
  const dpIds = ['dp-format', 'dp-hour', 'dp-len', 'dp-cap', 'dp-hook', 'dp-subs', 'dp-sound'];
  function dpRun() {
    const v = id => $('#' + id), fmt = v('dp-format').value;
    $('#dp-len-row').hidden = !SNPredict.isVideo(fmt); $('#dp-len-out').textContent = v('dp-len').value + ' sec';
    const r = SNPredict.score({ format: fmt, hour: v('dp-hour').value, length: v('dp-len').value, caption: v('dp-cap').value, hook: v('dp-hook').checked, subtitles: v('dp-subs').checked, sound: v('dp-sound').checked });
    SNPredict.gauge($('#dp-gauge'), r.score, r.color);
    $('#dp-label').textContent = r.label; $('#dp-label').style.background = r.color;
    $('#dp-range').textContent = `${r.low} to ${r.high}`; $('#dp-eng').textContent = r.eng;
    $('#dp-tips').innerHTML = (r.tips.length ? r.tips : ['Looks great. Post it!']).map(t => `<li style="display:flex;gap:8px"><span style="color:var(--red);font-weight:800">→</span>${t}</li>`).join('');
  }
  let dpTimer; $('#dp-form').addEventListener('input', () => { clearTimeout(dpTimer); dpTimer = setTimeout(dpRun, 180); });
  $('#dp-schedule').addEventListener('click', () => { openComposer(); cap.value = $('#dp-cap').value; updCount(); updScore(); });

  const addDraft = (title, daysAhead, time, ch) => {
    const d = new Date(today); d.setDate(d.getDate() + daysAhead); const key = Date.now() + Math.random();
    posts.push({ key, d: d.getDate(), t: time, ch, cap: title, date: d }); renderUpcoming(); calMonth = new Date(d.getFullYear(), d.getMonth(), 1); renderCal(key);
    return d;
  };
  const SUGG = [
    ['R', 'linear-gradient(135deg,#FF4365,#8A4DFF)', 'Behind the scenes: baking at 6 am', 'Reel · Wed 8 pm · 88/100 · 9k to 12k', 5, '20:00', ['ig', 'fb']],
    ['C', 'linear-gradient(135deg,#12C99B,#3B5BFF)', '5 winter drinks, ranked by our staff', 'Carousel · Fri 7 pm · 76/100 · 6k to 8k', 7, '19:00', ['ig']],
    ['S', 'linear-gradient(135deg,#FFC53D,#FF4365)', 'Poll: which Christmas special should we bring back?', 'Story · Sun 11 am · 64/100 · 2k to 3k', 9, '11:00', ['ig', 'fb']],
  ];
  $('#sugg').innerHTML = SUGG.map((g, n) => `<div class="sg"><span class="th" style="background:${g[1]}">${g[0]}</span><span><b>${g[2]}</b><small>${g[3]}</small></span><button class="btn btn-ghost" type="button" data-sg="${n}">Add to planner</button></div>`).join('');
  $$('[data-sg]').forEach(b => b.addEventListener('click', () => {
    const g = SUGG[+b.dataset.sg], d = addDraft(g[2], g[4], g[5], g[6]);
    b.textContent = 'Added ✓'; b.disabled = true; b.closest('.sg').classList.add('added');
    toast(`Added to ${d.toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })}`);
  }));

  const IDEA_T = [['Reel', '#FF4365', t => `Behind the scenes: getting ready for ${t}`], ['Carousel', '#3B5BFF', t => `5 things to try this ${t}, picked by our team`], ['Reel', '#FF4365', t => `Staff answer: what does ${t} mean to you?`], ['Story', '#8A4DFF', t => `Poll: which ${t} special should we make?`], ['Photo', '#E0A800', t => `${t} offer: 15% off this weekend`]];
  function ideasFor(topic) {
    const t = (topic || 'this week').trim();
    $('#idea-list').innerHTML = IDEA_T.map(([f, c, fn], n) => `<li style="animation-delay:${n * 60}ms"><span class="fmt" style="background:${c}">${f}</span>${fn(t)}<button type="button" data-idea-add="${n}">+ Draft</button></li>`).join('');
    $$('[data-idea-add]').forEach(b => b.addEventListener('click', () => { const n = +b.dataset.ideaAdd; addDraft(IDEA_T[n][2](t), 3 + n, '19:00', ['ig']); b.textContent = 'Added ✓'; b.disabled = true; toast('Idea saved as a draft'); }));
  }
  $('#idea-form').addEventListener('submit', e => { e.preventDefault(); ideasFor($('#idea-topic').value); });

  const HY = { 2025: [3.1, 3.4, 3.2, 3.9, 4.4, 4.1, 4.8, 5.2, 5.0, 5.9, 6.4, 7.1], 2026: [6.8, 7.4, 8.1, 7.9, 9.2, 10.4, 11.1, 12.6, 12.0, 13.8, 15.2, 16.4] };
  const MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function drawHist(mode) {
    const W = 640, H = 240, P = 34, max = 18, bw = (W - P - 10) / 12, ys = mode === 'cmp' ? ['2025', '2026'] : [mode];
    let g = '';
    for (let v = 0; v <= max; v += 6) { const y = H - 28 - v / max * (H - 50); g += `<line x1="${P}" x2="${W - 10}" y1="${y}" y2="${y}" stroke="#EEEBF8"/><text x="${P - 6}" y="${y + 4}" text-anchor="end" font-size="11" fill="#55507A" font-family="Inter">${v}k</text>`; }
    MN.forEach((m, i) => {
      ys.forEach((yr, k) => {
        const val = HY[yr][i], h = val / max * (H - 50), w = ys.length > 1 ? bw * .34 : bw * .6, x = P + i * bw + (ys.length > 1 ? bw * (.13 + k * .38) : bw * .2);
        const best = Math.max(...HY[yr]) === val;
        g += `<rect class="hb2" x="${x}" y="${H - 28 - h}" width="${w}" height="${h}" rx="5" fill="${ys.length > 1 && k === 0 ? '#D6D2EC' : best ? '#FF4365' : '#3B5BFF'}" style="animation-delay:${i * 35}ms"><title>${m} ${yr}: ${val}k</title></rect>`;
      });
      g += `<text x="${P + i * bw + bw / 2}" y="${H - 8}" text-anchor="middle" font-size="11" fill="#55507A" font-family="Inter">${m}</text>`;
    });
    $('#dh-chart').innerHTML = g;
    const yr = mode === 'cmp' ? '2026' : mode, arr = HY[yr], bi = arr.indexOf(Math.max(...arr)), tot = arr.reduce((a, b) => a + b, 0);
    $('#dh-best').textContent = `${MN[bi]} ${yr}`; $('#dh-best-n').textContent = `${arr[bi]}k reached`;
    $('#dh-total').textContent = Math.round(tot) + 'k';
    $('#dh-total-n').textContent = yr === '2026' ? `+${Math.round((tot / HY[2025].reduce((a, b) => a + b, 0) - 1) * 100)}% vs 2025` : 'Your first full year';
  }
  $$('[data-yr]').forEach(b => b.addEventListener('click', () => { $$('[data-yr]').forEach(x => x.setAttribute('aria-pressed', x === b)); drawHist(b.dataset.yr); }));
  let predReady = false;
  document.addEventListener('click', e => { const b = e.target.closest('[data-view="predict"]'); if (b && !predReady) { predReady = true; dpRun(); ideasFor('Christmas'); drawHist('2026'); } });
'''
R('  /* AI + WhatsApp connections */', JS + '\n  /* AI + WhatsApp connections */')
R('<script>\n(() => {\n  const $ = (s, r = document)', '<script src="js/site.js"></script>\n<script>\n(() => {\n  const $ = (s, r = document)')
open(p, 'w', encoding='utf-8').write(s)
print('patched')
