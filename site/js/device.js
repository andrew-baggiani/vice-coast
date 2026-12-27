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
  if (/apple m\d/i.test(n)) return 'high'; if (/apple/i.test(n)) return phone ? Math.min(w, h) >= 390 && dpr >= 3 || Math.min(w, h) >= 744 ? 'high' : 'med' : 'high';
  if ((k = num(/rtx[^0-9]*(\d{4})/i, n))) return k % 100 >= 60 && k >= 3060 || k >= 4050 ? 'ultra' : 'high'; if ((k = num(/radeon rx[^0-9]*(\d{4})/i, n))) return k >= 6600 ? 'ultra' : 'high';
  if (/geforce|quadro|radeon (rx|pro)|\barc\b/i.test(n)) return 'high'; if (/intel|radeon|vega/i.test(n) && !phone) return 'med';
  return phone ? 'med' : 'high';
}
