// Police: who saw what, where they think you are, how they hunt and box you in, and how you shake them off.
// Roadblocks, spike strips, the helicopter and respray garages are in chase.js.
import { THREE, clamp, wrap } from './core.js';
import { G, on, emit } from './state.js'; import { lead } from './lead.js'; import { FLAGS } from './ui.js';
import { RX, RZ, NX, NZ, J0, P, rayBlock } from './world.js';
import { Car } from './vehicles.js';
import { steerTo, streetPath, VN } from './ai.js';
import { lightbar, policeDecals } from './automodels.js';
import { Audio } from './audio.js';
const R = Math.random, V = new THREE.Vector3(), BUSY = { fly: 1, down: 1, ko: 1, fuse: 1, act: 1, ride: 1, swim: 1, cower: 1, pop: 1 };
export const lookKey = () => { const l = G.player.hero.look; return [lead.key, l.print, l.pants, l.tee, l.hair, l.shades ? 1 : 0].join(); };

export class Police {
  constructor() {
    this.cars = []; this.t = 0; this.seen = 0; this.bust = 0; this.eye = 0; this.rad = 0; this.known = null; this.wit = null; this.el = document.getElementById('wit');
    on('pedhit', (p, s) => this.crime(s > 9 ? .8 : .45, 'Pedestrian knocked over'));
    on('carhit', (a, b, v) => {
      const pl = G.player.car; if (a != pl && b != pl) return; const o = a == pl ? b : a;
      if (o.harbor) { const k = Math.hypot(o.x - pl.x, o.z - pl.z) || 1; if (v > 7 && (pl.vx * (o.x - pl.x) + pl.vz * (o.z - pl.z)) / k > (o.vx * (pl.x - o.x) + o.vz * (pl.z - o.z)) / k) this.crime(.3, 'Rammed a police boat', 1); } /* only if you did the ramming */ else if (o.cop) { if (G.heat > 0 || v > 9) this.crime(.35, 'Hit a patrol car', 1); } else if (o.traffic && v > 9) this.crime(.28, 'Hit and run');
      if (o.traffic && o.ai) o.ai.scared = 5;
    });
    on('steal', c => { if (c.owned || c.mine) return; if (c.traffic) this.crime(.7, 'Car taken'); else if (c.S.heli) this.crime(.9, 'Helicopter taken'); else if (c.S.boat) { if (c.river) this.crime(.55, 'Boat taken'); } else if (R() < .35) { this.crime(.4, 'Car alarm'); Audio.fx('caralarm', .5, { x: c.x, z: c.z, ref: 16 }); } });
  }
  // ---- crimes and witnesses. Small crimes only count if somebody sees them and finishes the phone call.
  crime(k, why, sure) {
    if (G.noHeat || k <= 0 || G.rules && !G.rules.law && !G.mission) return; const p = G.player;
    if (G.heat > 0 || G.mission || sure || k >= 1.15 || this.cars.some(c => c.hp > 0 && G.dist(c.x, c.z) < 45)) return this.raise(k, why);
    if (this.wit) { this.wit.k = Math.min(2.6, this.wit.k + k); this.wit.why = why; return; }
    const q = this.pick(); if (q) return this.call(q, k, why); if (!(this.nt > G.t)) { this.nt = G.t + 14; G.ui.toast('Nobody saw that', ''); }
  }
  raise(k, why, at) {
    const h0 = Math.ceil(G.heat), p = G.player; G.heat = Math.min(5, G.heat + k); this.seen = Math.max(this.seen, 9); this.lost = 0;
    if (!this.known) this.known = { x: at?.x ?? p.x, z: at?.z ?? p.z, car: at ? at.car : p.car, look: at?.look ?? lookKey() };
    if (!at) this.eye = Math.max(this.eye, .6); if (Math.ceil(G.heat) > h0) { G.ui.toast(why, FLAGS[Math.min(5, Math.ceil(G.heat))]); Audio.fx('squelch', .5, { gap: 1 }); }
  }
  pick() {
    const p = G.player; let b = null, m = 36;
    for (const q of G.peds) { if (q.gone || q.dead || q.foe || q.o.mission || q.room || BUSY[q.st] || q.so && q.so.k != 'watch') continue; const dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz); if (d < 2.6 || d > m || Math.abs(p.y - q.y) > 6 || rayBlock(q.x, q.y + 1.5, q.z, dx / d, 0, dz / d, d) < d - .6) continue; m = d; b = q; }
    return b;
  }
  call(q, k, why) {
    const p = G.player; q.act(); q.stand(); q.st = 'act'; q.v = 0; q.a.phone = 1; q.h = Math.atan2(p.x - q.x, p.z - q.z) + .6; q.p.express('scared', 1, 7); G.social ? G.social.say(q, 'call', { now: 1, far: 40 }) : q.say('Police? Yes. Right now!');
    this.wit = { q, k, why, t: 6.5, T: 6.5, x: p.x, z: p.z, car: p.car, look: lookKey() }; G.ui.toast('Someone’s calling the police', 'Get to them before the call ends'); Audio.fx('beep', .4, { r: 1.2 }); Audio.fx('beep', .4, { r: 1.2, at: .16, gap: 0 });
  }
  witness(dt) {
    const w = this.wit, e = this.el; if (!w) { if (e && !e.hidden) e.hidden = true; return; }
    const q = w.q, p = G.player, d = G.dist(q.x, q.z), end = (a, b) => { this.wit = null; if (e) e.hidden = true; if (a) G.ui.toast(a, b || ''); }; w.t -= dt;
    if (q.gone || q.st == 'fuse') return end('Call ended', 'Try not to be seen this time'); if (!q.dead && q.st != 'act') { q.a.phone = 0; return end('Call ended', ''); }
    if (!q.dead && (d < 2.4 || p.aiming && G.arsenal.lock === q && d < 18)) { q.a.phone = 0; q.st = 'idle'; q.t = 0; q.sT = 0; q.o.brave = 0; G.social ? G.social.say(q, 'saw', { now: 1 }) : q.say('I saw nothing! Nothing!'); q.scare(p.x, p.z, 1.1); return end('Witness scared off', ''); }
    if (w.t <= 0) { if (!q.dead) { q.a.phone = 0; q.st = 'idle'; q.t = 2; } end(); return this.raise(w.k, w.why, w); }
    if (!e || q.dead || G.cine || G.paused) { if (e) e.hidden = true; return; } V.set(q.x, q.y + 2.35, q.z).project(G.cam); const back = V.z > 1; let x = (V.x * .5 + .5) * innerWidth, y = (-V.y * .5 + .5) * innerHeight; if (back) { x = innerWidth - x; y = innerHeight * .8; }
    e.hidden = false; e.style.transform = `translate(${clamp(x, 60, innerWidth - 60)}px,${clamp(y, 60, innerHeight - 150)}px)`; e.style.setProperty('--v', w.t / w.T);
  }
  // ---- what they can see. Known car or clothes: far. A car or outfit they have not linked to you: only up close, unless you draw attention.
  range() {
    const p = G.player, k = this.known, far = p.car ? 95 : p.a.crouch > .5 ? 34 : 58; if (!k) { this.hid = 0; return far; }
    const same = p.car ? k.car === p.car : k.look === lookKey(), loud = p.car ? p.car.speed > 27 || p.car.burn || p.car.S.heli && p.car.speed > 4 : G.t < (G.arsenal.hot || 0); this.hid = !same; return same || loud ? far : p.car ? 24 : 15;
  }
  sees(x, y, z, r) { const p = G.player, dx = p.x - x, dy = p.y + 1 - y, dz = p.z - z, d = Math.hypot(dx, dy, dz) || 1; return d < r && rayBlock(x, y, z, dx / d, dy / d, dz / d, d) > d - 1.8; }
  memory(see, dt) {
    const p = G.player, h = G.heat, k = this.known; if (h <= 0) { this.eye = 0; this.rad = 0; this.lost = 0; if (!this.wit) this.known = null; return; }
    if (see) { if (this.lost) { this.lost = 0; G.ui.toast('Spotted', 'They have eyes on you again'); Audio.fx('squelch', .5, { gap: 1 }); } this.eye = 1.1; this.seen = 8; this.rad = 0; this.known = { x: p.x, z: p.z, car: p.car, look: lookKey() }; return; }
    this.seen -= dt; if ((this.eye -= dt) > 0 && k) { k.x = p.x; k.z = p.z; return; }
    this.rad = Math.min(150, (this.rad || 24) + 8 * dt); if (this.seen < 4 && !this.lost) { this.lost = 1; G.ui.toast('They lost you', p.car ? 'Leave the red circle, swap cars or find a garage' : 'Leave the red circle, hide or change clothes'); }
    if (this.seen >= 0) return; const out = k && Math.hypot(p.x - k.x, p.z - k.z) > this.rad; this.rate = .12 + (out ? .17 : 0) + (G.indoor || this.hid ? .17 : 0); G.heat = Math.max(0, h - dt * this.rate); if (G.heat <= 0) { G.ui.toast('Heat’s off', 'Nobody’s looking for you now'); emit('cool'); }
  }
  // ---- patrol cars
  add(c) { c.cop = 1; c.live = true; c.ai = 0; if (!c.bar) { c.bar = lightbar(c.m); c.decal = policeDecals(c.m); } c.S = { ...c.S, top: 54 + G.heat * 2, acc: 11 + G.heat, grip: 1.12 }; this.cars.push(c); return c; }
  spawn() {
    const p = G.player; if (VN.spot) for (let n = 0; n < 24; n++) { const q = VN.spot(p.x, p.z, 70, 210); if (!q) continue; V.set(q.x, 1, q.z).project(G.cam); if (V.z < 1 && Math.abs(V.x) < 1 && G.dist(q.x, q.z) < 130 && n < 18) continue; return this.add(new Car(G.heat > 2.4 && R() < .5 ? 'manatee' : 'calypso', q.x, q.z, q.yaw, { color: '#f4f6f7' })); }
    else for (let n = 0; n < 18; n++) {
      const i = clamp(Math.round((p.x + 315) / P) + (R() * 5 - 2 | 0), 0, NX), j = clamp(Math.round((p.z + 360) / P) + (R() * 5 - 2 | 0), J0, NZ), x = RX(i) + (R() - .5) * 6, z = RZ(j) + (R() - .5) * 6, q = G.dist(x, z); if (q < 62 || q > 230) continue;
      V.set(x, 1, z).project(G.cam); if (V.z < 1 && Math.abs(V.x) < 1 && q < 140) continue; return this.add(new Car(G.heat > 2.4 && R() < .5 ? 'manatee' : 'calypso', x, z, Math.atan2(p.x - x, p.z - z), { color: '#f4f6f7' }));
    }
  }
  flash(c, hot) { if (!c.bar) return; if (c.decal) c.decal.visible = !(c.m.dm?.hits.length > 2) && !c.blown; const f = G.t * 3.2 % 1 < .5; if (hot) { c.bar.r.material.color.setRGB(f ? 6 : .3, 0, .02); c.bar.b.material.color.setRGB(0, .1, f ? .3 : 7); } else { c.bar.r.material.color.setRGB(.04, 0, 0); c.bar.b.material.color.setRGB(0, 0, .05); } }
  hunt(c, i, d, dt) {
    const p = G.player, k = this.known, m = p.car; if (this.eye <= 0 && k) { // spread out over the search area
      if (!c.sp || c.spT < G.t || Math.hypot(c.sp[0] - c.x, c.sp[1] - c.z) < 13) if (VN.spot) { const q = VN.spot(k.x, k.z, 0, this.rad + 20) || k; c.sp = [q.x, q.z]; c.spT = G.t + 13; } else { const a = R() * 6.28, q = Math.sqrt(R()) * (this.rad + 12), x = clamp(k.x + Math.cos(a) * q, -315, 315), z = clamp(k.z + Math.sin(a) * q, RZ(J0), 360), I = RX(Math.round((x + 315) / P)), J = RZ(Math.round((z + 360) / P)); c.sp = R() < .5 ? [I, z] : [x, J]; c.spT = G.t + 13; }
      const [x, z] = streetPath(c.x, c.z, ...c.sp); return steerTo(c, x, z, dt, { max: 23 });
    }
    if (!c.los && d > 20) { const [x, z] = k ? streetPath(c.x, c.z, k.x, k.z) : [p.x, p.z]; return steerTo(c, x, z, dt, { max: 42 }); }
    if (!m) return steerTo(c, p.x, p.z, dt, { max: 30, stop: d < 14 });
    const s = Math.sin(m.yaw), q = Math.cos(m.yaw), v = m.speed, L = clamp(d / 32, 0, 1.15), x = p.x + m.vx * L, z = p.z + m.vz * L, sd = (c.x - p.x) * q - (c.z - p.z) * s > 0 ? 1 : -1, job = v > 8 && d < 60 ? i % 3 : 3; let u = 0, l = 0, mx = d < 26 ? Math.max(v + 7, 9) : 43;
    if (job == 0) { u = -1.8; l = d < 7.5 ? sd * .2 : sd * 2; } else if (job == 1) { u = 1.2; l = d < 6.5 ? 0 : -sd * 2.6; } else if (job == 2) { u = 7 + v * .55; l = 0; mx = Math.min(46, v + 13); } // clip the rear corner, squeeze alongside, or get in front and brake
    if (job == 2 && (c.x - p.x) * s + (c.z - p.z) * q > 5 + v * .3) mx = Math.max(4, v - 7); steerTo(c, x + s * u + q * l, z + q * u - s * l, dt, { max: mx });
  }
  update(dt) {
    this.witness(dt); const p = G.player, h = G.heat, want = h > .35 ? Math.min(Math.ceil(h - .01), G.Q.cops, G.harbor?.on ? 1 : 9) : 0; if (this.cars.length < want && (this.t -= dt) < 0) { this.t = 2.4; this.spawn(); }
    const r = this.range(); let see = 0, close = 99; for (let i = this.cars.length - 1; i >= 0; i--) {
      const c = this.cars[i], d = G.dist(c.x, c.z); if (c.dead) { this.cars.splice(i, 1); continue; } this.flash(c, h > 0); if (c.held || c.thrown) { c.gas = 0; continue; } const drop = () => { c.kill(); this.cars.splice(i, 1); };
      if (c.hp <= 0) { c.gas = c.steer = 0; c.brake = 1; if (d > 90) drop(); continue; }
      if (h <= 0) { c.gas = .5; c.brake = 0; if (d > 110) drop(); else { const [x, z] = VN.path ? VN.path(c.x, c.z, ...(c.home ||= (q => q ? [q.x, q.z] : [c.x, c.z])(VN.spot(p.x, p.z, 230, 420)))) : streetPath(c.x, c.z, clamp(c.x * 2 - p.x, -315, 315), clamp(c.z * 2 - p.z, RZ(J0), 360)); steerTo(c, x, z, dt, { max: 14 }); } continue; }
      if (d > 260) { drop(); continue; } if ((c.eT = (c.eT || 0) - dt) < 0) { c.eT = .1 + R() * .1; c.los = this.sees(c.x, c.y + 1.3, c.z, r); } if (c.los) see = 1; if (c.los || d < 9) close = Math.min(close, d); this.hunt(c, i, d, dt); Audio.siren(d, c);
    }
    if (h > 0) { for (const f of G.foes) if (f.team == 'cop' && f.on && f.los && !f.gone && G.dist(f.x, f.z) < r + 6) { see = 1; break; } if (G.chase?.eye(r) || G.harbor?.see) see = 1; if (G.harbor) close = Math.min(close, G.harbor.close * .8); } this.memory(see, dt);
    if (h > 0) { const slow = p.car ? p.car.speed < 1.3 && !p.car.S.heli : p.v < 5.2, T = p.car ? 7 : 4.6; this.bust = close < (p.car ? 5.5 : 4.2) && slow ? this.bust + dt : Math.max(0, this.bust - dt * 1.5); G.ui.bust(this.bust / T); if (this.bust > T) { this.bust = 0; emit('busted'); } } else if (this.bust || !this.b0) { this.b0 = 1; this.bust = 0; G.ui.bust(0); }
  }
  draw(g, p, z) { // on the minimap: the search area, and which way each unit is looking
    if (G.heat <= 0) return; const k = this.known; if (k && this.eye <= 0) { g.beginPath(); g.arc(k.x - p.x, k.z - p.z, this.rad, 0, 7); g.fillStyle = 'rgba(255,74,74,.22)'; g.fill(); g.lineWidth = 2 / z; g.strokeStyle = 'rgba(255,120,120,.9)'; g.stroke(); }
    for (const c of [...this.cars, ...(G.harbor?.cars || [])]) if (c.hp > 0) { const a = Math.atan2(Math.cos(c.yaw), Math.sin(c.yaw)); g.beginPath(); g.moveTo(c.x - p.x, c.z - p.z); g.arc(c.x - p.x, c.z - p.z, this.hid ? 24 : 46, a - .55, a + .55); g.closePath(); g.fillStyle = c.los ? 'rgba(255,90,90,.42)' : 'rgba(120,170,255,.30)'; g.fill(); }
  }
  clear() { for (const c of this.cars) c.kill(); this.cars = []; G.heat = 0; this.bust = 0; this.lost = 0; this.eye = this.rad = 0; this.known = null; this.wit = null; if (this.el) this.el.hidden = true; G.chase?.clear(); G.harbor?.clear(); }
}
