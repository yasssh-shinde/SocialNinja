# ---------- AI predictions page: predictor, what to post next, ideas, history (inserted into build_site.py) ----------
PRED_CSS = '''
/* ===== predictions ===== */
.pred{display:grid;grid-template-columns:1.05fr 1fr;gap:0;max-width:1060px;margin:44px auto 0;border:2px solid var(--ink);border-radius:30px;overflow:hidden;background:#fff;box-shadow:12px 12px 0 var(--ink);text-align:left}
.pred form{padding:28px;border-right:1.5px solid var(--line)}
.pred h2{font:800 22px var(--display);margin-bottom:16px;letter-spacing:-.01em}
.range-row{display:flex;align-items:center;gap:12px}
.range-row input{flex:1;accent-color:var(--red)}
.range-row output{font-weight:700;font-size:14px;min-width:56px;text-align:right}
.toggles{display:grid;gap:4px;margin:4px 0 16px}
.toggles label{display:flex;align-items:center;gap:12px;padding:9px 10px;border-radius:12px;font-size:14.5px;cursor:pointer}
.toggles label:hover{background:var(--soft)}
.toggles input{width:20px;height:20px;accent-color:var(--jade);flex:none}
.pred-out{padding:28px;background:linear-gradient(180deg,#FBFAFF,#fff);display:flex;flex-direction:column;gap:14px}
.pred-out .gauge{width:100%;max-width:260px;margin:0 auto;display:block}
.pred-label{align-self:center;color:var(--ink);font-weight:800;font-size:14px;padding:5px 14px;border-radius:999px;margin-top:-6px}
.pred-stats{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.pred-stats div{background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:12px 14px}
.pred-stats small{display:block;font-size:12.5px;color:var(--ink-2);font-weight:600}
.pred-stats b{font:800 22px var(--display)}
.pred-list h3{font-size:14px;font-weight:700;margin-bottom:6px}
.pred-list ul{list-style:none;display:grid;gap:6px;font-size:14px}
.pred-list li{display:flex;gap:8px;line-height:1.4}
.pred-list.good li::before{content:"✓";color:#0B8A69;font-weight:800}
.pred-list.tip li::before{content:"→";color:var(--red);font-weight:800}
.disclaim{font-size:12.5px;color:var(--ink-2)}
.next-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:40px}
.next-c{border:2px solid var(--ink);border-radius:24px;overflow:hidden;background:#fff;display:flex;flex-direction:column}
.next-c .top{padding:20px;color:#fff;min-height:130px;display:flex;flex-direction:column;justify-content:space-between}
.next-c .top span{font-size:12.5px;font-weight:700;background:rgba(255,255,255,.2);border-radius:999px;padding:4px 10px;align-self:flex-start}
.next-c .top b{font:800 21px/1.15 var(--display);margin-top:16px}
.next-c .bot{padding:18px 20px;display:grid;gap:10px;font-size:14.5px}
.next-c .meter2{height:10px;border-radius:9px;background:var(--soft);overflow:hidden}
.next-c .meter2 i{display:block;height:100%;border-radius:9px}
.next-c .why{color:var(--ink-2);font-size:13.5px}
.idea-chips{display:flex;gap:8px;flex-wrap:wrap;margin:26px 0 20px}
.idea-chips button{padding:9px 16px;border-radius:999px;font-weight:600;font-size:14.5px;border:1.5px solid var(--line);background:#fff}
.idea-chips button[aria-pressed="true"]{background:var(--ink);color:#fff;border-color:var(--ink)}
.ideas{list-style:none;display:grid;gap:10px}
.ideas li{display:flex;align-items:center;gap:12px;background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:14px 16px;font-size:15.5px;font-weight:500;opacity:0;animation:fade .4s ease forwards}
.ideas .fmt{font-size:12px;font-weight:700;color:#fff;border-radius:999px;padding:4px 10px;flex:none;min-width:78px;text-align:center}
.hist-wrap{display:grid;grid-template-columns:1.6fr 1fr;gap:20px;margin-top:40px}
.hist-card{background:#fff;border:1.5px solid var(--line);border-radius:26px;padding:22px}
.hist-card header{display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap}
.hist-card header b{font:700 17px var(--display)}
.seg-btns{display:flex;gap:6px;margin-left:auto}
.seg-btns button{font-weight:600;font-size:13px;padding:6px 12px;border-radius:999px;color:var(--ink-2)}
.seg-btns button[aria-pressed="true"]{background:var(--ink);color:#fff}
.hb2{transform-box:fill-box;transform-origin:bottom;animation:grow .7s cubic-bezier(.2,1.2,.4,1) both}
.hist-stats{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.hist-stats div{border-radius:20px;padding:16px}
.hist-stats small{display:block;font-size:12.5px;font-weight:600;color:var(--ink-2)}
.hist-stats b{display:block;font:800 26px var(--display);margin:4px 0 2px}
.hist-stats span{font-size:13px;color:var(--ink-2)}
.how3{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:36px}
.pred-teaser{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center;border-radius:36px;padding:48px;background:linear-gradient(135deg,#FFF1C7,#FFE3E9 55%,#EEE3FF);border:2px solid var(--ink)}
.pred-teaser h2{font-size:clamp(30px,4vw,50px);margin:14px 0}
.pt-card{background:#fff;border-radius:24px;padding:20px;border:2px solid var(--ink);box-shadow:10px 10px 0 var(--ink);display:grid;grid-template-columns:150px 1fr;gap:16px;align-items:center}
.pt-card ul{list-style:none;display:grid;gap:8px;font-size:14px}
.pt-card li b{display:block;font-size:12px;color:var(--ink-2);font-weight:600}
@media (max-width:1020px){.pred,.hist-wrap,.pred-teaser{grid-template-columns:1fr}.pred form{border-right:0;border-bottom:1.5px solid var(--line)}.next-grid,.how3{grid-template-columns:1fr 1fr}.pred-teaser{padding:32px}}
@media (max-width:640px){.next-grid,.how3,.pred-stats{grid-template-columns:1fr}.pt-card{grid-template-columns:1fr}.pred form,.pred-out{padding:20px}}
'''
with open(OUT + '/css/site.css', 'a', encoding='utf-8') as fh:
    fh.write(PRED_CSS)

