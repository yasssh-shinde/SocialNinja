# Builds the multi-page SocialNinja website from the original single page.
import os, re, sys
SRC = r'C:/Users/Yash/Desktop/bookumrahcab/SocialNinja/socialninja-website.html'
OUT = r'C:/Users/Yash/Desktop/bookumrahcab/SocialNinja/website'
os.makedirs(OUT + '/css', exist_ok=True); os.makedirs(OUT + '/js', exist_ok=True)
src = open(SRC, encoding='utf-8').read()
src = src.replace('<li>Link in bio page</li>', '<li>Link in bio page</li><li>WhatsApp alerts when posts go live</li>', 1)
src = src.replace('<li>Unlimited scheduled posts</li>', '<li>Unlimited scheduled posts</li><li>Predictions: what to post next and how it will do</li>', 1)
src = src.replace('<li>Track 5 competitors</li>', '<li>Track 5 competitors</li><li>Post and reply from WhatsApp, ChatGPT, Claude or Gemini</li>', 1)
src = src.replace('<li>Priority help on WhatsApp</li>', '<li>AI and WhatsApp approvals for your team</li><li>Priority help on WhatsApp</li>', 1)
src = src.replace('<span class="pill"><i>New</i> Google Business Profile posts are here</span>', '<a class="pill" href="ai-assistants.html" style="text-decoration:none"><i>New</i> Works with ChatGPT, Claude, Gemini and WhatsApp →</a>', 1)
base_css = src[src.index('<style>') + 7:src.index('</style>')]
index_main = src[src.index('<main id="main">'):src.index('</main>') + 7]
symbol = src[src.index('<svg width="0" height="0"'):src.index('</svg>', src.index('<svg width="0" height="0"')) + 6]

# ---------- extra shared CSS ----------
EXTRA = r'''
/* ===== multi-page additions ===== */
.m-only{display:none}
@media (max-width:1180px){
  .nav ul{display:none}
  .menu-btn{display:inline-flex}
  .nav.open ul{display:flex;flex-direction:column;position:absolute;left:0;right:0;top:72px;background:#fff;padding:14px 20px 22px;border-bottom:1px solid var(--line);margin:0;gap:4px;box-shadow:0 20px 30px -20px rgba(23,18,58,.25)}
  .nav.open ul a{display:block;padding:12px 4px;font-size:17px}
  .nav.open ul .m-only{display:block}
  .nav .right .login{display:none}
}
[id]{scroll-margin-top:90px}
a.card{text-decoration:none;color:inherit}
a.card.c-ink{color:#fff}
.card .more{display:inline-flex;align-items:center;gap:6px;font-weight:700;font-size:14.5px;margin-top:18px}
.card .more svg{transition:transform .2s}
a.card:hover .more svg{transform:translateX(4px)}
.center-cta{display:flex;justify-content:center;gap:14px;flex-wrap:wrap;margin-top:36px}
.demo-band{display:grid;grid-template-columns:1.1fr 1fr;gap:40px;align-items:center;border-radius:36px;padding:48px;background:linear-gradient(135deg,#FFE3E9,#EEE3FF 50%,#D5F7EC);border:2px solid var(--ink)}
.demo-band h2{font-size:clamp(30px,4vw,50px);margin-bottom:14px}
.demo-band .cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:26px}
.demo-shot{background:var(--ink);border-radius:22px;padding:14px;display:grid;grid-template-columns:44px 1fr;gap:12px;box-shadow:10px 10px 0 var(--ink);transform:rotate(1.5deg);transition:transform .3s}
.demo-band:hover .demo-shot{transform:rotate(0)}
.demo-shot .sbar{display:flex;flex-direction:column;gap:8px}
.demo-shot .sbar i{height:30px;border-radius:9px}
.demo-shot .body{background:#F4F3FB;border-radius:14px;padding:12px;display:grid;gap:10px}
.demo-shot .k{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.demo-shot .k span{height:46px;border-radius:10px;border:1.5px solid var(--ink)}
.demo-shot .ch{height:90px;border-radius:10px;background:#fff;overflow:hidden}
footer.site{padding:0}
.foot-grid{display:grid;grid-template-columns:1.4fr repeat(4,1fr);gap:30px;padding:60px 0 30px;border-top:1.5px solid var(--line)}
.foot-grid p{font-size:14.5px;color:var(--ink-2);margin-top:14px;max-width:30ch}
.foot-grid h3{font:700 14px var(--body);color:var(--ink);margin-bottom:12px}
.foot-grid ul{list-style:none;display:grid;gap:9px}
.foot-grid a:not(.logo){text-decoration:none;color:var(--ink-2);font-size:14.5px}
.foot-grid a:not(.logo):hover{color:var(--ink);text-decoration:underline}
.foot-bottom{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;font-size:13.5px;color:var(--ink-2);padding-bottom:40px}
@media (max-width:1020px){.demo-band{grid-template-columns:1fr;padding:32px}.foot-grid{grid-template-columns:1fr 1fr 1fr}.foot-grid>div:first-child{grid-column:1/-1}}
@media (max-width:640px){.foot-grid{grid-template-columns:1fr 1fr}}
.ribbon{width:110%}
.auth-art .ribbon{width:120%}
.nav ul a[aria-current="page"]{color:var(--ink);font-weight:700;box-shadow:inset 0 -3px 0 var(--yellow)}
.menu-btn svg{width:24px;height:24px}
.page-hero{padding:80px 0 60px;position:relative;overflow:clip;text-align:center}
.page-hero h1{font-size:clamp(42px,6vw,76px);font-weight:800;max-width:16ch;margin:18px auto 20px}
.page-hero .lede{margin-inline:auto}
.page-hero .cta{display:flex;gap:14px;justify-content:center;flex-wrap:wrap;margin-top:30px}
.page-hero .ribbon{height:120px;opacity:.9}
.page-hero.with-ribbon{padding-bottom:150px}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:14px;padding:7px 14px;border-radius:999px;background:var(--soft);color:var(--ink-2)}
.eyebrow i{width:8px;height:8px;border-radius:50%;background:var(--red)}
.split{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center;padding:56px 0}
.split.flip .split-art{order:-1}
.split h2{font-size:clamp(30px,3.6vw,46px);margin:14px 0 14px}
.split .ticks{margin-top:22px}
.split-art{border-radius:30px;padding:34px;border:2px solid var(--ink);min-height:340px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden}
.split-art > .inner{width:100%;max-width:420px}
.chip-row{display:flex;flex-wrap:wrap;gap:8px}
.chip{font-size:13px;font-weight:600;padding:6px 12px;border-radius:999px;background:#fff;border:1.5px solid rgba(23,18,58,.14)}
.mock{background:#fff;border-radius:20px;padding:18px;border:1.5px solid rgba(23,18,58,.12);box-shadow:8px 8px 0 rgba(23,18,58,.9)}
.mock h4{font:700 14px var(--body);margin-bottom:12px;display:flex;justify-content:space-between;align-items:center}
.mock h4 small{font-weight:600;color:var(--ink-2);font-size:12px}
.mrow{display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:12px;font-size:13.5px;font-weight:500}
.mrow:nth-child(even){background:var(--soft)}
.mrow .sw{width:12px;height:12px;border-radius:4px;flex:none}
.mrow b{margin-left:auto;font-family:var(--display)}
.cta-band{background:var(--ink);color:#fff;border-radius:36px;padding:64px 48px;display:flex;justify-content:space-between;align-items:center;gap:30px;flex-wrap:wrap;position:relative;overflow:hidden}
.cta-band h2{font-size:clamp(30px,4vw,50px);max-width:16ch}
.cta-band p{color:#CFCBEA;margin-top:10px}
.cta-band .btn-main{background:#fff;color:var(--ink);box-shadow:0 5px 0 var(--yellow)}
.cta-band::after{content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;background:conic-gradient(var(--red),var(--yellow),var(--jade),var(--blue),var(--grape),var(--red));opacity:.9;filter:blur(1px)}
.cta-band > *{position:relative;z-index:1}

/* comparison table */
.table-wrap{overflow-x:auto;border:2px solid var(--ink);border-radius:26px;margin-top:40px;background:#fff}
table.cmp{width:100%;border-collapse:collapse;min-width:640px;font-size:15px}
.cmp th,.cmp td{padding:15px 20px;text-align:left;border-bottom:1px solid var(--line)}
.cmp thead th{font:800 18px var(--display);background:var(--soft);position:sticky;top:0}
.cmp thead th:not(:first-child),.cmp td:not(:first-child){text-align:center}
.cmp tbody tr:hover{background:#FBFAFF}
.cmp .grp td{background:#FFF8E5;font-weight:700;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:#8A5A00}
.yes{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:8px;background:var(--jade);color:#fff;font-weight:800;font-size:13px}
.no{color:#B9B4D6;font-weight:700}

/* blog */
.filters{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:26px}
.filters button{padding:9px 16px;border-radius:999px;font-weight:600;font-size:14.5px;border:1.5px solid var(--line);background:#fff}
.filters button[aria-pressed="true"]{background:var(--ink);color:#fff;border-color:var(--ink)}
.posts{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:40px}
.post{border-radius:24px;overflow:hidden;border:1.5px solid var(--line);background:#fff;display:flex;flex-direction:column;text-decoration:none;transition:transform .25s,box-shadow .25s}
a.post:hover{transform:translateY(-5px);box-shadow:0 20px 40px -20px rgba(23,18,58,.35)}
.post .cover{aspect-ratio:16/10;display:flex;align-items:flex-end;padding:20px;color:#fff;font:800 24px/1.1 var(--display);letter-spacing:-.02em}
.post .body{padding:18px 20px 22px;display:flex;flex-direction:column;gap:8px;flex:1}
.post .cat{font-size:12.5px;font-weight:700;color:var(--ink-2)}
.post h3{font-size:20px;line-height:1.2}
.post p{font-size:14.5px;color:var(--ink-2)}
.post .meta{margin-top:auto;font-size:13px;color:var(--ink-2);display:flex;justify-content:space-between}
.soon{font-size:11.5px;font-weight:700;padding:3px 9px;border-radius:999px;background:var(--soft)}
.post.featured{grid-column:1/-1;display:grid;grid-template-columns:1.2fr 1fr}
.post.featured .cover{aspect-ratio:auto;min-height:320px;font-size:40px}
.post.featured .body{padding:34px;justify-content:center}
.post.featured h3{font-size:32px}
.article{max-width:720px;margin:0 auto;padding:30px 0 60px}
.article h2{font-size:32px;margin:40px 0 12px}
.article p,.article li{font-size:18px;line-height:1.7;color:#2C2752}
.article p{margin-bottom:18px}
.article ul{padding-left:22px;margin-bottom:18px}
.article li{margin-bottom:8px}
.article .callout{background:var(--soft);border-left:5px solid var(--grape);border-radius:14px;padding:18px 22px;margin:26px 0}
.byline{display:flex;gap:12px;align-items:center;justify-content:center;color:var(--ink-2);font-size:14.5px;margin-top:6px}
.byline i{width:36px;height:36px;border-radius:50%;background:conic-gradient(var(--red),var(--yellow),var(--jade),var(--blue),var(--red))}

/* about / values */
.values{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:40px}
.value{border-radius:24px;padding:28px;border:2px solid var(--ink)}
.value h3{font-size:24px;margin:16px 0 8px}
.value p{color:var(--ink-2)}
.value .ico{width:52px;height:52px;border-radius:16px;display:grid;place-items:center;background:#fff;border:2px solid var(--ink)}
.story{display:grid;grid-template-columns:1fr 1.2fr;gap:60px;align-items:start}
.story p{font-size:18px;color:#2C2752;margin-bottom:18px;line-height:1.7}
.timeline{list-style:none;display:grid;gap:14px}
.timeline li{display:grid;grid-template-columns:96px 1fr;gap:16px;align-items:start;padding:16px;border-radius:18px;background:var(--soft)}
.timeline b{font-family:var(--display);font-size:18px}

/* forms */
.field{display:grid;gap:7px;margin-bottom:16px}
.field label{font-weight:600;font-size:14.5px}
.field .hint{font-size:13px;color:var(--ink-2)}
.input{width:100%;font:inherit;font-size:16px;padding:13px 15px;border-radius:14px;border:2px solid var(--line);background:#fff;color:var(--ink);transition:border-color .2s,box-shadow .2s}
.input:hover{border-color:#CFCAEB}
.input:focus{outline:none;border-color:var(--blue);box-shadow:0 0 0 4px rgba(59,91,255,.15)}
.input[aria-invalid="true"]{border-color:var(--red);box-shadow:0 0 0 4px rgba(255,67,101,.12)}
textarea.input{min-height:140px;resize:vertical}
select.input{appearance:none;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2317123A' stroke-width='2.5' stroke-linecap='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E") right 14px center/18px no-repeat;padding-right:44px}
.err{font-size:13px;color:#C8143B;font-weight:600;min-height:0}
.err:empty{display:none}
.pw{position:relative}
.pw .input{padding-right:70px}
.pw button{position:absolute;right:8px;top:50%;transform:translateY(-50%);font-size:13px;font-weight:700;padding:6px 10px;border-radius:9px;color:var(--blue)}
.pw button:hover{background:var(--soft)}
.meter{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin-top:2px}
.meter i{height:6px;border-radius:6px;background:var(--line);transition:background .25s}
.check{display:flex;gap:10px;align-items:flex-start;font-size:14.5px;margin:6px 0 18px}
.check input{width:20px;height:20px;accent-color:var(--ink);margin-top:1px;flex:none}
.btn-block{width:100%;justify-content:center}
.social-btns{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.sbtn{display:flex;align-items:center;justify-content:center;gap:10px;padding:12px;border-radius:14px;border:2px solid var(--line);font-weight:600;font-size:15px;background:#fff;transition:border-color .2s,background .2s}
.sbtn:hover{border-color:var(--ink);background:var(--soft)}
.sbtn svg{width:20px;height:20px}
.or{display:flex;align-items:center;gap:14px;color:var(--ink-2);font-size:13.5px;margin:22px 0}
.or::before,.or::after{content:"";flex:1;height:1.5px;background:var(--line)}
.types{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.types label{cursor:pointer}
.types input{position:absolute;opacity:0;pointer-events:none}
.types span{display:flex;flex-direction:column;align-items:center;gap:6px;padding:12px 6px;border-radius:14px;border:2px solid var(--line);font-weight:600;font-size:13.5px;text-align:center;transition:all .2s}
.types span i{width:30px;height:30px;border-radius:10px;display:grid;place-items:center}
.types input:checked + span{border-color:var(--ink);background:var(--soft);box-shadow:3px 3px 0 var(--ink)}
.types input:focus-visible + span{outline:3px solid var(--blue);outline-offset:2px}
.form-ok{display:none;text-align:center;padding:30px 10px}
.form-ok.show{display:block;animation:fade .4s ease}
.form-ok .big{width:72px;height:72px;border-radius:50%;background:var(--jade);display:grid;place-items:center;margin:0 auto 18px}
.form-ok h3{font-size:28px;margin-bottom:8px}

/* auth layout */
.auth{min-height:100svh;display:grid;grid-template-columns:1fr 1fr}
.auth-form{display:flex;flex-direction:column;padding:28px clamp(20px,5vw,72px)}
.auth-form .logo{margin-bottom:auto}
.auth-box{width:100%;max-width:420px;margin:40px auto}
.auth-box h1{font-size:clamp(34px,4vw,46px);font-weight:800;margin-bottom:8px}
.auth-box .sub{color:var(--ink-2);margin-bottom:26px}
.auth-box .sub a,.auth-foot a,.link{color:var(--blue);font-weight:600;text-decoration:none}
.auth-box .sub a:hover,.link:hover{text-decoration:underline}
.auth-foot{margin-top:auto;font-size:13.5px;color:var(--ink-2);display:flex;gap:18px;flex-wrap:wrap}
.row-between{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.auth-art{background:var(--ink);color:#fff;position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:center;padding:60px clamp(30px,5vw,80px)}
.auth-art h2{font-size:clamp(32px,3.6vw,50px);max-width:13ch;position:relative;z-index:1}
.auth-art p{color:#CFCBEA;margin-top:14px;max-width:40ch;position:relative;z-index:1}
.auth-art .ribbon{z-index:0;height:160px;inset:auto -10% 40px -10%}
.floaty{position:relative;z-index:1;margin-top:40px;display:grid;gap:12px;max-width:380px}
.floaty .card-s{background:#fff;color:var(--ink);border-radius:18px;padding:14px 16px;display:flex;gap:12px;align-items:center;font-weight:600;font-size:14px;box-shadow:6px 6px 0 var(--c,var(--jade));animation:bob 6s ease-in-out infinite}
.floaty .card-s:nth-child(2){margin-left:40px;animation-delay:-2s}
.floaty .card-s:nth-child(3){margin-left:12px;animation-delay:-4s}
.floaty .card-s small{display:block;font-weight:500;color:var(--ink-2);font-size:12.5px}
.floaty .card-s i{width:36px;height:36px;border-radius:12px;flex:none}
@keyframes bob{50%{transform:translateY(-8px)}}

/* contact */
.contact-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:start}
.form-card{border:2px solid var(--ink);border-radius:28px;padding:34px;box-shadow:10px 10px 0 var(--yellow)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.ways{display:grid;gap:14px}
.way{display:flex;gap:16px;align-items:center;padding:20px;border-radius:22px;text-decoration:none;transition:transform .2s}
.way:hover{transform:translateX(4px)}
.way .ic{width:52px;height:52px;border-radius:16px;display:grid;place-items:center;background:#fff;flex:none}
.way b{display:block;font-size:17px}.way span{font-size:14.5px;color:var(--ink-2)}

/* legal */
.legal{max-width:760px;margin:0 auto;padding:20px 0 80px}
.legal h2{font-size:26px;margin:34px 0 10px}
.legal p,.legal li{color:#2C2752;font-size:16.5px;line-height:1.7}
.legal ul{padding-left:22px}
.draft{background:#FFF1C7;border:2px dashed #E0A800;border-radius:16px;padding:14px 18px;font-weight:600;font-size:15px;margin-bottom:20px}

@media (max-width:1020px){
  .menu-btn{display:inline-flex}
  .nav.open ul{display:flex;flex-direction:column;position:absolute;left:0;right:0;top:72px;background:#fff;padding:14px 20px 22px;border-bottom:1px solid var(--line);margin:0;gap:4px;box-shadow:0 20px 30px -20px rgba(23,18,58,.25)}
  .nav.open ul a{display:block;padding:12px 4px;font-size:17px}
  .split,.story,.contact-grid,.auth{grid-template-columns:1fr}
  .split.flip .split-art{order:0}
  .posts,.values{grid-template-columns:1fr 1fr}
  .post.featured{grid-template-columns:1fr}
  .auth-art{display:none}
}
@media (max-width:640px){
  .posts,.values,.two,.social-btns{grid-template-columns:1fr}
  .cta-band{padding:44px 26px}
  .page-hero{padding-top:56px}
  .form-card{padding:24px}
  .nav .right .btn{display:none}
}
'''
open(OUT + '/css/site.css', 'w', encoding='utf-8').write(base_css.strip() + '\n' + EXTRA)

