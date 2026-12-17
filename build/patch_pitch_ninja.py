"""Adds ninja animations and the day-90 finale to the SocialNinja pitch. Run once."""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
if 'id="finale"' in s:
    sys.exit('already patched')

def R(a, b):
    global s
    assert s.count(a) == 1, 'anchor problem: ' + a[:70]
    s = s.replace(a, b, 1)

CSS = r'''
/* ===== ninja mascot ===== */
.nj{display:block;width:100%;height:auto;overflow:visible}
.nj .ink{fill:#17123A}
.nj.glow .ink{stroke:rgba(255,255,255,.8);stroke-width:1.6}
.nj-belt{fill:var(--belt,#fff);stroke:var(--belt-edge,none);stroke-width:1.4;transition:fill .4s}
.nj-knot{stroke:var(--belt,#fff);transition:stroke .4s}
.nj-tails path{fill:none;stroke-width:4.5;stroke-linecap:round;transform-box:fill-box;transform-origin:100% 50%;animation:flut .5s ease-in-out infinite alternate}
.nj-tails .t2{animation-delay:-.25s}
.nj-leg,.nj-arm{transform-box:fill-box;transform-origin:50% 10%;transition:transform .2s}
.nj-eyes{transform-box:fill-box;transform-origin:center;animation:blink 4.2s infinite}
.nj-slash{fill:none;stroke:#fff;stroke-width:5;stroke-linecap:round;stroke-dasharray:110;stroke-dashoffset:110;opacity:0}
.nj.run{animation:bob .15s ease-in-out infinite alternate}
.nj.run .nj-leg.f{animation:stride .3s ease-in-out infinite alternate}
.nj.run .nj-leg.b{animation:stride .3s ease-in-out infinite alternate-reverse}
.nj.run .nj-arm.f{animation:swing .3s ease-in-out infinite alternate-reverse}
.nj.run .nj-arm.b{animation:swing .3s ease-in-out infinite alternate}
.nj.run .nj-tails path{animation-duration:.16s}
.nj.slashing .nj-slash{animation:slash .4s ease-out}
.nj.slashing .nj-arm.f{animation:none;transform:rotate(-125deg)}
.nj.wave .nj-arm.f{animation:wave .45s ease-in-out 1.9s 8 alternate}
.nj.hang .nj-leg.f{animation:dangle 1.7s ease-in-out infinite alternate}
.nj.hang .nj-leg.b{animation:dangle 1.7s ease-in-out -.85s infinite alternate}
@keyframes flut{from{transform:rotate(-9deg)}to{transform:rotate(11deg)}}
@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}
@keyframes bob{to{transform:translateY(-4px) rotate(5deg)}}
@keyframes stride{from{transform:rotate(-34deg)}to{transform:rotate(34deg)}}
@keyframes swing{from{transform:rotate(-42deg)}to{transform:rotate(42deg)}}
@keyframes slash{0%{opacity:1;stroke-dashoffset:110}55%{opacity:1;stroke-dashoffset:0}100%{opacity:0;stroke-dashoffset:-110}}
@keyframes wave{from{transform:rotate(-130deg)}to{transform:rotate(-170deg)}}
@keyframes dangle{from{transform:rotate(-7deg)}to{transform:rotate(7deg)}}

/* cover: ninja on a rope */
.rope-wrap{position:absolute;top:0;right:max(4%,calc((100% - 1120px)/2));width:190px;height:min(58vh,520px);pointer-events:none;z-index:1}
.hang-swing{position:absolute;inset:0;transform-origin:50% 0;animation:drop 1.2s cubic-bezier(.3,1.35,.5,1) .5s both,sway 3.8s ease-in-out 1.7s infinite}
.rope{position:absolute;left:50%;top:0;bottom:208px;width:3px;margin-left:-1.5px;background:repeating-linear-gradient(180deg,#17123A 0 7px,#55507A 7px 10px);border-radius:2px}
.hang-nj{position:absolute;bottom:0;left:0;width:190px;pointer-events:auto;cursor:pointer}
.hang-nj.spin{animation:spin .8s cubic-bezier(.4,1.3,.5,1)}
@keyframes drop{from{transform:translateY(-110%)}to{transform:none}}
@keyframes sway{0%,100%{transform:rotate(3deg)}50%{transform:rotate(-3deg)}}
@keyframes spin{to{transform:rotate(360deg)}}

/* throwing star that sticks next to each heading */
.shk-hit{display:inline-block;width:.42em;height:.42em;margin-left:.2em;vertical-align:.06em;opacity:0}
.shk-hit svg{width:100%;height:100%}
.in .shk-hit{animation:shkIn .9s cubic-bezier(.2,.7,.3,1) .35s forwards}
@keyframes shkIn{0%{opacity:1;transform:translate(55vw,-35vh) rotate(0)}80%{transform:none rotate(1080deg)}88%{transform:translate(-.07em,.02em) rotate(1086deg)}100%{opacity:1;transform:rotate(1080deg)}}
.nw{white-space:nowrap}

/* 90-day track runner */
.track{padding-top:62px}
.runner{position:absolute;top:4px;left:0;width:48px;transform:translateX(-50%);z-index:2;transition:left .1s linear}
.flipbox{transition:transform .25s}
.back .flipbox{transform:scaleX(-1)}
.phase .when{top:200px}

/* smoke puff behind each outcome tick */
.outcome{position:relative}
.poof{position:absolute;left:30px;top:50%;width:0;height:0;pointer-events:none}
.poof i{position:absolute;width:26px;height:26px;margin:-13px;border-radius:50%;background:rgba(255,255,255,.75);opacity:0}
.outcome.in .poof i{animation:poof .9s ease-out .35s}
.poof i:nth-child(2){--x:-26px;--y:-18px}.poof i:nth-child(3){--x:24px;--y:-20px}.poof i:nth-child(4){--x:-22px;--y:18px}.poof i:nth-child(5){--x:26px;--y:16px}.poof i:nth-child(1){--x:0px;--y:-30px}
@keyframes poof{0%{opacity:.9;transform:scale(.3)}100%{opacity:0;transform:translate(var(--x),var(--y)) scale(1.6)}}

/* ===== finale: the day-90 run ===== */
.finale{height:430vh;padding:0;overflow:visible;background:#120E30;color:#fff}
.fin-stage{position:sticky;top:0;height:100vh;height:100svh;overflow:hidden;display:flex;align-items:center;background:radial-gradient(120% 80% at 80% 0%,#2C2270 0%,#17123A 45%,#0E0A26 100%)}
.moon{position:absolute;right:7%;top:7%;width:clamp(120px,24vh,240px);aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 34% 32%,#FFF7DA,#FFDB75 58%,#F2B636);box-shadow:0 0 110px 28px rgba(255,197,61,.22);transform:translateY(var(--my,30vh));opacity:.95}
.moon::before,.moon::after{content:"";position:absolute;border-radius:50%;background:rgba(214,150,30,.25)}
.moon::before{width:22%;height:22%;left:56%;top:22%}.moon::after{width:14%;height:14%;left:30%;top:60%}
.star{position:absolute;width:3px;height:3px;border-radius:50%;background:#fff;animation:tw 2.6s ease-in-out infinite alternate}
@keyframes tw{from{opacity:.15}to{opacity:.9}}
.city{position:absolute;left:0;right:0;bottom:0;width:100%;height:22vh;fill:#0B0820}
.fin-ribbon{position:absolute;left:-6%;right:-6%;bottom:-40px;width:112%;height:150px;pointer-events:none}
.fin-ribbon path{fill:none;stroke-width:15;stroke-linecap:round;stroke-dasharray:1700;stroke-dashoffset:1700;transition:stroke-dashoffset 1.6s cubic-bezier(.6,0,.2,1)}
.fin-ribbon path:nth-child(2){transition-delay:.1s}.fin-ribbon path:nth-child(3){transition-delay:.2s}.fin-ribbon path:nth-child(4){transition-delay:.3s}
.done .fin-ribbon path{stroke-dashoffset:0}
.fin-in{position:relative;z-index:2;display:flex;flex-direction:column;gap:clamp(16px,3.4vh,38px)}
.fin-head{text-align:center}
.fin-kicker{font-size:14px;font-weight:700;color:#BDB8E0}
.fin-day{font-size:clamp(56px,12.5vh,148px);font-weight:900;letter-spacing:-.05em;line-height:.95;max-width:none;margin:6px 0 8px;color:#fff;font-variant-numeric:tabular-nums}
.fin-day span{background:linear-gradient(90deg,#FF4365,#FFC53D,#12C99B,#6E86FF);-webkit-background-clip:text;background-clip:text;color:transparent}
.fin-msg{font-size:clamp(16px,2.1vh,21px);font-weight:600;color:#D9D5F5;min-height:1.5em}
.fin-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.fc{position:relative;border-radius:22px;padding:20px;min-height:clamp(118px,17vh,160px);background:#1D1745;border:1.5px solid rgba(255,255,255,.14);overflow:hidden;display:flex;flex-direction:column;justify-content:flex-end;transition:box-shadow .5s,border-color .5s}
.fc strong{font-size:clamp(30px,4.6vh,48px);font-weight:900;letter-spacing:-.04em;line-height:1;color:var(--c);font-variant-numeric:tabular-nums}
.fc span{font-size:14.5px;font-weight:600;margin-top:6px}
.fc small{font-size:12.5px;color:#A9A4D0;margin-top:2px}
.fc .val{opacity:0;transform:translateY(10px);transition:opacity .4s .2s,transform .4s .2s;display:flex;flex-direction:column}
.fc.open .val{opacity:1;transform:none}
.seal{position:absolute;inset:0;z-index:2;background:var(--c);color:#17123A;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;font-weight:800;font-size:15px;transition:transform .7s cubic-bezier(.3,.9,.3,1),opacity .6s}
.seal svg{width:30px;height:30px;color:#17123A}
.seal.a{clip-path:polygon(0 0,100% 0,0 100%)}.seal.b{clip-path:polygon(100% 0,100% 100%,0 100%)}
.fc.open .seal.a{transform:translate(-28%,-42%) rotate(-14deg);opacity:0}
.fc.open .seal.b{transform:translate(28%,42%) rotate(14deg);opacity:0}
.cut{position:absolute;left:0;top:100%;height:4px;margin-top:-2px;width:var(--w,120%);background:#fff;box-shadow:0 0 16px 3px #fff;transform-origin:0 50%;transform:rotate(var(--a,-30deg)) scaleX(0);opacity:0;z-index:3;border-radius:4px}
.fc.open .cut{animation:cut .55s ease-out}
@keyframes cut{0%{opacity:1;transform:rotate(var(--a)) scaleX(0)}45%{opacity:1;transform:rotate(var(--a)) scaleX(1)}100%{opacity:0;transform:rotate(var(--a)) scaleX(1)}}
.done .fc{border-color:var(--c);box-shadow:0 0 0 1px var(--c),0 0 34px -6px var(--c)}
.fin-road{position:relative;height:clamp(130px,21vh,190px)}
.lane{position:absolute;left:46px;right:46px;bottom:0;height:22px}
.rail{position:absolute;inset:0;border-radius:12px;background:rgba(255,255,255,.08)}
.trail{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:12px;overflow:hidden;display:grid;grid-template-rows:repeat(4,1fr)}
.trail i:nth-child(1){background:#FF4365}.trail i:nth-child(2){background:#FFC53D}.trail i:nth-child(3){background:#12C99B}.trail i:nth-child(4){background:#3B5BFF}
.flag{position:absolute;bottom:26px;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;font-size:12.5px;font-weight:700;color:#8E89B8;transition:color .3s}
.flag::before{content:"";width:22px;height:15px;margin-left:20px;background:#3A3270;clip-path:polygon(0 0,100% 50%,0 100%);transform-origin:0 50%;transition:background .3s}
.flag::after{content:"";order:-1}
.flag b{order:2;margin-top:4px;white-space:nowrap}
.flag i{width:2px;height:30px;background:#5A5390;margin-top:-15px}
.flag.hit{color:#fff}.flag.hit::before{background:var(--c);animation:pennant .6s ease-in-out infinite alternate}
@keyframes pennant{from{transform:skewY(-8deg) scaleX(.9)}to{transform:skewY(8deg)}}
.fin-runner{position:absolute;bottom:18px;left:0;width:clamp(86px,15vh,136px);transform:translateX(-50%);z-index:3}
.jumpbox.flipjump{animation:flipjump 1s cubic-bezier(.3,.6,.4,1)}
@keyframes flipjump{0%{transform:none}15%{transform:translateY(6%) scaleY(.85)}50%{transform:translateY(-150%) rotate(-200deg)}85%{transform:translateY(0) rotate(-360deg)}92%{transform:translateY(4%) scaleY(.9) rotate(-360deg)}100%{transform:rotate(-360deg)}}
.fin-toast{position:absolute;left:50%;bottom:calc(100% + 10px);transform:translateX(-50%);white-space:nowrap;background:#fff;color:#17123A;font-weight:800;font-size:14px;padding:8px 14px;border-radius:999px;opacity:0;pointer-events:none;box-shadow:0 10px 24px -8px rgba(0,0,0,.5)}
.fin-toast.show{animation:toast 1.9s ease forwards}
@keyframes toast{0%{opacity:0;transform:translate(-50%,10px) scale(.8)}12%{opacity:1;transform:translate(-50%,0) scale(1.05)}20%{transform:translate(-50%,0) scale(1)}80%{opacity:1}100%{opacity:0;transform:translate(-50%,-8px)}}
.fin-end{display:flex;justify-content:center;opacity:0;transform:translateY(14px);transition:opacity .6s .5s,transform .6s .5s;pointer-events:none}
.done .fin-end{opacity:1;transform:none;pointer-events:auto}
.fin-end a{display:inline-flex;align-items:center;gap:10px;background:#fff;color:#17123A;font-weight:800;text-decoration:none;padding:13px 22px;border-radius:999px;box-shadow:0 6px 0 #FFC53D;transition:transform .2s}
.fin-end a:hover{transform:translateY(-3px)}
.cf{position:absolute;width:10px;height:14px;border-radius:2px;z-index:4;pointer-events:none}
.cf.cf-s{width:22px;height:22px;background:none}
.cf svg{width:100%;height:100%}
@media (max-width:980px){
  .fin-cards{grid-template-columns:1fr 1fr;gap:12px}
  .fc{padding:16px;min-height:104px}
  .rope-wrap{width:140px}.hang-nj{width:140px}.rope{bottom:152px}
}
@media (max-width:760px){.rope-wrap{display:none}}
@media (max-width:620px){.fc span{font-size:13px}.fin-day{font-size:clamp(48px,10vh,80px)}.lane{left:34px;right:34px}.flag{font-size:11px}}
@media (prefers-reduced-motion:reduce){
  .finale{height:auto}.fin-stage{position:relative;height:auto;padding:90px 0 120px}
  .fc .seal{display:none}.fc .val{opacity:1;transform:none}.moon{transform:none}
}
'''
R('\n.rv{opacity:0;transform:translateY(26px)', CSS + '\n.rv{opacity:0;transform:translateY(26px)')

