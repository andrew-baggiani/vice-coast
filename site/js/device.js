// Which graphics level to start on, judged by the name of the graphics chip. Only a starting point: the smoothness
// governor (pace.js) still steps down on a device that struggles, and a level picked by hand in Settings always wins.
export function chip() { try { const c = document.createElement('canvas'), g = c.getContext('webgl2') || c.getContext('webgl'), e = g.getExtension('WEBGL_debug_renderer_info'), n = String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER) || ''); g.getExtension('WEBGL_lose_context')?.loseContext(); return n; } catch (e) { return ''; } }
const num = (r, n) => { const m = r.exec(n); return m ? +m[1] : 0; };
export function startLevel(n, phone, w = screen.width, h = screen.height, dpr = devicePixelRatio) {
  let k; // Snapdragon phones, then other phones, then computers
  if ((k = num(/adreno[^0-9x]*(\d{3})\b/i, n))) return k >= 730 && k < 900 ? 'high' : k >= 640 ? 'med' : 'low';
  if (/adreno.*x\d/i.test(n)) return 'high';
  if ((k = num(/xclipse[^0-9]*(\d{3})/i, n))) return k >= 940 ? 'high' : 'med';
  if (/immortalis/i.test(n)) return 'high'; if ((k = num(/mali-g(\d+)/i, n))) return k >= 715 && k < 1000 ? 'high' : k == 610 || k == 615 || k == 710 || (k >= 76 && k <= 78) ? 'med' : 'low';
  if (/apple m\d/i.test(n)) return 'high'; if (/apple/i.test(n)) return phone && !(Math.min(w, h) >= 393 && Math.min(w, h) < 700 && dpr >= 3) ? 'med' : 'high'; // iPhones do not name their chip; the wider ones have the memory for High
  if ((k = num(/rtx[^0-9]*(\d{4})/i, n))) return k % 100 >= 60 && k >= 3060 || k >= 4050 ? 'ultra' : 'high'; if ((k = num(/radeon rx[^0-9]*(\d{4})/i, n))) return k >= 6600 ? 'ultra' : 'high';
  if (/geforce|quadro|radeon (rx|pro)|\barc\b/i.test(n)) return 'high'; if (/intel|radeon|vega/i.test(n) && !phone) return 'med';
  return phone ? 'med' : 'high';
}
// A page that runs out of memory simply dies. So a note is kept while the game loads and for its first half minute. If the
// note is still there next time, the last visit ended that way: this one starts a level lower, and so does every later one
// unless the player picks a level by hand.
const NOTE = 'vicecoast1.start', CAP = 'vicecoast1.cap', ORDER = ['low', 'med', 'high', 'ultra'], LOWER = { ultra: 'high', high: 'med', med: 'low', low: 'low' };
export function afterCrash() { try { const q = LOWER[localStorage.getItem(NOTE)]; if (q) localStorage.setItem(CAP, q); return q || null; } catch (e) { return null; } }
export function capped(q) { try { const c = localStorage.getItem(CAP); return c && ORDER.indexOf(c) < ORDER.indexOf(q) ? c : q; } catch (e) { return q; } }
export function leaveNote(q) { const clear = () => { try { localStorage.removeItem(NOTE); } catch (e) { } }; try { localStorage.setItem(NOTE, q); } catch (e) { } addEventListener('pagehide', clear); document.addEventListener('visibilitychange', () => { if (document.hidden) clear(); }); return clear; }