# ---------- shared pieces ----------
FONTS = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">'''

FAVICON = '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 48 48%22%3E%3Ccircle cx=%2224%22 cy=%2224%22 r=%2222%22 fill=%22%2317123A%22/%3E%3Crect x=%224%22 y=%2210%22 width=%2240%22 height=%2210%22 fill=%22%23FF4365%22/%3E%3Crect x=%229%22 y=%2225%22 width=%2230%22 height=%229%22 rx=%224.5%22 fill=%22%23FFE2CF%22/%3E%3C/svg%3E">'

def head(title, desc, extra=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#17123A">
{FAVICON}
{FONTS}
<link rel="stylesheet" href="css/site.css">
{extra}
</head>
'''

NAV_ITEMS = [('features.html', 'Features'), ('ai-assistants.html', 'AI tools'), ('predict.html', 'Predictions'),
             ('pricing.html', 'Pricing'), ('agencies.html', 'For agencies'), ('blog.html', 'Blog')]

LOGO = '<a class="logo" href="index.html" aria-label="SocialNinja home"><svg aria-hidden="true"><use href="#mark"/></svg><span>social</span><b>ninja</b></a>'

def nav(active=''):
    cur = ' aria-current="page"'
    lis = ''.join('<li><a href="' + h + '"' + (cur if h == active else '') + '>' + t + '</a></li>' for h, t in NAV_ITEMS)
    lis += '<li class="m-only"><a href="dashboard.html">Live demo</a></li><li class="m-only"><a href="login.html">Log in</a></li>'
    return f'''<a class="skip" href="#main">Skip to content</a>
{symbol}
<header class="nav" id="nav">
  <div class="wrap">
    {LOGO}
    <ul id="menu">{lis}</ul>
    <div class="right">
      <a class="login" href="dashboard.html">Live demo</a>
      <a class="login" href="login.html">Log in</a>
      <a class="btn btn-main" href="signup.html">Start free</a>
      <button class="menu-btn" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    </div>
  </div>
</header>
'''

FOOTER = f'''<footer class="site">
  <div class="wrap">
    <div class="foot-grid">
      <div>{LOGO}<p>Plan, post, reply and measure every social channel from one colourful dashboard. Made for small businesses, creators and agencies.</p></div>
      <div><h3>Product</h3><ul><li><a href="features.html">Features</a></li><li><a href="pricing.html">Pricing</a></li><li><a href="ai-assistants.html">AI tools and WhatsApp</a></li><li><a href="predict.html">AI predictions</a></li><li><a href="dashboard.html">Live demo</a></li><li><a href="switch.html">Switching tools</a></li></ul></div>
      <div><h3>For you</h3><ul><li><a href="agencies.html">For agencies</a></li><li><a href="features.html#client-reports">Client reports</a></li><li><a href="features.html#link-in-bio">Link in bio</a></li><li><a href="blog.html">Blog</a></li></ul></div>
      <div><h3>Company</h3><ul><li><a href="about.html">About</a></li><li><a href="contact.html">Contact</a></li><li><a href="privacy.html">Privacy</a></li><li><a href="terms.html">Terms</a></li></ul></div>
      <div><h3>Account</h3><ul><li><a href="login.html">Log in</a></li><li><a href="signup.html">Start free</a></li><li><a href="forgot-password.html">Reset password</a></li></ul></div>
    </div>
    <div class="foot-bottom"><span>© 2026 SocialNinja. Made in India.</span><span>Prices in rupees · GST invoices · Help on WhatsApp</span></div>
  </div>
</footer>
<script src="js/site.js"></script>
</body>
</html>
'''

RIBBON = lambda cls='ribbon': f'''<svg class="{cls}" viewBox="0 0 1400 230" preserveAspectRatio="none" aria-hidden="true">
    <path d="M-20 150 C 250 60, 420 230, 700 140 S 1150 40, 1420 120" stroke="#FF4365"/>
    <path d="M-20 168 C 250 78, 420 248, 700 158 S 1150 58, 1420 138" stroke="#FFC53D"/>
    <path d="M-20 186 C 250 96, 420 266, 700 176 S 1150 76, 1420 156" stroke="#12C99B"/>
    <path d="M-20 204 C 250 114, 420 284, 700 194 S 1150 94, 1420 174" stroke="#3B5BFF"/>
  </svg>'''

ARROW = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def cta_band(title='Your next month of posts, sorted today.', sub='Free for 3 accounts. No card needed.'):
    return f'''<section style="padding-top:20px"><div class="wrap"><div class="cta-band rv"><div><h2>{title}</h2><p>{sub}</p></div><a class="btn btn-main" href="signup.html">Start free {ARROW}</a></div></div></section>'''

def page(fname, title, desc, active, body, extra_head=''):
    html = head(title, desc, extra_head) + '<body>\n' + nav(active) + '<main id="main">\n' + body + '\n</main>\n' + FOOTER
    open(f'{OUT}/{fname}', 'w', encoding='utf-8').write(html)

# ---------- index ----------
idx = index_main
for a, b in [('href="#pricing">Start free, no card needed', 'href="signup.html">Start free, no card needed'),
             ('<a class="btn btn-ghost" href="#features">See what it does</a>', '<a class="btn btn-ghost" href="features.html">See what it does</a>'),
             ('<a class="btn btn-ghost" href="#">Start free</a>', '<a class="btn btn-ghost" href="signup.html">Start free</a>'),
             ('<a class="btn btn-main" href="#">Try Green free for 14 days</a>', '<a class="btn btn-main" href="signup.html?plan=green">Try Green free for 14 days</a>'),
             ('<a class="btn btn-ghost" href="#">Try Black free for 14 days</a>', '<a class="btn btn-ghost" href="signup.html?plan=black">Try Black free for 14 days</a>'),
             ('<a class="btn btn-main rv" href="#pricing">Start free</a>', '<a class="btn btn-main rv" href="signup.html">Start free</a>'),
             ('<p class="price-foot rv">Prices include GST. Students and NGOs get 50% off, just ask.</p>', '<p class="price-foot rv">Prices include GST. <a class="link" href="pricing.html">Compare every plan in detail</a>.</p>')]:
    assert a in idx, a; idx = idx.replace(a, b)
idx = idx.replace('<main id="main">', '').replace('</main>', '')
page('index.html', 'SocialNinja · Plan, post and measure every social channel from one dashboard',
     'SocialNinja is a colourful, easy social media tool for small businesses, creators and agencies. Schedule posts, reply from one inbox, track competitors and send client reports. Priced in rupees.',
     '', idx, '<script type="application/ld+json">{"@context":"https://schema.org","@type":"SoftwareApplication","name":"SocialNinja","applicationCategory":"BusinessApplication","operatingSystem":"Web, Android, iOS","offers":{"@type":"AggregateOffer","priceCurrency":"INR","lowPrice":"0","highPrice":"2499"}}</script>')

# ---------- features ----------
def split(color, eyebrow_col, eyebrow, h, p, ticks, art, flip=False):
    t = ''.join(f'<li>{x}</li>' for x in ticks)
    sid = re.sub(r'[^a-z0-9]+', '-', eyebrow.lower()).strip('-')
    return f'''<div class="split{' flip' if flip else ''}" id="{sid}">
  <div class="rv"><span class="eyebrow"><i style="background:{eyebrow_col}"></i>{eyebrow}</span><h2>{h}</h2><p class="lede">{p}</p><ul class="ticks">{t}</ul></div>
  <div class="split-art rv" style="background:{color}"><div class="inner">{art}</div></div>
</div>'''

planner_art = '''<div class="mock"><h4>December <small>9 posts planned</small></h4>
<div class="mini-cal" style="grid-auto-rows:30px">
<i></i><i class="p1"></i><i></i><i class="p2"></i><i class="p3"></i><i></i><i class="p4"></i>
<i class="p5"></i><i></i><i class="p1"></i><i class="p3"></i><i></i><i class="p2"></i><i></i>
<i></i><i class="p4"></i><i class="p1"></i><i></i><i class="p5"></i><i class="p3"></i><i class="p1"></i>
<i class="p2"></i><i></i><i class="p3"></i><i class="p1"></i><i></i><i class="p4"></i><i></i></div>
<div class="chip-row" style="margin-top:14px"><span class="chip">Best time: Fri 8 pm</span><span class="chip">Auto-resize for each app</span></div></div>'''
inbox_art = '''<div class="mock"><h4>Inbox <small>4 need a reply</small></h4>
<div class="mrow"><span class="sw" style="background:#E1306C"></span>Is Sunday brunch open for 8?<b style="font-size:12px;color:var(--red)">Booking</b></div>
<div class="mrow"><span class="sw" style="background:#1877F2"></span>Loved the paneer roll 🔥<b style="font-size:12px;color:#0B8A69">Happy</b></div>
<div class="mrow"><span class="sw" style="background:#34A853"></span>★★★★☆ Parking was hard<b style="font-size:12px;color:#8A5A00">Review</b></div>
<div class="mrow"><span class="sw" style="background:#0A66C2"></span>Do you cater office lunches?<b style="font-size:12px;color:var(--blue)">Lead</b></div></div>'''
results_art = '''<div class="mock"><h4>This month <small>vs last month</small></h4>
<svg viewBox="0 0 300 120" width="100%" height="130" aria-hidden="true"><path d="M0 100 C 40 95, 60 70, 100 74 S 160 40, 200 44 S 260 14, 300 10" fill="none" stroke="#FF4365" stroke-width="5" stroke-linecap="round"/><path d="M0 110 C 50 106, 90 96, 140 96 S 230 80, 300 70" fill="none" stroke="#3B5BFF" stroke-width="4" stroke-linecap="round" stroke-dasharray="2 10"/></svg>
<div class="chip-row"><span class="chip">Reach ▲ 18%</span><span class="chip">Followers ▲ 32%</span><span class="chip">Link taps ▲ 9%</span></div></div>'''
comp_art = '''<div class="mock"><h4>Followers gained <small>this month</small></h4>
<div class="mrow"><span class="sw" style="background:var(--red)"></span>You<b>+1.2k</b></div>
<div class="mrow"><span class="sw" style="background:var(--yellow)"></span>Cafe Bloom<b>+890</b></div>
<div class="mrow"><span class="sw" style="background:var(--jade)"></span>The Roll Co.<b>+660</b></div>
<div class="mrow"><span class="sw" style="background:var(--blue)"></span>Spice Lane<b>+410</b></div></div>'''
ai_art = '''<div class="ai-box" style="box-shadow:8px 8px 0 var(--ink)"><b style="font-size:13px;color:var(--ink-2)">Caption ideas · Friendly · Hinglish</b>
<p style="margin:10px 0 6px">☕ Monday ko thoda sweet banao. Our new hazelnut latte is here!</p><p style="margin-bottom:6px">Weekend plans? Our brunch has you covered 🥞</p><p class="typed" id="typed">Fresh batch just out of the oven. Come early!</p>
<div class="chips"><span>#MumbaiCafe</span><span>#BrunchTime</span><span>#AndheriEats</span></div></div>'''
report_art = '''<div class="report" style="transform:rotate(-2deg)"><div class="rh"><span>Monthly report · Bloom Cafe</span><span style="color:var(--red)">Your agency</span></div><div class="rb" style="height:110px"><i style="height:40%;background:var(--red)"></i><i style="height:60%;background:var(--yellow)"></i><i style="height:52%;background:var(--jade)"></i><i style="height:78%;background:var(--blue)"></i><i style="height:95%;background:var(--grape)"></i></div><div class="chip-row" style="margin-top:12px"><span class="chip">Sent on the 1st</span><span class="chip">PDF + link</span></div></div>'''
bio_art = '''<div class="bio" style="width:220px;box-shadow:8px 8px 0 var(--ink)"><div class="face"></div><b style="text-align:center;font-size:14px">@bloomcafe</b><span style="background:var(--red)">Order on WhatsApp</span><span style="background:var(--blue)">See the menu</span><span style="background:var(--jade)">Book a table</span><span style="background:var(--grape)">Winter offer</span></div>'''
team_art = '''<div class="mock"><h4>Waiting for approval <small>2 posts</small></h4>
<div class="mrow"><span class="sw" style="background:var(--grape)"></span>Diwali offer carousel<b style="font-size:12px;color:#8A5A00">With client</b></div>
<div class="mrow"><span class="sw" style="background:var(--jade)"></span>New menu Reel<b style="font-size:12px;color:#0B8A69">Approved ✓</b></div>
<div class="chip-row" style="margin-top:12px"><span class="chip">Aisha · Writer</span><span class="chip">Rohan · Designer</span><span class="chip">Client · Approver</span></div></div>'''

PRED_FEAT_ART = '''<div class="pt-card" style="box-shadow:8px 8px 0 var(--ink)"><svg viewBox="0 0 200 116" width="150" aria-hidden="true"><path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#EEEBF8" stroke-width="18" stroke-linecap="round"/><path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#FFC53D" stroke-width="18" stroke-linecap="round" stroke-dasharray="251.3" stroke-dashoffset="80"/><text x="100" y="90" text-anchor="middle" font-family="Bricolage Grotesque, Inter" font-weight="800" font-size="42" fill="#17123A">68</text></svg><ul><li><b>Likely reach</b>5k to 7k people</li><li><b>Make it better</b>Show the best moment in the first 3 seconds</li><li><b>Post next</b>Behind-the-scenes Reel, Wed 8 pm</li></ul></div>'''

AI_FEAT_ART = '''<div class="mini-chats" style="max-width:380px"><div class="mini-chat" style="--c:#10A37F"><span class="asst-ic" style="width:34px;height:34px;background:#10A37F"></span><span>"Schedule a Reel for Friday 8 pm"<small>ChatGPT · Scheduled ✓</small></span></div><div class="mini-chat" style="--c:#D97757"><span class="asst-ic" style="width:34px;height:34px;background:#D97757"></span><span>"How did last week go?"<small>Claude · Reach up 18%</small></span></div><div class="mini-chat" style="--c:#25D366"><span class="asst-ic" style="width:34px;height:34px;background:#25D366"></span><span>"post this tomorrow 7pm"<small>WhatsApp · Done! ✅</small></span></div></div>'''
feat_body = f'''<section class="page-hero with-ribbon">
  {RIBBON()}
  <div class="wrap rv"><span class="eyebrow"><i></i>Features</span>
  <h1>Everything you need to run social. Nothing you don't.</h1>
  <p class="lede">Eight tools that work together, so your posts, messages, numbers and reports finally live in one place.</p>
  <div class="cta"><a class="btn btn-main" href="signup.html">Start free {ARROW}</a><a class="btn btn-ghost" href="pricing.html">See pricing</a></div></div>
</section>
<section style="padding-top:20px"><div class="wrap">
{split('#FFE3E9', 'var(--red)', 'Planner', 'Plan a whole month in one afternoon.', 'Drag posts onto a colourful calendar. We post them at the right time, in the right size, on every channel.', ['Instagram, Facebook, LinkedIn, YouTube, X, TikTok, Pinterest, Threads and Google Business Profile', 'Best time to post, worked out from your own audience', 'Reuse your best posts with one tap'], planner_art)}
{split('#D5F7EC', 'var(--jade)', 'One inbox', 'Every comment, DM and review in one list.', 'Stop jumping between apps. Reply to Instagram DMs, Facebook comments and Google reviews from one place.', ['Tag messages as booking, lead or complaint', 'Saved replies for the questions you get every day', 'Assign a message to a teammate'], inbox_art, True)}
{split('#FFF1C7', 'var(--yellow)', 'Results', 'Numbers in plain words, with what to try next.', 'See your reach, followers, clicks and best posts. Every Monday we send a short summary to your email or WhatsApp.', ['Compare any two months side by side', 'Find your best post and best time to post', 'See which posts bring website visits'], results_art)}
{split('#E2E7FF', 'var(--blue)', 'Competitors', 'See what works for others in your area.', 'Add up to 5 competitors and watch their growth, top posts and posting times next to yours.', ['Followers gained and lost each month', 'Their most liked posts this week', 'Tips when they try something that works'], comp_art, True)}
{split('#EEE3FF', 'var(--grape)', 'Caption helper', 'Never stare at a blank caption again.', 'Get three caption ideas and hashtags in your own tone, in English, Hindi or Hinglish.', ['Pick a tone: friendly, funny or professional', 'Hashtags that fit your city and topic', 'Rewrite any caption shorter or longer'], ai_art)}
{split('#17123A', 'var(--yellow)', 'Client reports', 'Reports your clients actually read.', 'Branded PDF reports with your agency logo. Set them up once and they go out on the 1st of every month.', ['Your logo and colours, not ours', 'Pick the numbers each client cares about', 'Share as a PDF or a live link'], report_art, True)}
{split('#FFE9DA', 'var(--red)', 'Link in bio', 'One link that does the selling.', 'A simple page for your Instagram bio with your menu, WhatsApp, offers and bookings. See which button gets the most taps.', ['Ready in 2 minutes, no design skills needed', 'WhatsApp, call and map buttons', 'Tap counts for every button'], bio_art)}
{split('#FFF1C7', 'var(--yellow)', 'Predictions', 'Know how a post will do before you post it.', 'SocialNinja learns from your past posts. It predicts how each video will perform, tells you what to post next and keeps your full history.', ['A score out of 100 and a likely reach for every post', 'What to post next, with the best day and time', 'Fresh ideas and every month of history, compared year on year'], PRED_FEAT_ART)}
<div class="center-cta rv" style="margin-top:-20px"><a class="btn btn-ghost" href="predict.html">Try the predictor</a></div>
{split('#17123A', 'var(--grape)', 'AI and WhatsApp', 'Just ask. SocialNinja does the rest.', 'Connect ChatGPT, Claude or Gemini with our MCP connector, or message us on WhatsApp. Schedule posts, read results and reply to customers in plain words.', ['Works with ChatGPT, Claude and Gemini', 'Send a photo on WhatsApp and say when to post it', 'Nothing goes live without your OK, unless you allow it'], AI_FEAT_ART, True)}
<div class="center-cta rv" style="margin-top:-20px"><a class="btn btn-ghost" href="ai-assistants.html">See AI and WhatsApp</a></div>
{split('#D5F7EC', 'var(--jade)', 'Teams and approvals', 'Your team writes. Your client says yes.', 'Invite writers, designers and clients. Posts wait for a thumbs-up before they go live.', ['Set who can post, edit or only view', 'Clients approve from a link, no login needed', 'Comments on every post'], team_art, True)}
</div></section>
{cta_band()}'''
page('features.html', 'Features · SocialNinja', 'Planner, one inbox, results, competitor tracking, caption helper, client reports, link in bio and team approvals. Everything you need to run social media in one place.', 'features.html', feat_body)

# ---------- pricing ----------
pi = src.index('<section id="pricing"'); pj = src.index('</section>', pi) + 10
pricing_sec = src[pi:pj]
for a, b in [('<a class="btn btn-ghost" href="#">Start free</a>', '<a class="btn btn-ghost" href="signup.html">Start free</a>'),
             ('<a class="btn btn-main" href="#">Try Green free for 14 days</a>', '<a class="btn btn-main" href="signup.html?plan=green">Try Green free for 14 days</a>'),
             ('<a class="btn btn-ghost" href="#">Try Black free for 14 days</a>', '<a class="btn btn-ghost" href="signup.html?plan=black">Try Black free for 14 days</a>'),
             ('<h2 class="rv">Pick your belt.</h2>', '<span class="eyebrow rv"><i style="background:var(--jade)"></i>Pricing</span><h1 class="rv" style="font-size:clamp(42px,6vw,76px);font-weight:800;margin-top:16px">Pick your belt.</h1>'),
             ('style="padding-top:40px"', 'style="padding-top:70px"')]:
    pricing_sec = pricing_sec.replace(a, b)
Y = '<span class="yes" aria-label="Included">✓</span>'; N = '<span class="no" aria-label="Not included">–</span>'
rows = [('grp', 'Posting'), ('3', '10', 'Up to 50', 'Social accounts'), ('30 a month', 'Unlimited', 'Unlimited', 'Scheduled posts'),
        (Y, Y, Y, 'Calendar and drag-and-drop'), (N, Y, Y, 'Best time to post'), (N, Y, Y, 'Caption helper'), (N, Y, Y, 'Bulk upload from a spreadsheet'),
        ('grp', 'Replies'), (N, Y, Y, 'One inbox for comments, DMs and reviews'), (N, Y, Y, 'Saved replies'), (N, N, Y, 'Assign messages to teammates'),
        ('grp', 'Results'), ('30 days', 'All time', 'All time', 'History'), (N, '5', '20', 'Competitors tracked'), (N, N, Y, 'Meta and Google ads results'),
        ('grp', 'Teams and clients'), ('1', '2', 'Unlimited', 'Team members'), (N, N, Y, 'Client approvals'), (N, N, Y, 'Reports with your own logo'), (N, N, '10', 'Brands'),
        ('grp', 'AI predictions'), ('3 a month', 'Unlimited', 'Unlimited', 'Predict how a post will do'), (N, Y, Y, 'What to post next, every Monday'), (N, Y, Y, 'Idea generator'), (N, Y, Y, 'Compare any year with the last'),
        ('grp', 'AI and WhatsApp'), ('Alerts', 'Post, reply, results', 'Everything', 'WhatsApp'), (N, Y, Y, 'ChatGPT, Claude and Gemini connector (MCP)'), (N, N, Y, 'Approve posts and send reports by chat'),
        ('grp', 'Help'), ('Email', 'WhatsApp', 'Priority WhatsApp', 'Support'), (N, Y, Y, 'Free move from another tool')]
trs = ''
for r in rows:
    if r[0] == 'grp': trs += f'<tr class="grp"><td colspan="4">{r[1]}</td></tr>'
    else: trs += f'<tr><td>{r[3]}</td><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td></tr>'
price_body = pricing_sec + f'''
<section style="padding-top:10px"><div class="wrap">
  <h2 class="rv">Compare every plan.</h2>
  <div class="table-wrap rv"><table class="cmp"><caption class="skip">Plan comparison</caption><thead><tr><th scope="col">What you get</th><th scope="col">White</th><th scope="col">Green</th><th scope="col">Black</th></tr></thead><tbody>{trs}</tbody></table></div>
</div></section>
<section id="faq" style="padding-top:20px">
  <div class="wrap faq-grid">
    <div class="rv"><h2>Billing questions.</h2><p class="lede" style="margin-top:16px">Still unsure? <a class="link" href="contact.html">Talk to us</a>, we'll help you pick.</p></div>
    <div class="rv">
      <details open><summary>Do I need a card for the free trial?</summary><p>No. Try Green or Black free for 14 days. We'll ask for payment only if you decide to stay.</p></details>
      <details><summary>Can I pay by UPI?</summary><p>Yes. Pay by UPI, card or net banking. Yearly plans can also pay by bank transfer.</p></details>
      <details><summary>Will I get a GST invoice?</summary><p>Yes. Add your GST number in settings and every invoice will include it.</p></details>
      <details><summary>Can I change plans later?</summary><p>Move up or down any time. We adjust your next bill for the days you've already paid for.</p></details>
      <details><summary>What happens if I cancel?</summary><p>You keep your plan until the end of the billing period, then move to the free white belt. Your data stays, and you can download it any time.</p></details>
    </div>
  </div>
</section>
{cta_band('Start on the white belt. It is free forever.', 'Upgrade only when you need more.')}'''
page('pricing.html', 'Pricing · SocialNinja', 'Simple rupee pricing with GST invoices. Free forever for 3 accounts. Green belt ₹799 a month for businesses, Black belt ₹2,499 a month for agencies.', 'pricing.html', price_body)

# ---------- agencies ----------
ag_switch = '''<div class="mock" style="max-width:420px"><h4>Your clients <small>10 brands</small></h4>
<div class="mrow"><span class="sw" style="background:var(--red)"></span>Bloom Cafe<b style="font-size:12px;color:#0B8A69">12 posts ready</b></div>
<div class="mrow"><span class="sw" style="background:var(--yellow)"></span>Dr. Mehta Dental<b style="font-size:12px;color:#8A5A00">2 to approve</b></div>
<div class="mrow"><span class="sw" style="background:var(--jade)"></span>FitZone Gym<b style="font-size:12px;color:#0B8A69">Report sent</b></div>
<div class="mrow"><span class="sw" style="background:var(--blue)"></span>Urban Threads<b style="font-size:12px;color:var(--red)">3 new DMs</b></div>
<div class="mrow"><span class="sw" style="background:var(--grape)"></span>Sharma Realty<b style="font-size:12px;color:#0B8A69">8 posts ready</b></div></div>'''
ag_body = f'''<section class="page-hero with-ribbon">
  {RIBBON()}
  <div class="wrap rv"><span class="eyebrow"><i style="background:var(--grape)"></i>For agencies and freelancers</span>
  <h1>Run every client from one screen.</h1>
  <p class="lede">Switch between brands in one click, get posts approved without chasing on WhatsApp, and send reports with your own logo. One rupee price, not per-seat dollars.</p>
  <div class="cta"><a class="btn btn-main" href="signup.html?plan=black">Try Black belt free for 14 days {ARROW}</a><a class="btn btn-ghost" href="contact.html">Book a demo</a></div></div>
</section>
<section style="padding-top:20px"><div class="wrap">
{split('#EEE3FF', 'var(--grape)', 'Client workspaces', 'Every client in its own neat box.', 'Each brand gets its own calendar, inbox, results and team. Nothing gets posted to the wrong account.', ['Up to 10 brands and 50 accounts on Black belt', 'Switch brands in one click', 'Add more brands any time'], ag_switch)}
{split('#D5F7EC', 'var(--jade)', 'Approvals', 'Clients approve from a link. No login, no chasing.', 'Send a week of posts as one link. Your client taps approve or leaves a comment on the post itself.', ['Reminders if a client forgets', 'A record of who approved what and when', 'Approved posts go live on time automatically'], team_art, True)}
{split('#17123A', 'var(--yellow)', 'White-label reports', 'Reports with your logo, sent on the 1st.', 'Pick the numbers each client cares about. We build the PDF and email it for you every month.', ['Your logo, colours and domain', 'Notes from you at the top of each report', 'Live link version for clients who prefer it'], report_art)}
</div></section>
<section class="steps"><div class="wrap">
  <div class="sec-head rv"><h2>Partner programme: earn while you grow.</h2><p class="lede">Recommend SocialNinja to your clients and earn 20% of what they pay, every month, for as long as they stay.</p></div>
  <div class="step-grid">
    <div class="step rv"><div class="n" style="background:var(--red)">1</div><h3>Apply in 2 minutes</h3><p>Tell us about your agency. We reply within one working day.</p></div>
    <div class="step rv" style="transition-delay:.1s"><div class="n" style="background:var(--blue)">2</div><h3>Share your link</h3><p>Your clients get an extra month free when they join with your link.</p></div>
    <div class="step rv" style="transition-delay:.2s"><div class="n" style="background:var(--jade)">3</div><h3>Get paid monthly</h3><p>20% of every payment, straight to your bank account on the 5th.</p></div>
  </div>
</div></section>
{cta_band('Bring your first 3 clients across free.', 'We move their accounts and scheduled posts for you.')}'''
page('agencies.html', 'For agencies · SocialNinja', 'Client workspaces, approvals by link, white-label reports and a 20% partner programme. SocialNinja for agencies and freelancers, priced in rupees.', 'agencies.html', ag_body)

# ---------- switching tools ----------
si = src.index('<section id="switch">'); sj = src.index('</section>', si) + 10
sw_sec = src[si:sj].replace('<h2>Moving from another tool? Bring everything with you.</h2>', '<span class="eyebrow"><i style="background:var(--jade)"></i>Free move</span><h1 style="font-size:clamp(40px,5.4vw,66px);font-weight:800;margin-top:14px">Moving from another tool? Bring everything with you.</h1>')
cmp2 = [('Prices in rupees with GST invoice', Y), ('Help on WhatsApp in English and Hindi', Y), ('Hindi and Hinglish caption ideas', Y),
        ('Google Business Profile posts in the same calendar', Y), ('Client approvals by link, no login', Y), ('Reports with your own logo', Y),
        ('Free move of your accounts and scheduled posts', Y), ('Free plan, forever', Y)]
cmp2_rows = ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in cmp2)
sw_body = sw_sec.replace('<section id="switch">', '<section id="switch" style="padding-top:70px">') + f'''
<section style="padding-top:10px"><div class="wrap">
  <div class="sec-head rv"><h2>Why people switch to SocialNinja.</h2><p class="lede">Metricool, Buffer and Hootsuite are good tools. If you work in India, here's what you get with us.</p></div>
  <div class="table-wrap rv" style="max-width:760px"><table class="cmp" style="min-width:0"><thead><tr><th scope="col">With SocialNinja you get</th><th scope="col">Included</th></tr></thead><tbody>{cmp2_rows}</tbody></table></div>
</div></section>
<section class="steps"><div class="wrap">
  <div class="sec-head rv"><h2>How the free move works.</h2></div>
  <div class="step-grid">
    <div class="step rv"><div class="n" style="background:var(--red)">1</div><h3>Tell us your old tool</h3><p>Pick it from the list when you sign up, or message us on WhatsApp.</p><span class="time">2 minutes</span></div>
    <div class="step rv" style="transition-delay:.1s"><div class="n" style="background:var(--blue)">2</div><h3>Export your queue</h3><p>We send you a simple guide. Most tools let you download a file in one click.</p><span class="time">5 minutes</span></div>
    <div class="step rv" style="transition-delay:.2s"><div class="n" style="background:var(--jade)">3</div><h3>We do the rest</h3><p>Your scheduled posts appear in your SocialNinja calendar, with dates and images.</p><span class="time">Same day</span></div>
  </div>
</div></section>
{cta_band('Switch this week, free.', 'Our team moves everything across for you.')}'''
page('switch.html', 'Switching from Metricool, Buffer or Hootsuite · SocialNinja', 'Looking for a Metricool, Buffer or Hootsuite alternative? SocialNinja moves your accounts and scheduled posts across for free, with rupee pricing and WhatsApp help.', 'switch.html', sw_body)

