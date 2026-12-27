// Street life: flowering trees, flower beds, café tables, menu boards, scooters, sail flags, festoon lights and bunting.
// Runs once the streets are laid out, with its own random numbers, so nothing else in the city moves when this changes.
import { pick, rng, lin } from './core.js'; import { RX, RZ, NX, NZ, J0, near, addCol, terrain, distSwamp, SEA } from './world.js'; import { tube } from './north.js';
// kinds of tree: [blossom, second blossom, leaf]
export const BLOOM = [['#e2321c', '#f2702a', '#3f6a26'], ['#8268d6', '#b49be8', '#4c6a40'], ['#ea6aa2', '#f7b3cf', '#4a6e34'], ['#e6a818', '#f5cf55', '#5a7a28'], ['#5f8f3a', '#86ad4c', '#3a6026']];
// which scanned trees stand in which district: [kind, smallest scale, spread]
const S_ = ['slim', 1.25, .35], G_ = ['gnarl', 1.35, .4], I_ = ['isle', 1.02, .3], B_1 = ['broad', .34, .09];
const KIND = { night: [S_, B_1], shops: [S_, B_1, S_], old: [B_1, S_, B_1], fin: [S_, B_1], downtown: [S_, B_1], condo: [B_1, S_], marina: [G_, S_], ocean: [G_, S_], suburb: [B_1, S_, B_1], villa: [B_1, G_] };
const WHICH = { night: [1, 1, 2], shops: [0, 0, 3], old: [2, 2, 0], fin: [4, 3, 4], downtown: [4, 1, 3], condo: [2, 3], marina: [0, 3], ocean: [0, 2], suburb: [1, 0, 3], villa: [2, 3] }, FLAG = ['#ff4f7d', '#ffd23f', '#21c7c1', '#fff6e6', '#ff8a3d'];
export function verge(C) {
  const r = rng(90210), grid = new Map(), key = (x, z) => Math.floor(x / 4) + ',' + Math.floor(z / 4), put = (x, z) => { const k = key(x, z); (grid.get(k) || grid.set(k, []).get(k)).push([x, z]); };
  for (const p of C.props) put(p.x, p.z); for (const k of ['palm', 'tree', 'bush', 'lamp']) for (const p of C.inst[k]) put(p[0], p[1]);
  const free = (x, z, R) => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const p of grid.get(key(x + a * 4, z + b * 4)) || []) if (Math.hypot(p[0] - x, p[1] - z) < R) return false; return !C.way(x, z, 1.2) && !near(x, z, .5).length; };
  const prop = (t, x, z, a, R) => { if (!free(x, z, R)) return 0; C.prop(t, x, z, a); put(x, z); return 1; };
  const B_ = C.inst.bloom = BLOOM.map(() => []);
  for (let i = 0; i < NX; i++) for (let j = J0; j < NZ; j++) {
    const D = C.dist(i, j), kinds = WHICH[D]; if (!kinds) continue; const cx = RX(i) + 45, cz = RZ(j) + 45; C.chunk(i + ',' + j); const own = kinds[Math.floor(r() * kinds.length)];
    for (let s = 0; s < 4; s++) {
      if (D == 'ocean' && s == 2) continue; const home = D == 'suburb' || D == 'villa', P = (a, e = 36.3) => [cx + [a, a, e, -e][s], cz + [e, -e, a, a][s]], along = s > 1 ? Math.PI / 2 : 0, face = [0, Math.PI, Math.PI / 2, -Math.PI / 2][s];
      for (const a0 of [-29, -13, 3, 19]) if (r() < (home ? .42 : .74)) { const [x, z] = P(a0 + (r() - .5) * 2); if (!free(x, z, 1.5)) continue; put(x, z); { const K = KIND[D] || [S_], q = r() < .8 ? K[(i * 7 + j * 3 + 90) % K.length] : K[Math.floor(r() * K.length)]; C.inst.street.push([x, z, q[1] + r() * q[2], r() * 6.28, q[0]]); } addCol(x - .24, x + .24, z - .24, z + .24, 5, { thin: 1, nofloor: 1, trunk: 6, tx: x, tz: z }); C.box(x, .15, z, 1.42, .035, 1.42, '#a39e94', 13); C.box(x, .18, z, 1.20, .015, 1.20, '#5a4632', 35, { nb: 1 }); }
      if (home) continue; for (let k = 0; k < 3; k++) if (r() < .62) { const a = -30 + r() * 60; for (let q = 0; q < 2; q++) { const [x, z] = P(a + q * 2.35); prop('bed', x, z, along, 1.45); } }
      if (['old', 'ocean', 'shops', 'fin', 'marina', 'condo'].includes(D) && r() < .55) { const a = -26 + r() * 46, n = 2 + (r() < .5 ? 1 : 0); for (let q = 0; q < n; q++) { const [x, z] = P(a + q * 2.3, 36.15); prop('cafe', x, z, face + r() * .5, 1.35); } const [x, z] = P(a - 1.7, 36.2); prop('board', x, z, along + Math.PI / 2, .9); }
    }
  }
  // pots beside the doors, bags beside the bins
  for (const h of C.halls) { if (h.door[1] > 1e4 || r() > .34) continue; const nx = [0, 1, 0, -1][h.q], nz = [1, 0, -1, 0][h.q], k = r() < .6 ? 'pot1' : 'pot2'; C.chunk(Math.round(h.x / 90) + ',' + Math.round(h.z / 90)); for (const q of [-1, 1]) { const x = h.door[0] + nx * .55 + nz * q * 1.42, z = h.door[1] + nz * .55 - nx * q * 1.42; prop(k, x, z, r() * 6.28, .3); } }
  for (const p of C.props.filter(p => p.t == 'trash')) if (r() < .30) prop('bag', p.x + (r() - .5) * .5, p.z + (r() < .5 ? -.75 : .75), r() * 6.28, .3);
  // the beach: parasols in three colours, towels, coolers, boards, cabanas
  { const S = C.props.filter(p => p.t == 'umbrella'), TW = ['#ff6f91', '#21b7c9', '#ffc53d', '#7a63c4', '#ff8a3d', '#3d8f4e'], wet = (x, z) => terrain(x, z) < SEA + .14, sand = (t, x, z, a, R) => { if (wet(x, z) || !free(x, z, R)) return; C.prop(t, x, z, a); put(x, z); };
    S.forEach((p, n) => { p.t = ['umbrella', 'umbrella2', 'umbrella3'][Math.floor(r() * 3)]; C.chunk('b' + Math.floor((p.z + 368) / 82)); for (let k = 0; k < 2; k++) if (r() < .7) { const a = r() * 6.28, d = 2.2 + r() * 1.6, x = p.x + Math.sin(a) * d, z = p.z + Math.cos(a) * d; if (wet(x, z) || !free(x, z, 1.0)) continue; put(x, z); const y = terrain(x, z), t = -Math.PI / 2 + (r() - .5) * .9; C.box(x, y + .012, z, .92, .018, 1.86, TW[Math.floor(r() * 6)], r() < .7 ? 30 : 0, { a: t, ao: 1 }); } const q = r(), a = r() * 6.28, x = p.x + Math.sin(a) * 1.5, z = p.z + Math.cos(a) * 1.5; if (q < .36) sand('cooler', x, z, a, .7); else if (q < .56) sand('ball', x + 1, z, a, .7); else if (q < .66) sand('castle', x + 1.6, z + .8, a, 1.2); });
    for (let k = 0; k < 30; k++) { const z = -1040 + k * 43 + r() * 12; if (z > 225 || Math.abs(z + 90) < 16 || Math.abs(z + 640) < 38) continue; const x = 340 + r() * 3; if (r() < .62) for (let q = 0; q < 3; q++) sand('cabana', x, z + q * 3.3, Math.PI / 2, 1.9); else sand('boards', x + 2, z, Math.PI / 2, 1.6); } }
  // the swamp: more trees, reeds at the water's edge, lily pads on it
  { const L = C.inst.lily = []; let n = 0; for (let k = 0; k < 9000 && n < 170; k++) { const x = -345 - r() * 600, z = -430 + r() * 780, h = terrain(x, z); if (h < -2.2 || distSwamp(x, z) < 9 || !free(x, z, 3.4)) continue; n++; put(x, z); C.inst.cyp.push([x, z, .8 + r() * .9, r() * 6.28]); addCol(x - .4, x + .4, z - .4, z + .4, 5, { thin: 1, nofloor: 1 }); }
    for (let k = 0, m = 0; k < 40000 && m < 1300; k++) { const x = -335 - r() * 640, z = -440 + r() * 805, h = terrain(x, z); if (h > -.62 || h < -1.32) continue; m++; C.inst.grass.push([x, z, 1.25 + r() * .8, r() * 6.28]); }
    for (let k = 0; k < 9000 && L.length < 620; k++) { const x = -345 - r() * 620, z = -430 + r() * 780, h = terrain(x, z); if (h > -1.25) continue; const c = 3 + Math.floor(r() * 6); for (let q = 0; q < c; q++) { const a = r() * 6.28, d = .5 + r() * 2.2, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (terrain(X, Z) < -1.12) L.push([X, Z, .7 + r() * .9, r() * 6.28]); } } }
  // wires over the road between buildings on both sides
  const wire = (a, b, kind) => { const L = Math.hypot(b[0] - a[0], b[2] - a[2]), n = 10, at = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - L * .055 * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t]; for (let k = 0; k < n; k++) tube(C, at(k / n), at((k + 1) / n), .016, '#1f2224', 3, 3);
    if (kind) { const m = Math.round(L / 1.05); for (let k = 1; k < m; k++) { const p = at(k / m); C.box(p[0], p[1] - .19, p[2], .15, .17, .15, '#ffdf9e', 7, { nb: 1 }); } C.light((a[0] + b[0]) / 2, (a[2] + b[2]) / 2, 13, '#ffc983', .55); }
    else { const m = Math.round(L / .62), B = C.cur.s, ew = Math.abs(b[0] - a[0]) > 1; for (let k = 0; k < m; k++) { const p = at(k / m), q = at((k + .82) / m), o = at((k + .41) / m), c = lin(FLAG[k % 5]), nn = ew ? [0, 0, 1] : [1, 0, 0]; for (const f of [1, -1]) { const N = nn.map(v => v * f), v = [p, q, [o[0], o[1] - .52, o[2]]].map(e => B.vert(e[0], e[1], e[2], ...N, c, 0, 1)); const up = ew ? f > 0 : f < 0; B.i.push(...(up ? [v[0], v[2], v[1]] : [v[0], v[1], v[2]])); } } } };
  // a wall to hang the wire from, or a pole at the kerb where there is none
  const tall = (x, z) => near(x, z, .3).some(c => c.y1 > 8 && !c.thin), hook = (x, z, dx, dz) => { if (tall(x + dx * 11.8, z + dz * 11.8)) return [x + dx * 11, 7.2 + r(), z + dz * 11]; const X = x + dx * 9.4, Z = z + dz * 9.4; if (!free(X, Z, .8)) return null; put(X, Z); return [X, 7.3, Z, 1]; };
  const span = (x, z, dx, dz, k) => { const a = hook(x, z, -dx, -dz), b = a && hook(x, z, dx, dz); if (!b) return; for (const p of [a, b]) if (p[3]) C.prop('pole', p[0], p[2], 0); wire(a, b, k); };
  const kindOf = (a, b) => [a, b].some(d => d == 'night' || d == 'old') ? 1 : [a, b].some(d => d == 'shops' || d == 'ocean' || d == 'marina') ? (r() < .35 ? 1 : -1) : -1;
  for (let i = 1; i < NX; i++) for (let j = J0; j < NZ; j++) { const k = kindOf(C.dist(i - 1, j), C.dist(i, j)); if (k < 0) continue; C.chunk(i + ',' + j); for (const o of [-19, -4, 12]) if (r() < .66) span(RX(i), RZ(j) + 45 + o, 1, 0, k); }
  for (let j = J0 + 1; j < NZ; j++) for (let i = 0; i < NX; i++) { const k = kindOf(C.dist(i, j - 1), C.dist(i, j)); if (k < 0) continue; C.chunk(i + ',' + j); for (const o of [-19, -4, 12]) if (r() < .66) span(RX(i) + 45 + o, RZ(j), 0, 1, k); }
}
