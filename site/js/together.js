// What people do together on the beach: volleyball, a disc or a ball going to and fro, dancing round a speaker, a yoga class, somebody having their picture taken,
// people up to their waists in the sea, anglers on the pier. A Scene owns a few pedestrians in state 'follow' and tells each of them where to go (guide).
// Scare, hit or rob one of them and they are ordinary people again; once they have calmed down they come back and carry on. You can join the game and the dance.
import { FOLK, sandy } from './humans.js'; import { THREE, U, clamp, lerp, damp, dampAng, wrap, sstep } from './core.js'; import { G } from './state.js'; import { groundH, near, SEA } from './world.js'; import { Audio } from './audio.js';
const R = Math.random, one = L => L[R() * L.length | 0], grav = 9.8, V = new THREE.Vector3(), W = new THREE.Vector3(), at2 = (p, q) => Math.atan2(q.x - p.x, q.z - p.z), gap = (p, q) => Math.hypot(p.x - q.x, p.z - q.z);
const M = {}, mat = (k, o) => M[k] ||= new THREE.MeshStandardMaterial(typeof o == 'function' ? o() : o);
const paint = k => { // pictures for the balls, the disc and the net
  const net = k == 'net', c = document.createElement('canvas'), n = net ? 64 : 256; c.width = n; c.height = net ? 64 : 128; const g = c.getContext('2d');
  if (net) { g.strokeStyle = '#f2efe6'; g.lineWidth = 4; for (const v of [0, 32, 64]) { g.beginPath(); g.moveTo(v, 0); g.lineTo(v, 64); g.moveTo(0, v); g.lineTo(64, v); g.stroke(); } }
  else { const C = k == 'volley' ? ['#f3efe2', '#e8c23a', '#2d5fa8', '#f3efe2', '#e8c23a', '#2d5fa8'] : ['#f4f1ea', '#d8432f', '#f4f1ea', '#e9b93a', '#f4f1ea', '#2f7fae']; C.forEach((q, i) => { g.fillStyle = q; g.fillRect(i * n / 6, 0, n / 6 + 1, 128); }); if (k == 'volley') { g.strokeStyle = '#0003'; g.lineWidth = 2; for (let i = 0; i < 18; i++) { g.beginPath(); g.moveTo(i * n / 18, 0); g.lineTo(i * n / 18, 128); g.stroke(); } } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (net) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };

class Ball { // goes from hand to hand; where it comes down is known the moment it leaves. fly: 1 on its way, 2 loose, 0 held
  constructor(k, r) { this.r = r; this.k = k; const disc = k == 'disc'; this.m = new THREE.Mesh(disc ? new THREE.LatheGeometry([[0, .022], [.095, .02], [.125, .012], [.136, -.004], [.13, -.012], [.118, .004], [0, .012]].map(p => new THREE.Vector2(...p)), 28) : new THREE.SphereGeometry(r, 22, 16), disc ? mat('disc', { color: '#ff7a2f', roughness: .42, side: THREE.DoubleSide }) : mat(k, () => ({ map: paint(k), roughness: .62 }))); this.m.castShadow = true; G.scene.add(this.m); this.x = this.y = this.z = this.vx = this.vy = this.vz = this.t = this.T = this.fly = this.sp = 0; this.held = null; }
  go(x, y, z, T, bow = 0) { this.held = null; this.fly = 1; this.t = 0; this.T = T; this.bow = bow; this.a = [this.x, this.y, this.z]; const g = this.g = this.k == 'disc' ? 1.7 : grav; this.vy = (y - this.y) / T + g * T / 2; this.vx = (x - this.x) / T; this.vz = (z - this.z) / T; this.sp = 4 + R() * 6; }
  step(dt) {
    const o = this.m; if (this.held) { o.position.set(this.x, this.y, this.z); return; }
    if (this.fly == 1) { const t = this.t += dt, b = this.bow * Math.sin(Math.PI * clamp(t / this.T)), l = Math.hypot(this.vx, this.vz) || 1; this.x = this.a[0] + this.vx * t + this.vz / l * b; this.y = this.a[1] + this.vy * t - this.g * t * t / 2; this.z = this.a[2] + this.vz * t - this.vx / l * b; }
    else if (this.fly == 2) { this.vy -= grav * dt; this.x += this.vx * dt; this.y += this.vy * dt; this.z += this.vz * dt; const g = groundH(this.x, this.z, this.y + .3), y = Math.max(g, SEA - .06) + (this.k == 'disc' ? .02 : this.r); if (this.y < y) { this.y = y; if (this.vy < -1.1) { Audio.fx('ball', clamp(-this.vy / 9, .08, .5), { x: this.x, z: this.z, ref: 7 }); G.fx.smoke(this.x, y - this.r, this.z, 1, .8, .16); this.vy *= -.34; this.vx *= .6; this.vz *= .6; } else this.vy = 0; const k = Math.exp(-3 * dt); this.vx *= k; this.vz *= k; this.down = 1; } for (const c of near(this.x, this.z, this.r)) if (c.y1 > this.y && c.y0 < this.y + .2) { this.vx *= -.5; this.vz *= -.5; this.x += this.vx * dt * 3; this.z += this.vz * dt * 3; break; } }
    o.position.set(this.x, this.y, this.z); if (this.k == 'disc') { o.rotation.set(this.fly == 1 ? .16 : 0, o.rotation.y + (this.fly == 1 ? 19 * dt : 0), 0, 'XYZ'); return; } const v = Math.hypot(this.vx, this.vz), w = (this.fly == 2 && this.vy == 0 ? v / this.r : this.sp) * dt; if (v > .05 && w) o.quaternion.premultiply(Q.setFromAxisAngle(V.set(this.vz / v, 0, -this.vx / v), w));
  }
  drop() { this.down = 0; if (this.fly == 1) this.vy -= this.g * this.t; else if (this.held) this.vx = this.vy = this.vz = 0; this.held = null; this.fly = 2; }
  hit(v) { Audio.fx('ball', v, { x: this.x, z: this.z, ref: 9, jit: .08, gap: .05 }); }
  kick(P) { // you are in the way: it comes off you
    if (this.held || Math.abs(this.y - P.y - .9) > .95) return 0; const dx = this.x - P.x, dz = this.z - P.z, d = Math.hypot(dx, dz) || .01; if (d > .3 + this.r) return 0; const v = 1.4 + P.v * 1.25 + Math.hypot(this.vx, this.vz) * .4; if (this.fly == 1) this.vy -= this.g * this.t; this.fly = 2; this.down = 0; this.vx = dx / d * v; this.vz = dz / d * v; this.vy = Math.abs(this.vy) * .3 + P.v * .45; this.x = P.x + dx / d * (.31 + this.r); this.z = P.z + dz / d * (.31 + this.r); this.hit(.4); return 1;
  }
  off() { G.scene.remove(this.m); }
}
const Q = new THREE.Quaternion();
const own = (p, x, z) => { const s = Math.sin(p.h), c = Math.cos(p.h), dx = x - p.x, dz = z - p.z; return [dx * c - dz * s, dx * s + dz * c]; }; // a place as somebody sees it: metres to their left, metres ahead
const by = (p, l, f) => [p.x + Math.cos(p.h) * l + Math.sin(p.h) * f, p.z - Math.sin(p.h) * l + Math.cos(p.h) * f]; // and back
// both hands to two points in the person's own space, w how much
function hands(p, w, L, r, dt, k = 13) { const m = p.gm, a = p.a; m.w = damp(m.w || 0, w, k, dt); if (L) { if (!m.L || m.w < .04) { m.L = [...L]; m.R = [...r]; } else for (let i = 0; i < 3; i++) { m.L[i] = damp(m.L[i], L[i], 20, dt); m.R[i] = damp(m.R[i], r[i], 20, dt); } } if (m.w < .012) { if (m.f && a.hold === m.f) a.hold = null; return; } if (!m.L) return; m.f ||= go => { const s = (p.p?.obj || p.obj).scale.x || 1, q = p.gm; if (!q) return; go('hl', q.L[0] / s, q.L[1] / s, q.L[2] / s, q.w * (q.one ? 0 : 1)); go('hr', q.R[0] / s, q.R[1] / s, q.R[2] / s, q.w); }; a.hold = m.f; }

class Scene {
  constructor(S) { this.S = S; this.P = []; this.t = 0; this.s = Math.sin(S.a || 0); this.c = Math.cos(S.a || 0); this.y = groundH(S.x, S.z, S.y ?? 2); const C = this.constructor, L = [...C.folk, ...(C.also || [])].filter(w => FOLK[w] && (C.dry || sandy(w))); this.cast = (L.length ? L : [...C.folk]).sort(() => R() - .5); }
  at(l, u) { return [this.S.x + this.c * l + this.s * u, this.S.z - this.s * l + this.c * u]; } // the scene's own metres: l to the left, u ahead of where it faces
  to(x, z) { const dx = x - this.S.x, dz = z - this.S.z; return [dx * this.c - dz * this.s, dx * this.s + dz * this.c]; }
  add(l, u, folk) { const [x, z] = this.at(l, u), p = new G.Ped(x, z, { folk: folk || this.cast[this.P.length % this.cast.length], st: 'follow', h: (this.S.a || 0) + (u > 0 ? Math.PI : 0) }); p.scn = this; p.gm = { l, u, w: 0, on: 1 }; p.guide = dt => this.guide(p, dt); if (this.S.y !== undefined) p.y = this.y; this.P.push(p); return p; }
  ok(p) { return p === G.player ? this.you : p.st == 'follow'; }
  go(p, x, z, v, face, dt) { // walks or runs there; the last steps are sideways or backwards, with the eyes where they belong
    const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz), a = p.a, m = p.gm; m.gap = d; const tv = d > .13 ? clamp(d * 3.4, .55, v) : 0, th = Math.atan2(dx, dz); a.dir = 1; if (d < 2.3 || !tv) { const r = tv ? wrap(th - p.h) : 0; p.md = r; a.strafe = tv ? dampAng(a.strafe, r, 10, dt) : damp(wrap(a.strafe), 0, 10, dt); return [face, tv]; } p.md = 0; a.strafe = damp(wrap(a.strafe), 0, 10, dt); return [th, tv];
  }
  loose(p) { const a = p.a, m = p.gm; if (m?.f && a.hold === m.f) a.hold = null; if (m) { m.w = 0; m.on = 0; m.dn = 0; } a.film = a.strafe = a.crouch = a.air = 0; a.dir = 1; p.md = p.lift = 0; a.halt('dn'); a.halt('gm'); } // an ordinary person again
  update(dt) {
    this.t += dt; let n = 0; for (const p of [...this.P]) { if (p.dead || p.gone) { this.P.splice(this.P.indexOf(p), 1); p.guide = null; this.lost?.(p); continue; } if (p.st != 'follow' && p.gm.on) { this.loose(p); this.lost?.(p); } if (/flee|cower|ko|fly|down|fuse/.test(p.st)) p.wary = G.t + 7; if ((p.st == 'idle' || p.st == 'walk') && !(p.wary > G.t) && !p.foe) { p.act(); p.st = 'follow'; p.gm.on = 1; } if (this.ok(p)) n++; }
    this.n_ = n; this.play(dt, n);
  }
  say(p, k, d = 22) { if (p && p !== G.player && G.dist(p.x, p.z) < d) G.social?.say(p, k); }
  end() { for (const p of this.P) if (!p.dead) { p.scn = p.guide = null; p.kill(); } this.P = []; }
}
const duo = P => { const m = G.pal?.m, L = G.pal?.here; return G.pal?.st == 'with' && L && !L.foe && !m.riding && !m.busy && gap(L, P) < 14 ? L : null; }; // Cal or Wren, if they are with you
const act = (p, k, o = {}) => p.a.play(k, { fade: .14, out: .28, mask: 'up', id: 'gm', ...o });
const ready = p => (p.p?.obj || p.obj).scale.x || 1;