# ---------- blog ----------
posts = [('Instagram', 'linear-gradient(135deg,#FF4365,#8A4DFF)', 'How to plan a month of Instagram posts in one afternoon', 'A simple weekly rhythm any small business can follow.', '6 min read', True),
         ('Google', 'linear-gradient(135deg,#12C99B,#3B5BFF)', 'Google Business Profile posts: the free trick most shops ignore', 'Why posting weekly on Google helps people find you nearby.', '5 min read', False),
         ('Agencies', 'linear-gradient(135deg,#17123A,#8A4DFF)', 'The client report template that stops "so what did you do?"', 'What to put in a monthly report and what to leave out.', '7 min read', False),
         ('Instagram', 'linear-gradient(135deg,#FFC53D,#FF4365)', '30 Reel ideas for restaurants and cafes', 'Behind the scenes, staff picks, and more ideas you can film today.', '8 min read', False),
         ('LinkedIn', 'linear-gradient(135deg,#3B5BFF,#12C99B)', 'Founder posts on LinkedIn: a beginner\'s guide', 'How to write posts people actually finish reading.', '6 min read', False),
         ('Agencies', 'linear-gradient(135deg,#8A4DFF,#FF4365)', 'How to get client approvals without chasing on WhatsApp', 'A calmer way to get a yes before posts go live.', '4 min read', False),
         ('Google', 'linear-gradient(135deg,#FF4365,#FFC53D)', 'How to reply to bad Google reviews (with examples)', 'Short, kind replies that win back trust.', '5 min read', False)]
