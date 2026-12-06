// Moves for the retro kit: light sweep, flip digits, ticket tear, line draw, warranty stamp, carbon print,
// paint split, Polaroid wall scrub, sticky sub nav. Transform and opacity only on scroll; reduced motion rests.
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const light = reduce || matchMedia('(max-width: 899px)').matches || matchMedia('(hover: none)').matches;
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const ease = 'expo.out';

// Light sweep follows the cursor on stencil surfaces
if (!light) $$('[data-sweep]').forEach(s => {
  const mx = gsap.quickTo(s, '--mx', { duration: .9, ease: 'power3.out', unit: '%' }), my = gsap.quickTo(s, '--my', { duration: .9, ease: 'power3.out', unit: '%' });
  s.addEventListener('pointermove', e => { const r = s.getBoundingClientRect(); mx(((e.clientX - r.left) / r.width) * 100); my(((e.clientY - r.top) / r.height) * 100); });
});

// Flip digits roll to their value when seen
$$('[data-flip]').forEach(f => {
  const rolls = $$('.r', f);
  const land = r => { r.style.transform = `translateY(-${+r.dataset.d * 10}%)`; };
  if (reduce) { rolls.forEach(land); return; }
  rolls.forEach(r => { r.style.transform = 'translateY(0)'; });
  const io = new IntersectionObserver(([e]) => { if (!e.isIntersecting) return; rolls.forEach((r, i) => { r.style.transitionDelay = `${.12 + i * .09}s`; land(r); }); io.disconnect(); }, { threshold: .5 });
  io.observe(f);
});
// A flip counter can be re targeted: el.dispatchEvent(new CustomEvent('flip', { detail: '12.99' }))
document.addEventListener('flip', e => {
  const f = e.target.closest('[data-flip]'); if (!f) return;
  const s = String(e.detail), digits = s.replace(/\D/g, '').split(''), rolls = $$('.r', f);
  rolls.forEach((r, i) => { const d = digits[i] ?? '0'; r.dataset.d = d; r.style.transitionDelay = `${i * .06}s`; r.style.transform = `translateY(-${+d * 10}%)`; });
  f.setAttribute('aria-label', s);
});

// Line drawings draw themselves on first view
const drawables = $$('[data-draw]').filter(el => el.tagName === 'svg' || el.querySelector('svg'));
drawables.forEach(el => {
  const svg = el.tagName === 'svg' ? el : el.querySelector('svg');
  const shapes = $$('path, line, polyline, circle, rect', svg).filter(s => s.getTotalLength);
  if (reduce || !shapes.length) return;
  shapes.forEach(s => { let L = 10; try { L = s.getTotalLength() || 10; } catch {} if (s.tagName === 'circle' || s.tagName === 'rect') L = Math.max(L, 10); s.style.strokeDasharray = L; s.style.strokeDashoffset = L; });
  const io = new IntersectionObserver(([e]) => { if (!e.isIntersecting) return; const small = el.classList.contains('ico');
    gsap.to(shapes, { strokeDashoffset: 0, duration: small ? .6 : 1.4, ease: 'power2.inOut', stagger: small ? .05 : .08, onComplete: () => shapes.forEach(s => { s.style.strokeDasharray = ''; s.style.strokeDashoffset = ''; }) }); io.disconnect(); }, { threshold: .3 });
  io.observe(el);
});

// Warranty card: the Registered stamp presses when the form becomes valid, again on submit
$$('[data-warranty]').forEach(f => {
  const email = f.querySelector('input[type=email]');
  const check = () => f.classList.toggle('valid', email.validity.valid && email.value.length > 3);
  email.addEventListener('input', check);
  f.addEventListener('submit', () => { if (f.checkValidity()) f.classList.add('done'); });
});

