// Accordions, tabs, card flips, cart, forms. Works without motion.js.
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

// Stand in photos fall back to the Higgsfield originals until prep-images.sh has run
const CDN = 'https://d8j0ntlcm91z4.cloudfront.net/user_35tLGLYteZIKJz8NTX4aURcTw1k/';
const fall = img => { const id = (window.AP_GEN || {})[img.dataset.gen]; if (id && !img.dataset.fell) { img.dataset.fell = '1'; img.src = CDN + id + '.png'; } };
const wireImgs = (root = document) => $$('img[data-gen]', root).forEach(img => { img.addEventListener('error', () => fall(img)); if (img.complete && img.naturalWidth === 0) fall(img); });
wireImgs();

// Toast
const toast = document.createElement('div'); toast.className = 'toast'; toast.setAttribute('role', 'status'); document.body.appendChild(toast);
let tt; const say = m => { toast.textContent = m; toast.classList.add('show'); clearTimeout(tt); tt = setTimeout(() => toast.classList.remove('show'), 2800); };

// ---------- Cart (this browser only; Shopify replaces it) ----------
const CAT = {
  starter: { name: 'General Starter Deck', price: 29.99, img: 'r-pk-starter', url: '/products/general-starter-deck' },
  expansion: { name: 'Squarebody Syndicate Expansion', price: 12.99, img: 'r-pk-expansion', url: '/products/squarebody-syndicate-expansion' },
  booster: { name: 'Squarebody Syndicate Booster', price: 4.99, img: 'r-pk-sbpack', url: '/products/squarebody-syndicate-booster' },
};
const read = () => { try { return JSON.parse(localStorage.getItem('ap_cart')) || {}; } catch { return {}; } };
const write = c => { try { localStorage.setItem('ap_cart', JSON.stringify(c)); } catch {} render(); };
const money = n => '$' + n.toFixed(2);
const setQty = (id, n) => { const c = read(); if (n <= 0) delete c[id]; else c[id] = Math.min(20, n); write(c); };
function render() {
  const c = read(); const n = Object.entries(c).reduce((a, [id, q]) => a + q + (id === 'starter' ? q : 0), 0);
  $$('[data-cart-count]').forEach(el => { el.textContent = n; el.toggleAttribute('data-zero', n === 0); });
  const lines = $('#cart-lines'); if (!lines) return;
  const ids = Object.keys(c).filter(id => CAT[id]);
  $('#cart-empty').hidden = ids.length > 0; $('#cart-full').hidden = ids.length === 0;
  let sub = 0, save = 0; lines.innerHTML = '';
  const slot = k => `<div class="slot"><img src="/media/gen/${k}.jpg" data-gen="${k}" alt=""></div>`;
  ids.forEach(id => {
    const p = CAT[id], q = c[id]; sub += p.price * q;
    lines.insertAdjacentHTML('beforeend', `<li class="line">${slot(p.img)}<div><a class="nm" href="${p.url}">${p.name}</a><span class="meta">Pre-order · Est. ship spring 2027</span><div class="qty"><button type="button" data-set="${id}" data-d="-1" aria-label="Remove one ${p.name}">−</button><output>${q}</output><button type="button" data-set="${id}" data-d="1" aria-label="Add one ${p.name}">+</button></div></div><div class="pr">${money(p.price * q)}<button type="button" class="rm" data-rm="${id}">Remove</button></div></li>`);
    if (id === 'starter') { save += 12.99 * q; lines.insertAdjacentHTML('beforeend', `<li class="line gift">${slot('r-pk-expansion')}<div><span class="nm">Squarebody Syndicate Expansion</span><span class="meta" style="color:var(--red)">Free gift · ${q} with ${q} Starter Deck${q > 1 ? 's' : ''} · added automatically</span></div><div class="pr"><s class="muted" style="font-size:.9em">${money(12.99 * q)}</s>$0.00</div></li>`); }
  });
  wireImgs(lines);
  $('#c-sub').textContent = money(sub); $('#c-save').textContent = money(save); $('#c-total').textContent = money(sub);
}
document.addEventListener('click', e => {
  const a = e.target.closest('[data-add]');
  if (a) { const id = a.dataset.add, q = a.hasAttribute('data-use-qty') ? +($('#qty')?.textContent || 1) : 1; const c = read(); c[id] = Math.min(20, (c[id] || 0) + q); write(c); say(`${CAT[id].name} added${id === 'starter' ? '. Free Squarebody Expansion added too' : ''}.`); return; }
  const s = e.target.closest('[data-set]'); if (s) { setQty(s.dataset.set, (read()[s.dataset.set] || 0) + +s.dataset.d); return; }
  const r = e.target.closest('[data-rm]'); if (r) { setQty(r.dataset.rm, 0); return; }
  if (e.target.closest('[data-checkout]')) { say('Shopify checkout opens here. (Demo)'); return; }
  const v = e.target.closest('[data-video]'); if (v) { say('Video slot. The real video drops in here once it is shot.'); return; }
});
render();