cards = ''
for i, (cat, bg, t, d, rt, live) in enumerate(posts):
    feat = ' featured' if i == 0 else ''
    tag = 'a' if live else 'article'
    href = ' href="blog-post.html"' if live else ''
    meta = f'<span>{rt}</span>' + ('' if live else '<span class="soon">Coming soon</span>')
    cards += f'<{tag} class="post{feat} rv" data-cat="{cat}"{href}><div class="cover" style="background:{bg}">{cat}</div><div class="body"><span class="cat">{cat}</span><h3>{t}</h3><p>{d}</p><div class="meta">{meta}</div></div></{tag}>'
cats = ['All', 'Instagram', 'Google', 'LinkedIn', 'Agencies']
fbtn = ''.join(f'<button type="button" aria-pressed="{"true" if c == "All" else "false"}" data-filter="{c}">{c}</button>' for c in cats)
blog_body = f'''<section class="page-hero" style="padding-bottom:20px">
  <div class="wrap rv"><span class="eyebrow"><i style="background:var(--yellow)"></i>The SocialNinja blog</span>
  <h1>Simple social media advice for busy people.</h1>
  <p class="lede">Short, practical guides for business owners, creators and agencies. No jargon.</p>
  <div class="filters" role="group" aria-label="Filter articles">{fbtn}</div></div>
</section>
<section style="padding-top:0"><div class="wrap"><div class="posts" id="posts">{cards}</div></div></section>
{cta_band('Put these tips to work.', 'Plan your month in SocialNinja, free.')}'''
page('blog.html', 'Blog · SocialNinja', 'Simple social media advice for business owners, creators and agencies: Instagram, Google Business Profile, LinkedIn and client reporting.', 'blog.html', blog_body)

