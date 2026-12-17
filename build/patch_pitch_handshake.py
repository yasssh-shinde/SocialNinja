"""Adds the ninja x seofox.io handshake scene to the bottom of the pitch. Run once."""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
if 'class="deal' in s:
    sys.exit('already patched')
def R(a, b):
    global s
    assert s.count(a) == 1, 'anchor: ' + a[:60]
    s = s.replace(a, b, 1)

CSS = r'''
/* handshake at the bottom */
.deal{max-width:470px;margin:70px auto 0}
.deal svg{width:100%;height:auto;overflow:visible}
.deal p{margin-top:6px;font-size:16px;font-weight:600;color:#BDB8E0}
.hs-n,.hs-w{opacity:0;transition:transform 1.1s cubic-bezier(.2,.9,.3,1),opacity .6s}
.hs-n{transform:translateX(-110px)}.hs-w{transform:translateX(110px)}
.deal.in .hs-n,.deal.in .hs-w{opacity:1;transform:none}
.deal .ol{stroke:rgba(255,255,255,.75);stroke-width:2}
.hs-arm-n{transform-box:view-box;transform-origin:166px 128px}
.hs-arm-w{transform-box:view-box;transform-origin:280px 128px}
.deal.in .hs-arm-n{animation:shkN 3.6s ease-in-out 1.15s infinite}
.deal.in .hs-arm-w{animation:shkW 3.6s ease-in-out 1.15s infinite}
@keyframes shkN{0%,42%,100%{transform:none}8%,26%{transform:rotate(8deg)}17%,35%{transform:rotate(-5deg)}}
@keyframes shkW{0%,42%,100%{transform:none}8%,26%{transform:rotate(-8deg)}17%,35%{transform:rotate(5deg)}}
.hs-pony{transform-box:fill-box;transform-origin:0 0;animation:pony 1.8s ease-in-out infinite alternate}
@keyframes pony{from{transform:rotate(-6deg)}to{transform:rotate(8deg)}}
.spk{opacity:0;transform-box:fill-box;transform-origin:center}
.deal.in .spk{animation:spk 3.6s ease-out 1.15s infinite}
.deal.in .spk:nth-of-type(2){animation-delay:1.3s}.deal.in .spk:nth-of-type(3){animation-delay:1.45s}
@keyframes spk{0%{opacity:0;transform:scale(.2)}12%{opacity:1;transform:scale(1.15) rotate(20deg)}34%{opacity:0;transform:scale(.6) rotate(45deg)}100%{opacity:0}}
.hs-blink{transform-box:fill-box;transform-origin:center;animation:blink 3.7s infinite}
'''
R('\n.rv{opacity:0;transform:translateY(26px)', CSS + '\n.rv{opacity:0;transform:translateY(26px)')