// ---------- Menu ----------
const mb = $('.menu-btn'), sheet = $('#sheet');
const menu = open => { sheet.classList.toggle('open', open); mb.setAttribute('aria-expanded', String(open)); document.body.style.overflow = open ? 'hidden' : ''; if (window.lenis) open ? window.lenis.stop() : window.lenis.start(); };
mb?.addEventListener('click', () => menu(!sheet.classList.contains('open')));
$$('a', sheet || document.createElement('div')).forEach(a => a.addEventListener('click', () => menu(false)));
document.addEventListener('keydown', e => { if (e.key === 'Escape' && sheet?.classList.contains('open')) { menu(false); mb.focus(); } });
matchMedia('(min-width: 1024px)').addEventListener('change', () => menu(false));

// ---------- Accordions ----------
$$('.acc-btn').forEach(b => b.addEventListener('click', () => { const open = b.getAttribute('aria-expanded') === 'true'; b.setAttribute('aria-expanded', String(!open)); document.getElementById(b.getAttribute('aria-controls')).hidden = open; }));

// ---------- FAQ filter chips ----------
$$('[data-filter]').forEach(group => {
  const chips = $$('.chip', group), items = $$('.acc-item', group.parentElement);
  const apply = g => { chips.forEach(c => c.setAttribute('aria-pressed', String(c.dataset.g === g))); items.forEach(i => { i.hidden = g !== 'all' && i.dataset.group !== g; }); };
  chips.forEach(c => c.addEventListener('click', () => apply(c.dataset.g)));
  const pre = new URLSearchParams(location.search).get('for'); apply(chips.some(c => c.dataset.g === pre) ? pre : 'all');
});

// ---------- Tabs ----------
$$('[role=tablist]').forEach(list => {
  const tabs = $$('[role=tab]', list);
  const go = t => { tabs.forEach(o => { const on = o === t; o.setAttribute('aria-selected', String(on)); o.tabIndex = on ? 0 : -1; const p = document.getElementById(o.getAttribute('aria-controls')); if (p) p.hidden = !on; }); if (t.dataset.shot) $$('.gal .main .slot').forEach(s => s.classList.toggle('on', s.dataset.slot === t.dataset.shot)); };
  tabs.forEach((t, i) => { t.addEventListener('click', () => go(t)); t.addEventListener('keydown', e => { const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (d) { e.preventDefault(); const n = tabs[(i + d + tabs.length) % tabs.length]; n.focus(); go(n); } }); });
});

// ---------- Card flips ----------
$$('.flip').forEach(f => f.addEventListener('click', () => f.setAttribute('aria-pressed', String(f.getAttribute('aria-pressed') !== 'true'))));

// ---------- GNX sample: reveal answers in order ----------
$$('[data-reveal]').forEach(btn => {
  const card = document.getElementById(btn.dataset.reveal), ans = $$('.ans', card); let n = 0;
  btn.addEventListener('click', () => { n = n >= ans.length ? 0 : n + 1; ans.forEach((a, i) => a.hidden = i >= n); btn.textContent = n >= ans.length ? 'Start over' : `Reveal Q${n + 1}`; btn.setAttribute('aria-expanded', String(n > 0)); });
});

// ---------- Die (Track Day) ----------
$$('[data-roll]').forEach(btn => btn.addEventListener('click', () => {
  const die = $(btn.dataset.roll) || $('.die'); const r = 1 + Math.floor(Math.random() * 6);
  die.animate?.([{ transform: 'rotate(0)' }, { transform: 'rotate(360deg)' }], { duration: matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 500, easing: 'cubic-bezier(.16,1,.3,1)' });
  setTimeout(() => { die.textContent = r; }, 200);
  $$('tr[data-match]').forEach(tr => tr.classList.toggle('on', tr.dataset.match.split(',').map(Number).includes(r)));
  const out = $('#roll-out'); if (out) out.textContent = { 1: "Passenger's Pick", 2: 'Trivia Lane', 4: 'Trivia Lane', 3: 'Vehicle Alley', 5: 'Vehicle Alley', 6: 'Hijack' }[r];
}));

// ---------- Quantity ----------
const qty = $('#qty');
$$('[data-qty]').forEach(b => b.addEventListener('click', () => { qty.textContent = Math.min(9, Math.max(1, (+qty.textContent || 1) + +b.dataset.qty)); }));

// ---------- Forms (demo: nothing is sent) ----------
$$('form[data-form]').forEach(f => f.addEventListener('submit', e => {
  e.preventDefault();
  if (!f.checkValidity()) { const bad = f.querySelector(':invalid'); f.reportValidity(); bad?.focus(); return; }
  const ok = f.querySelector('.ok'); if (ok) { ok.hidden = false; ok.focus?.(); }
  $$('input:not([type=checkbox]), textarea, select', f).forEach(i => { if (i.type !== 'hidden') i.value = ''; });
  say('Sent. (Demo: nothing left this browser)');
}));

// Header over the photo hero: transparent while the hero is in view, solid afterwards
const hdr = document.querySelector('[data-hdr].over'), heroEl = document.querySelector('.hero-photo');
if (hdr && heroEl && 'IntersectionObserver' in window) {
  const sentinel = document.createElement('div'); sentinel.style.cssText = 'position:absolute;top:0;left:0;height:90px;width:1px;pointer-events:none';
  heroEl.prepend(sentinel);
  new IntersectionObserver(([e]) => hdr.classList.toggle('solid', !e.isIntersecting), { threshold: 0 }).observe(sentinel);
}