art_body = f'''<section class="page-hero" style="padding-bottom:10px">
  <div class="wrap rv"><a class="eyebrow" href="blog.html" style="text-decoration:none">← Back to the blog</a>
  <h1 style="max-width:20ch">How to plan a month of Instagram posts in one afternoon</h1>
  <div class="byline"><i aria-hidden="true"></i><span>SocialNinja team · 6 min read</span></div></div>
</section>
<section style="padding-top:20px"><div class="wrap"><article class="article">
<p>Most small businesses post when they remember. That usually means a burst of posts, then silence for two weeks. The fix isn't more time. It's one focused afternoon a month.</p>
<h2>Step 1: pick four themes</h2>
<p>Choose four things you can always talk about. For a cafe that might be:</p>
<ul><li><b>The food</b>: new dishes, close-ups, specials</li><li><b>The people</b>: staff, regulars (with permission), suppliers</li><li><b>Behind the scenes</b>: prep, deliveries, opening up</li><li><b>Offers</b>: weekday deals, festivals, events</li></ul>
<p>Give each theme one day of the week. Now you never have to ask "what should I post?"</p>
<h2>Step 2: shoot in one go</h2>
<p>Spend an hour taking photos and short clips for all four themes. Shoot in good light, near a window, and film everything both vertical and square.</p>
<div class="callout"><b>Tip:</b> film every clip for at least 10 seconds. You can always cut it shorter, but you can't make it longer.</div>
<h2>Step 3: write captions in a batch</h2>
<p>Write all your captions in one sitting. Keep them short, ask a question at the end, and add a clear next step like "Order on WhatsApp" or "Book a table, link in bio".</p>
<h2>Step 4: schedule and forget</h2>
<p>Drop everything onto your calendar. In SocialNinja you can drag posts onto days, and we'll suggest the best time based on when your followers are online.</p>
<h2>Step 5: check once a week</h2>
<p>Every Monday, look at one thing: which post did best last week? Make more like that. Over a few months, this one habit does more than any trick.</p>
</article></div></section>
{cta_band('Try the one-afternoon plan.', 'SocialNinja is free for 3 accounts.')}'''
page('blog-post.html', 'How to plan a month of Instagram posts in one afternoon · SocialNinja', 'A simple five-step method any small business can use to plan a month of Instagram posts in one afternoon.', 'blog.html', art_body,
     '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article","headline":"How to plan a month of Instagram posts in one afternoon","author":{"@type":"Organization","name":"SocialNinja"}}</script>')

# ---------- about ----------
about_body = f'''<section class="page-hero with-ribbon">
  {RIBBON()}
  <div class="wrap rv"><span class="eyebrow"><i style="background:var(--blue)"></i>About us</span>
  <h1>Social media should feel calm, not chaotic.</h1>
  <p class="lede">We build SocialNinja for the people who run a business and its Instagram at the same time.</p></div>
</section>
<section style="padding-top:20px"><div class="wrap story">
  <div class="rv"><h2>Why we built it.</h2></div>
  <div class="rv">
    <p>Most social media tools are built for big marketing teams. They're priced in dollars, packed with features nobody uses, and their help desk is in another time zone.</p>
    <p>Meanwhile, the cafe owner, the dentist, the boutique and the two-person agency are doing social media on their phone between customers. We built SocialNinja for them: bright, simple, priced in rupees, with real people to talk to on WhatsApp.</p>
  </div>
</div></section>
<section style="padding-top:0"><div class="wrap">
  <h2 class="rv">What we care about.</h2>
  <div class="values">
    <div class="value rv" style="background:#FFE3E9"><div class="ico">😌</div><h3>Calm over clever</h3><p>If a feature makes things more confusing, it doesn't ship.</p></div>
    <div class="value rv" style="background:#D5F7EC;transition-delay:.1s"><div class="ico">🤝</div><h3>Real help, fast</h3><p>A real person on WhatsApp, in your language, usually within the hour.</p></div>
    <div class="value rv" style="background:#FFF1C7;transition-delay:.2s"><div class="ico">₹</div><h3>Fair prices</h3><p>Rupee pricing that a small business can say yes to without a meeting.</p></div>
  </div>
</div></section>
{cta_band('Come and say hello.', 'We love hearing what you are building.')}'''
page('about.html', 'About · SocialNinja', 'SocialNinja builds a calm, colourful social media tool for small businesses, creators and agencies in India.', '', about_body)

# ---------- contact ----------
WA = '<svg width="28" height="28" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#25D366"/><path d="M16 7.5a8.4 8.4 0 00-7.2 12.8L7.6 24.5l4.3-1.1A8.4 8.4 0 1016 7.5zm4.9 11.9c-.2.6-1.2 1.2-1.7 1.2-.4.1-1 .1-1.6-.1-.4-.1-.9-.3-1.5-.6-2.6-1.1-4.3-3.8-4.4-4-.1-.2-1.1-1.4-1.1-2.7s.7-1.9.9-2.2c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.6 1.9 1.1 1 2 1.3 2.3 1.4.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.8.9c.3.1.4.2.5.3.1.2.1.6-.1 1.1z" fill="#fff"/></svg>'
contact_body = f'''<section class="page-hero" style="padding-bottom:30px">
  <div class="wrap rv"><span class="eyebrow"><i style="background:var(--jade)"></i>Contact</span>
  <h1>Talk to a real person.</h1>
  <p class="lede">Questions, a demo for your agency, or help moving from another tool. We usually reply within an hour on working days.</p></div>
</section>
<section style="padding-top:10px"><div class="wrap contact-grid">
  <div class="form-card rv">
    <form id="contact-form" novalidate>
      <div class="two">
        <div class="field"><label for="c-name">Your name</label><input class="input" id="c-name" name="name" autocomplete="name" required><span class="err" id="c-name-err"></span></div>
        <div class="field"><label for="c-email">Email</label><input class="input" id="c-email" name="email" type="email" autocomplete="email" required><span class="err" id="c-email-err"></span></div>
      </div>
      <div class="field"><label for="c-topic">What's it about?</label><select class="input" id="c-topic" name="topic"><option>A question about SocialNinja</option><option>Book a demo for my agency</option><option>Help moving from another tool</option><option>Billing</option><option>Something else</option></select></div>
      <div class="field"><label for="c-msg">Message</label><textarea class="input" id="c-msg" name="message" required></textarea><span class="err" id="c-msg-err"></span></div>
      <button class="btn btn-main btn-block" type="submit">Send message</button>
    </form>
    <div class="form-ok" id="contact-ok" role="status"><div class="big">{'<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'}</div><h3>Message sent</h3><p class="lede" style="margin:0 auto">Thanks! We'll reply to your email soon. For anything urgent, message us on WhatsApp.</p></div>
  </div>
  <div class="ways">
    <a class="way rv" style="background:#D5F7EC" href="https://wa.me/" target="_blank" rel="noopener"><span class="ic">{WA}</span><span><b>WhatsApp</b><span>Fastest. Mon to Sat, 9 am to 8 pm</span></span></a>
    <a class="way rv" style="background:#E2E7FF" href="mailto:hello@socialninja.app"><span class="ic"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#3B5BFF" stroke-width="2.2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg></span><span><b>hello@socialninja.app</b><span>We reply within one working day</span></span></a>
    <a class="way rv" style="background:#FFF1C7" href="blog.html"><span class="ic"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#C98A00" stroke-width="2.2" stroke-linecap="round"><path d="M4 19V5a2 2 0 012-2h12v18H6a2 2 0 01-2-2zM8 7h6M8 11h6"/></svg></span><span><b>Guides and tips</b><span>Answers to common questions</span></span></a>
  </div>
</div></section>'''
page('contact.html', 'Contact · SocialNinja', 'Talk to the SocialNinja team on WhatsApp or email. Questions, agency demos and free moves from other tools.', '', contact_body)

# ---------- legal ----------
def legal(fname, title, sections):
    secs = ''.join(f'<h2>{h}</h2><p>{p}</p>' for h, p in sections)
    body = f'''<section class="page-hero" style="padding-bottom:10px"><div class="wrap"><h1>{title}</h1><p class="lede">Last updated: December 2026</p></div></section>
<section style="padding-top:10px"><div class="wrap legal"><p class="draft">Draft for review. This text is a placeholder and must be checked by a lawyer before launch.</p>{secs}</div></section>'''
    page(fname, f'{title} · SocialNinja', f'SocialNinja {title.lower()}.', '', body)
legal('privacy.html', 'Privacy policy', [('What we collect', 'Your name, email, business details and the social accounts you choose to connect. We also collect basic usage data to improve the product.'),
      ('How we use it', 'To run your account, publish the posts you schedule, show your results, send you service emails and give you support.'),
      ('Connected accounts', 'We connect through the official platform connections. We never see or store your social media passwords. You can disconnect any account at any time.'),
      ('Sharing', 'We do not sell your data. We share it only with the services we need to run SocialNinja, such as hosting and payments.'),
      ('Your choices', 'You can download or delete your data at any time from settings, or by writing to us.')])
legal('terms.html', 'Terms of service', [('Using SocialNinja', 'You must follow the rules of each social platform you connect, and you are responsible for what you post.'),
      ('Plans and billing', 'Paid plans renew monthly or yearly until you cancel. Prices include GST. You can cancel any time from settings.'),
      ('Free plan', 'The white belt plan is free with the limits shown on the pricing page. We may change the limits with notice.'),
      ('Ending your account', 'You can close your account any time. We may suspend accounts that break these terms or the law.'),
      ('Contact', 'Questions about these terms? Write to hello@socialninja.app.')])