pred_widget = '''<div class="pred" id="predictor">
  <form id="pred-form" novalidate>
    <h2>Check a post before you publish</h2>
    <div class="two">
      <div class="field"><label for="pred-format">Type of post</label><select class="input" id="pred-format"><option value="reel">Instagram Reel</option><option value="short">YouTube Short</option><option value="carousel">Carousel</option><option value="photo">Photo</option><option value="story">Story</option><option value="linkedin">LinkedIn post</option></select></div>
      <div class="field"><label for="pred-hour">Posting time</label><select class="input" id="pred-hour"><option value="9">9 am</option><option value="13">1 pm</option><option value="17">5 pm</option><option value="20" selected>8 pm</option><option value="23">11 pm</option></select></div>
    </div>
    <div class="field" id="pred-len-row"><label for="pred-len">Video length</label><div class="range-row"><input type="range" id="pred-len" min="3" max="120" value="45"><output id="pred-len-out" for="pred-len">45 sec</output></div></div>
    <div class="field"><label for="pred-cap">Caption</label><textarea class="input" id="pred-cap" style="min-height:96px">Our winter menu is here ❄️ #MumbaiCafe #WinterMenu</textarea></div>
    <div class="toggles">
      <label><input type="checkbox" id="pred-hook">The best moment is in the first 3 seconds</label>
      <label><input type="checkbox" id="pred-subs" checked>Has subtitles</label>
      <label><input type="checkbox" id="pred-sound">Uses a trending sound</label>
    </div>
    <button class="btn btn-main btn-block" type="submit">Predict how it will do</button>
  </form>
  <div class="pred-out" id="pred-result" aria-live="polite">
    <svg class="gauge" id="pred-gauge" viewBox="0 0 200 116" role="img" aria-label="Predicted score"></svg>
    <span class="pred-label" id="pred-label">Good</span>
    <div class="pred-stats"><div><small>Likely reach</small><b id="pred-range">–</b></div><div><small>Likely engagement</small><b id="pred-eng">–</b></div></div>
    <div class="pred-list good"><h3>What's working</h3><ul id="pred-good"></ul></div>
    <div class="pred-list tip"><h3>Make it better</h3><ul id="pred-tips"></ul></div>
    <p class="disclaim">An estimate based on your past posts and similar accounts, not a promise. Try changing the options on the left.</p>
  </div>
</div>'''

