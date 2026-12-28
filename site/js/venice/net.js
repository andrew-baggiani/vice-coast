// The streets of Venice as a network: 1,400 pieces between junctions. x east, z south, metres.
// An edge: a, b (nodes), name, c (0 lane, 1 street, 2 one side of an avenue, 3 main road), w (width), one (1 = one way, a to b),
// walk (bit 0 pavement on the right going from a to b, bit 1 on the left), P (points), S (distance along), len, br (bridge it runs over).
import D from './data.js';
const dec = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
export const i16 = s => new Int16Array(dec(s).buffer), u8 = dec, NAMES = D.names;
const CELL = 24;
export class Net {
  constructor() {
    const n = i16(D.nodes), e = i16(D.e16), f = u8(D.e8); this.N = []; for (let i = 0; i < n.length; i += 2) this.N.push({ i: i / 2, x: n[i] / 10, z: n[i + 1] / 10 + 1500, E: [], light: 0 }); this.E = [];
    for (let k = 0, q = 0; k < e.length; q++) { const a = e[k], b = e[k + 1], nm = e[k + 2], m = e[k + 3], P = [[this.N[a].x, this.N[a].z]]; for (let j = 0; j < m; j++) P.push([e[k + 4 + j * 2] / 10, e[k + 5 + j * 2] / 10 + 1500]); P.push([this.N[b].x, this.N[b].z]); k += 4 + m * 2; this.E.push({ i: q, a, b, name: nm < 0 ? '' : D.names[nm], c: f[q * 4], w: f[q * 4 + 1] / 10, one: f[q * 4 + 2], walk: f[q * 4 + 3], P: smooth(P), br: null }); }
    for (const i of D.lights) this.N[i].light = 1; for (const q of this.E) this.measure(q); this.link();
  }
  measure(e) { const S = e.S = [0]; for (let i = 1; i < e.P.length; i++) S.push(S[i - 1] + Math.hypot(e.P[i][0] - e.P[i - 1][0], e.P[i][1] - e.P[i - 1][1])); e.len = S[S.length - 1]; }
  link() { // who meets whom, and a grid to find the nearest street quickly
    for (const n of this.N) n.E = []; for (const e of this.E) { this.N[e.a].E.push(e); if (e.b != e.a) this.N[e.b].E.push(e); }
    this.G = new Map(); for (const e of this.E) for (let i = 0; i < e.P.length - 1; i++) { const [x0, z0] = e.P[i], [x1, z1] = e.P[i + 1], n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 12)), s = { e, i }; let last = ''; for (let k = 0; k <= n; k++) { const kx = Math.floor((x0 + (x1 - x0) * k / n) / CELL), kz = Math.floor((z0 + (z1 - z0) * k / n) / CELL), key = kx * 4096 + kz; if (key !== last) { (this.G.get(key) || this.G.set(key, []).get(key)).push(s); last = key; } } }
  }
  at(e, s, o = 0) { // a point s along the street, o to the right of its middle; also the direction
    const S = e.S, P = e.P; s = Math.max(0, Math.min(e.len, s)); let i = 1, j = S.length - 1; while (i < j) { const m = (i + j) >> 1; if (S[m] < s) i = m + 1; else j = m; } const a = P[i - 1], b = P[i], l = S[i] - S[i - 1] || 1e-6, t = (s - S[i - 1]) / l, dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l; return { x: a[0] + (b[0] - a[0]) * t - dz * o, z: a[1] + (b[1] - a[1]) * t + dx * o, dx, dz };
  }
  near(x, z, r = 60, ok) { // the nearest point on a street: { e, s, o (to the right of its middle), d, x, z }
    let best = null, B = r * r; const n = Math.ceil(r / CELL), a = Math.floor(x / CELL), b = Math.floor(z / CELL); for (let q = 0; q <= n; q++) { if (best && (q - 1) * CELL > Math.sqrt(B)) break; for (let i = a - q; i <= a + q; i++) for (let j = b - q; j <= b + q; j++) { if (Math.max(Math.abs(i - a), Math.abs(j - b)) != q) continue; const g = this.G.get(i * 4096 + j); if (g) for (const { e, i: k } of g) { if (ok && !ok(e)) continue; const p = e.P[k], w = e.P[k + 1], dx = w[0] - p[0], dz = w[1] - p[1], L = dx * dx + dz * dz || 1e-9, t = Math.max(0, Math.min(1, ((x - p[0]) * dx + (z - p[1]) * dz) / L)), X = p[0] + dx * t, Z = p[1] + dz * t, d = (x - X) ** 2 + (z - Z) ** 2; if (d < B) { B = d; const l = Math.sqrt(L); best = { e, s: e.S[k] + l * t, o: ((z - Z) * dx - (x - X) * dz) / l, x: X, z: Z, d: 0 }; } } } }
    if (best) best.d = Math.sqrt(B); return best;
  }
  // ways on from node n when you come from e: [[edge, direction (1 = a to b)], ...]
  on(n, e) { const o = []; for (const q of this.N[n].E) { if (q.a == n && (q !== e || q.a == q.b)) o.push([q, 1]); if (q.b == n && !q.one && q !== e) o.push([q, -1]); } return o; }
  // where a car drives: metres to the right of the middle
  lane(e, k = 0) { return e.one ? (k ? 1 : -1) * e.w * .24 : e.c == 3 ? (k ? .36 : .155) * e.w : e.c == 0 ? Math.min(1.25, e.w * .25) : e.w * .25; }
  lanes(e) { return e.c >= 2 ? 2 : 1; }
  route(x, z, tx, tz, o = {}) { // quickest way through the streets: [[x, z], ...], both ends included
    const A = this.near(x, z, 400), B = this.near(tx, tz, 400); if (!A || !B) return [[x, z], [tx, tz]]; const cost = e => e.len * (e.c == 0 ? 2.2 : e.c == 1 ? 1.25 : 1) * (e.br?.shut ? 3 : 1);
    const g = new Map(), from = new Map(), H = new Heap(), h = n => Math.hypot(this.N[n].x - tx, this.N[n].z - tz), push = (n, c, p) => { if (c < (g.get(n) ?? 1e9)) { g.set(n, c); from.set(n, p); H.push(c + h(n), n); } }; const k = cost(A.e) / A.e.len;
    if (A.e === B.e && (!A.e.one || o.wrong || B.s >= A.s)) return [[x, z], ...this.piece(A.e, A.s, B.s), [tx, tz]]; push(A.e.b, (A.e.len - A.s) * k, [A.e, 1, null]); if (!A.e.one || o.wrong) push(A.e.a, A.s * k, [A.e, -1, null]); let end = null, best = 1e9; const kb = cost(B.e) / B.e.len;
    for (let it = 0; H.n && it < 4000; it++) { const n = H.pop(), c = g.get(n); if (c + h(n) * .9 > best) break; if (n == B.e.a) { const v = c + B.s * kb; if (v < best) { best = v; end = [n, 1]; } } if (n == B.e.b && (!B.e.one || o.wrong)) { const v = c + (B.e.len - B.s) * kb; if (v < best) { best = v; end = [n, -1]; } } for (const e of this.N[n].E) { if (e.a == n) push(e.b, c + cost(e), [e, 1, n]); if (e.b == n && (!e.one || o.wrong)) push(e.a, c + cost(e), [e, -1, n]); } }
    if (!end) return [[x, z], [tx, tz]]; const L = []; L.push(this.piece(B.e, end[1] > 0 ? 0 : B.e.len, B.s)); for (let n = end[0]; n != null;) { const p = from.get(n); if (!p) break; const [e, d, m] = p; L.push(m == null ? this.piece(e, A.s, d > 0 ? e.len : 0) : this.piece(e, d > 0 ? 0 : e.len, d > 0 ? e.len : 0)); n = m; }
    const R = [[x, z]]; for (const q of L.reverse()) for (const p of q) { const l = R[R.length - 1]; if (Math.hypot(p[0] - l[0], p[1] - l[1]) > .8) R.push(p); } R.push([tx, tz]); return R;
  }
  piece(e, s0, s1) { const o = [], p = this.at(e, s0), q = this.at(e, s1); o.push([p.x, p.z]); const I = e.S.map((s, i) => i).filter(i => e.S[i] > Math.min(s0, s1) + .5 && e.S[i] < Math.max(s0, s1) - .5); if (s1 < s0) I.reverse(); for (const i of I) o.push(e.P[i]); o.push([q.x, q.z]); return o; }
  // a spot in a lane somewhere between r0 and r1 metres away: { x, z, yaw, e, s, dir, k }
  spot(x, z, r0, r1, o = {}) { for (let t = 0; t < (o.tries || 24); t++) { const a = Math.random() * 6.283, r = r0 + Math.random() * (r1 - r0), q = this.near(x + Math.sin(a) * r, z + Math.cos(a) * r, 40, e => e.c > 0 && !e.br && e.len > 24 && (!o.ok || o.ok(e))); if (!q) continue; const d = Math.hypot(q.x - x, q.z - z); if (d < r0 * .8 || d > r1 * 1.2) continue; const dir = q.e.one ? 1 : Math.random() < .5 ? 1 : -1, k = Math.random() * this.lanes(q.e) | 0, s = Math.max(12, Math.min(q.e.len - 12, q.s)), p = this.at(q.e, s, this.lane(q.e, k) * dir); return { x: p.x, z: p.z, yaw: Math.atan2(p.dx * dir, p.dz * dir), e: q.e, s, dir, k }; } return null; }
}
class Heap { constructor() { this.a = []; this.n = 0; } push(c, v) { const a = this.a; let i = this.n++; a[i] = [c, v]; while (i) { const p = (i - 1) >> 1; if (a[p][0] <= a[i][0]) break; [a[p], a[i]] = [a[i], a[p]]; i = p; } } pop() { const a = this.a, r = a[0][1], l = a[--this.n]; a.length = this.n; if (this.n) { a[0] = l; let i = 0; for (;;) { let m = i, b = 2 * i + 1; if (b < this.n && a[b][0] < a[m][0]) m = b; if (b + 1 < this.n && a[b + 1][0] < a[m][0]) m = b + 1; if (m == i) break; [a[m], a[i]] = [a[i], a[m]]; i = m; } } return r; } }
function smooth(P) { // the map gives corners every ten metres or so: round them
  if (P.length < 3) return P; const o = [P[0]], n = P.length; for (let i = 0; i < n - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n - 1, i + 2)], L = Math.hypot(c[0] - b[0], c[1] - b[1]), la = Math.hypot(b[0] - a[0], b[1] - a[1]) || L, ld = Math.hypot(d[0] - c[0], d[1] - c[1]) || L, bend = Math.abs(Math.atan2((c[0] - b[0]) * (b[1] - a[1]) - (c[1] - b[1]) * (b[0] - a[0]), (c[0] - b[0]) * (b[0] - a[0]) + (c[1] - b[1]) * (b[1] - a[1]))) + Math.abs(Math.atan2((d[0] - c[0]) * (c[1] - b[1]) - (d[1] - c[1]) * (c[0] - b[0]), (d[0] - c[0]) * (c[0] - b[0]) + (d[1] - c[1]) * (c[1] - b[1])));
    const k = bend < .02 || bend > 1.6 ? 1 : Math.min(12, Math.ceil(L / 4.5)); const T = (p, q, r, l0, l1) => { const u = [(q[0] - p[0]) / (l0 || 1), (q[1] - p[1]) / (l0 || 1)], v = [(r[0] - q[0]) / (l1 || 1), (r[1] - q[1]) / (l1 || 1)]; return l0 && l1 ? [(u[0] * l1 + v[0] * l0) / (l0 + l1), (u[1] * l1 + v[1] * l0) / (l0 + l1)] : l0 ? u : v; }; const m0 = i ? T(a, b, c, la, L) : [(c[0] - b[0]) / L, (c[1] - b[1]) / L], m1 = i < n - 2 ? T(b, c, d, L, ld) : [(c[0] - b[0]) / L, (c[1] - b[1]) / L];
    for (let j = 1; j <= k; j++) { const t = j / k, t2 = t * t, t3 = t2 * t, h0 = 2 * t3 - 3 * t2 + 1, h1 = t3 - 2 * t2 + t, h2 = -2 * t3 + 3 * t2, h3 = t3 - t2; o.push([h0 * b[0] + h1 * L * m0[0] + h2 * c[0] + h3 * L * m1[0], h0 * b[1] + h1 * L * m0[1] + h2 * c[1] + h3 * L * m1[1]]); } } return o;
}