# throwing-star symbol
R('  </defs>\n</svg>\n\n<header class="top"',
  '    <symbol id="shk" viewBox="0 0 40 40"><path d="M20 1 L24.5 15.5 L39 20 L24.5 24.5 L20 39 L15.5 24.5 L1 20 L15.5 15.5Z" fill="currentColor"/><circle cx="20" cy="20" r="3.6" fill="#fff"/></symbol>\n  </defs>\n</svg>\n\n<header class="top"')

# cover ninja on a rope
R('  <span class="scroll-hint">Scroll to read',
  '  <div class="rope-wrap" aria-hidden="true"><div class="hang-swing"><i class="rope"></i><div class="hang-nj" data-ninja="hang wave"></div></div></div>\n  <span class="scroll-hint">Scroll to read')

# runner on the 90-day track
R('<div class="track" id="track" aria-hidden="true">',
  '<div class="track" id="track" aria-hidden="true">\n      <div class="runner" id="runner"><div class="flipbox" data-ninja="glow"></div></div>')

seal = '<svg viewBox="0 0 40 40"><use href="#shk"/></svg><b>Day –</b>'
cards = [('#FFC53D', 40, 1.1, 'search phrases on Google\'s first page'),
         ('#6E86FF', 12000, 1.6, 'website visits a month'),
         ('#FF4365', 1500, 1.8, 'free sign-ups'),
         ('#12C99B', 150, 2.2, 'paying customers')]