// Tickets: close siblings in the same group when one opens
$$('.ticket').forEach(t => t.addEventListener('toggle', () => { if (!t.open) return; $$(`.ticket[data-group="${t.dataset.group}"]`).forEach(o => { if (o !== t && o.open) o.open = false; }); }));
// Ticket lookup filter
$$('[data-ticket-search]').forEach(inp => {
  const tickets = $$('.ticket'); const groups = $$('.ftabs button');
  inp.addEventListener('input', () => { const q = inp.value.trim().toLowerCase(); tickets.forEach(t => { const hit = !q || t.textContent.toLowerCase().includes(q); t.style.opacity = hit ? '' : '.25'; t.style.pointerEvents = hit ? '' : 'none'; }); });
});
// Folder tabs filter tickets by group
$$('[data-ftabs]').forEach(bar => {
  const btns = $$('button', bar), tickets = $$('.ticket');
  const apply = g => { btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.g === g))); tickets.forEach(t => { t.hidden = g !== 'all' && t.dataset.group !== g; }); };
  btns.forEach(b => b.addEventListener('click', () => apply(b.dataset.g)));
  const pre = new URLSearchParams(location.search).get('for'); apply(btns.some(b => b.dataset.g === pre) ? pre : 'all');
  if (location.hash) { const t = document.querySelector(location.hash); if (t?.classList.contains('ticket')) { apply('all'); t.open = true; t.scrollIntoView({ block: 'center' }); } }
});

// Carbon copy: children print in one by one
$$('.print-in').forEach(el => {
  const go = () => { $$(':scope > *', el).forEach((c, i) => { c.style.animationDelay = `${i * .09}s`; }); el.classList.add('go'); };
  if (reduce) { el.classList.add('go'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { go(); io.disconnect(); } }, { threshold: .2 }); io.observe(el);
  new MutationObserver(() => { el.classList.remove('go'); requestAnimationFrame(go); }).observe(el, { childList: true });
});

// Paint split moves with scroll on the collab page
$$('.split[data-scrub]').forEach(sec => {
  if (light) { sec.style.setProperty('--cut', '46%'); return; }
  gsap.fromTo(sec, { '--cut': '74%' }, { '--cut': '28%', ease: 'none', scrollTrigger: { trigger: sec, start: 'top bottom', end: 'bottom top', scrub: .6 } });
});

// Polaroid wall: pinned horizontal scrub on desktop, plain grid otherwise
$$('[data-wall-scrub]').forEach(wrap => {
  const track = wrap.querySelector('.wall-track'); if (!track || light) return;
  const dist = () => track.scrollWidth - wrap.clientWidth;
  if (dist() < 80) return;
  gsap.to(track, { x: () => -dist(), ease: 'none', scrollTrigger: { trigger: wrap, start: 'top 80px', end: () => `+=${dist()}`, pin: true, scrub: .8, invalidateOnRefresh: true, anticipatePin: 1 } });
});

// Sticky sub nav highlights the section in view
$$('.sticky-sub').forEach(nav => {
  const links = $$('a', nav), secs = links.map(a => document.querySelector(a.getAttribute('href'))).filter(Boolean);
  if (!secs.length) return;
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); }), { rootMargin: '-30% 0px -60% 0px' });
  secs.forEach(s => io.observe(s));
});

// Drive in screen: lights drop when the video plays
$$('.drivein').forEach(d => {
  const btn = d.querySelector('.play'), sec = d.closest('.lot-dim'), vid = d.querySelector('video');
  btn?.addEventListener('click', () => { d.classList.add('playing'); if (sec) sec.style.backgroundColor = '#141414'; if (vid) { vid.controls = true; vid.play?.(); } });
});

// Hero rise for retro heroes
$$('[data-rhero]').forEach(h => {
  if (reduce) return;
  const tl = gsap.timeline({ defaults: { ease } });
  tl.from(h.querySelectorAll('[data-r]'), { y: 28, opacity: 0, duration: 1, stagger: .12 }, .1);
});

addEventListener('load', () => ScrollTrigger.refresh());
