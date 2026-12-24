// Deck motion: cards pop into a hand, words light up as you read, mode cards are dealt into a fan,
// the deck shuffles into stat cards, round steps stack, the ghost word drifts, the cut cards land.
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const light = matchMedia('(pointer: coarse), (max-width: 900px)').matches;
const wide = matchMedia('(min-width: 1024px)').matches;

if (!reduce) {
  gsap.registerPlugin(ScrollTrigger);
  const spring = 'back.out(1.5)';

  // Hero: headline lines rise, the cards rise from the deck and spread into a hand
  const hand = document.querySelector('[data-hand]');
  const hero = document.querySelector('.dk-hero');
  if (hero) {
    const lines = gsap.utils.toArray('.dk-hero .mask > span');
    const bits = gsap.utils.toArray('.dk-hero [data-hero]');
    const cards = hand ? [...hand.children] : [];
    // Build the timeline first: from() tweens set their start states at once, so the text never shows early
    const tl = gsap.timeline({ delay: .25 });
    tl.fromTo(lines, { y: 0, yPercent: 110, rotation: 2.5, opacity: 0, transformOrigin: '0% 100%' }, { y: 0, yPercent: 0, rotation: 0, opacity: 1, duration: 1.5, ease: 'expo.out', stagger: .14, onComplete: () => lines.forEach(l => { gsap.set(l, { clearProps: 'all' }); l.closest('.mask')?.classList.add('done'); }) }, 0)
      .from(bits, { y: 22, opacity: 0, duration: 1.3, ease: 'power3.out', stagger: .1, clearProps: 'all' }, .7);
    if (cards.length) tl.from(cards, { y: light ? 70 : 260, x: 0, rotation: 0, opacity: 0, duration: light ? .9 : 1.2, ease: 'back.out(1.3)', stagger: .12,
      onComplete: () => { cards.forEach(c => gsap.set(c, { clearProps: 'all' })); hand.classList.add('ready'); } }, .35);
    document.documentElement.classList.remove('pre');
    gsap.to('.dk-hand', { yPercent: light ? -14 : -10, ease: 'none', scrollTrigger: { trigger: '.dk-hero', start: 'top top', end: 'bottom top', scrub: light ? .3 : true } });
  }


  // Section titles: each heading's lines rise in turn out of their masks, then the label and side copy follow
  const heads = new Set();
  gsap.utils.toArray('.mask > span').forEach(el => { if (!el.closest('.dk-hero, .hero')) heads.add(el.closest('h1, h2, h3, .h1, .h2') || el.closest('.mask')); });
  heads.forEach(h => {
    const lines = h.querySelectorAll('.mask > span');
    const group = h.closest('.dhead, .rhead, .faq-head, .dk-acc > div, .dk-press-l, .phero, .phero2, .faq-hero') || h.parentElement;
    const extras = group ? [...group.querySelectorAll('.dl, .label, .dhead-r, :scope > .lead, .faq-note')].filter(x => !x.closest('.mask')) : [];
    const tl = gsap.timeline({ scrollTrigger: { trigger: h, start: 'top 88%', once: true } });
    tl.fromTo(lines, { y: 0, yPercent: 110, rotation: 2.5, opacity: 0, transformOrigin: '0% 100%' }, { y: 0, yPercent: 0, rotation: 0, opacity: 1, duration: light ? .9 : 1.3, ease: 'expo.out', stagger: light ? .08 : .12,
      onComplete: () => lines.forEach(l => { gsap.set(l, { clearProps: 'all' }); l.closest('.mask')?.classList.add('done'); }) }, 0);
    if (extras.length) tl.fromTo(extras, { y: 18, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: 'power3.out', stagger: .08, clearProps: 'all', onComplete: () => extras.forEach(x => x.classList.add('in')) }, .25);
    extras.forEach(x => x.classList.add('pending'));
  });

  // Statement: words light up in reading order, photo chips pop in when the reader gets there
  document.querySelectorAll('[data-words]').forEach(p => {
    const items = [];
    [...p.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(t => {
          if (!t) return;
          if (/^\s+$/.test(t)) { frag.append(t); return; }
          const s = document.createElement('span'); s.className = 'w'; s.textContent = t; frag.append(s); items.push(s);
        });
        n.replaceWith(frag);
      } else if (n.classList?.contains('dk-chip')) items.push(n);
    });
    ScrollTrigger.create({ trigger: p, start: 'top 80%', end: 'bottom 45%', scrub: true,
      onUpdate: s => { const k = Math.round(s.progress * items.length); items.forEach((it, i) => it.classList.toggle('on', i < k)); } });
  });

  // Modes: dealt from one deck in the middle into a fan
  const fan = document.querySelector('[data-fan]');
  if (fan) {
    const cards = [...fan.children];
    const finish = () => { cards.forEach(c => gsap.set(c, { clearProps: 'all' })); fan.classList.add('ready'); };
    if (!light && innerWidth >= 900) {
      const fr = fan.getBoundingClientRect(), mid = fr.left + fr.width / 2;
      gsap.from(cards, { x: i => { const r = cards[i].getBoundingClientRect(); return `+=${mid - (r.left + r.width / 2)}`; }, y: '+=140', rotation: 0, opacity: 0, duration: 1.1, ease: spring, stagger: .14, onComplete: finish,
        scrollTrigger: { trigger: fan, start: 'top 78%', once: true } });
    } else {
      gsap.from(cards, { y: 60, rotation: 4, opacity: 0, duration: .9, ease: 'expo.out', stagger: .12, onComplete: finish, scrollTrigger: { trigger: fan, start: 'top 85%', once: true } });
    }
  }

  // Deal yourself in: as the table scrolls up, throw the pile and land the stat cards
  const sh = document.querySelector('[data-shuffle]');
  if (sh) {
    const pile = sh.querySelectorAll('.dk-pile .pc'), stats = sh.querySelectorAll('.pc-stat');
    if (wide && !light) {
      const END = [[-150, -4, -8], [-52, 0, -3], [52, 0, 3], [150, -4, 8]];
      gsap.set(stats, { translate: 'none', x: 0, y: 0, xPercent: -50, yPercent: -50, rotation: 0, opacity: 0 });
      gsap.set(pile, { rotation: i => (i - 2.5) * 2.2, x: i => i * 1.5, y: i => i * -1.5 });
      const tl = gsap.timeline({ scrollTrigger: { trigger: sh.querySelector('.dk-table'), start: 'top 85%', end: 'bottom 70%', scrub: .5 } });
      tl.to(pile, { x: i => (i % 2 ? 1 : -1) * (380 + i * 70), y: i => (i % 3 - 1) * 260, rotation: i => (i % 2 ? 1 : -1) * (30 + i * 12), opacity: 0, duration: 1, ease: 'power2.in', stagger: .06 }, 0)
        .to(stats, { opacity: 1, duration: .15, stagger: .18 }, .35)
        .to(stats, { xPercent: i => END[i][0] - 50, yPercent: i => END[i][1] - 50, rotation: i => END[i][2], duration: .8, ease: 'back.out(1.3)', stagger: .18 }, .35);
    } else if (pile.length) {
      // Phones and tablets: the same throw, sized for the 2x2 grid. The pile sits mid-table, flies off both sides as you
      // scroll, and each stat card is dealt from the deck into its own grid spot (offsets measured from layout, not transforms)
      const table = sh.querySelector('.dk-table'), wrap = sh.querySelector('.dk-pile');
      const fromX = el => table.offsetWidth / 2 - (el.offsetLeft + el.offsetWidth / 2);
      const fromY = el => table.offsetHeight / 2 - (el.offsetTop + el.offsetHeight / 2);
      const TILT = [-3, 2, 2.5, -2];
      gsap.set(wrap, { width: () => stats[0].offsetWidth * .9 });
      gsap.set(pile, { rotation: i => (i - 2.5) * 2.2, x: i => i * 1.2, y: i => i * -1.2 });
      // Played once on its own clock, not scrubbed: touch scrolling sends uneven updates, so a scrubbed throw stutters on phones
      gsap.set([...pile, ...stats], { force3D: true, willChange: 'transform, opacity' });
      gsap.set(stats, { x: fromX, y: fromY, rotation: i => (i - 1.5) * 4, scale: .92, opacity: 0 });
      const tl = gsap.timeline({ paused: true, defaults: { force3D: true },
        onComplete: () => gsap.set([...pile, ...stats], { willChange: 'auto' }) });
      tl.to(pile, { x: i => (i % 2 ? 1 : -1) * (innerWidth * .7 + i * 24), y: i => (i % 3 - 1) * 110, rotation: i => (i % 2 ? 1 : -1) * (24 + i * 8), opacity: 0, duration: .75, ease: 'power3.in', stagger: .05 }, .15)
        .to(stats, { opacity: 1, duration: .2, ease: 'power1.out', stagger: .12 }, .3)
        .to(stats, { x: 0, y: 0, rotation: i => TILT[i], scale: 1, duration: .95, ease: 'expo.out', stagger: .12 }, .3);
      ScrollTrigger.create({ trigger: table, start: 'top 72%', once: true, onEnter: () => tl.play() });
    }
  }

  // Round steps: sticky cards. Each new card tilts in and lands on its tab line; the ones underneath shrink and darken a step each time
  const steps = gsap.utils.toArray('.dk-step');
  if (steps.length) {
    if (wide && !light) {
      const css = getComputedStyle(steps[0].parentElement), TOP = parseFloat(css.getPropertyValue('--top')) || 104, TAB = parseFloat(css.getPropertyValue('--tab')) || 72;
      steps.forEach((s, i) => {
        const land = `top ${TOP + i * TAB}px`;
        if (i) gsap.fromTo(s, { rotation: i % 2 ? 2.2 : -2.2, y: 40 }, { rotation: 0, y: 0, ease: 'none', scrollTrigger: { trigger: s, start: 'top bottom', end: land, scrub: .5 } });
        steps.slice(i + 1).forEach((next, k) => {
          const depth = k + 1;
          gsap.fromTo(s, { scale: 1 - (depth - 1) * .04, '--dim': (depth - 1) * .14 }, { scale: 1 - depth * .04, '--dim': depth * .14, ease: 'none', immediateRender: false,
            scrollTrigger: { trigger: next, start: 'top bottom', end: `top ${TOP + (i + depth) * TAB}px`, scrub: .5 } });
        });
      });
    } else {
      // Phones and tablets: the step cards are dealt across the swipe rail, one after another, each tilting flat as it lands
      gsap.from(steps, { x: 90, y: 30, rotation: i => (i % 2 ? -5 : 5), opacity: 0, duration: .9, ease: 'back.out(1.3)', stagger: .12, clearProps: 'all',
        scrollTrigger: { trigger: steps[0].parentElement, start: 'top 85%', once: true } });
    }
  }

  // Ghost word drifts across the section
  document.querySelectorAll('[data-ghost]').forEach(g => {
    gsap.fromTo(g, { xPercent: 10 }, { xPercent: -10, ease: 'none', scrollTrigger: { trigger: g.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  // Cut the deck: two cards slap down
  const cut = document.querySelector('[data-cut]');
  if (cut) gsap.from(cut.children, { y: '+=240', rotation: 0, opacity: 0, duration: 1, ease: spring, stagger: .15, clearProps: 'all', scrollTrigger: { trigger: cut, start: 'top 80%', once: true } });

  // Mode, stat and strip cards tilt toward the cursor a touch
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('.dk-spec').forEach(el => {
      const rx = gsap.quickTo(el, 'rotationX', { duration: .6, ease: 'power3.out' }), ry = gsap.quickTo(el, 'rotationY', { duration: .6, ease: 'power3.out' });
      gsap.set(el, { transformPerspective: 900 });
      el.addEventListener('pointermove', e => { const r = el.getBoundingClientRect(); ry(((e.clientX - r.left) / r.width - .5) * 6); rx(-((e.clientY - r.top) / r.height - .5) * 6); });
      el.addEventListener('pointerleave', () => { rx(0); ry(0); });
    });
  }

  addEventListener('load', () => ScrollTrigger.refresh());
}

// Card press: the nomination card fills in as you type and gets stamped on submit (works without motion too)
document.querySelectorAll('[data-press]').forEach(form => {
  const card = document.querySelector('[data-card]'); if (!card) return;
  const outs = {}; card.querySelectorAll('[data-out]').forEach(o => { outs[o.dataset.out] = o; o.dataset.ph = o.textContent; o.classList.add('ph'); });
  let t;
  form.querySelectorAll('[data-bind]').forEach(inp => inp.addEventListener('input', () => {
    const o = outs[inp.dataset.bind]; if (!o) return;
    const v = inp.value.trim(); o.textContent = v || o.dataset.ph; o.classList.toggle('ph', !v);
    card.classList.remove('stamped'); card.classList.add('tap'); clearTimeout(t); t = setTimeout(() => card.classList.remove('tap'), 140);
  }));
  form.addEventListener('submit', () => { if (!form.querySelector('.ok')?.hidden) { card.classList.remove('stamped'); void card.offsetWidth; card.classList.add('stamped'); } });
});

// Lineup: picking a product card swaps the big feature above it
const lu = document.querySelector('[data-lineup]'), luData = document.getElementById('lineup-data');
if (lu && luData) {
  const data = Object.fromEntries(JSON.parse(luData.textContent).map(p => [p.id, p]));
  const f = k => lu.querySelector(`[data-f="${k}"]`);
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const tabs = [...document.querySelectorAll('[data-pick]')];
  const fill = p => {
    f('ph').innerHTML = p.img ? `<img src="${esc(p.img)}" alt="${esc(p.alt)}" data-fit="${p.fit}" decoding="async" />` : `<div class="ph">Product image<br/>${esc(p.name)}</div>`;
    f('ix').textContent = Math.floor(p.price); f('sku').textContent = p.sku; f('name').textContent = p.name;
    f('price').textContent = '$' + p.price.toFixed(2);
    f('rows').innerHTML = p.rows.map(([t, d]) => `<div><dt>${esc(t)}</dt><dd>${esc(d)}</dd></div>`).join('');
    const cta = f('cta'); cta.href = p.href; f('ctat').textContent = p.cta;
    if (p.buy) cta.dataset.add = p.id; else cta.removeAttribute('data-add');
    f('note').innerHTML = `<b>${esc(p.note[0])}</b> ${esc(p.note[1])}`;
  };
  tabs.forEach(t => t.addEventListener('click', () => {
    const p = data[t.dataset.pick]; if (!p || t.getAttribute('aria-pressed') === 'true') return;
    tabs.forEach(x => { const on = x === t; x.setAttribute('aria-pressed', on ? 'true' : 'false'); x.querySelector('.dk-prod-f span').textContent = on ? 'Showing' : 'View'; });
    const parts = [lu.querySelector('.dk-buy-art'), lu.querySelector('.dk-spec')];
    if (reduce) { fill(p); return; }
    gsap.timeline()
      .to(parts, { y: 16, opacity: 0, duration: .22, ease: 'power2.in', stagger: .04 })
      .add(() => fill(p))
      .to(parts, { y: 0, opacity: 1, duration: .6, ease: 'power3.out', stagger: .06, clearProps: 'transform,opacity' });
    if (lu.getBoundingClientRect().top < 0) { if (window.lenis) window.lenis.scrollTo(lu, { offset: -96, duration: 1 }); else lu.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  }));
}
// Product grid on its own (no spotlight on the page): cards link to the product
if (!lu) document.querySelectorAll('[data-pick][data-href]').forEach(t => t.addEventListener('click', () => { location.href = t.dataset.href; }));
