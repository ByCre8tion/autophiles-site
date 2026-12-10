// ---------- Cart (Shopify AJAX API) ----------
const money = n => '$' + (n / 100).toFixed(2);
async function count() { try { const c = await (await fetch('/cart.js', { headers: { Accept: 'application/json' } })).json(); $$('[data-cart-count]').forEach(el => { el.textContent = c.item_count; el.toggleAttribute('data-zero', c.item_count === 0); }); } catch {} }
async function add(id, q, name) {
  const r = await fetch('/cart/add.js', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ items: [{ id: +id, quantity: q }] }) });
  if (!r.ok) { const e = await r.json().catch(() => ({})); say(e.description || 'Could not add that right now.'); return; }
  say(`${name || 'Added'} added to your cart.`); count();
}
document.addEventListener('click', e => {
  const a = e.target.closest('[data-add]');
  if (a) { e.preventDefault(); const q = a.hasAttribute('data-use-qty') ? +($('#qty')?.textContent || 1) : 1; add(a.dataset.add, q, a.dataset.name); return; }
  const v = e.target.closest('[data-video]'); if (v) { say('Video coming soon.'); return; }
});
document.addEventListener('change', e => { const s = e.target.closest('[data-variants]'); if (s) { const b = $('[data-add][data-use-qty]'); if (b) b.dataset.add = s.value; } });
count();
