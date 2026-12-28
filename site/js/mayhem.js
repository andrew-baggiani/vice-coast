// Mayhem: everything reckless you do stacks up while the bar lasts. Each new kind of trouble raises the multiplier; the total is paid out in cash.
import { clamp } from './core.js'; import { G, on } from './state.js'; import { Audio } from './audio.js';
const RANK = [[0, ''], [400, 'Rowdy'], [1200, 'Reckless'], [3000, 'Outrageous'], [7000, 'Public menace'], [15000, 'Total mayhem']];
export class Mayhem {
  constructor() {
    this.reset(); this.el = document.getElementById('may'); const me = by => by === G.player;
    on('popped', (p, by) => { if (me(by)) this.add(p.foe ? 'Took one out' : 'Bystander down', p.foe ? 80 : 30); }); on('exploded', (c, by) => { if (me(by)) this.add(c.S.heli ? 'Chopper down' : c.cop ? 'Cop car toasted' : 'Car blown up', c.S.heli ? 400 : 140); });
    on('prop', o => this.add(o.t == 'hydrant' ? 'Hydrant' : o.t == 'tree' ? 'Timber' : 'Smash', o.t == 'hydrant' ? 25 : o.t == 'tree' ? 20 : 6)); on('carhit', (a, b, v) => { const c = G.player.car; if (c && (a === c || b === c) && v > 7) this.add(v > 18 ? 'Pile-up' : 'Bump', v * 3 | 0); }); on('pedhit', (p, s) => { if (s > 6) this.add('Bowling', 25); });
  }
  reset() { this.sum = 0; this.t = 0; this.kinds = new Map(); this.last = ''; }
  get mult() { return clamp(1 + (this.kinds.size - 1) * .5 + [...this.kinds.values()].reduce((a, n) => a + Math.min(n - 1, 6) * .1, 0), 1, 10); }
  add(name, pts) {
    if (!pts || G.mission?.d.arena || G.cine || !G.started) return; const n = (this.kinds.get(name) || 0) + 1; this.kinds.set(name, n); this.sum += pts * (n > 8 ? .4 : 1); this.t = this.T = clamp(3.6 - this.kinds.size * .08, 2.4, 3.6); this.last = n > 1 ? `${name} ×${n}` : name; if (pts > 20) Audio.tone(520 * 1.0595 ** Math.min(this.kinds.size * 2 + n, 22), .07, .05, 'triangle'); this.draw(1);
  }
  update(dt) {
    if (this.t <= 0) return; if ((this.t -= dt) > 0) { this.el?.style.setProperty('--v', this.t / this.T); return; }
    const m = this.mult, cash = Math.round(this.sum * m * .5); if (cash >= 10) { G.money += cash; G.best.mayhem = Math.max(G.best.mayhem || 0, cash); const r = [...RANK].reverse().find(q => this.sum * m >= q[0]); if (r[1]) { G.ui.big(r[1] + '!'); Audio.win(); G.buzz?.(60); } else Audio.coin(); G.ui.feed(`+$${cash.toLocaleString()}`); } this.reset(); if (this.el) this.el.classList.remove('on');
  }
  draw(hit) { const e = this.el; if (!e) return; const m = this.mult; e.innerHTML = `<b>×${m.toFixed(1).replace('.0', '')}</b><span>${this.last.replace(/[<&]/g, '')}</span><em>$${Math.round(this.sum * m * .5).toLocaleString()}</em>`; e.classList.add('on'); if (hit) { e.classList.remove('hit'); void e.offsetWidth; e.classList.add('hit'); } }
}
