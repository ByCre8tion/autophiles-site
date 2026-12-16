// Motion system: GSAP + ScrollTrigger + Lenis.
// Desktop gets everything. Touch and small screens get a lighter set. Reduced motion gets none.
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import { scrubZoom } from './scrubzoom.js';

const root = document.documentElement;
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const light = matchMedia('(pointer: coarse), (max-width: 900px)').matches;
const ease = 'expo.out';
// Mark an element finished so its CSS start state no longer applies, then drop inline styles
const done = el => { el.classList.add('done'); el.closest('.mask')?.classList.add('done'); gsap.set(el, { clearProps: 'all' }); };
const esc = t => t.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

// Pinned zoom section first, so pins below it measure after it (draws a still even with reduced motion)
document.querySelectorAll('[data-scrubzoom]').forEach(scrubZoom);

if (reduce) root.classList.remove('pre');
if (!reduce) {
  gsap.registerPlugin(ScrollTrigger);
  // Phones: the address bar showing and hiding resizes the viewport; do not re-measure every trigger for it (that is the jump)
  ScrollTrigger.config({ ignoreMobileResize: true });
  root.classList.add('motion');

  if (!light) {
    const lenis = new Lenis({ lerp: 0.1, smoothWheel: true, wheelMultiplier: 1 }); window.lenis = lenis;
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(a => a.addEventListener('click', e => { const t = document.querySelector(a.getAttribute('href')); if (t) { e.preventDefault(); lenis.scrollTo(t, { duration: 1.2, offset: -88 }); } }));
  }

  // Hero: headline rises, box art wipes up, the pump drops in, then the stamp slams down
  const hero = document.querySelector('.hero');
  if (hero) {
    const lines = gsap.utils.toArray('.hero .mask > span');
    const art = hero.querySelector('.hero-art .slot');
    const tl = gsap.timeline({ delay: .1 });
    tl.fromTo(lines, { yPercent: 105 }, { yPercent: 0, duration: 1.1, ease, stagger: .12, onComplete: () => lines.forEach(done) }, 0);
    tl.from('.hero [data-hero]', { y: 24, opacity: 0, duration: .9, ease, stagger: .08, clearProps: 'all' }, .3);
    if (art) tl.fromTo(art, { clipPath: 'inset(100% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.25, ease: 'expo.inOut', clearProps: 'clipPath' }, .15);
    if (art) tl.fromTo(art.querySelector('img, .ph'), { scale: 1.18 }, { scale: 1, duration: 1.6, ease, clearProps: 'transform' }, .15);
    const bg = hero.querySelector('[data-hero-img]');
    if (bg) tl.fromTo(bg, { scale: 1.08 }, { scale: 1, duration: 2.4, ease, clearProps: 'transform' }, 0);
    if (hero.querySelector('.hero-art .meter')) tl.from('.hero-art .meter', { yPercent: -60, opacity: 0, duration: .8, ease, clearProps: 'opacity' }, .95);
    const slam = hero.querySelector('[data-slam]');
    if (slam) {
      tl.fromTo(slam, { scale: 1.8, opacity: 0, rotate: -18 }, { scale: 1, opacity: 1, rotate: -8, duration: .3, ease: 'power4.in', clearProps: 'transform,opacity' }, 1.4);
      tl.fromTo('.hero-art .tilt', { y: 0 }, { y: 4, duration: .06, ease: 'power1.out', yoyo: true, repeat: 1, clearProps: 'y' }, 1.7);
    }
    root.classList.remove('pre');

    if (!light) {
      // Scroll drift: art rises faster than the copy
      if (bg) gsap.to(bg, { yPercent: 10, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
      if (hero.querySelector('.hero-art')) gsap.to('.hero-art', { yPercent: -10, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
      gsap.to('.hero-copy', { yPercent: 8, opacity: .35, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
      // Box tilts toward the cursor
      const tilt = hero.querySelector('[data-tilt]');
      if (tilt && matchMedia('(hover: hover) and (pointer: fine)').matches) {
        const rx = gsap.quickTo(tilt, 'rotationX', { duration: .7, ease: 'power3.out' });
        const ry = gsap.quickTo(tilt, 'rotationY', { duration: .7, ease: 'power3.out' });
        hero.addEventListener('pointermove', e => { const r = hero.getBoundingClientRect(); ry(((e.clientX - r.left) / r.width - .5) * 9); rx(-((e.clientY - r.top) / r.height - .5) * 7); });
        hero.addEventListener('pointerleave', () => { rx(0); ry(0); });
      }
    }
  } else if (!document.querySelector('.dk-hero')) root.classList.remove('pre');

  // Marquee leans with scroll speed
  const skew = document.querySelector('.marquee .skew');
  if (skew && !light) {
    const set = gsap.quickTo(skew, 'skewX', { duration: .5, ease: 'power3.out' });
    ScrollTrigger.create({ onUpdate: s => set(gsap.utils.clamp(-10, 10, s.getVelocity() / -250)) });
    ScrollTrigger.addEventListener('scrollEnd', () => set(0));
  }

  // Section titles: handled in deck.js (smoother line-by-line rise)

  // Generic rise
  gsap.utils.toArray('[data-rise]').forEach(el => {
    gsap.fromTo(el, { opacity: 0, y: light ? 18 : 32 }, { opacity: 1, y: 0, duration: light ? .75 : 1, ease, onComplete: () => done(el), scrollTrigger: { trigger: el, start: 'top 92%', once: true } });
  });

  // Cards dealt onto the table (mode cards too on small screens)
  const deals = gsap.utils.toArray('[data-deal]');
  if (light) deals.push(...document.querySelectorAll('.modes.stack'));
  deals.forEach(group => {
    gsap.from(group.children, { yPercent: 18, rotate: 3.5, scale: .94, opacity: 0, duration: 1.15, ease, stagger: .12, clearProps: 'all', scrollTrigger: { trigger: group, start: 'top 85%', once: true } });
  });

  // Vehicle Trivia card flips once on its own to show there is a front, unless someone already tapped it
  const vt = document.querySelectorAll('.flats .flip')[1];
  if (vt) {
    let touched = false; vt.addEventListener('click', () => { touched = true; }, { once: true });
    ScrollTrigger.create({ trigger: vt, start: 'top 70%', once: true, onEnter: () => {
      setTimeout(() => { if (touched) return; vt.setAttribute('aria-pressed', 'true');
        setTimeout(() => { if (!touched) vt.setAttribute('aria-pressed', 'false'); }, 1800); }, 900);
    } });
  }

  // Mode cards stack on desktop: the card underneath settles back as the next one lands
  if (!light) {
    const modes = gsap.utils.toArray('.modes.stack .mode');
    modes.forEach((m, i) => {
      const next = modes[i + 1]; if (!next) return;
      gsap.to(m, { scale: .95, ease: 'none', scrollTrigger: { trigger: next, start: 'top bottom', end: `top ${108 + (i + 1) * 22}px`, scrub: true } });
    });
  }

  // Every card climbs: pin the section and step through Q1, Q2, Q3
  const climb = document.querySelector('[data-climb]');
  if (climb && !light) {
    const list = climb.querySelector('.climb'), card = climb.querySelector('.gnx');
    const rows = climb.querySelectorAll('.climb li'), qs = climb.querySelectorAll('.gnx .qq');
    ScrollTrigger.create({
      trigger: climb, start: 'top top', end: '+=1000', pin: true,
      onToggle: s => { list.classList.toggle('scrubbing', s.isActive); card.classList.toggle('scrubbing', s.isActive); },
      onUpdate: s => { const k = Math.min(2, Math.floor(s.progress * 3)); rows.forEach((r, i) => r.classList.toggle('on', i === k)); qs.forEach((q, i) => q.classList.toggle('on', i === k)); }
    });
  }

  // Words fill in as you read
  gsap.utils.toArray('[data-scrub]').forEach(p => {
    p.innerHTML = p.textContent.trim().split(/\s+/).map(w => `<span class="w">${esc(w)}</span>`).join(' ');
    gsap.to(p.querySelectorAll('.w'), { opacity: 1, ease: 'none', stagger: .1, scrollTrigger: { trigger: p, start: 'top 82%', end: 'bottom 50%', scrub: true } });
  });

  // Photos open up from a frame as they scroll in
  gsap.utils.toArray('.scale-in').forEach(el => {
    const st = { trigger: el, start: 'top 95%', end: 'top 40%', scrub: true };
    gsap.fromTo(el, { clipPath: 'inset(7% 7% 7% 7%)' }, { clipPath: 'inset(0% 0% 0% 0%)', ease: 'none', scrollTrigger: st });
    const img = el.querySelector('img, .ph'); if (img) gsap.fromTo(img, { scale: 1.22 }, { scale: 1, ease: 'none', scrollTrigger: { ...st } });
  });

  // Stamp press (the hero stamp has its own slam)
  gsap.utils.toArray('.stamp:not([data-slam])').forEach(s => {
    gsap.fromTo(s, { scale: 1.6, opacity: 0, rotate: -16 }, { scale: 1, opacity: 1, rotate: -8, duration: .3, ease: 'power4.in', clearProps: 'transform,opacity', scrollTrigger: { trigger: s, start: 'top 85%', once: true } });
  });

  // Line drawing wipe, desktop only
  if (!light) gsap.utils.toArray('[data-wipe]').forEach(el => {
    gsap.fromTo(el, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: 1.6, ease: 'power2.inOut', clearProps: 'clipPath', scrollTrigger: { trigger: el, start: 'top 80%', once: true } });
  });

  // Footer words rise
  const king = gsap.utils.toArray('.ftr .king b');
  if (king.length) gsap.from(king, { yPercent: 110, duration: 1, ease, stagger: .12, scrollTrigger: { trigger: '.ftr .king', start: 'top 92%', once: true } });

  // Die roll on the Track Day tile
  const die = document.querySelector('[data-die-auto]');
  if (die) ScrollTrigger.create({ trigger: die, start: 'top 85%', once: true, onEnter: () => { let n = 0; const id = setInterval(() => { die.textContent = 1 + Math.floor(Math.random() * 6); if (++n > 8) { clearInterval(id); die.textContent = '6'; } }, 80); } });

  // Fonts and late images shift layout: re-measure pins once everything is in
  addEventListener('load', () => ScrollTrigger.refresh());
}

// Pump meters roll in every tier except reduced motion (they rest on the value)
document.querySelectorAll('[data-pump]').forEach(p => {
  // Wheels ship empty so the price reads once (aria label); the roller digits are built here
  p.querySelectorAll('.wheel[data-d]').forEach(w => { if (!w.firstChild) { const s = document.createElement('div'); s.className = 'strip'; s.dataset.d = w.dataset.d; s.innerHTML = Array.from({ length: 30 }, (_, i) => `<span>${i % 10}</span>`).join(''); w.appendChild(s); } });
  const strips = [...p.querySelectorAll('.strip')];
  const land = s => `translateY(-${(20 + +s.dataset.d) * (100 / 30)}%)`;
  if (reduce) { strips.forEach(s => { s.style.transform = land(s); }); return; }
  const go = () => strips.forEach((s, i) => { s.style.transition = `transform ${1.4 + (strips.length - i) * .2}s cubic-bezier(.16,1,.3,1) .35s`; s.style.transform = land(s); });
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { go(); io.disconnect(); } }, { threshold: .4 });
  io.observe(p);
});