# ---------- auth pages ----------
G = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 12.2c0-.7-.1-1.4-.2-2H12v3.9h5.6a4.8 4.8 0 01-2.1 3.1v2.6h3.4c2-1.8 3.1-4.5 3.1-7.6z" fill="#4285F4"/><path d="M12 22.5c2.8 0 5.2-.9 6.9-2.5l-3.4-2.6c-.9.6-2.1 1-3.5 1-2.7 0-5-1.8-5.8-4.3H2.7v2.7A10.5 10.5 0 0012 22.5z" fill="#34A853"/><path d="M6.2 14.1a6.3 6.3 0 010-4.1V7.3H2.7a10.5 10.5 0 000 9.5z" fill="#FBBC05"/><path d="M12 5.6c1.5 0 2.9.5 4 1.6l3-3A10.5 10.5 0 002.7 7.3L6.2 10C7 7.4 9.3 5.6 12 5.6z" fill="#EA4335"/></svg>'
FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#1877F2"/><path d="M13.2 19.5v-6h2l.3-2.4h-2.3V9.6c0-.7.2-1.2 1.2-1.2h1.3V6.3c-.2 0-1-.1-1.9-.1-1.9 0-3.1 1.1-3.1 3.2v1.7H8.6v2.4h2.1v6z" fill="#fff"/></svg>'

def auth_page(fname, title, desc, form_html, art_h, art_p, cards):
    cs = ''.join(f'<div class="card-s" style="--c:{c}"><i style="background:{c}"></i><span>{a}<small>{b}</small></span></div>' for a, b, c in cards)
    html = head(title, desc, '<meta name="robots" content="noindex">') + f'''<body>
{symbol}
<main class="auth" id="main">
  <div class="auth-form">
    {LOGO}
    <div class="auth-box">{form_html}</div>
    <div class="auth-foot"><a href="index.html">← Back to website</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="contact.html">Help</a></div>
  </div>
  <aside class="auth-art" aria-hidden="true">
    {RIBBON()}
    <h2>{art_h}</h2><p>{art_p}</p>
    <div class="floaty">{cs}</div>
  </aside>
</main>
<script src="js/site.js"></script>
</body>
</html>
'''
    open(f'{OUT}/{fname}', 'w', encoding='utf-8').write(html)

login_form = f'''<h1>Welcome back</h1>
<p class="sub">New to SocialNinja? <a href="signup.html">Create a free account</a></p>
<div class="social-btns"><button class="sbtn" type="button" data-demo>{G}Google</button><button class="sbtn" type="button" data-demo>{FB}Facebook</button></div>
<div class="or">or log in with email</div>
<form id="login-form" novalidate>
  <div class="field"><label for="l-email">Email</label><input class="input" id="l-email" type="email" autocomplete="email" required placeholder="you@business.com"><span class="err" id="l-email-err"></span></div>
  <div class="field"><div class="row-between"><label for="l-pw">Password</label><a class="link" href="forgot-password.html" style="font-size:14px">Forgot password?</a></div>
    <div class="pw"><input class="input" id="l-pw" type="password" autocomplete="current-password" required><button type="button" class="show-pw" aria-controls="l-pw" aria-pressed="false">Show</button></div><span class="err" id="l-pw-err"></span></div>
  <label class="check"><input type="checkbox" checked> Keep me logged in on this device</label>
  <button class="btn btn-main btn-block" type="submit">Log in</button>
</form>'''
auth_page('login.html', 'Log in · SocialNinja', 'Log in to your SocialNinja account.', login_form,
          'Your week is already planned.', 'Pick up where you left off: 9 posts ready, 3 new messages and a fresh weekly summary.',
          [('Reel published to Instagram', 'Today, 7:00 pm', 'var(--jade)'), ('3 new messages', 'Instagram, Google, LinkedIn', 'var(--red)'), ('Weekly summary is ready', 'Reach up 18% this week', 'var(--yellow)')])

signup_form = f'''<h1>Start free</h1>
<p class="sub">Already have an account? <a href="login.html">Log in</a></p>
<div class="social-btns"><button class="sbtn" type="button" data-demo>{G}Google</button><button class="sbtn" type="button" data-demo>{FB}Facebook</button></div>
<div class="or">or sign up with email</div>
<form id="signup-form" novalidate>
  <fieldset class="field" style="border:0"><legend style="font-weight:600;font-size:14.5px;margin-bottom:7px">I'm using SocialNinja for</legend>
    <div class="types">
      <label><input type="radio" name="type" value="business" checked><span><i style="background:#FFE3E9">🏪</i>My business</span></label>
      <label><input type="radio" name="type" value="creator"><span><i style="background:#FFF1C7">🎬</i>Me, a creator</span></label>
      <label><input type="radio" name="type" value="agency"><span><i style="background:#EEE3FF">💼</i>My clients</span></label>
    </div></fieldset>
  <div class="field"><label for="s-name">Your name</label><input class="input" id="s-name" autocomplete="name" required><span class="err" id="s-name-err"></span></div>
  <div class="field"><label for="s-email">Work email</label><input class="input" id="s-email" type="email" autocomplete="email" required placeholder="you@business.com"><span class="err" id="s-email-err"></span></div>
  <div class="field"><label for="s-pw">Password</label>
    <div class="pw"><input class="input" id="s-pw" type="password" autocomplete="new-password" required aria-describedby="s-pw-hint"><button type="button" class="show-pw" aria-controls="s-pw" aria-pressed="false">Show</button></div>
    <div class="meter" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
    <span class="hint" id="s-pw-hint">At least 8 characters. A number or symbol makes it stronger.</span><span class="err" id="s-pw-err"></span></div>
  <label class="check"><input type="checkbox" id="s-terms" required> <span>I agree to the <a class="link" href="terms.html">terms</a> and <a class="link" href="privacy.html">privacy policy</a></span></label>
  <span class="err" id="s-terms-err" style="display:block;margin:-10px 0 14px"></span>
  <button class="btn btn-main btn-block" type="submit" id="s-submit">Create my free account</button>
  <p class="hint" style="text-align:center;margin-top:12px;font-size:13px;color:var(--ink-2)" id="plan-note">Free forever for 3 accounts. No card needed.</p>
</form>'''
auth_page('signup.html', 'Start free · SocialNinja', 'Create your free SocialNinja account. Free forever for 3 social accounts, no card needed.', signup_form,
          'A month of posts, sorted in one afternoon.', 'Join free in under a minute. Connect your accounts and plan your first week today.',
          [('Free forever for 3 accounts', 'Upgrade only when you need more', 'var(--jade)'), ('Help on WhatsApp', 'Real people, English and Hindi', 'var(--yellow)'), ('Free move from your old tool', 'We bring your posts across', 'var(--grape)')])

forgot_form = '''<h1>Reset your password</h1>
<p class="sub">Enter your email and we'll send you a link to set a new password.</p>
<form id="forgot-form" novalidate>
  <div class="field"><label for="f-email">Email</label><input class="input" id="f-email" type="email" autocomplete="email" required placeholder="you@business.com"><span class="err" id="f-email-err"></span></div>
  <button class="btn btn-main btn-block" type="submit">Send reset link</button>
</form>
<div class="form-ok" id="forgot-ok" role="status"><div class="big"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg></div><h3>Check your email</h3><p class="sub">If an account exists for <b id="f-sent"></b>, a reset link is on its way. It works for 30 minutes.</p></div>
<p style="margin-top:24px"><a class="link" href="login.html">← Back to log in</a></p>'''
auth_page('forgot-password.html', 'Reset password · SocialNinja', 'Reset your SocialNinja password.', forgot_form,
          'Happens to the best of us.', 'You will be back to planning posts in a minute.',
          [('Reset link sent', 'Check your inbox and spam folder', 'var(--blue)'), ('Works for 30 minutes', 'Then request a fresh one', 'var(--yellow)')])
# Appended to build_site.py: rebuilds index.html with links to every page.
# ---------- AI assistants + WhatsApp page (inserted into build_site.py) ----------
MCP_URL = 'https://mcp.socialninja.app/mcp'
COPY_ICON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 012-2h10"/></svg>'

def asst_icon(k, size=34):
    # simple generic tiles, not the companies' official logos
    tiles = {
        'chatgpt': ('#10A37F', '<path d="M12 4l2.2 5.8L20 12l-5.8 2.2L12 20l-2.2-5.8L4 12l5.8-2.2z" fill="#fff"/>'),
        'claude': ('#D97757', '<g stroke="#fff" stroke-width="2.4" stroke-linecap="round"><path d="M12 4v16M4 12h16M6.3 6.3l11.4 11.4M17.7 6.3L6.3 17.7"/></g>'),
        'gemini': ('linear-gradient(135deg,#4285F4,#9B72CB 60%,#D96570)', '<path d="M12 3c.6 4.7 4.3 8.4 9 9-4.7.6-8.4 4.3-9 9-.6-4.7-4.3-8.4-9-9 4.7-.6 8.4-4.3 9-9z" fill="#fff"/>'),
        'whatsapp': ('#25D366', '<path d="M12 4.2a7.8 7.8 0 00-6.7 11.9L4.2 19.8l3.8-1a7.8 7.8 0 104-14.6zm4.5 11c-.2.5-1.1 1-1.6 1.1-.4.1-.9.1-1.5-.1-.4-.1-.8-.3-1.4-.5-2.4-1-4-3.5-4.1-3.7-.1-.2-1-1.3-1-2.5s.6-1.8.9-2c.2-.3.5-.3.6-.3h.5c.1 0 .4 0 .5.4l.8 1.8c.1.2.1.3 0 .5l-.3.4-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.1 1.5 1.8 1 .9 1.8 1.2 2.1 1.3.3.1.4.1.6-.1l.7-.9c.2-.2.3-.2.6-.1l1.7.8c.2.1.4.2.4.3.1.2.1.6-.1 1z" fill="#fff"/>'),
    }
    bg, path = tiles[k]
    return f'<span class="asst-ic" style="width:{size}px;height:{size}px;background:{bg}" aria-hidden="true"><svg viewBox="0 0 24 24" width="{int(size*.6)}" height="{int(size*.6)}">{path}</svg></span>'