cards_html = ''.join(
    f'<div class="fc" style="--c:{c}" data-to="{to}" data-exp="{ex}"><i class="cut"></i>'
    f'<div class="seal a">{seal}</div><div class="seal b">{seal}</div>'
    f'<div class="val"><strong>0</strong><span>{lab}</span><small>Day 90 target</small></div></div>'
    for c, to, ex, lab in cards)
flags = ''.join(f'<span class="flag" style="left:{x}%;--c:{c}"><i></i><b>Day {d}</b></span>'
                for x, d, c in [(33.33, 30, '#12C99B'), (66.66, 60, '#6E86FF'), (100, 90, '#FFC53D')])
city = ('M0 160V92h60V72h50v28h60V56h30V40h15v16h35v30h70V66h60v30h50V60h40V30h10v30h40v30h70V70h60V50h50v30h60V60h40v35h60V46h40v30'
        'h60V66h50V36h10v30h40v25h60V60h60v20h60V50h50v35h60V70h50v90z')
FINALE = f'''<!-- finale: the day-90 run -->
<section class="finale" id="finale" aria-label="What day 90 looks like">
  <div class="fin-stage" id="fin-stage">
    <div class="moon" id="moon" aria-hidden="true"></div>
    <div id="stars" aria-hidden="true"></div>
    <svg class="city" viewBox="0 0 1400 160" preserveAspectRatio="none" aria-hidden="true"><path d="{city}"/></svg>
    <svg class="fin-ribbon" viewBox="0 0 1400 200" preserveAspectRatio="none" aria-hidden="true">
      <path d="M-20 120 C 260 30, 440 200, 720 110 S 1160 20, 1420 90" stroke="#FF4365"/>
      <path d="M-20 137 C 260 47, 440 217, 720 127 S 1160 37, 1420 107" stroke="#FFC53D"/>
      <path d="M-20 154 C 260 64, 440 234, 720 144 S 1160 54, 1420 124" stroke="#12C99B"/>
      <path d="M-20 171 C 260 81, 440 251, 720 161 S 1160 71, 1420 141" stroke="#3B5BFF"/>
    </svg>
    <div class="wrap fin-in">
      <div class="fin-head">
        <p class="fin-kicker">Now watch the 90 days play out</p>
        <h2 class="fin-day">Day <span id="fin-day">0</span></h2>
        <p class="fin-msg" id="fin-msg" aria-live="polite">Keep scrolling to start the run</p>
      </div>
      <div class="fin-cards">{cards_html}</div>
      <div class="fin-road">
        <div class="lane" id="lane">
          <div class="rail"></div><div class="trail" id="trail"><i></i><i></i><i></i><i></i></div>
          {flags}
          <div class="fin-runner" id="fin-runner"><span class="fin-toast" id="fin-toast"></span><div class="jumpbox" id="jumpbox"><div class="flipbox" data-ninja="glow"></div></div></div>
        </div>
      </div>
      <div class="fin-end"><a href="#start">Let's start the 90 days <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M12 5v14M6 13l6 6 6-6"/></svg></a></div>
    </div>
  </div>
</section>

<!-- close -->'''
R('<!-- close -->', FINALE)
R('<section class="close dk">', '<section class="close dk" id="start">')