nexts = [('linear-gradient(135deg,#FF4365,#8A4DFF)', 'Reel', 'Behind the scenes: baking at 6 am', 'Wed, 8 pm', 88, '9k to 12k', 'Your behind-the-scenes Reels reach 2.1× more people than your average post.'),
         ('linear-gradient(135deg,#12C99B,#3B5BFF)', 'Carousel', '5 winter drinks, ranked by our staff', 'Fri, 7 pm', 76, '6k to 8k', 'Lists get saved 3× more on your page. Saves help new people find you.'),
         ('linear-gradient(135deg,#FFC53D,#FF4365)', 'Story', 'Poll: which Christmas special should we bring back?', 'Sun, 11 am', 64, '2k to 3k', 'Polls bring replies, and your followers love voting on the menu.')]
next_html = ''.join(f'''<div class="next-c rv"><div class="top" style="background:{bg}"><span>{fmt} · {when}</span><b>{t}</b></div>
<div class="bot"><div class="row-between"><span>Predicted score</span><b>{sc}/100</b></div><div class="meter2"><i style="width:{sc}%;background:{'#12C99B' if sc >= 75 else '#FFC53D'}"></i></div>
<div class="row-between"><span>Likely reach</span><b>{rng}</b></div><p class="why"><b>Why:</b> {why}</p></div></div>''' for bg, fmt, t, when, sc, rng, why in nexts)

idea_btns = ''.join(f'<button type="button" data-idea="{k}" aria-pressed="false">{k}</button>' for k in ['Cafe', 'Salon', 'Clinic', 'Gym', 'Boutique', 'Agency'])

predict_body = f'''<section class="page-hero with-ribbon" style="padding-bottom:110px">
  {RIBBON()}
  <div class="wrap rv"><span class="eyebrow"><i style="background:var(--yellow)"></i>New · AI predictions</span>
  <h1>Know how a post will do before you post it.</h1>
  <p class="lede">SocialNinja learns from your past posts and tells you what to post next, gives you fresh ideas, and predicts how each video will perform. Try it below.</p>
  {pred_widget}
  </div>
</section>

<section id="next" style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>What to post next, picked for you.</h2><p class="lede">Every Monday, SocialNinja looks at what worked for you and suggests your next posts, with the best day, time and format.</p></div>
  <div class="next-grid">{next_html}</div>
  <div class="center-cta rv"><a class="btn btn-main" href="dashboard.html">Add these to my planner in the demo {ARROW}</a></div>
</div></section>

<section id="ideas" class="steps"><div class="wrap">
  <div class="sec-head rv"><h2>Never run out of ideas.</h2><p class="lede">Pick your kind of business and get ready-to-film ideas. In your account, ideas are based on your own best posts and what is trending near you.</p></div>
  <div class="idea-chips rv" role="group" aria-label="Kind of business">{idea_btns}</div>
  <ul class="ideas" id="ideas-out" aria-live="polite"></ul>
</div></section>

<section id="history"><div class="wrap">
  <div class="sec-head rv"><h2>Your whole history, in one place.</h2><p class="lede">See every month since you started, compare this year with last year, and find your best months, days, times and formats.</p></div>
  <div class="hist-wrap">
    <div class="hist-card rv"><header><b>Monthly reach</b><div class="seg-btns" role="group" aria-label="Chart view"><button type="button" data-hist="one" aria-pressed="true">2026</button><button type="button" data-hist="cmp" aria-pressed="false">2026 vs 2025</button></div></header>
      <svg id="hist-chart" viewBox="0 0 720 260" width="100%" role="img" aria-label="Monthly reach grew from 6.8 thousand in January to 16.4 thousand in December 2026, more than double 2025"></svg></div>
    <div class="hist-stats rv">
      <div style="background:#FFE3E9"><small>Best month ever</small><b>Dec 2026</b><span>16.4k people reached</span></div>
      <div style="background:#D5F7EC"><small>Growth vs last year</small><b>+132%</b><span>Total reach, 2026 vs 2025</span></div>
      <div style="background:#FFF1C7"><small>Best day and time</small><b>Fri 8 pm</b><span>Across 412 posts</span></div>
      <div style="background:#E2E7FF"><small>Best format</small><b>Reels</b><span>2.4× your average reach</span></div>
    </div>
  </div>
</div></section>

<section style="padding-top:10px"><div class="wrap">
  <div class="sec-head rv"><h2>How predictions work.</h2></div>
  <div class="how3">
    <div class="step rv"><div class="n" style="background:var(--red)">1</div><h3>We learn from your posts</h3><p>Every post you have shared: format, time, caption, length and how it did.</p></div>
    <div class="step rv" style="transition-delay:.1s"><div class="n" style="background:var(--blue)">2</div><h3>We compare with what's working</h3><p>Similar accounts in your area and topic, plus sounds and formats that are trending now.</p></div>
    <div class="step rv" style="transition-delay:.2s"><div class="n" style="background:var(--jade)">3</div><h3>You get a score and tips</h3><p>A score out of 100, a likely reach range and simple changes that would help.</p></div>
  </div>
  <p class="rv" style="margin-top:22px;color:var(--ink-2)">Works from your AI assistant too: ask ChatGPT, Claude or Gemini "How will this Reel do at 6 pm?" <a class="link" href="ai-assistants.html">Connect an AI tool</a>.</p>
</div></section>
{cta_band('Post smarter from your very next post.', 'Predictions are included on Green and Black belts. Try 3 free on White.')}'''
page('predict.html', 'AI predictions: what to post next and how it will perform · SocialNinja',
     'SocialNinja predicts how your video or post will perform before you publish, suggests what to post next, gives you ideas and shows your full analytics history.',
     'predict.html', predict_body)

