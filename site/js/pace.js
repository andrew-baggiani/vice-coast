// Keeps the game smooth on whatever it runs on. It watches the time between frames: too slow and it lowers the resolution first,
// then the graphics level. If nothing helps, the picture was never the problem (a battery saver holding the screen at 30, a slow
// processor), so the good picture comes back and that speed becomes the new normal.
export const ORDER = ['ultra', 'high', 'med', 'low'];
export class Pace { // o: scale() setScale(v) level() setLevel(k) auto()
  constructor(o) { this.o = o; this.ft = 16; this.cpu = 6; this.slow = this.fast = 0; this.cap = 0; this.wait = 240; this.from = null; this.hz = 0; this.H = []; }
  // screens at 120 Hz and up cook a phone: draw every other refresh. Returns true when this refresh should be skipped
  skip(raw, on) { if (raw > 2 && raw < 40) { this.H.push(raw); if (this.H.length >= 90) { this.H.sort((a, b) => a - b); this.hz = 1000 / this.H[22]; this.H.length = 0; } } if (!on || this.hz < 110) return this.odd = false; return this.odd = !this.odd; }
  tick(raw, cpu = 0) {
    if (raw > 200) return; this.ft += (raw - this.ft) * .06; this.cpu += (cpu - this.cpu) * .06; if (this.wait > 0) { this.wait--; return; }
    const o = this.o, s = o.scale(), lim = Math.max(21, this.cap * 1.25); this.slow = this.ft > lim ? this.slow + 1 : 0; this.fast = this.ft < 14.5 || this.ft < 17.4 && s < .8 ? this.fast + 1 : 0;
    if (this.slow > 50) this.down(s); else if (this.fast > 420 && s < 1) { o.setScale(Math.min(1, s + .05)); this.fast = 0; this.from = null; }
  }
  down(s) {
    const o = this.o, k = o.level(), i = ORDER.indexOf(k); this.slow = 0; this.wait = 45; this.from ||= { ft: this.ft, k, s }; if (s > .701) return o.setScale(Math.max(.7, s - .1));
    if (o.auto() && i >= 0 && i < 3) { o.setLevel(ORDER[i + 1]); o.setScale(.9); this.wait = 90; return; }
    const f = this.from; if (this.ft > f.ft * .9) { this.cap = this.ft; if (this.cpu < 13) { if (o.level() != f.k) o.setLevel(f.k, 1); o.setScale(f.s); } else o.setScale(1); this.wait = 90; } else this.wait = 600; this.from = null;
  }
}
