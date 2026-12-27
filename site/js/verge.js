// Street life: flowering trees, flower beds, café tables, menu boards, scooters, sail flags, festoon lights and bunting.
// Runs once the streets are laid out, with its own random numbers, so nothing else in the city moves when this changes.
import { pick, rng, lin } from './core.js'; import { RX, RZ, NX, NZ, J0, near, addCol } from './world.js'; import { tube } from './north.js';
// kinds of tree: [blossom, second blossom, leaf]
export const BLOOM = [['#e2321c', '#f2702a', '#3f6a26'], ['#8268d6', '#b49be8', '#4c6a40'], ['#ea6aa2', '#f7b3cf', '#4a6e34'], ['#e6a818', '#f5cf55', '#5a7a28'], ['#5f8f3a', '#86ad4c', '#3a6026']];
const WHICH = { night: [1, 1, 2], shops: [0, 0, 3], old: [2, 2, 0], fin: [4, 3, 4], downtown: [4, 1, 3], condo: [2, 3], marina: [0, 3], ocean: [0, 2] }, FLAG = ['#ff4f7d', '#ffd23f', '#21c7c1', '#fff6e6', '#ff8a3d'];
export function verge(C) {
  const r = rng(90210), grid = new Map(), key = (x, z) => Math.floor(x / 4) + ',' + Math.floor(z / 4), put = (x, z) => { const k = key(x, z); (grid.get(k) || grid.set(k, []).get(k)).push([x, z]); };
  for (const p of C.props) put(p.x, p.z); for (const k of ['palm', 'tree', 'bush', 'lamp']) for (const p of C.inst[k]) put(p[0], p[1]);
  const free = (x, z, R) => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const p of grid.get(key(x + a * 4, z + b * 4)) || []) if (Math.hypot(p[0] - x, p[1] - z) < R) return false; return !C.way(x, z, 1.2) && !near(x, z, .5).length; };
  const prop = (t, x, z, a, R) => { if (!free(x, z, R)) return 0; C.prop(t, x, z, a); put(x, z); return 1; };
  const B_ = C.inst.bloom = BLOOM.map(() => []);
  for (let i = 0; i < NX; i++) for (let j = J0; j < NZ; j++) {
    const D = C.dist(i, j), kinds = WHICH[D]; if (!kinds) continue; const cx = RX(i) + 45, cz = RZ(j) + 45; C.chunk(i + ',' + j); const own = kinds[Math.floor(r() * kinds.length)];
    for (let s = 0; s < 4; s++) {
      if (D == 'ocean' && s == 2) continue; const P = (a, e = 36.3) => [cx + [a, a, e, -e][s], cz + [e, -e, a, a][s]], along = s > 1 ? Math.PI / 2 : 0, face = [0, Math.PI, Math.PI / 2, -Math.PI / 2][s];
      for (const a0 of [-29, -13, 3, 19]) if (r() < .74) { const [x, z] = P(a0 + (r() - .5) * 2); if (!free(x, z, 1.5)) continue; put(x, z); B_[r() < .85 ? own : kinds[0]].push([x, z, .86 + r() * .34, r() * 6.28]); addCol(x - .24, x + .24, z - .24, z + .24, 5, { thin: 1, nofloor: 1 }); C.box(x, .15, z, 1.34, .10, 1.34, '#b9ae9a', 0); C.box(x, .24, z, 1.14, .22, 1.14, '#ffffff', 31, { nb: 1 }); }
      for (let k = 0; k < 3; k++) if (r() < .62) { const a = -30 + r() * 60; for (let q = 0; q < 2; q++) { const [x, z] = P(a + q * 2.35); prop('bed', x, z, along, 1.45); } }
      if (['old', 'ocean', 'shops', 'fin', 'marina', 'condo'].includes(D) && r() < .55) { const a = -26 + r() * 46, n = 2 + (r() < .5 ? 1 : 0); for (let q = 0; q < n; q++) { const [x, z] = P(a + q * 2.3, 36.15); prop('cafe', x, z, face + r() * .5, 1.35); } const [x, z] = P(a - 1.7, 36.2); prop('board', x, z, along + Math.PI / 2, .9); }
      if (['fin', 'downtown', 'shops', 'night', 'condo'].includes(D) && r() < .34) { const a = -28 + r() * 52; for (let q = 0; q < 3; q++) { const [x, z] = P(a + q * .72, 36.3); prop('scoot', x, z, face + Math.PI + .25, .65); } }
      if (['shops', 'marina', 'ocean'].includes(D) && r() < .4) { const a = -28 + r() * 50; for (const q of [0, 5]) { const [x, z] = P(a + q, 36.4); prop('flag', x, z, along, .9); } }
    }
  }
  // wires over the road between buildings on both sides
  const wire = (a, b, kind) => { const L = Math.hypot(b[0] - a[0], b[2] - a[2]), n = 10, at = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - L * .055 * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t]; for (let k = 0; k < n; k++) tube(C, at(k / n), at((k + 1) / n), .016, '#1f2224', 3, 3);
    if (kind) { const m = Math.round(L / 1.05); for (let k = 1; k < m; k++) { const p = at(k / m); C.box(p[0], p[1] - .19, p[2], .15, .17, .15, '#ffdf9e', 7, { nb: 1 }); } C.light((a[0] + b[0]) / 2, (a[2] + b[2]) / 2, 13, '#ffc983', .55); }
    else { const m = Math.round(L / .62), B = C.cur.s, ew = Math.abs(b[0] - a[0]) > 1; for (let k = 0; k < m; k++) { const p = at(k / m), q = at((k + .82) / m), o = at((k + .41) / m), c = lin(FLAG[k % 5]), nn = ew ? [0, 0, 1] : [1, 0, 0]; for (const f of [1, -1]) { const N = nn.map(v => v * f), v = [p, q, [o[0], o[1] - .52, o[2]]].map(e => B.vert(e[0], e[1], e[2], ...N, c, 0, 1)); const up = ew ? f > 0 : f < 0; B.i.push(...(up ? [v[0], v[2], v[1]] : [v[0], v[1], v[2]])); } } } };
  // a wall to hang the wire from, or a pole at the kerb where there is none
  const tall = (x, z) => near(x, z, .3).some(c => c.y1 > 8 && !c.thin), hook = (x, z, dx, dz) => { if (tall(x + dx * 11.8, z + dz * 11.8)) return [x + dx * 11, 7.2 + r(), z + dz * 11]; const X = x + dx * 9.4, Z = z + dz * 9.4; if (!free(X, Z, .8)) return null; put(X, Z); return [X, 7.3, Z, 1]; };
  const span = (x, z, dx, dz, k) => { const a = hook(x, z, -dx, -dz), b = a && hook(x, z, dx, dz); if (!b) return; for (const p of [a, b]) if (p[3]) { C.cyl(p[0], .15, p[2], .16, .3, '#2a2f31', 3, { n: 8 }); C.cyl(p[0], .45, p[2], .075, 7, '#343b3d', 3, { n: 7, r2: .05 }); C.cyl(p[0], 7.4, p[2], .09, .14, '#d8b25a', 3, { n: 8, r2: .02 }); addCol(p[0] - .12, p[0] + .12, p[2] - .12, p[2] + .12, 7, { thin: 1, nofloor: 1 }); } wire(a, b, k); };
  const kindOf = (a, b) => [a, b].some(d => d == 'night' || d == 'old') ? 1 : [a, b].some(d => d == 'shops' || d == 'ocean' || d == 'marina') ? (r() < .35 ? 1 : 0) : -1;
  for (let i = 1; i < NX; i++) for (let j = J0; j < NZ; j++) { const k = kindOf(C.dist(i - 1, j), C.dist(i, j)); if (k < 0) continue; C.chunk(i + ',' + j); for (const o of [-19, -4, 12]) if (r() < .66) span(RX(i), RZ(j) + 45 + o, 1, 0, k); }
  for (let j = J0 + 1; j < NZ; j++) for (let i = 0; i < NX; i++) { const k = kindOf(C.dist(i, j - 1), C.dist(i, j)); if (k < 0) continue; C.chunk(i + ',' + j); for (const o of [-19, -4, 12]) if (r() < .66) span(RX(i) + 45 + o, RZ(j), 0, 1, k); }
}