// ---- beach volleyball, two against two. l runs along the net, u across it; over the net in three touches: up, set, smash
const NET = 2.3, HL = 4, HU = 7, TO = 5, OVER = { serve: 1, spike: 1, tip: 1 };
export class Volley extends Scene {
  static folk = ['surfer', 'beach', 'runner', 'jogger', 'street', 'student']; static also = ['boxer', 'baller', 'marta'];
  constructor(S) { super(S); this.ball = new Ball('volley', .107); this.score = [0, 0]; for (const [l, u] of [[-1.9, -4], [1.9, -4.2], [1.9, 4], [-1.9, 4.2]]) this.add(l, u).gm.tm = u < 0 ? 0 : 1; this.tm = this.n = 0; this.serveTo(R() < .5 ? 0 : 1); this.ball.held = this.srv; this.st = 'walk'; this.w = 1; }
  team(t) { const L = this.P.filter(p => p.gm.tm == t && !p.gm.out && this.ok(p)); if (this.you && G.player.gm.tm == t) L.push(G.player); return L; }
  pick(t, l, u) { const [x, z] = this.at(l, u); let b = null, m = 1e9; for (const p of this.team(t)) { const d = Math.hypot(p.x - x, p.z - z) * (p === G.player ? .7 : 1); if (d < m) { m = d; b = p; } } return b; }
  serveTo(t) { const T = this.team(t); this.srv = T.length > 1 ? T.find(p => p !== this.last?.[t]) || T[0] : T[0] || this.P.find(p => this.ok(p) && !p.gm.out); (this.last ||= [])[t] = this.srv; this.sl = (R() - .5) * 4; }
  // ---- the ball leaves somebody's hands. k: serve, pass (to be set), lob (to be smashed), spike, tip
  send(k, l, u, y, T, who) {
    const b = this.ball, [x, z] = this.at(l, u), Y = groundH(x, z, this.y + .6) + y, u0 = this.to(b.x, b.z)[1]; if (u0 * u < 0) for (const c = u0 / (u0 - u); T < 2.3; T += .04) { const t = T * c, vy = (Y - b.y) / T + grav * T / 2; if (b.y + vy * t - grav * t * t / 2 > this.y + NET + .14) break; } if (who === G.player && OVER[k]) T = Math.max(T, Math.hypot(who.x - x, who.z - z) / 4.4 + .45);
    b.go(x, Y, z, T); b.down = 0; b.hit(k == 'spike' ? .85 : k == 'serve' ? .6 : .38); this.kind = k; this.who = who; this.land = [x, z]; this.from = [b.a[0], b.a[2]]; if (who) { const m = who.gm; m.t0 = G.t; m.cl = m.jp = 0; m.slow = who !== G.player && OVER[k] && R() < (this.hard || (k == 'spike' ? .26 : .12)); } this.hard = 0;
  }
  guide(p, dt) {
    const b = this.ball, m = p.gm, s = m.tm ? 1 : -1, net = this.at(0, 0), fn = Math.atan2(net[0] - p.x, net[1] - p.z), fb = at2(p, b); m.eye = b; if (m.out) { m.eye = G.player; const [x, z] = this.at(...m.out); return this.go(p, x, z, 1.7, fn, dt); }
    this.arms(p, dt); this.jump(p, dt);
    if (this.st == 'fetch' && p === this.f) { if (m.pk > G.t) { if (m.pk - G.t < .42 && !b.held) { b.held = p; b.fly = 0; } return [fb, 0]; } if (b.held === p) { if (p === this.srv) { this.st = 'walk'; this.w = .7; } else { this.st = 'feed'; this.w = .55; } return [fb, 0]; } const r = this.go(p, b.x, b.z, this.you ? 4.8 : 3.6, fb, dt); if (m.gap < .55) { m.pk = G.t + .8; p.a.play('pick', { fade: .15, out: .3, id: 'gm' }); return [fb, 0]; } if (m.gap > .5) return r; }
    if (this.st == 'feed' && p === this.f) return [at2(p, this.srv), 0];
    if (p === this.srv && (this.st == 'walk' || this.st == 'toss')) { if (this.st == 'toss') return [fn, 0]; if (b.held !== p) return [fb, 0]; const [x, z] = this.at(this.sl, s * (HU + .35)); return this.go(p, x, z, this.you ? 3.2 : 2.1, fn, dt); }
    if (this.st == 'rally' && p === this.who && b.fly == 1) { const over = OVER[this.kind], f = Math.atan2(this.from[0] - this.land[0], this.from[1] - this.land[1]), face = this.kind == 'lob' ? fn : f, o = over ? .44 : this.kind == 'lob' ? .30 : .16, x = this.land[0] - Math.sin(face) * o, z = this.land[1] - Math.cos(face) * o; if (G.t - m.t0 < (m.slow ? .5 : .14)) return [fb, 0]; return this.go(p, x, z, m.slow ? 2.9 : 5.6, m.gap < 1 ? face : fb, dt); }
    if (this.st == 'over') return m.party > G.t ? [m.mood ? at2(p, this.team(m.tm).find(q => q !== p) || b) : fb, 0] : this.go(p, ...this.at(m.l, m.u), 1.5, fb, dt);
    // everybody else: closer to the net when their own side has the ball, back when it is coming, drifting with it from side to side
    const [bl] = this.to(b.x, b.z), live = this.st == 'rally', mine = live && this.tm == m.tm && !OVER[this.kind], l = m.l + (live ? clamp(bl * .28, -1, 1) : 0), u = live ? s * (mine ? 3 : 4.4) : m.u; return this.go(p, ...this.at(l, u), live ? 3.2 : 1.5, live ? fb : fn, dt);
  }
  jump(p, dt) { const m = p.gm, a = p.a, b = this.ball; if (this.st == 'rally' && p === this.who && this.kind == 'lob' && b.fly == 1) { const T = b.T - b.t; if (!m.cl && T < .44) { m.cl = 1; act(p, 'pitch', { at: 1.03 - T, fade: .12, end: 1.45 }); } if (!m.jp && T < .32 && m.gap < 1.3) m.jp = G.t; } if (m.jp) { const T = .64, u = (G.t - m.jp) / T; if (u >= 1) { m.jp = 0; p.lift = 0; a.land = .5; } else { p.lift = 4 * .5 * u * (1 - u); a.vy = 7.5 * (1 - 2 * u); } } a.air = damp(a.air, m.jp ? 1 : 0, 16, dt); if (a.air < .01) a.air = 0; }
  arms(p, dt) {
    const b = this.ball, m = p.gm, live = this.st == 'rally' && b.fly == 1, T = live ? b.T - b.t : 9, me = live && p === this.who, y = (b.y - (p.sy ?? p.y) - (p.lift || 0)), [l, f] = own(p, b.x, b.z), P = p === G.player; let w = 0, L, r, cr = 0;
    if (b.held === p) { w = 1; L = [.125, 1.06, .31]; r = [-.125, 1.06, .31]; const [x, z] = by(p, 0, .33); b.x = x; b.z = z; b.y = (p.sy ?? p.y) + 1.08 * ready(p); }
    else if (m.after > G.t) { const k = (m.after - G.t) / .3; w = sstep(0, .5, k); if (m.low) { L = [.05, 1.16, .5]; r = [-.05, 1.16, .5]; } else if (m.hit == 'pass') { L = [.17, 2.06, .24]; r = [-.17, 2.06, .24]; } else w = 0; }
    else if (me && OVER[this.kind]) { const x = clamp(l, -.3, .3) * (m.gap < 1.2 ? 1 : 0); w = sstep(.85, .45, T); L = [x + .045, lerp(.96, .86, sstep(.4, .05, T)), .53]; r = [x - .045, L[1], .5]; cr = .5 * w; }
    else if (me && this.kind == 'pass') { if (!m.cl && T < .60) { m.cl = 1; act(p, 'set', { at: .70 - T, end: 1.25, fade: .12, mask: m.gap < .5 && !P ? 'full' : 'up' }); } w = sstep(.3, .08, T) * (m.gap < 1.1 || P ? 1 : 0); L = [clamp(l, -.3, .3) + .12, clamp(y - .05, 1.5, 2.04), clamp(f, .08, .42)]; r = [clamp(l, -.3, .3) - .12, L[1], L[2]]; }
    else if (me && this.kind == 'lob' && (!P || m.jp || P.air)) { m.one = 1; w = sstep(.12, .02, T) * .9; L = [0, 1.4, .3]; r = [clamp(l, -.3, .15) - .02, clamp(y, 1.6, 2.06), clamp(f, .12, .45)]; }
    else if (live && !P) { w = .62; L = [.21, 1.0, .36]; r = [-.21, 1.0, .36]; cr = .3; }
    if (!(me && this.kind == 'lob') && !(m.w > .3 && m.one && w == 0)) m.one = 0; hands(p, w, L, r, dt, me ? 18 : 9); if (!P) p.a.crouch = damp(p.a.crouch, cr, 7, dt); m.lp = clamp((p.y + 1.65 - b.y) / Math.max(1.2, Math.hypot(l, f)) * .8, -.55, .3); if (!P) p.a.lookP = damp(p.a.lookP, live ? m.lp : 0, 6, dt);
  }
  touch() { // it has come down to whoever ran for it
    const b = this.ball, p = this.who, P = G.player, k = this.kind, d = p && this.ok(p) ? gap(p, b) : 9; if (d > (p === P ? 1.5 : 1.1)) { b.drop(); this.who = null; if (p && p !== P && d < 2.6 && R() < .7) act(p, 'shock', { at: .3, end: 1.1 }); return; }
    const m = p.gm, s = m.tm ? 1 : -1; m.after = G.t + .3; m.low = OVER[k]; m.hit = k; this.n = this.tm == m.tm && !OVER[k] ? this.n + 1 : 1; this.tm = m.tm; const mate = this.team(m.tm).find(q => q !== p), bl = this.to(b.x, b.z)[0]; if (p === P) this.felt?.(k);
    if (OVER[k] && mate) { if (R() < .4) this.say(mate, 'mine', 18); return this.send('pass', clamp(bl * .4 + (R() - .5) * 1.5, -2.6, 2.6), s * (1.25 + R() * .7), 2.05, 1.18 + R() * .2, mate); }
    if (k == 'pass' && mate) return this.send('lob', clamp(this.to(mate.x, mate.z)[0] * .6 + (R() - .5) * 1.1, -2.8, 2.8), s * (.9 + R() * .35), mate === P ? 2.3 : 2.5, 1.04 + R() * .16, mate);
    this.over(p, s);
  }
  over(p, s) { // across the net: hard and flat, a soft one over their heads, into the net, or out
    const P = G.player, t = p.gm.tm ? 0 : 1, m = p.gm, foes = this.team(t); if (p === P) { const q = this.tapQ || 0, aim = -G.input.mx * (m.tm ? -1 : 1), far = foes.length ? foes.reduce((a, f) => a + this.to(f.x, f.z)[0], 0) / foes.length : 0, l = Math.abs(aim) > .3 ? aim * 3.3 : far > 0 ? -2.7 : 2.7, u = -s * (q > 0 ? 3.6 + R() * 2 : 4.6 + R()); this.hard = q > .8 ? .8 : q > 0 ? .45 : .08; if (q > 0) { G.shake = Math.max(G.shake || 0, .14); this.smash = q; } this.tapQ = 0; return this.send(q > 0 ? 'spike' : 'tip', clamp(l, -3.6, 3.6), u, 1.04, q > .6 ? .5 : q > 0 ? .66 : 1.3, this.pick(t, l, u)); }
    const e = R(); if (e < .07) { const [x, z] = this.at(clamp(this.to(p.x, p.z)[0], -3, 3), s * .13); this.ball.go(x, this.y + NET - .35, z, .3); this.ball.hit(.7); this.kind = 'net'; this.who = null; return; }
    const wild = e < .22, hard = R() < .66, l = (R() - .5) * 2 * (wild ? HL + 1.6 : HL - .5), u = -s * (hard ? 3 + R() * (wild ? 5.6 : 3.4) : 2 + R() * 4), out = Math.abs(l) > HL || Math.abs(u) > HU; this.send(hard ? 'spike' : 'tip', l, u, out ? .11 : 1.04, hard ? .58 : 1.3, out ? null : this.pick(t, l, u));
  }
  point(t) { // t won the rally
    this.st = 'over'; this.w = this.you ? 1.7 : 2.5; this.who = null; this.score[t]++; this.serve_ = t; const A = this.team(t), B = this.team(1 - t); for (const p of A) if (p !== G.player) { p.gm.party = G.t + 1.7; p.gm.mood = 1; act(p, one(['cheer', 'clasp', 'cheer', 'yes']), { at: .2, end: 1.7, mask: 'full' }); p.p.express('smile', 1.1, 2.6); } for (const p of B) if (p !== G.player) { p.gm.party = G.t + 1.3; p.gm.mood = 0; act(p, one(['shrug', 'no', 'laugh', 'angry']), { end: 1.4 }); p.p.express(R() < .5 ? 'sad' : 'smile', .8, 2); }
    const w = A.find(p => p !== G.player && p !== this.pal), l = B.find(p => p !== G.player && p !== this.pal); if (w && R() < .65) this.say(w, 'point', 26); else this.say(l, 'miss', 26); this.scored?.(t); if (!this.you && this.score[t] >= 11) this.score = [0, 0];
  }
  play(dt, n) {
    const b = this.ball, P = G.player; if (this.you) this.mine(dt); b.step(dt); if (!this.you && P.st == 'foot' && b.kick(P) && /rally|toss|feed/.test(this.st)) { this.st = 'over'; this.w = 1.8; this.serve_ = this.tm; this.say(this.P.find(p => this.ok(p)), 'oops', 14); }
    if (this.st == 'rally') {
      if (b.fly == 1 && b.t >= b.T) { if (this.kind == 'net') { const s = this.tm ? 1 : -1; b.drop(); b.vx = this.s * s * .7; b.vz = this.c * s * .7; b.vy = -.6; } else if (!this.who) b.drop(); else if (this.who === P && this.kind == 'lob' && !this.tapQ && b.y > P.y + 1.75) { /* a moment longer for a late tap */ } else this.touch(); }
      else if (b.fly == 2 && b.down) { const [l, u] = this.to(b.x, b.z), out = Math.abs(l) > HL + .1 || Math.abs(u) > HU + .1; this.point(this.kind == 'net' || out ? 1 - this.tm : u < 0 ? 1 : 0); }
      if (this.who && !this.ok(this.who)) this.who = null;
    } else if (this.st == 'over') { if ((this.w -= dt) < 0) { this.serveTo(this.serve_ ?? 0); let f = null, m = 1e9; for (const p of this.P) if (this.ok(p) && !p.gm.out) { const d = gap(p, b) * (p === this.srv ? .8 : 1) + ((this.to(b.x, b.z)[1] < 0) == !p.gm.tm ? 0 : 5); if (d < m) { m = d; f = p; } } this.f = f; this.st = 'fetch'; } }
    else if (!this.srv || !this.ok(this.srv)) { if (n > 1) { if (b.held && b.held !== this.srv) b.drop(); this.serveTo(this.serve_ ?? 0); if (this.st != 'fetch') { this.st = 'over'; this.w = .4; if (b.held) b.drop(); } } }
    else if (this.st == 'fetch') { if (!this.f || !this.ok(this.f)) { this.st = 'over'; this.w = .3; } }
    else if (this.st == 'feed') { if (b.held === this.f) { if ((this.w -= dt) < 0) { const q = this.srv, d = gap(this.f, q), [x, z] = by(q, 0, .3); act(this.f, 'pitch', { at: .72, end: 1.4 }); b.go(x, (q.sy ?? q.y) + 1.15, z, .55 + d * .06); b.hit(.2); } } else if (b.fly == 1 && b.t >= b.T) { if (gap(this.srv, b) < 1.3) { b.held = this.srv; b.fly = 0; b.hit(.22); this.st = 'walk'; this.w = .8; } else { b.drop(); this.st = 'over'; this.w = .3; } } else if (b.fly == 2) { this.st = 'over'; this.w = .3; } }
    else if (this.st == 'walk') { const p = this.srv; if (b.held !== p) { this.st = 'over'; this.w = .3; } else if (p === P) this.w = this.w; else if (p.gm.gap < .3 && p.v < .3 && (this.w -= dt) < 0) this.toss(); }
    else if (this.st == 'toss' && b.fly == 1 && b.t >= b.T) { const p = this.srv, s = p.gm.tm ? 1 : -1, t = p.gm.tm ? 0 : 1, l = p === P && Math.abs(G.input.mx) > .3 ? -G.input.mx * (p.gm.tm ? -1 : 1) * 3 : (R() - .5) * 6, u = -s * (3.4 + R() * 2.8); this.tm = p.gm.tm; this.n = 0; this.st = 'rally'; this.send('serve', l, u, 1.04, 1.22, this.pick(t, l, u)); }
  }
  toss() { const p = this.srv, b = this.ball, [x, z] = by(p, -.08, .34); this.st = 'toss'; b.go(x, (p.sy ?? p.y) + 2.42, z, .62); act(p, 'pitch', { at: .43, fade: .16, end: 1.45 }); }
  lost(p) { const b = this.ball; if (b.held === p) b.drop(); if (this.who === p) this.who = null; if (this.f === p) this.f = null; }
  end() { this.quit(1); super.end(); this.ball.off(); }