predict_teaser = f'''<section style="padding:30px 0"><div class="wrap"><div class="pred-teaser rv">
  <div><span class="eyebrow" style="background:#fff"><i style="background:var(--yellow)"></i>New · AI predictions</span>
  <h2>Know how a video will do before you post it.</h2>
  <p class="lede">Get a score out of 100, a likely reach and simple tips for every post. Plus what to post next, fresh ideas and your full history.</p>
  <div class="center-cta" style="justify-content:flex-start;margin-top:26px"><a class="btn btn-main" href="predict.html">Try the predictor {ARROW}</a><a class="btn btn-ghost" href="predict.html#next">What should I post next?</a></div></div>
  <a class="pt-card" href="predict.html" style="text-decoration:none;color:inherit" aria-label="Try the predictor">
    <svg viewBox="0 0 200 116" width="150" aria-hidden="true"><path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#EEEBF8" stroke-width="18" stroke-linecap="round"/><path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#12C99B" stroke-width="18" stroke-linecap="round" stroke-dasharray="251.3" stroke-dashoffset="45"/><text x="100" y="90" text-anchor="middle" font-family="Bricolage Grotesque, Inter" font-weight="800" font-size="42" fill="#17123A">82</text></svg>
    <ul><li><b>Reel · Fri 8 pm</b>Winter menu in 15 seconds</li><li><b>Likely reach</b>9k to 12k people</li><li><b>Tip</b>Add a trending sound for +6 points</li></ul>
  </a>
</div></div></section>'''

PRED_FEAT_ART = '''<div class="pt-card" style="box-shadow:8px 8px 0 var(--ink)"><svg viewBox="0 0 200 116" width="150" aria-hidden="true"><path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#EEEBF8" stroke-width="18" stroke-linecap="round"/><path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#FFC53D" stroke-width="18" stroke-linecap="round" stroke-dasharray="251.3" stroke-dashoffset="80"/><text x="100" y="90" text-anchor="middle" font-family="Bricolage Grotesque, Inter" font-weight="800" font-size="42" fill="#17123A">68</text></svg><ul><li><b>Likely reach</b>5k to 7k people</li><li><b>Make it better</b>Show the best moment in the first 3 seconds</li><li><b>Post next</b>Behind-the-scenes Reel, Wed 8 pm</li></ul></div>'''