AI_CSS = '''
/* ===== AI assistants + WhatsApp ===== */
.asst-ic{display:inline-grid;place-items:center;border-radius:30%;flex:none}
.asst-row{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:26px}
.asst-pill{display:inline-flex;align-items:center;gap:9px;padding:7px 16px 7px 7px;border-radius:999px;background:#fff;border:1.5px solid var(--line);font-weight:600;font-size:15px}
.chat-demo{max-width:900px;margin:44px auto 0;border:2px solid var(--ink);border-radius:30px;background:#fff;box-shadow:12px 12px 0 var(--ink);overflow:hidden;text-align:left}
.cd-tabs{display:flex;gap:6px;padding:12px;border-bottom:1.5px solid var(--line);background:var(--soft);flex-wrap:wrap}
.cd-tabs button{display:flex;align-items:center;gap:8px;padding:7px 14px 7px 7px;border-radius:999px;font-weight:600;font-size:14.5px;color:var(--ink-2)}
.cd-tabs button[aria-selected="true"]{background:#fff;color:var(--ink);box-shadow:0 0 0 2px var(--ink)}
.cd-body{padding:26px;min-height:390px;display:flex;flex-direction:column;gap:14px;background:var(--cd-bg,#fff);transition:background .3s}
.cd-msg{max-width:78%;padding:12px 16px;border-radius:20px;font-size:15.5px;line-height:1.5;opacity:0;transform:translateY(10px);animation:fade .4s ease forwards}
.cd-msg.user{align-self:flex-end;background:var(--ink);color:#fff;border-bottom-right-radius:6px}
.cd-msg.bot{align-self:flex-start;background:var(--soft);border-bottom-left-radius:6px}
.cd-tool{align-self:flex-start;display:inline-flex;align-items:center;gap:8px;font-size:13px;font-weight:600;color:var(--ink-2);background:#fff;border:1.5px dashed #CFCAEB;border-radius:999px;padding:6px 12px;opacity:0;animation:fade .3s ease forwards}
.cd-tool i{width:8px;height:8px;border-radius:50%;background:var(--jade);animation:blink 1s steps(1) infinite}
.cd-card{margin-top:10px;background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:12px 14px;display:grid;grid-template-columns:48px 1fr;gap:12px;align-items:center}
.cd-card .th{width:48px;height:48px;border-radius:12px;background:linear-gradient(135deg,#FF4365,#8A4DFF)}
.cd-card b{display:block;font-size:14.5px}.cd-card small{color:var(--ink-2);font-size:13px}
.typing{align-self:flex-start;display:flex;gap:4px;padding:14px 16px;background:var(--soft);border-radius:20px}
.typing i{width:7px;height:7px;border-radius:50%;background:#A8A3C7;animation:bob2 1s infinite}
.typing i:nth-child(2){animation-delay:.15s}.typing i:nth-child(3){animation-delay:.3s}
@keyframes bob2{50%{transform:translateY(-5px)}}
.cd-input{display:flex;gap:10px;padding:14px 18px;border-top:1.5px solid var(--line);align-items:center;color:var(--ink-2);font-size:14.5px}
.cd-input span{flex:1;background:var(--soft);border-radius:999px;padding:11px 16px}
.cd-input button{padding:9px 16px;border-radius:999px;background:var(--ink);color:#fff;font-weight:600;font-size:14px}
.asks{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:40px}
.ask{border-radius:20px;padding:20px;font-size:16px;font-weight:600;position:relative;border:2px solid var(--ink);line-height:1.4}
.ask small{display:block;font-weight:500;color:var(--ink-2);font-size:13.5px;margin-top:8px}
.ask::before{content:"“";font:800 44px/1 var(--display);position:absolute;right:16px;top:8px;opacity:.25}
.connect-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:40px}
.conn{border:2px solid var(--ink);border-radius:26px;padding:26px;background:#fff;display:flex;flex-direction:column}
.conn header{display:flex;align-items:center;gap:12px;margin-bottom:16px}
.conn h3{font-size:24px}
.conn ol{padding-left:20px;display:grid;gap:8px;font-size:15px;color:#2C2752;margin-bottom:18px}
.conn .note{font-size:13px;color:var(--ink-2);margin-top:auto}
.url-box{display:flex;align-items:center;gap:8px;background:var(--ink);color:#fff;border-radius:14px;padding:10px 10px 10px 16px;font:600 14.5px ui-monospace,SFMono-Regular,Consolas,monospace;margin:30px auto 0;max-width:560px}
.url-box code{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.url-box button{display:inline-flex;align-items:center;gap:6px;background:#fff;color:var(--ink);border-radius:10px;padding:8px 12px;font:700 13.5px var(--body)}
.wa-sec{display:grid;grid-template-columns:1fr 380px;gap:60px;align-items:center}
.phone-wa{width:100%;max-width:360px;margin-inline:auto;border:10px solid var(--ink);border-radius:44px;overflow:hidden;background:#EFE7DD;box-shadow:14px 14px 0 #25D366}
.wa-top{background:#075E54;color:#fff;display:flex;align-items:center;gap:10px;padding:14px 14px 12px}
.wa-top b{display:block;font-size:15px}.wa-top small{font-size:12px;opacity:.8}
.wa-top .av{width:36px;height:36px;border-radius:50%;background:#fff;display:grid;place-items:center}
.wa-body{padding:14px 10px;display:flex;flex-direction:column;gap:8px;min-height:470px;background:#EFE7DD radial-gradient(rgba(0,0,0,.04) 1px,transparent 1px) 0 0/14px 14px}
.wa{max-width:84%;padding:8px 10px 6px;border-radius:12px;font-size:13.8px;line-height:1.4;box-shadow:0 1px 1px rgba(0,0,0,.08);opacity:0;animation:fade .35s ease forwards}
.wa.me{align-self:flex-end;background:#D9FDD3;border-top-right-radius:3px}
.wa.sn{align-self:flex-start;background:#fff;border-top-left-radius:3px}
.wa time{display:block;text-align:right;font-size:10.5px;color:#667781;margin-top:2px}
.wa .img{height:110px;border-radius:8px;margin-bottom:6px;background:radial-gradient(circle at 30% 30%,#FFC53D 0 16%,transparent 17%),linear-gradient(150deg,#FF4365,#8A4DFF)}
.wa .btns{display:grid;gap:4px;margin-top:6px}
.wa .btns span{display:block;text-align:center;color:#0B8A69;font-weight:600;border-top:1px solid #E9EDEF;padding-top:6px}
.cmds{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:24px}
.cmd{background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:14px}
.cmd code{display:block;font:600 14px ui-monospace,Consolas,monospace;color:#075E54;margin-bottom:4px}
.cmd span{font-size:13.5px;color:var(--ink-2)}
.tools-tbl td:first-child{font-weight:600}
.tools-tbl code{font:600 13px ui-monospace,Consolas,monospace;background:var(--soft);padding:3px 8px;border-radius:7px}
.safe{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:36px}
.safe div{border-radius:22px;padding:22px}
.safe b{display:block;font:800 19px var(--display);margin:12px 0 6px}
.safe p{font-size:14.5px;color:var(--ink-2)}
.ai-teaser{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center;background:var(--ink);color:#fff;border-radius:36px;padding:48px;position:relative;overflow:hidden}
.ai-teaser h2{font-size:clamp(30px,4vw,50px);margin:14px 0}
.ai-teaser p{color:#CFCBEA}
.ai-teaser .eyebrow{background:rgba(255,255,255,.1);color:#fff}
.ai-teaser .btn-main{background:#fff;color:var(--ink);box-shadow:0 5px 0 var(--yellow)}
.ai-teaser .btn-ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.5)}
.ai-teaser .btn-ghost:hover{background:rgba(255,255,255,.08)}
.mini-chats{display:grid;gap:12px}
.mini-chat{background:#fff;color:var(--ink);border-radius:18px;padding:12px 14px;display:grid;grid-template-columns:34px 1fr;gap:12px;align-items:center;font-size:14.5px;box-shadow:6px 6px 0 var(--c)}
.mini-chat:nth-child(2){margin-left:30px}.mini-chat:nth-child(4){margin-left:30px}
.mini-chat small{display:block;color:var(--ink-2);font-size:12.5px}
@media (max-width:1020px){.asks,.connect-grid{grid-template-columns:1fr 1fr}.wa-sec,.ai-teaser{grid-template-columns:1fr}.safe{grid-template-columns:1fr 1fr}.ai-teaser{padding:32px}}
@media (max-width:640px){.asks,.connect-grid,.cmds,.safe{grid-template-columns:1fr}.cd-body{padding:16px;min-height:430px}.cd-msg{max-width:92%}.mini-chat:nth-child(2),.mini-chat:nth-child(4){margin-left:0}}
'''
with open(OUT + '/css/site.css', 'a', encoding='utf-8') as fh:
    fh.write(AI_CSS)

asks = [('#FFE3E9', 'Schedule a Reel for Friday 8 pm on Instagram and Facebook about our winter menu.', 'Plans and schedules the post'),
        ('#D5F7EC', 'How did my posts do last week? What should I post more of?', 'Reads your results and suggests next steps'),
        ('#FFF1C7', 'Show me unanswered DMs and draft friendly replies.', 'Pulls your inbox and writes drafts for you to approve'),
        ('#E2E7FF', 'Write 10 captions for Diwali and put them in next week as drafts.', 'Fills your calendar with drafts'),
        ('#EEE3FF', 'Make the November report for Bloom Cafe and email it to the client.', 'Builds and sends client reports'),
        ('#FFE9DA', 'How will this Reel do if I post it at 6 pm? What should I post next?', 'Predicts performance and suggests your next posts')]
asks_html = ''.join(f'<div class="ask rv" style="background:{bg}">{q}<small>{a}</small></div>' for bg, q, a in asks)

conns = [('claude', 'Claude', ['Open <b>Settings → Connectors</b>', 'Choose <b>Add custom connector</b>', 'Paste the SocialNinja link below', 'Log in to SocialNinja and press <b>Allow</b>']),
         ('chatgpt', 'ChatGPT', ['Open <b>Settings → Apps and connectors</b>', 'Choose <b>Add</b> or <b>Create</b> a connector', 'Paste the SocialNinja link below', 'Log in to SocialNinja and press <b>Allow</b>']),
         ('gemini', 'Gemini', ['Open the connector or extension settings', 'Add a new MCP server', 'Paste the SocialNinja link below', 'Log in to SocialNinja and press <b>Allow</b>'])]
conns_html = ''.join(f'<div class="conn rv"><header>{asst_icon(k, 44)}<h3>{n}</h3></header><ol>{"".join(f"<li>{s}</li>" for s in steps)}</ol><p class="note">Menu names can change as each app updates. Stuck? We set it up with you on WhatsApp.</p></div>' for k, n, steps in conns)

tools = [('Plan and schedule posts', 'schedule_post', 'Green, Black'), ('Save drafts to the calendar', 'create_draft', 'Green, Black'),
         ('Read results and best times', 'get_results', 'Green, Black'), ('Read and reply to messages', 'list_messages · reply_message', 'Green, Black'),
         ('Check competitors', 'get_competitors', 'Green, Black'), ('Predict how a post will do', 'predict_performance', 'All plans'), ('Suggest what to post next', 'suggest_next_posts', 'Green, Black'), ('Generate post ideas', 'generate_ideas', 'Green, Black'), ('Read full analytics history', 'get_history', 'Green, Black'), ('Approve or reject posts', 'approve_post', 'Black'), ('Build and send client reports', 'create_report', 'Black')]
tools_rows = ''.join(f'<tr><td>{a}</td><td><code>{b}</code></td><td>{c}</td></tr>' for a, b, c in tools)

wa_cmds = [('post this tomorrow 7pm', 'Send a photo with this and it is scheduled'), ('how did this week go?', 'A short summary of your results'),
           ('messages', 'See and reply to new DMs and reviews'), ('approve', 'Say yes to posts waiting for you'),
           ('ideas for Diwali', 'Caption ideas in your tone'), ('pause all posts', 'Stops everything in one go')]
wa_cmds_html = ''.join(f'<div class="cmd"><code>{c}</code><span>{d}</span></div>' for c, d in wa_cmds)

