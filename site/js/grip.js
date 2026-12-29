// How a weapon is held: a pistol in the right hand, everything longer in both. Low in front of you while you walk, across the chest when you run, stock in the shoulder when you aim.
// The gun goes where the body allows it, the hands go where the gun wants them; reloading, pumping and recoil happen in the same place. What the weapons look like is in arms.js.
import { THREE, clamp, lerp } from './core.js'; import { G } from './state.js'; import { arm, armMesh, has } from './arms.js'; import { BI, HAND, BONES, NC } from './motion.js';
const V3 = THREE.Vector3, Q4 = THREE.Quaternion, V = new V3(), W = new V3(), D = new V3(), S = new V3(), P = new V3(), Q = new Q4(), QA = new Q4(), QR = new Q4(), QT = new Q4(), E = new THREE.Euler(0, 0, 0, 'YXZ'), H = [0, 0, 0, 1], ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// the right hand round a grip whose barrel points straight ahead; the left one flat under a fore-end (HU) and closing on something from the side (HL). ..W: from the middle of the palm back to the wrist
const HR = new Q4(-.425, .136, .530, .721).normalize(), HRi = HR.clone().invert(), HL = new Q4(-.274, -.053, -.823, .495).normalize(), RW = new V3(-.026, -.034, -.085), LW = new V3(.030, -.040, -.062), HU = new Q4(-.073, .143, -.978, .135).normalize(), UW = new V3(.044, -.035, -.052);
const HF = new Q4(-.425, -.136, -.530, .721).normalize(), FW = new V3(.026, -.034, -.085), PW = new V3(.040, -.052, -.066); // the left hand round an upright grip, and round the right one
HAND.long = Float32Array.from(HAND.gun); for (let i = 0; i < HAND.gun.length / 4; i++) if (BONES[NC + 2 + i].endsWith('_l')) HAND.long.set(HAND.wheel.subarray(i * 4, i * 4 + 4), i * 4); // the left hand closes round what it holds
export const LONG = { smg: 1, shotgun: 1, rifle: 1, launcher: 1 }, TIME = { pistol: 1.25, smg: 1.6, shotgun: 2.1, rifle: 1.75, launcher: 2.3, grenade: .8, charge: .5 };
let flashTex; const spark = () => flashTex ||= [0, 1].map(side => { // the flash: a ragged star from the front, a short flame from the side
  const c = document.createElement('canvas'), n = 128; c.width = c.height = n; const g = c.getContext('2d'); g.globalCompositeOperation = 'lighter'; const blob = (x, y, r, a, sx = 1) => { g.save(); g.translate(x, y); g.scale(sx, 1); const q = g.createRadialGradient(0, 0, 0, 0, 0, r); q.addColorStop(0, `rgba(255,244,214,${a})`); q.addColorStop(.35, `rgba(255,190,96,${a * .55})`); q.addColorStop(1, 'rgba(255,110,30,0)'); g.fillStyle = q; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore(); };
  if (side) { blob(24, 64, 24, 1, 1.3); for (let i = 0; i < 9; i++) blob(30 + i * 9.5, 64 + Math.sin(i * 2.1) * 3, 20 - i * 1.7, .62 - i * .05, 1.7); } else { blob(64, 64, 34, 1); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + .3, l = 26 + (i * 37 % 17); for (let k = 0; k < 6; k++) blob(64 + Math.cos(a) * l * k / 6 * 1.4, 64 + Math.sin(a) * l * k / 6 * 1.4, 13 - k * 1.7, .4); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(3.2, 2.6, 2), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
});
const star = new THREE.PlaneGeometry(.26, .26), flame = new THREE.PlaneGeometry(.34, .17).rotateY(-Math.PI / 2).translate(0, 0, .15), flash = () => { const g = new THREE.Group(), [a, b] = spark(); g.add(new THREE.Mesh(star, a), new THREE.Mesh(flame, b), new THREE.Mesh(flame.clone().rotateZ(Math.PI / 2), b)); for (const m of g.children) m.renderOrder = 8; return g; };
const fast = (k, id) => k.acts.reduce((m, q) => q.id == id ? Math.max(m, q.w) : m, 0);
// puts a weapon in somebody's hands. Answers with its record: k, m (the mesh), d (arms.js), t flash, cd until the next shot, ammo, re until it is loaded
export function hold(o, k, mag = 1) {
  drop(o); const m = has(k) ? armMesh(k) : new THREE.Group(), g = { k, m, d: has(k) ? arm(k) : null, t: 0, cd: 0, ammo: mag, re: 0, reT: 1, f: null, since: 9, kick: 0, p: new V3(), q: new Q4(), run: 0, palm: 1, on: 1, free: 0, o }; if (g.d?.flash) { g.f = flash(); g.f.position.fromArray(g.d.muzzle); g.f.visible = false; m.add(g.f); } G.scene.add(m); o.a.long = LONG[k] || 0; o.a.arm = LONG[k] ? (R, go) => carry(g, o.a, R, go) : k == 'pistol' ? (R, go) => short(g, o.a, R, go) : has(k) ? (R, go) => ready(g, o.a, R, go) : null; return o.gun = g;
}
export function drop(o) { if (o.gun) o.gun.m.removeFromParent(); o.gun = null; if (o.a) o.a.arm = null; }
// ---- something to throw: up by the shoulder, the other hand out in front, until the arm goes over
function ready(g, a, R, go) { g.up = lerp(g.up || 0, g.on && g.aim && !a.acts.some(q => q.k == 'throw' || q.k == 'use') ? 1 : 0, .16); const w = g.up; if (w < .02) return; const i = BI.upperarm_r * 3, J = R.P, s = R.J[BI.pelvis * 3 + 1] / .95; go('hr', J[i] - .05 * s, J[i + 1] - .07 * s, J[i + 2] + .16 * s, w); go('hl', J[BI.upperarm_l * 3] - .07 * s, J[i + 1] - .13 * s, J[i + 2] + .40 * s, w * .9); }
// ---- a pistol: held out in front in both hands when you aim, the left one round the right. Otherwise it simply hangs in the right hand
function short(g, a, R, go) {
  const w = g.on ? a.aim * (1 - fast(a, 'rl')) : 0; if (w < .02) return; const i = BI.hand_r * 3, J = R.P; QA.setFromEuler(E.set(-(a.aimP || 0) - a.kick * .16, a.yo || 0, 0)); P.set(J[i], J[i + 1] + .045 * w + .012 * a.kick, J[i + 2] - .030 * a.kick);
  go('hr', P.x, P.y, P.z, w, Q.copy(QA).multiply(HR).toArray(H)); P.sub(W.copy(RW).applyQuaternion(QA)); QT.setFromEuler(E.set(0, 0, -.34)); W.copy(PW).applyQuaternion(QA).add(P); go('hl', W.x, W.y, W.z, w, Q.copy(QA).multiply(QT).multiply(HF).toArray([]));
}
// ---- a long gun, in the body's own space (x left, y up, z ahead)
function carry(g, a, R, go) {
  if (!g.on || a.sit > .5 || fast(a, 'gu') > .2) { g.free = 1; return; } g.free = 0;
  const J = R.P, at = b => { const i = BI[b] * 3; return [J[i], J[i + 1], J[i + 2]]; }, [ux, uy, uz] = at('upperarm_r'), hip = at('pelvis'), am = a.aim, d = g.d, tube = g.k == 'launcher', re = g.re > 0 ? clamp(1 - g.re / g.reT) : -1, rl = re < 0 ? 0 : ss(0, .14, re) * (1 - ss(.86, 1, re)), size = R.J[BI.pelvis * 3 + 1] / .95;
  // at the ready, and across the chest on the run
  g.run = lerp(g.run, a.v > 3.9 && am < .3 ? 1 : 0, .10); const run = g.run, st = Math.min(a.v / 3, 1) * (1 - am), b1 = Math.sin(a.ph * 12.566) * .012 * st * (1 + run), b2 = Math.sin(a.ph * 6.2832) * .020 * st * (1 + run), br = Math.sin(a.t * 1.7) * .004;
  if (tube) { E.set(lerp(-.22, -.35, run) + b1, .10 + b2, 0); QR.setFromEuler(E); P.set(ux - .012, uy + .16 * size, uz + .02).sub(V.fromArray(d.top).applyQuaternion(QR)); P.y -= .02; } else { E.set(lerp(.58, -.52, run) + b1 * 2, lerp(.74, 1.02, run) + b2 * 2, lerp(-.12, .20, run)); QR.setFromEuler(E); P.set(ux * lerp(.55, .42, run) + b2, uy - lerp(.36, .37, run) * size + b1 + br, uz + lerp(.25, .24, run) * size); if (d.hand[2]) P.sub(V.fromArray(d.hand).applyQuaternion(QR)); }
  // in the shoulder
  if (am > .01) { E.set(-(a.aimP || 0) - a.kick * (tube ? .10 : .045), a.yo || 0, 0); QA.setFromEuler(E); if (tube) { S.set(ux - .012, uy + .155 * size, uz + .05).sub(V.fromArray(d.top).applyQuaternion(QA)); } else S.set(ux + .058, uy + .030 * size, uz + .110 * size).sub(V.fromArray(d.butt).applyQuaternion(QA)); S.add(V.set(0, 0, -.022 * a.kick).applyQuaternion(QA)); P.lerp(S, am); QR.slerp(QA, am); }
  if (rl) { QR.multiply(QT.setFromEuler(E.set((tube ? .30 : -.24) * rl, .10 * rl, (tube ? 0 : -.42) * rl))); P.y -= .05 * rl; P.z -= .02 * rl; }
  g.p.copy(P); g.q.copy(QR);
  // the right hand on the grip
  Q.copy(QR).multiply(HR); V.fromArray(d.hand).add(W.copy(RW)).applyQuaternion(QR).add(P); const T = Q.toArray(H); go('hr', V.x, V.y, V.z, 1, T);
  // the left one: under the fore-end, unless it has something else to do
  const pm = d.parts.pump, cyc = pm && g.since < .8 ? ss(.22, .36, g.since) * (1 - ss(.42, .60, g.since)) : 0; if (pm && re < 0) g.m.parts.pump.position.z = pm[1][2] * cyc; D.fromArray(d.fore); D.z += pm ? pm[1][2] * cyc : 0; let palm = 1;
  if (re >= 0) reload(g, re, hip, size); else for (const n of ['mag', 'rocket']) if (g.m.parts[n]) { g.m.parts[n].position.set(0, 0, 0); g.m.parts[n].visible = n != 'rocket' || g.ammo > 0; }
  if (g.away) { V.copy(g.away); palm = 0; } else { V.copy(D).applyQuaternion(QR).add(P); } g.away = null;
  if (tube && re < 0) { Q.copy(QR).multiply(HF); W.copy(FW).applyQuaternion(QR).add(V); } else { g.palm = lerp(g.palm, palm, .22); QT.copy(HL).slerp(HU, g.palm); Q.copy(QR).multiply(QT); W.copy(LW).lerp(UW, g.palm).applyQuaternion(QR).add(V); } go('hl', W.x, W.y, W.z, 1, Q.toArray([]));
}
// a new magazine from the belt, shells one by one, a rocket in at the front. u runs 0 to 1. Works in the gun's own space, only the belt is on the body
function reload(g, u, hip, size) {
  const d = g.d, M = g.m.parts.mag, inv = QT.copy(g.q).invert(), belt = new V3(hip[0] + .19 * size, hip[1] + .05 * size, hip[2] + .10).sub(g.p).applyQuaternion(inv), fore = new V3().fromArray(d.fore), mag = new V3().fromArray(d.mag), L = new V3(), way = (a, b, x, y) => L.lerpVectors(a, b, ss(x, y, u));
  if (g.k == 'shotgun') { const n = 3, k = clamp((u - .08) / .72), i = Math.min(k * n | 0, n - 1), q = k * n - i; if (u < .08) way(fore, belt, 0, .08); else if (u < .80) q < .55 ? L.lerpVectors(belt, mag, ss(.08, .55, q)) : L.lerpVectors(mag, belt, ss(.62, 1, i == n - 1 ? .62 : q)); else if (u < .88) L.lerpVectors(mag, fore, ss(.80, .88, u)); else { const c = ss(.88, .92, u) * (1 - ss(.94, .98, u)); L.copy(fore); L.z += d.parts.pump[1][2] * c; g.m.parts.pump.position.z = d.parts.pump[1][2] * c; } }
  else if (g.k == 'launcher') { const r = g.m.parts.rocket, z = 1 - ss(.45, .72, u); r.visible = u > .40; r.position.z = .34 * z; u < .30 ? way(fore, belt, .05, .30) : u < .45 ? way(belt, L.clone().set(0, d.mag[1], .52), .30, .45) : u < .72 ? L.set(0, d.mag[1] - .05, .52 - .12 * (1 - z)) : way(new V3(0, d.mag[1] - .05, .40), fore, .72, .90); }
  else { const out = mag.clone().add(V.set(.01, -.17, .02)); u < .12 ? way(fore, mag, 0, .12) : u < .24 ? way(mag, out, .13, .24) : u < .42 ? way(out, belt, .24, .40) : u < .60 ? way(belt, out, .44, .60) : u < .70 ? way(out, mag, .60, .69) : d.bolt && g.k == 'rifle' ? u < .80 ? way(mag, W.fromArray(d.bolt), .72, .80) : u < .86 ? L.fromArray(d.bolt).add(V.set(0, 0, -.05 * ss(.80, .85, u))) : way(new V3().fromArray(d.bolt), fore, .87, .97) : way(mag, fore, .74, .92); if (M) { M.visible = u < .13 || u < .40 || u > .46; M.position.copy(u > .13 && u < .70 ? V.copy(L).sub(mag) : V.set(0, 0, 0)); } }
  g.away = L.applyQuaternion(g.q).add(g.p).clone();
}
// ---- after the body has moved: the mesh goes where the hands are
// a fist round an upright stick at G (in the body's own space), which is turned by q: where the wrist goes and how the hand is turned
export const fist = (left, G, q) => { W.copy(left ? FW : RW).applyQuaternion(q).add(G); return [W.x, W.y, W.z, Q.copy(q).multiply(left ? HF : HR).toArray([])]; };
export function place(g, rig, h, a, dt) {
  if (!g.d) return; const m = g.m; g.since += dt; g.t -= dt; const Rq = rig.group; Rq.getWorldQuaternion(QT);
  if (LONG[g.k] && !g.free && !a.rag) { m.position.copy(g.p).applyMatrix4(Rq.matrixWorld); m.quaternion.copy(QT).multiply(g.q); } else {
    rig.quat('hand_r', Q).premultiply(QT).multiply(HRi); const k = clamp(a.aim * 1.15) * (1 - fast(a, 'rl')); if (k > 0) { E.set(-(a.aimP || 0) - a.kick * .10, h + (a.yo || 0), 0); Q.slerp(QA.setFromEuler(E), k); } rig.pos('hand_r', V); m.quaternion.copy(Q); m.position.copy(V).sub(W.copy(RW).applyQuaternion(Q)); if (!g.d.flash) { m.quaternion.multiply(QA.setFromEuler(E.set(g.k == 'charge' ? .3 : 0, 0, g.k == 'charge' ? 1.35 : .25))); m.position.add(W.set(.012, .004, .012).applyQuaternion(Q)); }
    const s = m.parts?.slide; if (s) s.position.z = g.since < .10 ? -.034 * Math.sin(clamp(g.since / .10) * Math.PI) : g.ammo <= 0 && g.re <= 0 || g.re > g.reT * .25 ? -.034 : 0; const mg = m.parts?.mag; if (mg) mg.visible = !(g.re > g.reT * .42 && g.re < g.reT * .78);
  }
  if (g.f) { g.f.visible = g.t > 0; if (g.t > 0) { g.f.rotation.z = Math.random() * 6.28; g.f.scale.setScalar(g.d.flash * (.75 + Math.random() * .55)); } }
}
export const muzzle = (g, o) => { g.m.updateMatrixWorld(true); return g.d ? o.fromArray(g.d.muzzle).applyMatrix4(g.m.matrixWorld) : g.m.getWorldPosition(o); };
export const shot = g => { g.t = .045; g.since = 0; };
