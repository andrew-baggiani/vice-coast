// What the fallen leave behind: the weapon they held, and what was in their pockets. Walk over it to take it.
import { THREE, clamp } from './core.js'; import { G } from './state.js'; import { groundH, near, touch, SEA } from './world.js'; import { GUNS } from './combat.js'; import { Audio } from './audio.js';
const R = Math.random, V3 = THREE.Vector3, Q = new THREE.Quaternion(), A = new V3(), E = new THREE.Euler(); let notes, noteM;
const wad = () => { if (!notes) { const P = [], K = [], c = new THREE.Color(); notes = new THREE.BufferGeometry(); for (let i = 0; i < 4; i++) { const a = (i - 1.5) * .42 + (i % 2) * .2, x = (i - 1.5) * .035, y = .006 + i * .004, w = .078, h = .033; const p = [[-w, -h], [w, -h], [w, h], [-w, h]].map(([u, v]) => [x + u * Math.cos(a) - v * Math.sin(a), y + Math.abs(u) * .10 * (i % 2 ? 1 : .4), u * Math.sin(a) + v * Math.cos(a)]); for (const j of [0, 2, 1, 0, 3, 2]) { P.push(...p[j]); c.set(i % 2 ? '#8fa384' : '#7a9070'); K.push(c.r, c.g, c.b); } } notes.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); notes.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); notes.computeVertexNormals(); noteM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide }); } const m = new THREE.Mesh(notes, noteM); m.scale.setScalar(1.25); return m; };
export class Loot {
  constructor() { this.L = []; }
  put(o, x, y, z, v, x2) { o.position.set(x, y, z); if (o.parent !== G.scene) G.scene.add(o); this.L.push({ o, v: new V3(...v), w: new V3((R() - .5) * 7, (R() - .5) * 5, (R() - .5) * 7), t: 0, still: 0, ...x2 }); if (this.L.length > (G.Q.lite ? 10 : 18)) this.rid(0); }
  // a weapon out of somebody's hand
  gun(g, p) { const m = g.m; if (!g.d || !G.scene) return 0; m.visible = true; for (const n in m.parts) { m.parts[n].visible = true; m.parts[n].position.set(0, 0, 0); } if (g.f) g.f.visible = false; const h = p.fh ?? p.h ?? 0, w = (p.v || 0) * .6; this.put(m, m.position.x, m.position.y, m.position.z, [Math.sin(h) * w + (R() - .5) * 1.4, .7 + R() * .8, Math.cos(h) * w + (R() - .5) * 1.4], { k: g.k, r: .03 }); return 1; }
  cash(n, p) { const a = R() * 6.28; this.put(wad(), p.x + Math.cos(a) * .2, p.y + .8, p.z + Math.sin(a) * .2, [Math.cos(a) * 1.1, 1.2, Math.sin(a) * 1.1], { n, r: .012 }); }
  rid(i) { G.scene.remove(this.L[i].o); this.L.splice(i, 1); }
  take(i) {
    const q = this.L[i], A_ = G.arsenal; this.rid(i); if (q.n) { G.money += q.n; Audio.cash?.(); G.ui.toast('+$' + q.n, ''); return; }
    const W = GUNS[q.k]; if (!W) return; const had = A_.own.includes(q.k); if (!had) A_.own.push(q.k); A_.ammo[q.k] = W.mag; if (A_.g && A_.cur == q.k && A_.g.re <= 0) A_.g.ammo = W.mag; Audio.fx('draw', .6); G.buzz?.(12); if (!had) G.ui.toast(W.n, G.ui.say('Yours now. Hold the weapon button to choose', 'Yours now. Mouse wheel to choose', 'Yours now')); G.ui.gun();
  }
  update(dt) {
    const P = G.player; for (let i = this.L.length - 1; i >= 0; i--) {
      const q = this.L[i], o = q.o, p = o.position, d = G.dist(p.x, p.z); q.t += dt; if (q.t > 90 || d > 110) { this.rid(i); continue; }
      if (!q.still) {
        q.v.y -= 13 * dt; p.addScaledVector(q.v, dt); if (q.v.x * q.v.x + q.v.z * q.v.z > .3) for (const c of near(p.x, p.z, .06)) { if (p.y > c.y1 || p.y < c.y0 || c.thin) continue; const h = touch(c, p.x, p.z, .06); if (!h) continue; p.x += h.nx * (.06 - h.d); p.z += h.nz * (.06 - h.d); const vn = q.v.x * h.nx + q.v.z * h.nz; if (vn < 0) { q.v.x -= 1.3 * vn * h.nx; q.v.z -= 1.3 * vn * h.nz; } }
        const g = groundH(p.x, p.z, p.y + .5, .1) + q.r; if (p.y <= g) { p.y = g; if (q.v.y < -1.2) { if (q.k) Audio.fx('gundrop', clamp(-q.v.y / 9, .2, .7), { x: p.x, z: p.z, ref: 7, gap: .06, jit: .1 }); q.v.y *= -.22; } else q.v.y = 0; const f = Math.exp(-7 * dt); q.v.x *= f; q.v.z *= f; q.w.multiplyScalar(Math.exp(-9 * dt)); q.down = (q.down || 0) + dt; }
        const a = q.w.length(); if (a > .02) o.quaternion.premultiply(Q.setFromAxisAngle(A.copy(q.w).multiplyScalar(1 / a), a * dt)); if (q.down) { E.setFromQuaternion(o.quaternion, 'YXZ'); Q.setFromEuler(E.set(0, E.y, q.k ? (E.z < 0 ? -1.57 : 1.57) : 0, 'YXZ')); o.quaternion.slerp(Q, 1 - Math.exp(-13 * dt)); } /* flat on its side */ if (q.down > .7) q.still = 1; if (p.y < SEA - 1.5) { this.rid(i); continue; }
      }
      if (P.st == 'foot' && q.t > .6 && d < (q.n ? 1.25 : .95) && Math.abs(p.y - P.y) < 1.2 && !G.cine && !G.mission?.d.arena) this.take(i);
    }
  }
}
