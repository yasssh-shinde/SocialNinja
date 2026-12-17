// SocialNinja extension: motion layer. Vanilla versions of the React Bits ideas
// (shiny text, border glow, count-up, click spark, animated list, confetti).
// Everything here is decoration: the app works the same without it.
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const ORDER = ['saved', 'compose', 'notes', 'drafts', 'settings'];
  const COLORS = ['#FF4365', '#FFC53D', '#12C99B', '#3B5BFF', '#8A4DFF'];

  /* ---------- sliding tab indicator + directional view slide ---------- */
  const ind = $('.tab-ind');
  function moveInd(v) {
    const b = $(`.tabs [data-go="${v}"]`);
    if (!b) { ind.style.opacity = 0; return; }
    ind.style.opacity = 1;
    ind.style.width = b.offsetWidth - 16 + 'px';
    ind.style.transform = `translateX(${b.offsetLeft + 8}px)`;
  }
  function view(v, prev) {
    moveInd(v);
    const el = $('#v-' + v);
    if (!el || calm || prev == null || prev === v) return;
    const dir = ORDER.indexOf(v) > ORDER.indexOf(prev) ? 1 : -1;
    el.animate([{ opacity: 0, transform: `translateX(${24 * dir}px)` }, { opacity: 1, transform: 'none' }], { duration: 380, easing: 'cubic-bezier(.22,1,.36,1)' });
    stagger(el);
  }
  addEventListener('resize', () => moveInd($('.tabs [aria-selected="true"]')?.dataset.go));

  /* ---------- animated lists: new cards rise in, deleted cards fold away ---------- */
  const known = new WeakSet(), seenIds = new Set();
  function stagger(root) {
    if (calm) return;
    $$('.list > .card', root).slice(0, 12).forEach((c, i) => {
      c.animate([{ opacity: 0, transform: 'translateY(12px) scale(.98)' }, { opacity: 1, transform: 'none' }],
        { duration: 420, delay: i * 45, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'backwards' });
    });
  }
  new MutationObserver((muts) => {
    for (const m of muts) for (const n of m.addedNodes) {
      if (!(n instanceof HTMLElement) || !n.matches('.card') || known.has(n)) continue;
      known.add(n);
      const id = n.dataset.id;
      if (id && !seenIds.has(id)) {
        const first = seenIds.size === 0;
        seenIds.add(id);
        if (!first && !calm && document.readyState === 'complete') {
          n.animate([{ opacity: 0, transform: 'translateY(-10px) scale(.96)', filter: 'blur(4px)' }, { opacity: 1, transform: 'none', filter: 'blur(0)' }],
            { duration: 520, easing: 'cubic-bezier(.34,1.56,.64,1)' });
        }
      }
    }
  }).observe(document.body, { childList: true, subtree: true });
  // seed ids already on screen so the first paint does not count as "new"
  setTimeout(() => { $$('.card[data-id]').forEach((c) => seenIds.add(c.dataset.id)); stagger($('.view:not([hidden])')); }, 60);

  document.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-a="del"], [data-del]');
    if (!b || b.dataset.fxDone || calm) return;
    const card = b.closest('.card');
    if (!card) return;
    e.stopImmediatePropagation(); e.preventDefault();
    const h = card.offsetHeight;
    card.animate([
      { opacity: 1, transform: 'none', height: h + 'px' },
      { opacity: 0, transform: 'translateX(40px) rotate(2deg)', height: h + 'px', offset: .6 },
      { opacity: 0, height: '0px', paddingTop: 0, paddingBottom: 0, marginTop: '-8px' }
    ], { duration: 380, easing: 'cubic-bezier(.65,0,.35,1)', fill: 'forwards' }).onfinish = () => {
      b.dataset.fxDone = '1'; b.click();
    };
  }, true);

  /* ---------- click ripple ---------- */
  document.addEventListener('pointerdown', (e) => {
    const b = e.target.closest('.btn, .chip-btn, .share button, .filters button, .ai-acts button, .tabs button');
    if (!b || calm) return;
    const r = b.getBoundingClientRect(), d = Math.max(r.width, r.height) * 2;
    const s = document.createElement('span');
    s.className = 'ripple';
    s.style.cssText = `width:${d}px;height:${d}px;left:${e.clientX - r.left - d / 2}px;top:${e.clientY - r.top - d / 2}px`;
    b.appendChild(s);
    setTimeout(() => s.remove(), 650);
  });

  /* ---------- typewriter for AI text ---------- */
  function type(ta, full, keep = 0) {
    if (calm) { ta.value = full; return Promise.resolve(); }
    return new Promise((res) => {
      const start = full.slice(0, keep), rest = full.slice(keep), step = Math.max(2, Math.ceil(rest.length / 60));
      let i = 0;
      ta.classList.add('typing');
      const tick = () => {
        i += step;
        ta.value = start + rest.slice(0, i);
        ta.scrollTop = ta.scrollHeight;
        if (i < rest.length) requestAnimationFrame(tick);
        else { ta.value = full; ta.classList.remove('typing'); ta.scrollTop = 0; res(); }
      };
      tick();
    });
  }

  /* ---------- confetti burst from an element ---------- */
  function confetti(from) {
    if (calm || !from) return;
    const r = from.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    for (let i = 0; i < 46; i++) {
      const p = document.createElement('i');
      p.className = 'conf';
      p.style.background = COLORS[i % COLORS.length];
      p.style.left = cx + 'px'; p.style.top = cy + 'px';
      if (i % 3 === 0) p.style.borderRadius = '50%';
      document.body.appendChild(p);
      const a = Math.random() * Math.PI * 2, v = 60 + Math.random() * 130;
      const dx = Math.cos(a) * v, dy = Math.sin(a) * v - 80;
      p.animate([
        { transform: 'translate(-50%,-50%) rotate(0)', opacity: 1 },
        { transform: `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) rotate(${Math.random() * 540}deg)`, opacity: 1, offset: .55 },
        { transform: `translate(calc(-50% + ${dx * 1.2}px), calc(-50% + ${dy + 160}px)) rotate(${Math.random() * 720}deg)`, opacity: 0 }
      ], { duration: 1100 + Math.random() * 500, easing: 'cubic-bezier(.2,.7,.3,1)' }).onfinish = () => p.remove();
    }
  }

  /* ---------- button text morph ---------- */
  function morph(btn, label) {
    if (!btn || btn.dataset.morphing) return;
    const old = btn.innerHTML;
    btn.dataset.morphing = '1';
    btn.classList.add('morphed');
    btn.textContent = label;
    setTimeout(() => { btn.innerHTML = old; btn.classList.remove('morphed'); delete btn.dataset.morphing; }, 1500);
  }

  /* ---------- count-up numbers in the stats ---------- */
  function countUp(root) {
    $$('.stat b', root).forEach((b) => {
      const to = +b.textContent || 0;
      if (calm || !to || b.dataset.counted === String(to)) return;
      b.dataset.counted = String(to);
      const t0 = performance.now();
      const f = (t) => { const p = Math.min(1, (t - t0) / 700); b.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(f); };
      requestAnimationFrame(f);
    });
  }
  const stats = $('#stats');
  if (stats) new MutationObserver(() => countUp(stats)).observe(stats, { childList: true });

  /* ---------- empty states get a floating ninja ---------- */
  const NINJA = `<svg class="e-nj" viewBox="0 0 64 64" aria-hidden="true"><ellipse cx="32" cy="60" rx="14" ry="2.5" fill="#17123A" opacity=".1"/><circle cx="32" cy="30" r="22" fill="#fff" stroke="#17123A" stroke-width="2.5"/><clipPath id="enc"><circle cx="32" cy="30" r="22"/></clipPath><g clip-path="url(#enc)"><rect x="0" y="10" width="64" height="4" fill="#FF4365"/><rect x="0" y="14" width="64" height="4" fill="#FFC53D"/><rect x="0" y="18" width="64" height="4" fill="#12C99B"/><rect x="0" y="22" width="64" height="4" fill="#3B5BFF"/></g><rect x="16" y="30" width="32" height="11" rx="5.5" fill="#17123A"/><g class="e-eyes"><circle cx="25" cy="35.5" r="2.6" fill="#fff"/><circle cx="39" cy="35.5" r="2.6" fill="#fff"/></g></svg>`;
  $$('.empty').forEach((e, i) => e.insertAdjacentHTML('afterbegin', NINJA.replaceAll('enc', 'enc' + i)));

  /* ---------- cursor spotlight on the AI box (border glow) ---------- */
  const ai = $('#ai');
  if (ai) ai.addEventListener('pointermove', (e) => {
    const r = ai.getBoundingClientRect();
    ai.style.setProperty('--mx', e.clientX - r.left + 'px');
    ai.style.setProperty('--my', e.clientY - r.top + 'px');
  });

  window.snFx = { view, type, confetti, morph };
  requestAnimationFrame(() => { moveInd($('.tabs [aria-selected="true"]')?.dataset.go); document.body.classList.add('ready'); });
})();
