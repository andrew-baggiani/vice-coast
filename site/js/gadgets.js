// What you throw, what you stick on and set off, and what brings you down safely: hand grenades, remote charges, the parachute on your back.
import { THREE, clamp, damp, wrap } from './core.js'; import { G } from './state.js'; import { groundH, near, touch, rayBlock, SEA } from './world.js'; import { armMesh, arm } from './arms.js'; import { muzzle } from './grip.js'; import { blast } from './crumple.js'; import { Audio } from './audio.js';
const V = THREE.Vector3, Q4 = THREE.Quaternion, D = new V(), T = new V(), M = new V(), UP = new V(0, 1, 0), Q = new Q4(), R = Math.random, GRAV = 15, FUSE = 2.3;
// a point against the side or roof of a car: how deep it is in, and which way is out (in the car's own space: x left, y up, z ahead)
const inCar = (c, x, y, z, r) => { const s = Math.sin(c.yaw), k = Math.cos(c.yaw), dx = x - c.x, dz = z - c.z, l = dx * k - dz * s, u = dx * s + dz * k - (c.mid || 0), h = y - c.y, hl = c.r + r, hu = c.len / 2 + r, top = c.m.H * (Math.abs(u + c.len * .06) < c.len * .26 ? 1 : .62) + r; if (Math.abs(l) > hl || Math.abs(u) > hu || h > top || h < .1) return null; const el = hl - Math.abs(l), eu = hu - Math.abs(u), et = top - h, m = Math.min(el, eu, et); return m == et ? [m, 0, 1, 0] : m == el ? [m, Math.sign(l), 0, 0] : [m, 0, 0, Math.sign(u)]; }, turn = (c, n) => { const s = Math.sin(c.yaw), k = Math.cos(c.yaw); return [n[1] * k + n[3] * s, n[2], n[3] * k - n[1] * s]; };
export class Gadgets {
  constructor() { this.gren = []; this.set = []; this.chute(); }
  // where it should land: at their feet, or where you are looking
  mark(P, lock, far) { if (lock) return T.set(lock.x + (lock.vx || 0) * .4, lock.y + (lock.m ? .7 : .15), lock.z + (lock.vz || 0) * .4); const c = G.cam; D.set(0, 0, -1).applyQuaternion(c.quaternion); const o = c.position; let L = Math.min(far, rayBlock(o.x, o.y, o.z, D.x, D.y, D.z, far)); for (let t = 2; t < L; t += .6) if (o.y + D.y * t < groundH(o.x + D.x * t, o.z + D.z * t, o.y + D.y * t + .3, 0)) { L = t; break; } return T.copy(o).addScaledVector(D, L); }
  // an ordinary overarm throw; it leaves the hand when the arm is right in front
  use(kind, P, g, lock, drive) {
    const to = this.mark(P, lock, kind == 'charge' ? 24 : 36).clone(); if (drive) return this.fly(kind, P, M.set(P.x, P.y + P.car.m.H + .35, P.z), to); const near_ = kind == 'charge' && !lock && Math.hypot(to.x - P.x, to.z - P.z) < 2.6; if (kind == 'grenade') { Audio.fx('pin', .55); if (g.m.parts.pin) g.m.parts.pin.visible = false; }
    P.h = Math.atan2(to.x - P.x, to.z - P.z); P.a.play(near_ ? 'use' : 'throw', { mask: 'up', speed: near_ ? 1.6 : 1.3, fade: .06, out: .2 }); let t = near_ ? .22 : .27; const f = dt => { if ((t -= dt) > 0) return; G.tick.delete(f); if (P.st == 'pop' || P.gun !== g) return; P.obj.updateMatrixWorld(true); muzzle(g, M); g.hide = G.t + (kind == 'grenade' ? .55 : .35); this.fly(kind, P, M, to, near_); }; G.tick.add(f);
  }
  fly(kind, P, from, to, short) {
    const o = armMesh(kind), dx = to.x - from.x, dz = to.z - from.z, d = Math.hypot(dx, dz), t = short ? .16 : clamp(d / 13, .38, 1.7), b = { kind, o, x: from.x, y: from.y, z: from.z, vx: dx / t, vy: (to.y - from.y) / t + GRAV * t / 2, vz: dz / t, t: 0, by: P, w: new V((R() - .5) * 14, (R() - .5) * 8, (R() - .5) * 14) }; if (kind == 'grenade' && o.parts.pin) { o.parts.pin.visible = false; } o.position.copy(from); G.scene.add(o); Audio.fx('whoosh', .35, { jit: .1 });
    if (kind == 'grenade') this.gren.push(b); else { this.set.push(b); if (this.set.length > 10) this.go(this.set[0]); this.count(); }
  }
  // one step of something in the air. Answers with what it touched: [nx, ny, nz, car]
  move(b, dt, r) {
    b.vy -= GRAV * dt; const n = Math.max(1, Math.ceil(Math.hypot(b.vx, b.vy, b.vz) * dt / .22)); for (let k = 0; k < n; k++) {
      b.x += b.vx * dt / n; b.y += b.vy * dt / n; b.z += b.vz * dt / n; const g = groundH(b.x, b.z, b.y + .4, .1); if (b.y < g + r) { b.y = g + r; return [0, 1, 0]; }
      for (const c of near(b.x, b.z, r)) if (b.y < c.y1 && b.y > c.y0 && !c.thin) { const h = touch(c, b.x, b.z, r); if (h) { b.x += h.nx * (r - h.d); b.z += h.nz * (r - h.d); return [h.nx, 0, h.nz]; } }
      for (const c of G.cars) { if (Math.abs(c.x - b.x) > 7 || Math.abs(c.z - b.z) > 7 || c.S.boat && !c.S.car || c === G.player.car && b.t < .4) continue; const h = inCar(c, b.x, b.y, b.z, r); if (h) { const w = turn(c, h); b.x += w[0] * h[0]; b.y += w[1] * h[0]; b.z += w[2] * h[0]; return [...w, c]; } }
    } return null;
  }
  spin(b, dt) { const a = b.w.length(); if (a > .05) b.o.quaternion.premultiply(Q.setFromAxisAngle(D.copy(b.w).multiplyScalar(1 / a), a * dt)); b.o.position.set(b.x, b.y, b.z); }
  // ---- grenades: they bounce, roll and go off; whoever sees one at their feet runs
  grenades(dt) {
    for (let i = this.gren.length - 1; i >= 0; i--) {
      const b = this.gren[i]; b.t += dt; const h = this.move(b, dt, .045); if (h) { const c = h[3], cx = c?.vx || 0, cz = c?.vz || 0, vn = (b.vx - cx) * h[0] + b.vy * h[1] + (b.vz - cz) * h[2]; if (vn < 0) { b.vx -= 1.38 * vn * h[0]; b.vy -= 1.38 * vn * h[1]; b.vz -= 1.38 * vn * h[2]; if (vn < -1.4) Audio.fx('clink', clamp(-vn / 14, .12, .6), { x: b.x, z: b.z, ref: 9, jit: .12, gap: .05 }); } if (h[1] > .5) { const f = vn < -1 ? .42 : Math.exp(-3.2 * dt); b.vx = cx + (b.vx - cx) * f; b.vz = cz + (b.vz - cz) * f; b.w.set(b.vz * 20, 0, -b.vx * 20); b.low = 1; } }
      if (b.y < SEA - .3) { b.vx *= .9; b.vz *= .9; b.vy = Math.max(b.vy, -1.2); if (!b.wet) { b.wet = 1; G.fx.splash(b.x, SEA, b.z, 8, .6); Audio.splash?.(.35, b.x, b.z); } } this.spin(b, dt);
      if (b.low && !((b.fT || 0) > b.t)) { b.fT = b.t + .3; for (const p of G.peds) if (!p.o.brave && !p.gone && p.st != 'flee' && Math.hypot(p.x - b.x, p.z - b.z) < 8) p.scare(b.x, b.z, 1.2); for (const f of G.foes) if (!f.gone && !(f.dodge?.t > G.t) && Math.hypot(f.x - b.x, f.z - b.z) < 6 && R() < .75) { f.dodge = { x: b.x, z: b.z, t: G.t + 1.5 }; if (R() < .5) f.say('Grenade!'); } }
      if (b.t > FUSE) { G.scene.remove(b.o); this.gren.splice(i, 1); blast(b.x, b.y + .1, b.z, 6.6, .95, b.by); }
    }
  }
  // ---- remote charges: stick to walls, ground and cars, until you press Detonate
  charges(dt) {
    for (let i = this.set.length - 1; i >= 0; i--) {
      const b = this.set[i]; b.t += dt; if (!b.on) { const h = this.move(b, dt, .03); if (h) this.stick(b, h); else if (b.y < SEA - .4 || b.t > 6) { this.rid(b); continue; } else this.spin(b, dt); }
      if (b.car) { const c = b.car; if (c.dead || c.blown) { this.rid(b); continue; } c.m.obj.updateMatrixWorld(); T.copy(b.l0); c.m.body.localToWorld(T); b.x = T.x; b.y = T.y; b.z = T.z; c.m.body.getWorldQuaternion(Q); b.o.position.copy(T); b.o.quaternion.copy(Q).multiply(b.q0); } b.o.parts.led.visible = (G.t * 1.6 + i * .3) % 1 < .5;
    }
  }
  stick(b, h) { b.on = b.t; b.vx = b.vy = b.vz = 0; const n = new V(h[0], h[1], h[2]); b.o.quaternion.setFromUnitVectors(UP, n); if (Math.abs(h[1]) > .9) b.o.quaternion.premultiply(Q.setFromAxisAngle(UP, G.player.h)); b.x += n.x * -.012; b.y += n.y * -.012; b.z += n.z * -.012; b.o.position.set(b.x, b.y, b.z); if (h[3]) { const c = b.car = h[3]; c.m.obj.updateMatrixWorld(true); b.l0 = c.m.body.worldToLocal(new V(b.x, b.y, b.z)); b.q0 = c.m.body.getWorldQuaternion(new Q4()).invert().multiply(b.o.quaternion); } Audio.fx('stick', .7, { x: b.x, z: b.z, ref: 9 }); Audio.fx('beep', .3, { r: 1.2, at: .12, x: b.x, z: b.z, ref: 7 }); G.buzz?.(10); }
  count() { document.body.dataset.charge = this.set.length ? '1' : ''; G.ui.gun(); }
  rid(b) { G.scene.remove(b.o); const i = this.set.indexOf(b); if (i >= 0) this.set.splice(i, 1); this.count(); }
  go(b) { const { x, y, z, car: c } = b; this.rid(b); if (c && !c.dead) { c.lastBy = G.player; c.damage(c.S.heli ? 999 : 95); if (c.hp <= 0 && !c.S.heli) c.explode(G.player); } blast(x, y, z, 6.8, 1, G.player); }
  detonate() { if (!this.set.length) return; Audio.fx('beep', .5, { r: 1.35, gap: .05 }); const L = [...this.set]; let k = 0, t = .12; const f = dt => { t -= dt; if (t > 0) return; t = .11; const b = L[k++]; if (b && this.set.includes(b)) this.go(b); if (k >= L.length) G.tick.delete(f); }; G.tick.add(f); G.buzz?.(40); }
  // ---- the parachute (how you fall under it is in player.js): nine cells of cloth on an arc, and the lines down to your shoulders
  chute() {
    const P = [], N = [], K = [], L = [], n = 45, m = 8, cell = 9, H = 3.7, R0 = 3.9, col = ['#20304a', '#e8e4da', '#c4512d'].map(c => new THREE.Color(c)), at = (i, j, s) => { const u = i / n, a = (u - .5) * 1.42, v = j / m, z = 1.02 - v * 2.1 * (1 - .18 * (2 * u - 1) ** 4), th = .30 * Math.sqrt(Math.max(v, .0)) * (1 - v) ** .8 * 2.2 + (v < .02 ? .10 : 0), puff = .085 * Math.abs(Math.sin(u * cell * Math.PI)) * (1 - v * .6), r = R0 + (s > 0 ? th + puff : -.02 - puff * .4); return new V(Math.sin(a) * r, H - R0 + Math.cos(a) * r - .06 * v, z); }, tri = (a, b, c, k) => { const q = new V().subVectors(b, a).cross(new V().subVectors(c, a)).normalize(); for (const v of [a, b, c]) { P.push(v.x, v.y, v.z); N.push(q.x, q.y, q.z); K.push(k.r, k.g, k.b); } };
    for (let i = 0; i < n; i++) { const c = i / n * cell | 0, k = col[c == 0 || c == 8 ? 2 : c % 2 ? 0 : 1]; for (const s of [1, -1]) for (let j = 0; j < m; j++) { const a = at(i, j, s), b = at(i + 1, j, s), e = at(i + 1, j + 1, s), f = at(i, j + 1, s); if (s > 0) { tri(a, b, e, k); tri(a, e, f, k); } else { tri(a, e, b, k); tri(a, f, e, k); } } const dk = new THREE.Color('#0d1118'); tri(at(i, 0, 1), at(i, 0, -1), at(i + 1, 0, -1), dk); tri(at(i, 0, 1), at(i + 1, 0, -1), at(i + 1, 0, 1), dk); }
    for (let i = 0; i <= cell; i++) for (const j of [1, 5]) { const a = at(i * n / cell, j, -1), s = i < cell / 2 ? -1 : 1; L.push(a.x, a.y, a.z, s * .19, .16, j == 1 ? .06 : -.05); } const g = new THREE.BufferGeometry(); for (const [k, a] of [['position', P], ['normal', N], ['color', K]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, 3)); const l = new THREE.BufferGeometry(); l.setAttribute('position', new THREE.Float32BufferAttribute(L, 3));
    const o = this.um = new THREE.Group(), top = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .8 })); top.castShadow = true; o.add(top, new THREE.LineSegments(l, new THREE.LineBasicMaterial({ color: '#2a2d33' }))); for (const q of o.children) q.layers.enable(1); o.visible = false; G.scene.add(o); this.uk = 0; this.dn = 9;
  }
  chuteStep(dt) {
    const P = G.player, on_ = P.glide && P.st == 'foot', o = this.um; if (on_) { this.uk = damp(this.uk, 1, 4.2, dt); this.dn = 0; o.position.set(P.x, P.sy + 1.30, P.z); this.uy = P.h; const w = Math.sin(G.t * 1.3); o.rotation.set(-.10 + clamp(P.v / 12) * .10 + (1 - this.uk) * -.5 + w * .015, P.h, clamp((P.turn || 0) * .22, -.34, .34) + Math.sin(G.t * .9) * .02, 'YXZ'); o.scale.set(.18 + .82 * this.uk, .55 + .45 * this.uk, .25 + .75 * this.uk); } else if (this.dn < 1.3) { // it drops behind you and is gone
      this.dn += dt; const u = this.dn / 1.3, e = u * u; o.position.y += (groundH(o.position.x, o.position.z, o.position.y) + .1 - o.position.y) * Math.min(1, dt * 2.6); o.position.x -= Math.sin(this.uy) * dt * 1.4; o.position.z -= Math.cos(this.uy) * dt * 1.4; o.rotation.x = -.1 - e * 1.5; o.scale.y = Math.max(.06, 1 - e * 1.1); o.scale.x = 1 - u * .45; if (this.dn >= 1.3) this.uk = 0; } o.visible = on_ || this.dn < 1.3 && this.uk > .05;
  }
  update(dt) { this.grenades(dt); this.charges(dt); this.chuteStep(dt); }
}
