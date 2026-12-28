// What people do with each other in passing: a handshake, a high five between two who know each other, couples who walk hand in hand, and friends who stop for a word.
// The arms are recordings of two people who really did it (gen/mocap/build.py); here the two hands are led to one place, so that they meet whatever size the two are.
import { clamp, damp, wrap } from './core.js'; import { G } from './state.js'; import { Audio } from './audio.js'; import { rayBlock } from './world.js';
const R = Math.random, at = (p, q) => Math.atan2(q.x - p.x, q.z - p.z), gap = (p, q) => Math.hypot(q.x - p.x, q.z - p.z), ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, obj = p => p.obj || p.p.obj, face = p => p.hero || p.p;
// a point of the world as somebody's own body sees it: x to their left, z ahead
export const local = (o, x, y, z) => { const k = o.scale.x || 1, h = o.rotation.y, s = Math.sin(h), c = Math.cos(h), dx = x - o.position.x, dz = z - o.position.z; return [(dx * c - dz * s) / k, (y - o.position.y) / k, (dx * s + dz * c) / k]; };
const lead = (p, e, w, f) => { const o = obj(p); p.a.hold = go => { const [x, y, z] = f(o); const L = local(o, x, y, z); go(e, L[0], L[1], L[2], w()); }; };
// right hands meet half way. s.t runs in seconds; the wrists stop a hand's length short of each other
export function clasp(p, q, s) {
  const w = () => ease(.22, .58, s.t) * (1 - ease(1.50, 1.88, s.t)) * s.w, f = me => { const a = obj(p), b = obj(q), A = a.position, B = b.position, d = Math.hypot(B.x - A.x, B.z - A.z) || 1, ux = (B.x - A.x) / d, uz = (B.z - A.z) / d, m = me === a ? -1 : 1, up = Math.sin((s.t - .55) * 13.5) * .032 * ease(.5, .7, s.t) * (1 - ease(1.3, 1.5, s.t)); return [(A.x + B.x) / 2 + ux * .078 * m, (A.y + B.y) / 2 + 1.05 * (a.scale.x + b.scale.x) / 2 + up, (A.z + B.z) / 2 + uz * .078 * m]; }; lead(p, 'hr', w, f); lead(q, 'hr', w, f);
}
// palms up high in passing: the hands meet between the two at the height of a head
export function slap(p, q, s) {
  const w = () => ease(.34, .62, s.t) * (1 - ease(.74, .92, s.t)) * s.w, f = me => { const a = obj(p), b = obj(q), A = a.position, B = b.position, d = Math.hypot(B.x - A.x, B.z - A.z) || 1, m = me === a ? -1 : 1; return [(A.x + B.x) / 2 + (B.x - A.x) / d * .03 * m, (A.y + B.y) / 2 + 1.70 * (a.scale.x + b.scale.x) / 2, (A.z + B.z) / 2 + (B.z - A.z) / d * .03 * m]; }; lead(p, 'hr', w, f); lead(q, 'hr', w, f);
}
// two walking side by side, q on p's left (sd 1) or right (-1)
export function hands(p, q, s) {
  const f = me => { const a = obj(p), b = obj(q), A = a.position, B = b.position, d = Math.hypot(B.x - A.x, B.z - A.z) || 1, ux = (B.x - A.x) / d, uz = (B.z - A.z) / d, m = me === a ? -1 : 1, h = a.rotation.y, sw = Math.sin(p.a.ph * 6.2832) * .055; return [(A.x + B.x) / 2 + ux * .030 * m + Math.sin(h) * sw, (A.y + B.y) / 2 + (.90 + Math.abs(sw) * .25) * (a.scale.x + b.scale.x) / 2, (A.z + B.z) / 2 + uz * .030 * m + Math.cos(h) * sw]; }, w = () => s.w; lead(p, s.sd > 0 ? 'hl' : 'hr', w, f); lead(q, s.sd > 0 ? 'hr' : 'hl', w, f);
}
const DUTY = /cop|swat|worker|roadcrew|chef|nurse|fed|reporter|bouncer|clerk|boxer/;
export class Meet {
  constructor() { this.L = []; this.C = []; this.talks = []; this.t = 6; this.ct = 0; }
  busy(p) { return p.sk || p.hh || p.a.hold; }
  fit(p) { return !p.dead && !p.gone && (p === G.player ? p.st == 'foot' && !p.car && !p.busy && !p.air && !p.aiming : !/fly|down|ko|fuse|act|ride|swim|pop|flee|cower|heed|sit/.test(p.st)); }
  // ---- hands that meet once. Whoever calls it brings the two face to face (shake) or past each other (five)
  shake(p, q, o = {}) { if (this.busy(p) || this.busy(q)) return null; const s = { k: 'shake', p, q, t: 0, on: 0, wait: 0, w: 1, ...o }; p.sk = q.sk = s; this.L.push(s); return s; }
  five(p, q) { const s = this.shake(p, q, { k: 'five' }); return s; }
  end(s, late) { const i = this.L.indexOf(s); if (i >= 0) this.L.splice(i, 1); for (const b of [s.p, s.q]) { if (b.sk === s) b.sk = null; b.a.halt('sk'); if (s.on) b.a.hold = null; } if (!late || s.on) s.then?.(s.on); }
  step(s, dt) {
    const { p, q } = s, d = gap(p, q); if (!this.fit(p) || !this.fit(q) || d > 7) return this.end(s);
    if (s.k == 'five') { // timed so that the hands are up when they pass
      if (!s.on) { const v = p.v * Math.cos(p.h - at(p, q)) + q.v * Math.cos(q.h - at(q, p)), T = (d - .72) / Math.max(v, .3); if ((s.wait += dt) > 5 || v < .4 && s.wait > 1) return this.end(s, 1); if (T < .74) { s.on = 1; s.t = Math.max(0, .74 - T); p.a.play('fiveA', { mask: 'up', fade: .14, out: .26, at: s.t, hand: 'open', id: 'sk' }); q.a.play('fiveB', { mask: 'up', fade: .14, out: .26, at: s.t, hand: 'open', id: 'sk' }); slap(p, q, s); face(p).express('smile', 1, 2); face(q).express('smile', 1, 2); } return; }
      s.t += dt; s.w = d > 1.25 ? 0 : 1; if (s.t > .70 && !s.hit) { s.hit = 1; if (d < 1.3) Audio.fx('slap', .5, { x: (p.x + q.x) / 2, z: (p.z + q.z) / 2, ref: 5 }); } if (s.t > 1.15) this.end(s); return;
    }
    const hs = Math.max(Math.abs(wrap(at(p, q) - p.h)), Math.abs(wrap(at(q, p) - q.h)));
    if (!s.on) { if (d < 1.0 && p.v < .7 && q.v < .7 && hs < .5) { s.on = 1; s.t = 0; p.a.play('shakeA', { mask: 'up', fade: .2, out: .34, speed: 1, hand: 'easy', id: 'sk' }); q.a.play('shakeB', { mask: 'up', fade: .2, out: .34, speed: 1, hand: 'easy', id: 'sk' }); clasp(p, q, s); face(p).express('smile', 1, 2.4); face(q).express('smile', 1, 2.4); } else if ((s.wait += dt) > (s.long || 3)) return this.end(s, 1); }
    else { s.t += dt; if (p.v > 1.2 || q.v > 1.2 || d > 1.5) s.off = 1; if (s.off) s.w = damp(s.w, 0, 14, dt); if (s.t > .62 && !s.hit) { s.hit = 1; Audio.fx('cloth', .3, { x: p.x, z: p.z, ref: 4 }); } if (s.t > 1.95 || s.off && s.w < .03) return this.end(s); }
    if (d < 1.6 && d > .3) { const e = clamp((d - .74) * 3.4, -.5, .5) * dt, ux = (q.x - p.x) / d, uz = (q.z - p.z) / d; if (!s.off) { p.x += ux * e; p.z += uz * e; q.x -= ux * e; q.z -= uz * e; } } // an arm's length apart
  }
  // ---- couples: two from the crowd who belong together (throng.js: two) and walk side by side
  pairs() {
    const L = G.peds.filter(p => p.two && !p.hh && !p.dead && p.st == 'walk' && G.dist(p.x, p.z) < 34); for (let p of L) {
      if (p.hh) continue; let q = L.find(o => o !== p && !o.hh && o.two === p.two && gap(o, p) < 2.4); if (!q) continue; if (p.mate === q) [p, q] = [q, p]; const l = (q.x - p.x) * Math.cos(p.h) - (q.z - p.z) * Math.sin(p.h); if (q.mate !== p) G.crowd.beside(p, q, l < 0 ? -1 : 1); let h = 0; for (const c of String(p.two)) h = h * 31 + c.charCodeAt(0) | 0; const s = { p, q, w: 0, love: (h >>> 3) % 5 < 3 && !DUTY.test(p.p.who) && !DUTY.test(q.p.who), sd: 1 }; p.hh = q.hh = s; this.C.push(s);
    }
  }
  walk(s, dt) {
    const { p, q } = s, d = gap(p, q), on = b => !b.dead && !b.gone && b.hh === s && /^(walk|cross|idle)$/.test(b.st); if (!on(p) || !on(q) || d > 3.4) { for (const b of [p, q]) if (b.hh === s) { b.hh = null; if (s.held) b.a.hold = null; } this.C.splice(this.C.indexOf(s), 1); return; } if (!s.love) return;
    const S = Math.sin(p.h), C = Math.cos(p.h), dx = q.x - p.x, dz = q.z - p.z, u = dx * S + dz * C, l = dx * C - dz * S, near = p.v > .35 && q.v > .35 && Math.abs(u) < .42 && Math.abs(l) > .42 && d < .98 && Math.abs(wrap(p.h - q.h)) < .55 && !p.sk && !q.sk && !p.ac && !q.ac && !(p.a.phone > .1) && !(q.a.phone > .1);
    s.w = damp(s.w, near ? 1 : 0, near ? 3 : 9, dt); if (!s.held && s.w > .02 && !p.a.hold && !q.a.hold) { s.held = 1; s.sd = Math.sign(l || 1); hands(p, q, s); } else if (s.held && s.w < .015) { s.held = 0; p.a.hold = q.a.hold = null; }
  }
  // ---- two walkers who know each other
  find() {
    const P = G.player, S = G.social; if (G.mission || G.heat > 0 || G.cine || G.indoor || G.crowd.hot(P.x, P.z, 1.5) || P.car && P.car.speed > 9) return 0; const L = G.peds.filter(p => p.st == 'walk' && !p.two && !p.mate && !p.room && !p.sk && !p.a.hold && !p.o.mission && !p.known && p.v > .6 && !G.peds.some(o => o.mate === p) && !DUTY.test(p.p.who) && G.dist(p.x, p.z) < 24 && G.dist(p.x, p.z) > 3.5);
    for (const p of L) for (const q of L) { if (p === q) continue; const d = gap(p, q); if (d < 2.6 || d > 9 || Math.cos(p.h - q.h) > -.75) continue; const h = at(p, q), l = Math.abs(Math.sin(wrap(h - p.h)) * d); if (Math.cos(h - p.h) < .75 || l > 2.2) continue; if (rayBlock(p.x, p.y + 1, p.z, Math.sin(h), 0, Math.cos(h), d) < d - .2) continue; if (R() < .35 && l < 1.3) { if (this.five(p, q)) { p.gl = q.gl = 0; S.say(p, 'hi', { soft: 1, far: 18 }); return 1; } } else { S.take(p, 'meet', { w: q }); S.take(q, 'meet', { w: p }); p.boss = 1; q.boss = 0; S.say(p, 'hi', { soft: 1, far: 18 }); return 1; } } return 0;
  }
  go(p, s, dt) { // walking up to each other; called by social.js for people in state meet
    const q = s.w, S = G.social; if (!q || q.dead || q.st != 'soc' || q.so?.w !== p || s.t > 9) return S.done(p); const d = gap(p, q); p.th = at(p, q); p.tv = d > .96 ? clamp((d - .74) * 1.1, .35, 1.4) : 0; p.gl = 0;
    if (p.boss && !p.sk && !s.did && d < 2) { s.did = 1; const stay = () => { for (const [a, b] of [[p, q], [q, p]]) if (!a.dead && a.st == 'soc' && a.so?.k == 'meet') { a.so0 = 'chat'; a.bud = b; } const ok = [p, q].every(b => !b.dead && b.st == 'soc' && b.so?.k == 'meet'); if (ok) { S.done(p); S.done(q); if (p.st == 'chat' && q.st == 'chat') { p.boss = 1; q.boss = 0; this.talks.push({ p, q, t: G.t + 8 + R() * 16 }); } } }; this.after = 0; const h = this.shake(p, q, { then: stay }); if (!h) stay(); S.say(q, 'hi', { soft: 1, far: 18 }); }
  }
  part(k) { const { p, q } = k; for (const b of [p, q]) if (!b.dead && b.st == 'chat' && b.loop) { G.social.rest(b); b.bud = null; b.wv = .9 + R() * .5; b.st = 'walk'; b.gl = 0; b.al = 0; } }
  update(dt) {
    for (const s of [...this.L]) this.step(s, dt); for (const s of [...this.C]) this.walk(s, dt); if ((this.ct -= dt) < 0) { this.ct = .3; this.pairs(); for (let i = this.talks.length - 1; i >= 0; i--) { const k = this.talks[i]; if (k.p.dead || k.q.dead || k.p.st != 'chat' || k.q.st != 'chat') this.talks.splice(i, 1); else if (G.t > k.t) { this.talks.splice(i, 1); this.part(k); } } }
    if (G.started && (this.t -= dt) < 0) this.t = this.find() ? 9 + R() * 14 : .7;
  }
}