SVG = '''    <div class="deal rv" role="img" aria-label="The SocialNinja ninja shaking hands with a woman from the seofox.io team">
      <svg viewBox="0 0 440 250" aria-hidden="true">
        <defs><clipPath id="hs-head"><circle cx="138" cy="74" r="38"/></clipPath></defs>
        <ellipse cx="140" cy="236" rx="52" ry="7" fill="rgba(0,0,0,.28)"/><ellipse cx="300" cy="236" rx="48" ry="7" fill="rgba(0,0,0,.28)"/>
        <!-- ninja -->
        <g class="hs-n">
          <g class="nj-tails"><path class="t1" d="M102 62 C 88 56, 78 50, 66 52" stroke="#FF4365"/><path class="t2" d="M102 68 C 90 71, 80 78, 70 86" stroke="#FFC53D"/></g>
          <rect class="ol" x="110" y="128" width="13" height="40" rx="6.5" fill="#17123A" transform="rotate(8 116 130)"/>
          <rect class="ol" x="120" y="172" width="16" height="58" rx="8" fill="#17123A"/><rect class="ol" x="144" y="172" width="16" height="58" rx="8" fill="#17123A"/>
          <rect class="ol" x="110" y="114" width="60" height="70" rx="22" fill="#17123A"/>
          <rect x="110" y="154" width="60" height="10" fill="#0B0820" stroke="#FFC53D" stroke-width="1.6"/>
          <path d="M126 164l-6 13M132 164l2 14" stroke="#0B0820" stroke-width="4.5" stroke-linecap="round"/>
          <circle class="ol" cx="138" cy="74" r="38" fill="#17123A"/>
          <g clip-path="url(#hs-head)"><rect x="96" y="45" width="90" height="6" fill="#FF4365"/><rect x="96" y="51" width="90" height="6" fill="#FFC53D"/><rect x="96" y="57" width="90" height="6" fill="#12C99B"/><rect x="96" y="63" width="90" height="6" fill="#3B5BFF"/></g>
          <rect x="110" y="74" width="62" height="19" rx="9.5" fill="#FFE2CF"/>
          <path d="M131 84c2.2-2.4 5.4-2.4 7.6 0M151 84c2.2-2.4 5.4-2.4 7.6 0" fill="none" stroke="#17123A" stroke-width="3" stroke-linecap="round"/>
          <g class="hs-arm-n"><path d="M166 128 L 212 150" stroke="rgba(255,255,255,.75)" stroke-width="18" stroke-linecap="round"/><path d="M166 128 L 212 150" stroke="#17123A" stroke-width="14" stroke-linecap="round"/><circle cx="215" cy="151" r="10" fill="#17123A" class="ol"/></g>
        </g>
        <!-- seofox.io team member -->
        <g class="hs-w">
          <path class="hs-pony" d="M322 52 C 344 56, 350 84, 340 112 C 336 92, 332 74, 318 66 Z" fill="#2B1B17" stroke="rgba(255,255,255,.5)" stroke-width="1.5"/>
          <rect x="304" y="132" width="13" height="40" rx="6.5" fill="#8A4DFF" transform="rotate(-8 310 134)"/>
          <rect x="284" y="176" width="15" height="54" rx="7" fill="#2A2350" stroke="rgba(255,255,255,.4)" stroke-width="1.5"/><rect x="304" y="176" width="15" height="54" rx="7" fill="#2A2350" stroke="rgba(255,255,255,.4)" stroke-width="1.5"/>
          <rect x="279" y="228" width="22" height="8" rx="4" fill="#FF4365"/><rect x="301" y="228" width="22" height="8" rx="4" fill="#FF4365"/>
          <rect x="294" y="98" width="14" height="16" rx="5" fill="#B97A56"/>
          <path d="M274 130 C 274 116, 284 108, 301 108 C 318 108, 328 116, 328 130 L 330 184 L 272 184 Z" fill="#8A4DFF"/>
          <path d="M290 110 L 301 132 L 312 110 Z" fill="#12C99B"/>
          <rect x="305" y="139" width="44" height="14" rx="4" fill="#fff" transform="rotate(-3 327 146)"/>
          <text x="327" y="149.5" text-anchor="middle" font-family="Inter,sans-serif" font-size="8" font-weight="800" fill="#17123A" transform="rotate(-3 327 146)">seofox.io</text>
          <circle cx="300" cy="72" r="30" fill="#B97A56"/>
          <path d="M270 72 C 268 46, 286 36, 302 36 C 322 36, 334 50, 331 70 C 322 58, 306 52, 290 54 C 282 56, 276 62, 270 72 Z" fill="#2B1B17" stroke="rgba(255,255,255,.5)" stroke-width="1.5"/>
          <g class="hs-blink"><ellipse cx="287" cy="73" rx="2.6" ry="3.2" fill="#2B1B17"/><ellipse cx="302" cy="73" rx="2.6" ry="3.2" fill="#2B1B17"/></g>
          <path d="M286 84c3.5 3.5 9 3.5 12.5 0" fill="none" stroke="#2B1B17" stroke-width="2.4" stroke-linecap="round"/>
          <circle cx="281" cy="80" r="3.5" fill="#E8907A" opacity=".6"/>
          <circle cx="321" cy="80" r="3" fill="#FFC53D"/>
          <g class="hs-arm-w"><path d="M280 128 L 230 150" stroke="#8A4DFF" stroke-width="15" stroke-linecap="round"/><path d="M238 146.5 L 233 148.8" stroke="#fff" stroke-width="15" stroke-linecap="butt"/><circle cx="226" cy="152" r="9.5" fill="#B97A56"/></g>
        </g>
        <path class="spk" d="M220 96l3 9 9 3-9 3-3 9-3-9-9-3 9-3z" fill="#FFC53D"/>
        <path class="spk" d="M196 112l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="#12C99B"/>
        <path class="spk" d="M246 110l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="#FF4365"/>
      </svg>
      <p>Let's shake on the next 90 days.</p>
    </div>
'''
R('    <div class="logos rv">\n      <span class="lg-sn" role="img" aria-label="SocialNinja" style="color:#fff">',
  SVG + '    <div class="logos rv">\n      <span class="lg-sn" role="img" aria-label="SocialNinja" style="color:#fff">')
R('.close .logos{justify-content:center;margin-top:60px}', '.close .logos{justify-content:center;margin-top:40px}')
open(p, 'w', encoding='utf-8').write(s)
print('patched')
