// Whoever is shot, or caught by an explosion, drops: the body falls by itself (rag.js) from the way they were moving and stays where it lies for a while.
// Nothing bursts, nothing covers the picture, no blood. The person is out of the town at once (Ped.pop in combat.js); only what is left to see is here.
import { G } from './state.js'; import { WALLS } from './rag.js'; import { terrain, SEA } from './world.js'; import { Audio } from './audio.js';
export class Bodies {
  constructor() { this.L = []; this.n = 0; }
  get most() { return G.Q.lite ? 8 : 16; }
  // v: how the body is thrown (m/s), o: { at, jab } where it was hit and how hard (rag.js)
  add(p, v, o) {
    const a = p.a, b = { p, t: 0, sleep: 0 }; if (p.seat) { p.y = p.seat.y; p.seat.o.sat = 0; p.seat = null; } if (p.bn) { p.bn.o.sat = 0; p.bn = null; } a.hold = null; a.hands = 'easy'; a.aim = 0; a.limp = 0; p.p.lip = null; p.p.shut = 1;
    if (a.rag) a.rag.push(v); else if (G.dist(p.x, p.z) < 95 && WALLS.n < (G.Q.lite ? 9 : 15)) p.drop(v, o); else { a.halt(); a.play('knock', { fade: .08, hold: 1, speed: 1.3, id: 'ko', hand: 'easy' }); a.v = 0; }
    this.L.push(b); if (this.L.length > this.most) { let k = this.L.findIndex(q => !this.seen(q.p)); this.clear(k < 0 ? 0 : k); } return b;
  }
  seen(p) { const c = G.cam.position, yaw = G.camc.yaw; return G.dist(p.x, p.z) < 60 && (p.x - c.x) * Math.sin(yaw) + (p.z - c.z) * Math.cos(yaw) > -1; }
  clear(i) { const b = this.L[i], p = b.p; if (!b) return; if (p.a.rag && !b.sleep) WALLS.n--; p.a.rag = null; G.scene.remove(p.p.obj); p.p.mesh.skeleton.dispose?.(); this.L.splice(i, 1); }
  wake(b) { if (!b.sleep || !b.p.a.rag) return; b.sleep = 0; WALLS.n++; b.p.a.rag.still = 0; b.p.a.rag.t = Math.min(b.p.a.rag.t, 2); }
  blast(x, z, R, k) { for (const b of this.L) { const p = b.p, dx = p.x - x, dz = p.z - z, d = Math.hypot(dx, dz) || .3; if (d > R || !p.a.rag) continue; const e = (1 - d / R) * k; this.wake(b); p.a.rag.push([dx / d * 8 * e, 5.5 * e, dz / d * 8 * e]); } }
  update(dt) {
    this.n++; for (let i = this.L.length - 1; i >= 0; i--) {
      const b = this.L[i], p = b.p, a = p.a, r = a.rag, O = p.p.obj, d = G.dist(p.x, p.z), seen = this.seen(p); b.t += dt; O.visible = d < 9 || seen; p.p.mesh.castShadow = d < G.Q.pedSh;
      if (r && !b.sleep) {
        r.step(dt); p.x = r.x; p.z = r.z; p.y = r.base; O.position.set(r.x, r.base, r.z); O.rotation.set(0, p.h, 0); p.p.level(d < 9 ? 0 : d < 24 ? 1 : 2); p.p.update(dt); if (r.hits > 2.4 && !(b.hs > G.t)) { b.hs = G.t + .2; Audio.fx(b.t < 1.2 && !b.th ? (b.th = 1, 'fall') : 'body', Math.min(.25 + r.hits / 10, .9), { x: r.x, z: r.z, ref: 11 }); }
        if (terrain(p.x, p.z) < SEA - .9 && r.y < SEA + .05) { if (!b.wet) { b.wet = 1; Audio.splash?.(.7, p.x, p.z); G.fx.splash(p.x, SEA, p.z, 16); } b.t += dt * 6; } if (r.still > .7 || r.t > 8) { b.sleep = 1; WALLS.n--; }
      } else if (r) { if ((this.n + i) % 5 == 0) for (const c of G.cars) if (c.speed > 1.5 && Math.abs(c.x - p.x) < 4 && Math.abs(c.z - p.z) < 4) { this.wake(b); break; } } else if (b.t < 2.5) p.p.update(dt);
      if (b.t > 12 && !seen || b.t > 60 && d > 12 || b.t > 150) this.clear(i);
    }
  }
}