ai_body = f'''<section class="page-hero with-ribbon" style="padding-bottom:110px">
  {RIBBON()}
  <div class="wrap rv"><span class="eyebrow"><i style="background:var(--grape)"></i>New · AI assistants and WhatsApp</span>
  <h1>Post from any AI tool. Or just ask.</h1>
  <p class="lede">Connect SocialNinja to ChatGPT, Claude, Gemini or any AI tool that supports connectors, or simply message us on WhatsApp. Post directly, check results, predict how a video will do and get ideas, in plain words.</p>
  <div class="asst-row">
    <span class="asst-pill">{asst_icon('chatgpt', 28)}ChatGPT</span><span class="asst-pill">{asst_icon('claude', 28)}Claude</span><span class="asst-pill">{asst_icon('gemini', 28)}Gemini</span><span class="asst-pill">{asst_icon('whatsapp', 28)}WhatsApp</span><span class="asst-pill" style="padding-left:16px">+ any MCP-ready AI tool</span>
  </div>

  <div class="chat-demo" id="chat-demo">
    <div class="cd-tabs" role="tablist" aria-label="Choose an assistant">
      <button type="button" role="tab" aria-selected="true" data-asst="chatgpt">{asst_icon('chatgpt', 26)}ChatGPT</button>
      <button type="button" role="tab" aria-selected="false" data-asst="claude">{asst_icon('claude', 26)}Claude</button>
      <button type="button" role="tab" aria-selected="false" data-asst="gemini">{asst_icon('gemini', 26)}Gemini</button>
      <button type="button" role="tab" aria-selected="false" data-asst="whatsapp">{asst_icon('whatsapp', 26)}WhatsApp</button>
    </div>
    <div class="cd-body" id="cd-body" aria-live="polite"></div>
    <div class="cd-input" aria-hidden="true"><span id="cd-placeholder">Ask ChatGPT…</span><button type="button" tabindex="-1">Send</button></div>
  </div></div>
</section>

<section style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>Things you can ask.</h2><p class="lede">Talk like you would to a helpful assistant. SocialNinja does the work in your account.</p></div>
  <div class="asks">{asks_html}</div>
</div></section>

<section class="steps" id="connect"><div class="wrap">
  <div class="sec-head rv"><h2>Connect your AI assistant in 2 minutes.</h2><p class="lede">SocialNinja works as a connector (an MCP server), the open standard many AI tools use. Add it once to ChatGPT, Claude, Gemini or any other tool that supports MCP, log in, and choose what it is allowed to do.</p></div>
  <div class="url-box rv"><code id="mcp-url">{MCP_URL}</code><button type="button" data-copy="#mcp-url">{COPY_ICON}<span>Copy</span></button></div>
  <div class="connect-grid">{conns_html}</div>
</div></section>

<section id="whatsapp"><div class="wrap wa-sec">
  <div class="rv">
    <span class="eyebrow"><i style="background:#25D366"></i>WhatsApp</span>
    <h2 style="margin:14px 0">No app? No problem. Do it all from WhatsApp.</h2>
    <p class="lede">Save the SocialNinja number, send a photo and say when to post it. Get your weekly results, reply to customers and approve posts, right inside the chat you already use all day.</p>
    <div class="cmds">{wa_cmds_html}</div>
    <div class="center-cta" style="justify-content:flex-start"><a class="btn btn-main" href="signup.html">Link my WhatsApp {ARROW}</a><a class="btn btn-ghost" href="dashboard.html">Try it in the live demo</a></div>
  </div>
  <div class="phone-wa rv" aria-label="Example WhatsApp chat with SocialNinja">
    <div class="wa-top"><span class="av"><svg width="26" height="26" aria-hidden="true"><use href="#mark"/></svg></span><span><b>SocialNinja</b><small>Business account</small></span></div>
    <div class="wa-body" id="wa-body">
      <div class="wa me" style="animation-delay:.2s"><div class="img"></div>post this tomorrow 7pm on insta and fb 🙏<time>6:41 pm ✓✓</time></div>
      <div class="wa sn" style="animation-delay:.9s">Done! ✅ Your post is scheduled for <b>tomorrow, 7:00 pm</b> on Instagram and Facebook.<br><br>Caption idea: <i>"Winter menu is here ❄️ Which one are you trying first?"</i><div class="btns"><span>Use this caption</span><span>Write my own</span></div><time>6:41 pm</time></div>
      <div class="wa me" style="animation-delay:1.8s">how did this week go?<time>6:43 pm ✓✓</time></div>
      <div class="wa sn" style="animation-delay:2.6s">📈 Great week! Reach <b>up 18%</b> to 12,400 people. Best post: your Friday Reel.<br>💬 You have <b>3 new messages</b>. Want to see them?<time>6:43 pm</time></div>
    </div>
  </div>
</div></section>

<section style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>You stay in control.</h2></div>
  <div class="safe">
    <div class="rv" style="background:#D5F7EC"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0B8A69" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg><b>You approve first</b><p>Choose whether posts go straight out or wait for your thumbs-up.</p></div>
    <div class="rv" style="background:#E2E7FF"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#3B5BFF" stroke-width="2.2" stroke-linecap="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/></svg><b>No passwords shared</b><p>Assistants log in through SocialNinja. They never see your social media passwords.</p></div>
    <div class="rv" style="background:#FFF1C7"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#C98A00" stroke-width="2.2" stroke-linecap="round"><path d="M4 6h16M4 12h10M4 18h6"/></svg><b>Pick what it can do</b><p>Allow reading only, or also posting and replying. Change it any time.</p></div>
    <div class="rv" style="background:#FFE3E9"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#FF4365" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M8 8l8 8M16 8l-8 8"/></svg><b>Switch off in one tap</b><p>Disconnect any assistant or WhatsApp number from your settings.</p></div>
  </div>
</div></section>

<section style="padding-top:10px"><div class="wrap">
  <div class="sec-head rv"><h2>What the connector can do.</h2><p class="lede">For the curious and for developers: these are the actions SocialNinja offers to AI assistants.</p></div>
  <div class="table-wrap rv" style="margin-top:0"><table class="cmp tools-tbl"><thead><tr><th scope="col">Action</th><th scope="col">Tool name</th><th scope="col">Plans</th></tr></thead><tbody>{tools_rows}</tbody></table></div>
</div></section>

<section id="faq" style="padding-top:20px"><div class="wrap faq-grid">
  <div class="rv"><h2>Questions about AI and WhatsApp.</h2></div>
  <div class="rv">
    <details open><summary>What is an MCP connector?</summary><p>MCP is an open standard that lets AI assistants use other apps safely. Adding SocialNinja as a connector lets ChatGPT, Claude or Gemini schedule posts and read results in your account, only with your permission.</p></details>
    <details><summary>Which plan do I need?</summary><p>WhatsApp alerts are free on every plan. Posting and replying from WhatsApp or an AI assistant come with the Green and Black belts.</p></details>
    <details><summary>Can the AI post without asking me?</summary><p>Only if you allow it. By default, anything an assistant creates is saved as a draft for you to approve.</p></details>
    <details><summary>Does WhatsApp cost extra?</summary><p>No. Messaging the SocialNinja WhatsApp number is included in your plan.</p></details>
    <details><summary>Do I need a paid ChatGPT, Claude or Gemini plan?</summary><p>Some assistants only allow connectors on certain plans. Check your assistant's settings, or use WhatsApp, which works for everyone.</p></details>
  </div>
</div></section>
{cta_band('Your social media, one message away.', 'Connect ChatGPT, Claude, Gemini or WhatsApp in 2 minutes.')}'''
page('ai-assistants.html', 'AI assistants and WhatsApp · SocialNinja',
     'Connect SocialNinja to ChatGPT, Claude or Gemini with our MCP connector, or run everything from WhatsApp. Schedule posts, check results and reply to customers by just asking.',
     'ai-assistants.html', ai_body)

ai_teaser = f'''<section style="padding:30px 0"><div class="wrap"><div class="ai-teaser rv">
  <div><span class="eyebrow"><i style="background:var(--grape)"></i>New · AI and WhatsApp</span>
  <h2>Post from any AI tool, or just WhatsApp us.</h2>
  <p>Connect SocialNinja to your favourite AI assistant, or message us on WhatsApp. Schedule posts, check results and reply to customers in plain words.</p>
  <div class="center-cta" style="justify-content:flex-start;margin-top:26px"><a class="btn btn-main" href="ai-assistants.html">See how it works {ARROW}</a><a class="btn btn-ghost" href="ai-assistants.html#whatsapp">Use it on WhatsApp</a></div></div>
  <div class="mini-chats" aria-hidden="true">
    <div class="mini-chat" style="--c:#10A37F">{asst_icon('chatgpt')}<span>"Schedule a Reel for Friday 8 pm"<small>ChatGPT · Scheduled on Instagram ✓</small></span></div>
    <div class="mini-chat" style="--c:#D97757">{asst_icon('claude')}<span>"How did last week go?"<small>Claude · Reach up 18% 📈</small></span></div>
    <div class="mini-chat" style="--c:#9B72CB">{asst_icon('gemini')}<span>"Draft replies to my new DMs"<small>Gemini · 3 drafts ready</small></span></div>
    <div class="mini-chat" style="--c:#25D366">{asst_icon('whatsapp')}<span>"post this tomorrow 7pm"<small>WhatsApp · Done! ✅</small></span></div>
  </div>
</div></div></section>'''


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



MORE = '<span class="more">Learn more <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>'
home = idx
for t in ['planner', 'one-inbox', 'results', 'caption-helper', 'competitors', 'client-reports', 'link-in-bio']:
    i = home.index('<article class="card')
    j = home.index('</article>', i)
    block = home[i:j].replace('<article class="card', f'<a href="features.html#{t}" class="card', 1)
    home = home[:i] + block + MORE + '</a>' + home[j + len('</article>'):]
assert '<article class="card' not in home

def rep(a, b):
    global home
    assert a in home, a[:70]
    home = home.replace(a, b, 1)

rep('<p class="note">Free forever for 3 accounts · Prices in rupees with GST invoice · Help on WhatsApp</p>',
    '<p class="note">Free forever for 3 accounts · Prices in rupees · <a class="link" href="dashboard.html">Try the live demo →</a></p>')

# features: "see every feature"
i = home.index('<section class="steps" id="how">')
k = home.rindex('  </div>\n</section>', 0, i)
home = home[:k] + '    <div class="center-cta rv"><a class="btn btn-ghost" href="features.html">See every feature</a></div>\n' + home[k:]

# steps: signup + demo
i = home.index('<section class="steps" id="how">'); j = home.index('</section>', i)
k = home.rindex('  </div>\n', i, j)
home = home[:k] + f'    <div class="center-cta rv"><a class="btn btn-main" href="signup.html">Create your free account {ARROW}</a><a class="btn btn-ghost" href="dashboard.html">Try the live demo</a></div>\n' + home[k:]

rep('<li>Cancel any time. Download your data whenever you like</li>\n      </ul>',
    '<li>Cancel any time. Download your data whenever you like</li>\n      </ul>\n      <div class="center-cta" style="justify-content:flex-start"><a class="btn btn-main" href="switch.html">How the free move works</a><a class="btn btn-ghost" href="contact.html">Ask us anything</a></div>')

demo_band = f'''<section style="padding:30px 0"><div class="wrap"><div class="demo-band rv">
  <div><span class="eyebrow" style="background:#fff"><i style="background:var(--jade)"></i>Live demo, no sign-up</span><h2 style="margin-top:14px">Click around the real dashboard.</h2><p class="lede">Schedule a post, reply to a customer and check your results in a sample account. Nothing is posted for real.</p>
  <div class="cta"><a class="btn btn-main" href="dashboard.html">Open the live demo {ARROW}</a><a class="btn btn-ghost" href="signup.html">Start free instead</a></div></div>
  <a class="demo-shot" href="dashboard.html" aria-label="Open the live demo"><div class="sbar"><i style="background:#fff"></i><i style="background:var(--red)"></i><i style="background:var(--yellow)"></i><i style="background:var(--jade)"></i><i style="background:var(--blue)"></i></div>
  <div class="body"><div class="k"><span style="background:#FFE3E9"></span><span style="background:#D5F7EC"></span><span style="background:#FFF1C7"></span></div>
  <div class="ch"><svg viewBox="0 0 300 90" width="100%" height="90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 75 C 40 70, 60 50, 100 54 S 160 30, 200 34 S 260 10, 300 6" fill="none" stroke="#FF4365" stroke-width="4"/><path d="M0 82 C 60 80, 100 70, 150 70 S 240 56, 300 50" fill="none" stroke="#3B5BFF" stroke-width="3"/></svg></div></div></a>
</div></div></section>'''

agency_split = split('#EEE3FF', 'var(--grape)', 'For agencies', 'Run every client from one screen.',
                     'Client workspaces, approvals by link and reports with your own logo. Plus 20% every month for each client you bring.',
                     ['Up to 10 brands on one Black belt plan', 'Clients approve posts without logging in', 'Monthly reports go out on the 1st, automatically'], ag_switch)
agency_split = agency_split.replace('id="for-agencies"', 'id="agencies"', 1)
agency_teaser = f'''<section style="padding:60px 0 30px"><div class="wrap">
{agency_split}
<div class="center-cta rv" style="justify-content:flex-start;margin-top:-20px"><a class="btn btn-main" href="agencies.html">See SocialNinja for agencies {ARROW}</a><a class="btn btn-ghost" href="contact.html">Book a demo</a></div>
</div></section>'''

bcards = ''
for cat, bg, t, d, rt, live in posts[:3]:
    href = 'blog-post.html' if live else 'blog.html'
    soon = '' if live else '<span class="soon">Coming soon</span>'
    bcards += f'<a class="post rv" href="{href}"><div class="cover" style="background:{bg}">{cat}</div><div class="body"><span class="cat">{cat}</span><h3>{t}</h3><p>{d}</p><div class="meta"><span>{rt}</span>{soon}</div></div></a>'
blog_teaser = f'''<section style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>Fresh from the blog.</h2><a class="btn btn-ghost" href="blog.html">Read all articles</a></div>
  <div class="posts" style="margin-top:0">{bcards}</div>
</div></section>'''

rep('<section id="pricing"', demo_band + '\n' + agency_teaser + '\n<section id="pricing"')
rep('<section id="faq" style="padding-top:20px">', blog_teaser + '\n<section id="faq" style="padding-top:20px">')
rep("<p class=\"lede\" style=\"margin-top:16px\">Can't find yours? Message us on WhatsApp, we usually reply within an hour.</p>",
    "<p class=\"lede\" style=\"margin-top:16px\">Can't find yours? <a class=\"link\" href=\"contact.html\">Talk to a real person</a>, we usually reply within an hour. Questions about paying? See <a class=\"link\" href=\"pricing.html#faq\">billing questions</a>.</p><p style=\"margin-top:18px\"><a class=\"btn btn-ghost\" href=\"about.html\">Meet the team behind SocialNinja</a></p>")
rep('<a class="btn btn-main rv" href="signup.html">Start free</a>',
    '<div class="center-cta rv" style="margin-top:30px"><a class="btn btn-main" href="signup.html" style="margin-top:0">Start free</a><a class="btn" href="dashboard.html" style="color:#fff;border:2px solid rgba(255,255,255,.5)">Try the live demo</a></div>')

home = home.replace('<section class="steps" id="how">', ai_teaser + '\n' + predict_teaser + '\n<section class="steps" id="how">', 1)
page('index.html', 'SocialNinja · Plan, post and measure every social channel from one dashboard',
     'SocialNinja is a colourful, easy social media tool for small businesses, creators and agencies. Schedule posts, reply from one inbox, track competitors and send client reports. Priced in rupees.',
     '', home, '<script type="application/ld+json">{"@context":"https://schema.org","@type":"SoftwareApplication","name":"SocialNinja","applicationCategory":"BusinessApplication","operatingSystem":"Web, Android, iOS","offers":{"@type":"AggregateOffer","priceCurrency":"INR","lowPrice":"0","highPrice":"2499"}}</script>')

print('pages built')
