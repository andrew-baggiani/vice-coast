// Menus without a mouse: a controller or the arrow keys move a highlight between whatever buttons are on top.
const ROOTS = ['#paper', '#clip', '#snap', '#film', '#photo', '#plan', '#panel', '#wheel', '#title'], $ = s => document.querySelector(s);
export const menu = () => ROOTS.map($).find(e => e && !e.hidden && !e.closest('[hidden]') && !e.classList.contains('gone')) || null;
const items = r => [...r.querySelectorAll('button,select,input')].filter(e => !e.disabled && e.offsetParent !== null || e.getClientRects().length && !e.disabled);
export const focus = e => { if (!e) return; document.body.classList.add('nav'); e.focus({ focusVisible: true }); e.scrollIntoView?.({ block: 'nearest', inline: 'nearest' }); };
const first = r => { const L = items(r); return L.find(e => e.hasAttribute('data-first')) || L.find(e => e.closest('#pbody')) || L[0]; };
const tell = (e, ...k) => k.forEach(t => e.dispatchEvent(new Event(t, { bubbles: true })));
export function move(dx, dy) { // to the nearest button that way; sideways on a slider or a list changes its value
  const r = menu(); if (!r) return 0; const a = document.activeElement, L = items(r); if (!L.includes(a)) { focus(first(r)); return 1; }
  if (dx && a.matches('input[type=range]')) { const s = +a.step || 1, w = Math.max(s, (a.max - a.min) / 20); a.value = +a.value + dx * Math.round(w / s) * s; tell(a, 'input', 'change'); return 1; }
  if (dx && a.matches('select')) { const i = Math.max(0, Math.min(a.options.length - 1, a.selectedIndex + dx)); if (i != a.selectedIndex) { a.selectedIndex = i; tell(a, 'input', 'change'); } return 1; }
  const row = dy && a.closest('.sets')?.contains(a) && a.closest('.set,.seg.loose'); if (row) { const S = [...row.closest('.sets').querySelectorAll('.set,.seg.loose')].filter(q => items(q).length && !q.parentElement.closest('.set')), n = S[S.indexOf(row) + dy]; if (n) { focus(n.querySelector('[aria-current]') || items(n)[0]); return 1; } }
  const A = a.getBoundingClientRect(); let b = null, m = 1e9; for (const e of L) { if (e === a) continue; const B = e.getBoundingClientRect(), cx = (B.left + B.right - A.left - A.right) / 2, cy = (B.top + B.bottom - A.top - A.bottom) / 2; if (cx * dx + cy * dy < 5) continue; const gap = dx ? (dx > 0 ? B.left - A.right : A.left - B.right) : dy > 0 ? B.top - A.bottom : A.top - B.bottom, off = dx ? Math.max(0, B.top - A.bottom, A.top - B.bottom) : Math.max(0, B.left - A.right, A.left - B.right), s = Math.max(0, gap) + off * 3 + Math.abs(dx ? cy : cx) * .35; if (s < m) { m = s; b = e; } }
  if (b) focus(b); return b ? 1 : 0;
}
export function press() { const r = menu(); if (!r) return 0; const a = document.activeElement; if (!r.contains(a) || !items(r).includes(a)) { focus(first(r)); return 1; } a.click(); return 1; }
export function tab(d) { const t = $('#panel').hidden ? null : $('#tabs'); if (!t) return 0; const L = [...t.children], i = L.findIndex(e => e.getAttribute('aria-current')), n = L[(i + d + L.length) % L.length]; n?.click(); const c = t.querySelector('[aria-current]'); c?.scrollIntoView?.({ block: 'nearest', inline: 'center' }); focus(items($('#pbody'))[0] || c); return 1; }