  // ---- you in the game
  invite(P) { const [l, u] = this.to(P.x, P.z); return !this.you && Math.abs(l) < HL + 2.4 && Math.abs(u) < HU + 2.4 && this.n_ > 2 ? { t: 'Join the game', s: 'Beach volleyball', f: () => this.join() } : null; }
  join() {
    const P = G.player, t = this.to(P.x, P.z)[1] < 0 ? 0 : 1, T = this.team(t).sort((a, b) => gap(a, P) - gap(b, P)), o = T.find(p => p !== this.who) || T[0]; if (!o) return; this.you = 1; this.score = [0, 0]; this.tapQ = 0; G.arsenal.stow(); const m = o.gm; P.gm = { tm: t, l: m.l, u: m.u, w: 0, on: 1 }; m.out = [(m.l < 0 ? -1 : 1) * (HL + 1.8), m.u * .55]; this.loose(o); m.on = 1; if (this.ball.held === o) { this.f = o; this.srv = P; this.st = 'feed'; this.w = .4; } /* here, you serve */ if (this.srv === o) this.srv = P; if (this.who === o) this.who = P; if (this.f === o && this.st != 'feed') this.f = this.team(t).find(p => p !== P) || this.P.find(p => this.ok(p) && !p.gm.out);
    const L = duo(P); if (L) { const q = this.team(t).find(p => p !== P); if (q) { const n = q.gm; L.gm = { tm: t, l: n.l, u: n.u, w: 0, on: 1 }; n.out = [(n.l < 0 ? -1 : 1) * (HL + 1.8), n.u * .25]; this.loose(q); n.on = 1; if (this.ball.held === q) this.ball.drop(); if (this.who === q) this.who = L; if (this.srv === q) this.srv = L; if (this.f === q) this.f = L; this.pal = L; this.palG = L.guide; L.guide = dt => this.guide(L, dt); this.P.push(L); G.pal.tell('volley', 0); } }
    this.say(this.team(t).find(p => p !== P && p !== L) || o, 'join', 30); G.ui.toast('Beach volleyball, first to five', 'Run to the ring and the ball is yours'); this.board(); G.camc.court = { x: this.S.x, z: this.S.z, yaw: (this.S.a || 0) + (t ? Math.PI : 0) }; const g = new THREE.RingGeometry(.9, 1, 44).rotateX(-Math.PI / 2), k = () => new THREE.MeshBasicMaterial({ color: '#ffd84a', transparent: true, opacity: .95, depthWrite: false }); this.ring = [new THREE.Mesh(g, k()), new THREE.Mesh(g, k()), new THREE.Mesh(new THREE.CircleGeometry(1, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#1c1410', transparent: true, depthWrite: false }))]; this.ball.m.scale.setScalar(1.3); for (const r of this.ring) { r.visible = false; r.renderOrder = 3; G.scene.add(r); } P.hero.express('smile', 1, 2);
  }
  board() { const t = G.player.gm.tm; G.ui.board([['Your side', this.score[t], 1], ['Their side', this.score[1 - t]]]); }
  scored(t) { if (!this.you) return; const P = G.player, me = t == P.gm.tm; this.board(); P.hero.express(me ? 'smile' : 'grit', 1.1, 1.8); if (me) { P.ch = 1.1; Audio.cheer?.(.35); } if (this.pal && R() < .55) G.pal.tell(me ? 'point' : 'lost', 0); const s = this.score[t]; if (s < TO) { if (this.smash && me) G.ui.toast(this.smash > .8 ? 'What a smash!' : 'Smash!', ''); this.smash = 0; return; } const pay = me ? 80 + (TO - this.score[1 - t]) * 10 : 0; if (me) { G.money += pay; Audio.win(); Audio.cheer?.(1); G.ui.toast(`You win ${s} to ${this.score[1 - t]}`, `+$${pay}`); G.gull?.shoot('volley'); } else G.ui.toast(`They win ${s} to ${this.score[1 - t]}`, 'One more?'); this.score = [0, 0]; this.w = 4; setTimeout(() => this.you && this.board(), 2600); }
  mine(dt) {
    const P = G.player, b = this.ball, I = G.input, [l, u] = this.to(P.x, P.z), away = P.st != 'foot' || G.arsenal.out || G.heat > .5 || G.mission || G.cine || Math.abs(l) > HL + 5 || Math.abs(u) > HU + 6; this.aw = away ? (this.aw || 0) + dt : 0; if (this.aw > .5 || P.st == 'pop' || G.down) return this.quit(); const m = P.gm; if (this.who !== P) this.tapQ = 0; m.gap = this.who === P ? Math.hypot(P.x - this.land[0], P.z - this.land[1]) : 0; this.arms(P, dt);
    const pr = !!(I.jump || I.fire); if (pr && !this.pr) this.press(); this.pr = pr; if (m.jp && !P.air) m.jp = 0; if (m.go && (this.who !== P || this.st != 'rally')) m.go = 0; if (m.go && b.T - b.t < .40) { m.go = 0; m.jp = 1; act(P, 'pitch', { at: clamp(1.03 - (b.T - b.t), .55, 1), fade: .1, end: 1.4 }); if (!P.air) { P.vy = 5.2; P.air = .2; P.jd = 1; Audio.jump(); } }
    const on = this.who === P && this.st == 'rally' && b.fly == 1; { const d = this.ring[2], g = groundH(b.x, b.z, this.y + .6), y = b.y - g; d.visible = b.fly > 0; d.position.set(b.x, g + .05, b.z); d.scale.setScalar(.16 + clamp(y / 6) * .16); d.material.opacity = .5 - clamp(y / 6) * .28; } this.ring.slice(0, 2).forEach((r, i) => { r.visible = on; if (!on) return; const [x, z] = this.land, T = clamp((b.T - b.t) / 1.2), g = groundH(x, z, this.y + .6); r.position.set(x, g + .06, z); r.scale.setScalar(i ? .55 + T * 1.6 : .55); r.material.opacity = i ? .85 * (1 - T * .6) : .95; r.material.color.set(m.gap < 1.4 ? '#8dffb5' : '#ffd84a'); });
    if (b.held === P) { this.sv = (this.sv || 0) + dt; G.near = { t: 'Serve', s: '', f: () => this.press() }; if (this.sv > 14) this.press(); } else { this.sv = 0; if (on && this.kind == 'lob') G.near = { t: 'Smash', s: '', f: () => this.press() }; else if (this.st != 'rally') G.near = { t: 'Stop playing', s: '', f: () => this.quit() }; else G.near ||= { t: on ? 'Into the ring' : 'Wait for it', s: '', f: () => { }, soft: 1 }; }
  }
  press() { const P = G.player, b = this.ball; if (b.held === P) { if (this.st != 'toss') { this.st = 'walk'; const s = P.gm.tm ? 1 : -1, n = this.at(0, 0); if (this.to(P.x, P.z)[1] * s < 2) return G.ui.toast('Serve from further back', ''); P.h = Math.atan2(n[0] - P.x, n[1] - P.z); P.v = 0; this.srv = P; this.toss(); } return; } const e = b.T - b.t; if (this.st == 'rally' && this.who === P && this.kind == 'lob' && e < .9 && !this.tapQ) { this.tapQ = 1 - clamp((Math.abs(e - .2) - .1) / .5) * .7; P.gm.go = 1; } }
  quit(silent) { if (!this.you) return; const P = G.player; this.you = 0; G.ui.board(null); G.camc.court = null; for (const r of this.ring || []) G.scene.remove(r); this.ring = null; this.ball.m.scale.setScalar(1); const m = P.gm; if (m?.f && P.a.hold === m.f) P.a.hold = null; P.a.halt('gm'); P.gm = null; if (this.ball.held === P) this.ball.drop(); if (this.who === P) this.who = null; if (this.srv === P) { this.srv = null; } if (this.pal) { const L = this.pal; this.pal = null; this.P = this.P.filter(p => p !== L); if (!L.dead) { this.loose(L); if (this.ball.held === L) this.ball.drop(); if (this.who === L) this.who = null; if (this.srv === L) this.srv = null; if (this.f === L) this.f = null; L.guide = this.palG; L.gm = null; } } for (const p of this.P) if (p.gm.out) p.gm.out = null; if (this.st != 'rally') { this.st = 'over'; this.w = .8; } if (!silent) { const q = this.P.find(p => this.ok(p)); if (q) { q.wv = 1.6; this.say(q, 'nice', 16); } } }
}

// ---- two people and something to throw
class Pair extends Scene {
  constructor(S) { super(S); }
  mate(p) { return this.P.find(q => q !== p); }
  lost(p) { const b = this.ball; if (b.held === p) b.drop(); if (this.who === p) this.who = null; if (this.f === p) this.f = null; }
  end() { super.end(); this.ball.off(); }
  fetch(p, dt) { const b = this.ball, m = p.gm, fb = at2(p, b); if (m.pk > G.t) { if (m.pk - G.t < .42 && !b.held) { b.held = p; b.fly = 0; this.f = null; this.w = 1.1; } return [fb, 0]; } const r = this.go(p, b.x, b.z, 3.8, fb, dt); if (m.gap < .55) { m.pk = G.t + .8; p.a.play('pick', { fade: .15, out: .3, id: 'gm' }); return [fb, 0]; } return r; }
}
export class Disc extends Pair { // thrown with a flick from across the body, ten metres and more
  static folk = ['surfer', 'beach', 'runner', 'student', 'jogger', 'street']; static also = ['baller', 'marta'];
  constructor(S) { super(S); this.ball = new Ball('disc', .136); this.add(0, -5.6); this.add(0, 5.6); this.w = 1.4; this.ball.held = this.P[0]; }
  guide(p, dt) {
    const b = this.ball, m = p.gm, q = this.mate(p), f = q ? at2(p, q) : p.h, have = b.held === p; m.eye = have && q ? q : b; const T = b.fly == 1 && this.who === p ? b.T - b.t : 9;
    if (have) { hands(p, 0, null, null, dt); if (m.thr) { p.p.R.pos('hand_r', V); b.x = V.x; b.y = V.y; b.z = V.z; } else { p.p.R.pos('hand_r', V); const k = Math.abs(b.x - V.x) + Math.abs(b.z - V.z) > 3 ? 1e3 : 25; b.x = damp(b.x, V.x, k, dt); b.y = damp(b.y, V.y, k, dt); b.z = damp(b.z, V.z, k, dt); } } else { const [l, u] = own(p, b.x, b.z); hands(p, sstep(.5, .12, T), [clamp(l, -.4, .4) + .09, clamp(b.y - p.y, .7, 1.9), clamp(u, .25, .55)], [clamp(l, -.4, .4) - .09, clamp(b.y - p.y - .02, .7, 1.9), clamp(u, .25, .55)], dt, 12); }
    if (this.f === p) return this.fetch(p, dt); if (have) { if (m.thr) return [f + 1.15, 0]; const [x, z] = this.at(m.l, m.u); return this.go(p, x, z, 1.8, this.w < .7 ? f + 1.15 : f, dt); }
    if (T < 9) return this.go(p, this.land[0] - Math.sin(f) * .32, this.land[1] - Math.cos(f) * .32, 5, at2(p, b), dt); return this.go(p, ...this.at(m.l, m.u), 2, f, dt);
  }
  play(dt, n) {
    const b = this.ball, h = b.held; b.step(dt); if (b.fly == 2 && !G.player.car) b.kick(G.player); if (h && !this.ok(h)) return b.drop(); if (n < 2) { if (b.fly == 1 && b.t >= b.T) b.drop(); return; }
    if (h) { const q = this.mate(h), m = h.gm; if (m.thr) { if (G.t > m.thr) { m.thr = 0; const [l, u] = this.to(q.x, q.z), wild = R() < .2, [x, z] = this.at(l + (R() - .5) * (wild ? 6 : 1.6), u + (R() - .5) * (wild ? 4 : 1)), d = Math.hypot(x - b.x, z - b.z); this.land = [x, z]; this.who = q; b.go(x, q.y + 1.2, z, d / 8.6 + .2, (R() - .3) * 1.5); Audio.fx('swing', .3, { x: b.x, z: b.z, ref: 8 }); } } else if (gap(h, q) < 24 && (this.w -= dt) < 0) { m.thr = G.t + .72; h.a.play('disc', { fade: .16, out: .3, id: 'gm' }); } }
    else if (b.fly == 1 && b.t >= b.T) { const p = this.who; if (p && this.ok(p) && gap(p, b) < 1) { b.held = p; b.fly = 0; this.w = 1.3 + R() * 1.4; b.hit(.1); if (R() < .25) p.p.express('smile', 1, 2.5); } else { b.drop(); b.vx *= .5; b.vz *= .5; this.f = p; if (p) { this.say(p, 'miss', 18); if (R() < .5) act(p, 'laugh', { end: 1.5 }); } } }
    else if (b.fly == 2 && !this.f && Math.hypot(b.vx, b.vz) < 1) this.f = this.P.filter(p => this.ok(p)).sort((p, q) => gap(p, b) - gap(q, b))[0];
  }
}
export class Toss extends Pair { // a beach ball, up and over with both hands
  static folk = ['beach', 'surfer', 'sundress', 'student', 'tourist', 'holiday'];
  constructor(S) { super(S); this.ball = new Ball('beachball', .19); this.add(0, -2.7); this.add(0, 2.7); this.w = 1; this.ball.held = this.P[0]; }
  guide(p, dt) {
    const b = this.ball, m = p.gm, q = this.mate(p), f = q ? at2(p, q) : p.h, have = b.held === p, T = b.fly == 1 && this.who === p ? b.T - b.t : 9; m.eye = have && q ? q : b;
    if (have) { m.up = damp(m.up || 0, this.w < .32 ? .55 : 0, this.w < .32 ? 13 : 6, dt); const y = 1.08 + m.up; hands(p, 1, [.2, y, .34], [-.2, y, .34], dt, 14); const [x, z] = by(p, 0, .4); b.x = x; b.z = z; b.y = p.y + (y + .03) * ready(p); } else { const [l, u] = own(p, b.x, b.z), y = clamp(b.y - p.y, .75, 1.95); m.up = 0; hands(p, m.after > G.t ? .9 : sstep(.55, .12, T), m.after > G.t ? [.2, 1.75, .42] : [clamp(l, -.35, .35) + .2, y, clamp(u, .2, .5)], m.after > G.t ? [-.2, 1.75, .42] : [clamp(l, -.35, .35) - .2, y, clamp(u, .2, .5)], dt, 12); }
    if (this.f === p) return this.fetch(p, dt); if (T < 9) return this.go(p, this.land[0] - Math.sin(f) * .36, this.land[1] - Math.cos(f) * .36, 3.6, f, dt); return this.go(p, ...this.at(m.l, m.u), 1.8, f, dt);
  }
  play(dt, n) {
    const b = this.ball, h = b.held; b.step(dt); if (b.fly == 2 && !G.player.car) b.kick(G.player); if (h && !this.ok(h)) return b.drop(); if (n < 2) { if (b.fly == 1 && b.t >= b.T) b.drop(); return; }
    if (h) { const q = this.mate(h); if (gap(h, q) < 12 && (this.w -= dt) < 0) { const wide = R() < .15, [l, u] = this.to(q.x, q.z), [x, z] = this.at(l + (R() - .5) * (wide ? 4.4 : 1.1), u + (R() - .5) * (wide ? 2.6 : .5)); this.land = [x, z]; this.who = q; h.gm.after = G.t + .3; b.go(x, q.y + 1.3, z, 1.25 + R() * .35); b.hit(.24); if (R() < .3) h.p.express('smile', 1, 3); } }
    else if (b.fly == 1 && b.t >= b.T) { const p = this.who; if (p && this.ok(p) && gap(p, b) < 1) { b.held = p; b.fly = 0; this.w = .8 + R() * 1.1; b.hit(.2); } else { b.drop(); this.f = p; if (p) { this.say(p, 'miss', 18); act(p, 'laugh', { end: 1.6 }); } } }
    else if (b.fly == 2 && !this.f && Math.hypot(b.vx, b.vz) < 1) this.f = this.P.filter(p => this.ok(p)).sort((p, q) => gap(p, b) - gap(q, b))[0];
  }
}

// ---- a speaker, and whoever cannot stand still next to it. Everybody has a dance of their own, all to the same beat
const BPM = 112, S16 = 60 / BPM / 4, BEAT = 60 / BPM, LEN = { dance: 1, dance2: 3.74, dance3: 2.31, dance4: 4.9, dance5: 2.98, dance6: 2.41 }, MOVES = { m: ['dance2', 'dance3', 'dance4', 'dance2', 'dance3'], f: ['dance4', 'dance5', 'dance6', 'dance2', 'dance5'] };
const swing = k => { const n = Math.max(2, Math.round(LEN[k] / BEAT / 2) * 2); return LEN[k] / (n * BEAT); }; // a whole number of beats
const BASS = [45, 0, 0, 45, 0, 0, 52, 0, 41, 0, 0, 41, 0, 48, 0, 43], PLUCK = [69, 0, 72, 0, 76, 0, 0, 74, 0, 72, 0, 69, 0, 67, 0, 0, 69, 0, 72, 0, 77, 0, 0, 76, 0, 74, 0, 72, 0, 71, 0, 67], hz = n => 440 * 2 ** ((n - 69) / 12);
export class Party extends Scene {
  static folk = ['street', 'beach', 'night', 'surfer', 'student', 'sundress', 'tourist', 'bigman']; static also = ['boxer', 'marta', 'baller'];
  constructor(S) { super(S); const n = G.Q.peds < 20 ? 3 : 4 + (R() * 2 | 0); for (let i = 0; i < n; i++) { const a = (i + .5) / n * 6.283 + (R() - .5) * .4, r = 1.75 + R() * .5; const m = this.add(Math.sin(a) * r, Math.cos(a) * r).gm; m.k = null; } this.k = 0; this.star = this.P[0]; this.w = 8; }
  guide(p, dt) {
    const m = p.gm, star = p === this.star, S = this.S, [x, z] = star ? this.at(.1, 1.05) : this.at(m.l, m.u), face = star ? Math.atan2(G.cam.position.x - p.x, G.cam.position.z - p.z) : at2(p, this.you && this.sp ? G.player : { x: S.x, z: S.z }); m.eye = star ? null : this.you ? G.player : this.star; if (!m.dn || m.dn < G.t && !star) { const L = MOVES[p.p.sex] || MOVES.m; m.k = one(L.filter(k => k != m.k)); m.dn = G.t + 9 + R() * 9; m.mv = 1; if (R() < .5) p.p.express('smile', 1, 6); }
    const r = this.go(p, x, z, 1.4, face, dt); if (r[1] > .3 && m.gap > .5) { if (!m.mv) { p.a.halt('dn'); m.mv = 1; } } else if (m.mv) { m.mv = 0; p.a.play(m.k, { fade: .4, out: .4, loop: 1, end: 1e9, at: (Audio.now?.() || G.t) % (LEN[m.k] / swing(m.k)) * swing(m.k), speed: swing(m.k), id: 'dn', hand: 'open' }); } if (!m.mv) r[1] = 0; return r;
  }
  play(dt, n) { if (!n) { this.bus?.set(0, 0, 400); return; } const P = G.player; if ((this.w -= dt) < 0) { this.w = 9 + R() * 7; const L = this.P.filter(p => this.ok(p) && p !== this.star); if (L.length) { if (this.star) this.star.gm.mv = 1; this.star = one(L); this.star.gm.mv = 1; if (R() < .6) this.say(this.star, 'tune', 14); } } this.music(); if (this.you) this.dance(dt); }
  music() { // its own small loop, written ahead of time so that the beat holds even when the picture stutters; only as loud as you are near
    const now = Audio.now?.(); if (!now) return; const B = this.bus ||= Audio.bus(); if (!B) return; const e = Audio.ear(this.S.x, this.S.z, 6), d = e.d; B.set(d > 60 ? 0 : (G.player.car ? .5 : 1) * .62 * e.g, clamp(e.pan, -1, 1) * clamp(d / 5), Math.max(500, 13000 * Math.exp(-d / 17))); if (d > 62) { this.nx = 0; return; } if (!this.nx || this.nx < now - .3) this.nx = now + .05;
    while (this.nx < now + .3) { const i = this.k % 16, j = this.k % 32, at = this.nx - now, o = B.in; if (i % 4 == 0) Audio.tone(128, .19, .62, 'sine', 41, at, o); if (i % 4 == 2) Audio.noise(8200, .05, .13, 'highpass', .8, at, o); else if (i % 2) Audio.noise(9800, .025, .05, 'highpass', .8, at, o); if (i == 4 || i == 12) Audio.noise(1700, .13, .30, 'bandpass', .7, at, o); const b = BASS[i]; if (b) { Audio.tone(hz(b), .24, .34, 'triangle', 0, at, o); Audio.tone(hz(b + 12), .12, .07, 'sawtooth', 0, at, o); } const p = this.k % 128 < 32 ? 0 : PLUCK[j]; if (p) { Audio.tone(hz(p), .34, .12, 'sine', 0, at, o); Audio.tone(hz(p) * 2.76, .10, .05, 'sine', 0, at, o); } if (this.k % 128 >= 64 && i % 8 == 0) for (const c of j < 16 ? [57, 60, 64] : [53, 57, 60]) Audio.tone(hz(c + 12), .5, .035, 'triangle', 0, at, o); this.k++; this.nx += S16; }
  }
  invite(P) { return !this.you && this.n_ > 1 && Math.hypot(P.x - this.S.x, P.z - this.S.z) < 4.2 ? { t: 'Dance', s: '', f: () => this.join() } : null; }
  join() { const P = G.player; G.arsenal.stow(); this.you = 1; this.sp = 0; this.dt_ = 0; P.busy = 1; P.v = 0; this.mk = null; this.sw = 0; const L = this.pal = duo(P), y = G.camc.yaw; this.pd = 0; if (L) { const X = P.x + Math.cos(y) * 1.5 + Math.sin(y) * .6, Z = P.z - Math.sin(y) * 1.5 + Math.cos(y) * .6; L.gm = { w: 0, on: 1, gap: 9 }; this.palG = L.guide; L.guide = dt => this.go(L, X, Z, 2.6, Math.atan2(G.cam.position.x - L.x, G.cam.position.z - L.z), dt); } L ? G.pal.tell('dance', 0) : this.say(this.P.find(p => this.ok(p)), 'join', 12); G.tips?.seen.add('dance'); P.hero.express('smile', 1.1, 4); G.ui.toast('Dancing', G.ui.touch ? 'Move to stop' : 'Move to stop. Action changes the step'); }
  dance(dt) { const P = G.player, I = G.input; this.dt_ += dt; if (this.dt_ > .5 && I.want > .4 || P.st != 'foot' || G.heat > .5 || G.mission || G.down) return this.quit(); if ((this.sw -= dt) < 0) this.step(); this.sp = this.dt_ > 3; P.h = dampAng(P.h, Math.atan2(G.cam.position.x - P.x, G.cam.position.z - P.z), 1.6, dt); if (this.dt_ > 6 && !this.shot) { this.shot = 1; G.gull?.shoot('dance'); for (const p of this.P) if (this.ok(p) && R() < .5) act(p, 'cheer', { end: 2.4, at: .2 }); Audio.cheer?.(.4); } const L = this.pal; if (L && !L.dead && !this.pd && (L.gm.gap < .3 && L.v < .3 || this.dt_ > 5)) { this.pd = 1; const k = one(MOVES[L.p.sex] || MOVES.m); L.a.play(k, { fade: .4, out: .4, loop: 1, end: 1e9, speed: swing(k), id: 'dn', hand: 'open' }); L.p.express('smile', 1, 6); } const pr = I.fire || I.press; if (pr && !this.pr && this.dt_ > .4) { this.step(); this.pd = 0; } this.pr = pr; }
  step() { const P = G.player, f = G.lead?.who == 'wren'; this.mk = one((f ? ['dance4', 'dance5', 'dance6', 'dance2'] : ['dance2', 'dance3', 'dance4']).filter(k => k != this.mk)); this.sw = 9; P.a.play(this.mk, { fade: .35, out: .35, loop: 1, end: 1e9, speed: swing(this.mk), id: 'dn', hand: 'open' }); P.hero.express(one(['smile', 'smug', 'cheese']), 1, 3); }
  quit() { if (!this.you) return; const P = G.player; this.you = 0; this.shot = 0; P.a.halt('dn'); P.busy = 0; const L = this.pal; this.pal = null; if (L && !L.dead) { this.loose(L); L.gm = null; L.guide = this.palG; } }
  end() { this.quit(); this.bus?.off(); this.bus = null; super.end(); }
}

// ---- a class on their mats, one of them in front showing how it goes
export class Yoga extends Scene {
  static folk = ['jogger', 'runner', 'beach', 'student', 'surfer', 'holiday'];
  constructor(S) { super(S); const lead = one(['jogger', 'runner', 'beach']); this.free = [2.1, -.5]; const t = this.add(0, 2.3, lead); t.gm.face = Math.PI; t.gm.lag = 0; const L = [[-2.1, -.5], [0, -.9], [-1.1, -3], [1.1, -3.2]].slice(0, G.Q.peds < 20 ? 2 : 3 + (R() * 2 | 0)); /* one mat is always left for you */ for (const [l, u] of L) { const m = this.add(l, u).gm; m.face = 0; m.lag = .25 + R() * .8; } this.t0 = G.t - R() * 18; this.w = 3; }
  guide(p, dt) { const m = p.gm, f = (this.S.a || 0) + m.face, r = this.go(p, ...this.at(m.l, m.u), 1.3, f, dt); m.eye = null; if (r[1]) { if (m.dn) { p.a.halt('dn'); m.dn = 0; } } else if (!m.dn && Math.abs(wrap(p.h - f)) < .1) { m.dn = 1; p.a.play('yoga', { fade: .7, out: .6, loop: 1, end: 1e9, at: (G.t - this.t0 - m.lag + 83) % 20.75, id: 'dn', hand: 'open' }); } return r; }
  play(dt, n) { if (this.you) this.mine(dt); if ((this.w -= dt) < 0) { this.w = 7 + R() * 6; if (n) this.say(this.P[0], 'yoga', 16); } }
  invite(P) { const [x, z] = this.at(...this.free); return !this.you && this.n_ > 1 && Math.hypot(P.x - x, P.z - z) < 1.9 ? { t: 'Take a mat', s: '', f: () => this.join() } : null; }
  join() { const P = G.player, [x, z] = this.at(...this.free); G.arsenal.stow(); this.you = 1; this.yt = 0; P.busy = 1; P.v = 0; P.x = x; P.z = z; P.h = this.S.a || 0; P.a.play('yoga', { fade: .7, out: .5, loop: 1, end: 1e9, at: (G.t - this.t0 - .35 + 83) % 20.75, id: 'dn', hand: 'open' }); P.hero.express('calm', 1, 9); G.ui.toast('Yoga', 'Breathe. Move to stop'); }
  mine(dt) { const P = G.player; this.yt += dt; G.stamina = 100; G.health = Math.min(100, G.health + dt * 5); if (this.yt > 21 && !this.full) { this.full = 1; G.ui.toast('You feel brand new', ''); } if (this.yt > .6 && G.input.want > .4 || P.st != 'foot' || G.heat > .5 || G.mission || G.down) this.quit(); }
  quit() { if (!this.you) return; this.you = 0; G.player.a.halt('dn'); G.player.busy = 0; }
  end() { this.quit(); super.end(); }
}

// ---- hold still. One more
export class Pose extends Scene {
  static folk = ['sundress', 'tourist', 'beach', 'holiday', 'student', 'street', 'surfer', 'night'];
  constructor(S) { super(S); this.add(0, -1.2); this.add(0, 1.2); this.m = this.P[0]; this.w = 1; this.i = 0; }
  guide(p, dt) { const q = this.P.find(o => o !== p), m = p.gm; m.eye = q; return this.go(p, ...this.at(m.l, m.u), 1.3, q ? at2(p, q) : p.h, dt); }
  play(dt, n) { const m = this.m, s = this.P.find(p => p !== m); if (n < 2 || !s || !m || m.dead) { for (const p of this.P) { p.a.film = 0; p.a.halt('dn'); } if (m?.dead) this.m = this.P[0]; this.w = 1; return; } const on = m.gm.gap < .3 && s.gm.gap < .3; s.a.film = damp(s.a.film, on ? 1 : 0, 5, dt); if (!on || (this.w -= dt) > 0) return; if (++this.i > 6) { this.i = 0; this.m = s; s.a.film = 0; m.a.halt('dn'); act(m, 'laugh', { end: 2.2 }); this.w = 2.6; return; } this.w = 2 + R() * 1.7; m.a.play(one(['hips', 'cheer', 'wave', 'arms', 'dance3', 'clasp', 'dance5']), { fade: .28, out: .28, loop: 1, end: 1e9, at: R(), id: 'dn', hand: 'open' }); m.p.express(one(['smile', 'smug', 'surprise', 'cheese']), 1.1, 3); if (R() < .35) this.say(s, 'pose', 12); }
}

// ---- up to the waist in the sea, splashing each other
export class Wade extends Scene {
  static folk = ['beach', 'surfer', 'beach', 'surfer'];
  constructor(S) { super(S); for (const [l, u] of [[.1, -1.2], [-.1, 1.2], [.5, .1]].slice(0, 2 + (R() * 2 | 0))) this.add(l + (R() - .5) * .3, u + (R() - .5) * .3); this.w = 2; } // side by side along the shore, so that they are all in equally deep
  guide(p, dt) { const m = p.gm, q = m.at && this.P.includes(m.at) ? m.at : this.P.find(o => o !== p); m.eye = q; const r = this.go(p, ...this.at(m.l, m.u), .8, q ? at2(p, q) : p.h, dt); if (r[1] && R() < dt * 3) G.fx.splash(p.x, SEA + .04, p.z, 2, .3); return r; }
  play(dt, n) { if (n < 2 || (this.w -= dt) > 0) return; this.w = 1.6 + R() * 3; const L = this.P.filter(p => this.ok(p)), p = one(L), q = one(L.filter(o => o !== p)); p.gm.at = q; act(p, 'disc', { at: .28, speed: 1.3, end: 1.1 }); const h = at2(p, q); setTimeout(() => { if (p.dead || q.dead) return; for (let i = 0; i < 34; i++) { const a = h + (R() - .5) * .8, v = 1.2 + R() * 2.6; G.fx.add(p.x + Math.sin(h) * .5, SEA + .12, p.z + Math.cos(h) * .5, { vx: Math.sin(a) * v, vz: Math.cos(a) * v, vy: 1.1 + R() * 2.1, s: .035 + R() * .035, g: .05, l: .45 + R() * .35, r: .92, gg: .98, bb: 1, a: .8, grav: 9.8, drag: .25 }); } Audio.fx('plop', .4, { x: p.x, z: p.z, ref: 9 }); if (R() < .7) { act(q, one(['scared', 'laugh', 'shock']), { end: 1.5, at: .1 }); q.p.express(one(['smile', 'surprise']), 1.1, 2); q.gm.at = p; } if (R() < .3) this.say(q, 'wet', 14); }, 380); }
}

// ---- a rod over the rail and all the time in the world
let ROD; const rod = () => { const m = new THREE.Mesh(ROD ||= new THREE.CylinderGeometry(.006, .02, 2.5, 6).translate(0, 1.1, 0), mat('rod', { color: '#2e2620', roughness: .5 })); m.userData.q = new THREE.Quaternion().setFromEuler(new THREE.Euler(1.0, 0, 0)); m.castShadow = true; return m; };
export class Angle extends Scene {
  static folk = ['grandpa', 'vaquero', 'worker', 'bigman', 'tourist']; static also = ['fisher', 'fisher', 'jazz', 'fed']; static dry = 1; // dry: on planks, any clothes will do
  constructor(S) { super(S); for (const l of R() < .45 ? [-.9, .9] : [0]) { const p = this.add(l, 0); p.h = S.a; p.gm.w0 = 4 + R() * 9; } this.w = 6 + R() * 9; }
  gear(p, on) { const m = p.gm; if (on && !m.rod) { m.rod = rod(); p.p.R.attach('hand_r', m.rod, 0, -.05, .03); m.line = new THREE.Line(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)), M.fl ||= new THREE.LineBasicMaterial({ color: '#e9eef2', transparent: true, opacity: .55 })); m.line.frustumCulled = false; G.scene.add(m.line); } else if (!on && m.rod) { p.p.R.detach(m.rod); G.scene.remove(m.line); m.line.geometry.dispose(); m.rod = m.line = null; } }
  guide(p, dt) { const m = p.gm, r = this.go(p, ...this.at(m.l, m.u), 1.2, this.S.a, dt); m.eye = null; if (r[1]) { if (m.dn) { p.a.halt('dn'); m.dn = 0; } } else if (!m.dn) { m.dn = 1; this.gear(p, 1); p.a.play('fish', { fade: .4, out: .4, loop: 1, end: 1e9, at: R() * 2, id: 'dn' }); } if ((m.w0 -= dt) < 0) { m.w0 = 9 + R() * 16; if (m.dn) p.a.play(R() < .5 ? 'reel' : 'cast', { fade: .25, out: .4, id: 'gm' }); } if (m.line) { const d = G.dist(p.x, p.z); m.line.visible = d < 45; if (d < 45) { m.rod.updateWorldMatrix(true, false); W.set(0, 2.34, 0).applyMatrix4(m.rod.matrixWorld); const a = m.line.geometry.attributes.position, x = p.x + Math.sin(this.S.a) * 6.5, z = p.z + Math.cos(this.S.a) * 6.5; a.setXYZ(0, W.x, W.y, W.z); a.setXYZ(1, lerp(W.x, x, .55), lerp(W.y, SEA, .72), lerp(W.z, z, .55)); a.setXYZ(2, x, SEA, z); a.needsUpdate = true; } } return r; }
  loose(p) { super.loose(p); this.gear(p, 0); } lost(p) { this.gear(p, 0); }
  play(dt, n) { if (n && (this.w -= dt) < 0) { this.w = 14 + R() * 20; this.say(one(this.P), 'bite', 9); } }
  end() { for (const p of this.P) if (p.gm.rod) this.gear(p, 0); super.end(); }
}

const KIND = { volley: Volley, disc: Disc, toss: Toss, party: Party, yoga: Yoga, pose: Pose, wade: Wade, angle: Angle }, COST = { angle: .4, pose: .5, wade: .6, toss: .6, disc: .6 };
export class Together {
  constructor() { this.spots = G.city.scenes || []; this.t = 0; this.fresh = 1; this.px = this.pz = 0; this.stuff(); }
  // what stands there whether anybody is using it or not: the nets, the speaker, the mats
  stuff() {
    const nets = this.spots.filter(s => s.k == 'volley'), D = new THREE.Object3D(), up = (m, L, f) => { L.forEach((s, i) => { D.scale.setScalar(1); f(s); D.updateMatrix(); m.setMatrixAt(i, D.matrix); }); m.instanceMatrix.needsUpdate = true; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; G.scene.add(m); return m; };
    if (nets.length) { const t = paint('net'), g = new THREE.PlaneGeometry(HL * 2 + 1.1, .95, 16, 1), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 41, uv.getY(i) * 4.3); this.nets = up(new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ map: t, transparent: true, alphaTest: .03, depthWrite: false, side: THREE.DoubleSide, roughness: 1 }), nets.length), nets, s => { D.position.set(s.x, groundH(s.x, s.z, 2) + NET - .49, s.z); D.rotation.set(0, s.a || 0, 0); }); this.nets.castShadow = false; }
    const box = this.spots.filter(s => s.k == 'party'); if (box.length) { const c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#1d2024'; g.fillRect(0, 0, 128, 64); for (const x of [34, 94]) for (const [r, q] of [[24, '#3b4149'], [19, '#0f1113'], [14, '#4a515b'], [6, '#17191c']]) { g.fillStyle = q; g.beginPath(); g.arc(x, 33, r, 0, 7); g.fill(); } g.fillStyle = '#ff6a3d'; g.fillRect(56, 6, 16, 5); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const side = new THREE.MeshStandardMaterial({ color: '#24282d', roughness: .6 }), face = new THREE.MeshStandardMaterial({ map: t, roughness: .55 }); up(new THREE.InstancedMesh(new THREE.BoxGeometry(.66, .34, .24), [side, side, side, side, face, face], box.length), box, s => { D.position.set(s.x, groundH(s.x, s.z, 2) + .165, s.z); D.rotation.set(0, s.a || 0, 0); }); }
    const L = []; for (const s of this.spots) if (s.k == 'yoga') for (const [l, u] of [[0, 2.3], [-2.1, -.5], [0, -.9], [2.1, -.5], [-1.1, -3], [1.1, -3.2]]) L.push([s, l, u]); if (L.length) { const col = ['#e0523f', '#2b8f98', '#7a5fb0', '#e39a2d', '#3f7f5a', '#c2577f'], m = up(new THREE.InstancedMesh(new THREE.BoxGeometry(.66, .016, 1.86), new THREE.MeshStandardMaterial({ roughness: .9 }), L.length), L, ([s, l, u]) => { const c = Math.cos(s.a || 0), n = Math.sin(s.a || 0), x = s.x + c * l + n * u, z = s.z - n * l + c * u, g = (a, b) => groundH(x + a, z + b, 2), h = g(0, 0); D.position.set(x, Math.max(h, (g(n * .9, c * .9) + g(-n * .9, -c * .9)) / 2) + .014, z); D.rotation.set(-Math.atan2(g(n * .9, c * .9) - g(-n * .9, -c * .9), 1.8), s.a || 0, 0, 'YXZ'); }); L.forEach((_, i) => m.setColorAt(i, new THREE.Color(col[i % 6]))); m.instanceColor.needsUpdate = true; m.castShadow = false; }
  }
  update(dt) {
    const P = G.player; if ((this.t -= dt) < 0) {
      this.t = .4; if (Math.hypot(P.x - this.px, P.z - this.pz) > 45) this.fresh = 1; this.px = P.x; this.pz = P.z; const cap = G.Q.peds < 20 ? 1 : G.Q.peds < 45 ? 2 : G.Q.peds < 70 ? 3 : 4, calm = !G.mission && G.heat < 1.2 && U.uRain.value < .25; let n = 0; const L = this.spots.map(s => [s, G.dist(s.x, s.z)]).filter(q => q[1] < 110 || q[0].on).sort((a, b) => a[1] - b[1]);
      for (const [s, d] of L) { const c = COST[s.k] || 1, late = U.uNight.value > .6 && s.k != 'party' && s.k != 'angle' && s.k != 'pose', want = d < 80 && calm && !late && n + c <= cap + .4 && (s.on || !(s.rest > G.t)); if (want) n += c; if (!s.on && want) { let seen = 0; if (!this.fresh && d < 66) { V.set(s.x, 1, s.z).project(G.cam); seen = V.z < 1 && Math.abs(V.x) < 1.15; } if (!seen) s.on = new KIND[s.k](s); } else if (s.on && (d > 98 || !want && d > 45 && !s.on.you || !s.on.P.length)) { s.on.end(); s.on = null; s.rest = G.t + (d > 98 ? 3 : 45); } } this.fresh = 0;
    }
    for (const s of this.spots) if (s.on) s.on.update(dt); if (!G.near && P.st == 'foot' && !P.busy && !G.cine && !G.mission && !G.indoor && G.heat < .5 && !G.arsenal.out) for (const s of this.spots) { const q = s.on?.invite?.(P); if (q) { G.near = { ...q, soft: 1, scn: 1 }; break; } }
  }
  near(k, r = 200) { let b = null, m = r; for (const s of this.spots) if (s.k == k) { const d = G.dist(s.x, s.z); if (d < m) { m = d; b = s; } } return b; }
}