# track runner logic inside the existing scroll handler
R("    phases.forEach((p,i)=>{const r=p.getBoundingClientRect();const v=Math.min(1,Math.max(0,(innerHeight*.55-r.top)/r.height));segs[i].style.width=(v*100)+'%'});",
  """    const vs=phases.map((p,i)=>{const r=p.getBoundingClientRect();const v=Math.min(1,Math.max(0,(innerHeight*.55-r.top)/r.height));segs[i].style.width=(v*100)+'%';return v});
    if(window.SNtrack)SNtrack(vs);""")

JS = r'''
/* ===== ninja animations ===== */
(()=>{
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  let nid=0;
  function ninja(cls){
    const id='njc'+(++nid);
    return `<svg class="nj ${cls||''}" viewBox="0 0 100 124" aria-hidden="true">
      <defs><clipPath id="${id}"><circle cx="50" cy="36" r="26"/></clipPath></defs>
      <ellipse cx="50" cy="120" rx="22" ry="3.5" fill="rgba(0,0,0,.2)"/>
      <g class="nj-tails"><path class="t1" d="M27 26 C 17 22, 10 16, 2 18" stroke="#FF4365"/><path class="t2" d="M27 31 C 18 33, 11 38, 3 44" stroke="#FFC53D"/></g>
      <g class="nj-arm b"><rect class="ink" x="30" y="63" width="10" height="27" rx="5"/></g>
      <g class="nj-leg b"><rect class="ink" x="38" y="88" width="11" height="29" rx="5.5"/></g>
      <g class="nj-leg f"><rect class="ink" x="52" y="88" width="11" height="29" rx="5.5"/></g>
      <rect class="ink" x="32" y="57" width="36" height="39" rx="13"/>
      <rect class="nj-belt" x="32" y="80" width="36" height="7"/>
      <path class="nj-knot" d="M41 87l-4 9M45 87l1 10" stroke-width="3.2" stroke-linecap="round" fill="none"/>
      <g class="nj-arm f"><rect class="ink" x="60" y="63" width="10" height="27" rx="5"/></g>
      <circle class="ink" cx="50" cy="36" r="26"/>
      <g clip-path="url(#${id})"><rect x="20" y="16" width="62" height="4.2" fill="#FF4365"/><rect x="20" y="20.2" width="62" height="4.2" fill="#FFC53D"/><rect x="20" y="24.4" width="62" height="4.2" fill="#12C99B"/><rect x="20" y="28.6" width="62" height="4.2" fill="#3B5BFF"/></g>
      <rect x="30" y="36" width="42" height="13" rx="6.5" fill="#FFE2CF"/>
      <g class="nj-eyes"><ellipse cx="47" cy="42.5" rx="2.8" ry="3.4" fill="#17123A"/><ellipse cx="62" cy="42.5" rx="2.8" ry="3.4" fill="#17123A"/></g>
      <path class="nj-slash" d="M76 12 C 102 34, 104 80, 76 106"/>
    </svg>`;
  }
  document.querySelectorAll('[data-ninja]').forEach(el=>el.innerHTML=ninja(el.dataset.ninja));
  const setBelt=(svg,c,edge)=>{svg.style.setProperty('--belt',c);svg.style.setProperty('--belt-edge',edge||'none')};
  const BELTS=[{d:0,c:'#FFFFFF',n:'White belt'},{d:30,c:'#12C99B',n:'Green belt'},{d:60,c:'#3B5BFF',n:'Blue belt'},{d:90,c:'#0B0820',e:'#FFC53D',n:'Black belt'}];

  // cover ninja: click for a spin
  const hn=document.querySelector('.hang-nj');
  if(hn)hn.addEventListener('click',()=>{hn.classList.remove('spin');void hn.offsetWidth;hn.classList.add('spin')});

  // throwing stars on section headings
  const starCols=['#FF4365','#3B5BFF','#12C99B','#8A4DFF','#FFC53D'];let sc=0;
  document.querySelectorAll('main section:not(.close):not(.finale) h2.rv').forEach(h=>{
    const col=h.closest('.plan')?'#FFC53D':starCols[sc++%starCols.length];
    const star=`<span class="shk-hit" aria-hidden="true" style="color:${col}"><svg viewBox="0 0 40 40"><use href="#shk"/></svg></span>`;
    const last=h.lastChild;
    if(last&&last.nodeType===3&&last.textContent.trim()){
      const t=last.textContent.replace(/\s+$/,''),k=t.lastIndexOf(' ');
      last.textContent=t.slice(0,k+1);
      h.insertAdjacentHTML('beforeend',`<span class="nw">${t.slice(k+1)}${star}</span>`);
    }else h.insertAdjacentHTML('beforeend',star);
  });

  // smoke puffs behind outcomes
  document.querySelectorAll('.outcome').forEach(o=>o.insertAdjacentHTML('afterbegin','<span class="poof" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>'));

  // runner on the 90-day track (called from the page's scroll handler)
  const runner=document.getElementById('runner');
  if(runner){
    const svg=runner.querySelector('.nj');let lastO=-1,rt;
    window.SNtrack=vs=>{
      const o=(vs[0]+vs[1]+vs[2])/3;runner.style.left=(o*100)+'%';
      const b=vs[0]<1?0:vs[1]<1?1:2;setBelt(svg,BELTS[b].c);
      if(lastO>=0&&Math.abs(o-lastO)>.0005&&!reduce){svg.classList.add('run');runner.classList.toggle('back',o<lastO);clearTimeout(rt);rt=setTimeout(()=>svg.classList.remove('run'),170)}
      lastO=o;
    };
  }

  // finale: the day-90 run
  const fin=document.getElementById('finale');
  if(!fin)return;
  const stage=document.getElementById('fin-stage'),lane=document.getElementById('lane'),fr=document.getElementById('fin-runner'),
        jb=document.getElementById('jumpbox'),nj=fr.querySelector('.nj'),trail=document.getElementById('trail'),
        dayEl=document.getElementById('fin-day'),msg=document.getElementById('fin-msg'),toast=document.getElementById('fin-toast'),
        moon=document.getElementById('moon'),cards=[...fin.querySelectorAll('.fc')],flags=[...fin.querySelectorAll('.flag')];
  const stars=document.getElementById('stars');
  for(let i=0;i<46;i++){const s=document.createElement('i');s.className='star';s.style.left=Math.random()*100+'%';s.style.top=Math.random()*62+'%';s.style.animationDelay=(-Math.random()*3)+'s';if(Math.random()<.3)s.style.width=s.style.height='2px';stars.appendChild(s)}
  const fmt=n=>n.toLocaleString('en-IN');
  let th=[.15,.4,.65,.9];
  function layout(){
    const lr=lane.getBoundingClientRect(),row=new Set(cards.map(c=>c.offsetTop)).size===1;
    th=row?cards.map(c=>{const r=c.getBoundingClientRect();return Math.min(.96,Math.max(.04,(r.left+r.width/2-lr.left)/lr.width))}):[.15,.4,.65,.9];
    cards.forEach((c,i)=>{
      c.querySelectorAll('.seal b').forEach(b=>b.textContent='Unlocks on day '+Math.max(1,Math.round(th[i]*90)));
      const cut=c.querySelector('.cut');cut.style.setProperty('--a',(-Math.atan2(c.offsetHeight,c.offsetWidth))+'rad');cut.style.setProperty('--w',Math.hypot(c.offsetWidth,c.offsetHeight)+'px');
    });
  }
  const say=t=>{if(msg.textContent!==t)msg.textContent=t};
  const pop=t=>{toast.textContent=t;toast.classList.remove('show');void toast.offsetWidth;toast.classList.add('show')};
  function slash(){nj.classList.remove('slashing');void nj.offsetWidth;nj.classList.add('slashing');setTimeout(()=>nj.classList.remove('slashing'),420)}
  function burst(){
    const sr=stage.getBoundingClientRect(),rr=fr.getBoundingClientRect(),ox=rr.left+rr.width/2-sr.left,oy=rr.top+rr.height*.35-sr.top;
    const cols=['#FF4365','#FFC53D','#12C99B','#3B5BFF','#8A4DFF','#FFFFFF'];
    for(let i=0;i<56;i++){
      const el=document.createElement('span');el.className='cf';
      if(i%3===0){el.classList.add('cf-s');el.style.color=cols[i%5];el.innerHTML='<svg viewBox="0 0 40 40"><use href="#shk"/></svg>'}else el.style.background=cols[i%6];
      el.style.left=ox+'px';el.style.top=oy+'px';stage.appendChild(el);
      const a=-Math.PI/2+(Math.random()-.5)*Math.PI*1.5,v=180+Math.random()*420,dx=Math.cos(a)*v,dy=Math.sin(a)*v;
      el.animate([{transform:'translate(-50%,-50%) rotate(0deg)',opacity:1},
        {transform:`translate(calc(-50% + ${dx}px),calc(-50% + ${dy}px)) rotate(${(Math.random()-.5)*900}deg)`,opacity:1,offset:.5},
        {transform:`translate(calc(-50% + ${dx*1.3}px),calc(-50% + ${dy+320}px)) rotate(${(Math.random()-.5)*1500}deg)`,opacity:0}],
        {duration:1700+Math.random()*900,easing:'cubic-bezier(.15,.7,.35,1)'}).onfinish=()=>el.remove();
    }
  }
  let last=-1,belt=-1,done=false,rt;
  function update(){
    const r=fin.getBoundingClientRect();
    let p=reduce?1:Math.min(1,Math.max(0,-r.top/(r.height-innerHeight)));
    if(p>.985)p=1;
    if(p===last)return;
    const fwd=p>last,first=last<0;
    fr.style.left=(p*100)+'%';trail.style.width=(p*100)+'%';
    moon.style.setProperty('--my',((1-p)*28)+'vh');
    const day=Math.round(p*90);dayEl.textContent=day;
    let b=0;BELTS.forEach((x,i)=>{if(day>=x.d)b=i});
    if(b!==belt){setBelt(nj,BELTS[b].c,BELTS[b].e);if(!first&&fwd&&b>belt&&b<3)pop(BELTS[b].n+' earned');belt=b}
    cards.forEach((c,i)=>{
      const open=p>=th[i];
      if(open&&!c.classList.contains('open')){c.classList.add('open');if(!first&&fwd)slash()}
      else if(!open)c.classList.remove('open');
      c.querySelector('strong').textContent=open?fmt(Math.round(+c.dataset.to*Math.pow(p,+c.dataset.exp))):'0';
    });
    flags.forEach(f=>f.classList.toggle('hit',p>=parseFloat(f.style.left)/100-.001));
    say(p===0?'Keep scrolling to start the run':day<30?'Month 1 · Getting ready':day<60?'Month 2 · Launching loudly':day<90?'Month 3 · Growing what works':'Black belt. Mission complete.');
    if(!reduce&&!first&&p<1){nj.classList.add('run');fr.classList.toggle('back',!fwd);clearTimeout(rt);rt=setTimeout(()=>nj.classList.remove('run'),170)}
    if(p===1&&!done){
      done=true;fin.classList.add('done');
      if(!reduce&&!first){clearTimeout(rt);nj.classList.remove('run');fr.classList.remove('back');jb.classList.remove('flipjump');void jb.offsetWidth;jb.classList.add('flipjump');setTimeout(burst,380)}
    }else if(p<1&&done){done=false;fin.classList.remove('done')}
    last=p;
  }
  let tick=false;
  addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(()=>{tick=false;update()})}},{passive:true});
  addEventListener('resize',()=>{layout();last=-1;update()});
  jb.addEventListener('animationend',()=>jb.classList.remove('flipjump'));
  layout();update();
})();
</script>
</body>'''
R('</script>\n</body>', JS)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
