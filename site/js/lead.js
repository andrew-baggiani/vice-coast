// Who you play as. Miko, Cal or Wren: same controls, same money, same city. Last Resort's jobs are written and voiced for Miko, Venice's for Cal and Wren,
// so whoever a job belongs to steps in for it and hands back afterwards.
import { G, emit } from './state.js'; import { LEADS, loadLead, dropLead, wear } from './humans.js';
const nap = s => new Promise(r => { let t = 0; const k = dt => { if ((t += dt) >= s) { G.tick.delete(k); r(); } }; (G.tick ||= new Set()).add(k); }), hero = () => G.player.hero;
let want = 'miko', lent = 0, asked = 0, turn = 0, fresh = 0;
const swap = w => { const old = hero().who; hero().become(w); if (old != 'miko' && old != want) setTimeout(() => { if (hero().who != old && want != old) dropLead(old); }, 25000); };
// what the other two can wear; '' is how they came
export const WARDROBE = { cal: { top: ['Shirt', ['', '#7d322b', '#3d5b3b', '#94733f', '#2a2b31', '#5b4a6b', '#b9ad93']], bottom: ['Jeans', ['', '#33486d', '#8b7a5b', '#4b5339', '#1f2025', '#6d4a3a']], shoes: ['Sneakers', ['', '#26272c', '#7d322b', '#33486d', '#5a6b4a']] }, wren: { top: ['Top', ['', '#2a2b31', '#c9bfac', '#3d5b3b', '#33486d', '#8a2f47', '#b98330']], bottom: ['Cargo pants', ['', '#2a2b31', '#8b7a5b', '#33486d', '#5f4a3a', '#7b2f2c']], shoes: ['Sneakers', ['', '#26272c', '#7d322b', '#33486d', '#b9ad93']] } };
const worn = { cal: {}, wren: {} }; let ink = Promise.resolve();
const get = async w => { const old = hero().who == w; await loadLead(w, G.Q.lite); if (!old && Object.values(worn[w] || {}).some(c => c)) await wear(w, worn[w]); };
export const lead = {
  worn, get key() { return want + Object.values(worn[want] || {}).join(); },
  dress(p, c) { const w = want; if (!worn[w] || (worn[w][p] || '') == c) return ink; worn[w][p] = c; return ink = ink.then(() => wear(w, worn[w])).catch(e => console.warn(e)).then(() => { if (G.started) G.save(); }); },
  get all() { return Object.entries(LEADS); }, get who() { return want; }, get lent() { return lent; }, get name() { return G.be?.name || LEADS[want].n; },
  async pick(w) { // -> 1 when you are that person now
    if (!LEADS[w]) return 0; const k = ++asked; if (w != want) { try { await get(w); } catch (e) { console.warn(e); if (k == asked) G.ui?.toast('Couldn’t load ' + LEADS[w].n, 'Check the connection and try again'); return 0; } if (k != asked) return 0; }
    want = w; if (!lent && hero().who != w) { swap(w); fresh = G.started ? 1 : 0; } if (G.started) G.save(); emit('who', w); return 1;
  },
  async hello() { // back from the Style page as somebody else: one short look at them, over as soon as you move
    if (!fresh) return; fresh = 0; const P = G.player, I = G.input; if (G.mission || G.cine || G.heat > 0 || P.st != 'foot' || P.aiming || P.busy || P.y < P.sy - .1 || G.opt.kcam === false) return;
    const q = G.cine = { t: 0, shot: 'orbit', a: P, ang: P.h + .55, r: 2.7, h: 1.35, ly: 1.12, w: -.22, fov: 38 }; P.wv = 1.3; hero().express('smile', .9, 2); await new Promise(r => { const f = () => { if (q.t > 1.9 || G.cine !== q || q.t > .25 && (Math.hypot(I.mx, I.my) > .3 || Math.hypot(I.lx, I.ly) > 1.5 || I.fire || I.aim || I.jump || P.st != 'foot')) { G.tick.delete(f); r(); } }; (G.tick ||= new Set()).add(f); }); if (G.cine === q) { G.cine = null; G.camc.T = null; G.camc.yaw = P.h; }
  },
  get, async lend(w = 'miko') { turn++; lent = 1; if (hero().who == w) return; G.fun.fade(1); await nap(.36); hero().become(w); await nap(.1); G.fun.fade(0); },
  async back() { if (!lent) return; const k = ++turn; do await nap(.6); while (k == turn && (G.mission || G.missions.wait || G.cine || G.retry || G.player.phT || G.player.st == 'pop')); if (k != turn) return; lent = 0; if (want == 'miko') return; G.fun.fade(1); await nap(.36); swap(want); await nap(.1); G.fun.fade(0); }
};
export const faces = () => lead.all.map(([w, l]) => `<button data-who="${w}" ${w == want ? 'aria-current="true"' : ''}><img src="tex/who/${w}.webp" alt="" width="72" height="72"><b>${l.n}</b></button>`).join('');
