// The ground of Venice: what it is made of, how high it lies, where the water starts, roads, raised pavements and the three bridges.
// It answers terrain(), groundH() and onRoad() for the whole game when this town is loaded (setTown in world.js).
import { WORLD, clamp, lerp, sstep } from '../core.js'; import { SEA, setTown } from '../world.js'; import { Net } from './net.js';
export const ST = 2, W = 1800, H = 2400, X0 = WORLD.x0, Z0 = WORLD.z0;
export const LAWN = 1, PARK = 2, SAND = 3, DUNE = 4, LOT = 5, PAVE = 6, FIELD = 7, WOOD = 8, COURT = 9, RUNWAY = 10, GOLF = 11, DIRT = 12;
export let K, S, R, net; // kind of ground, metres from the shore times four (land is positive), metres from the edge of the road (negative on it)
// the inland edge of the beach, z to x, and how the sand falls to the water
const BX = [[-1040, -1150], [-370, -1063], [300, -802], [968, -582], [1636, -394], [1970, -287], [2437, -147], [2838, -13], [3240, 120], [3712, 287]];
export const beachEdge = z => { let i = 1; while (i < BX.length - 1 && BX[i][0] < z) i++; const a = BX[i - 1], b = BX[i]; return lerp(a[1], b[1], clamp((z - a[0]) / (b[0] - a[0]))); };
// name, first and last point on the road that are still on the ground, the level stretch between, height, where it opens (metres along) and half the length of the opening part
export const BRIDGES = [
  { id: 'avenue', name: 'East Venice Avenue', a: [642, 3], b: [1196, 7], up: [840, 5], dn: [958, 6], H: 7.4, open: [895, 6] },
  { id: 'north', name: 'Tamiami Trail', a: [571, -172], b: [591, -620], up: [580, -312], dn: [594, -432], H: 7.4, open: [586, -380] },
  { id: 'circus', name: 'Tamiami Trail', a: [1790, 2252], b: [2138, 2456], up: [1905, 2330], dn: [2010, 2374], H: 7.4, open: [1957, 2353] }];
export async function load(url) {
  const im = new Image(); im.src = url; await im.decode(); const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' }); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, W, H).data, n = W * H; K = new Uint8Array(n); S = new Int8Array(n); for (let i = 0; i < n; i++) { K[i] = d[i * 4]; S[i] = d[i * 4 + 1] - 128; }
  for (let j = 0; j < H; j++) { const e = beachEdge(Z0 + j * ST) + 140; for (let i = Math.max(0, Math.floor((e - X0) / ST)); i < W; i++) if (K[j * W + i] == DUNE) K[j * W + i] = FIELD; } net = new Net(); bridges(); roads(); pavements(); setTown({ terrain, floor, raised, road, loose, surf, near: (...a) => net.near(...a) });
}
const bil = (A, x, z) => { const u = (x - X0) / ST - .5, v = (z - Z0) / ST - .5, i = Math.floor(u), j = Math.floor(v); if (i < 0 || j < 0 || i >= W - 1 || j >= H - 1) return null; const a = u - i, b = v - j, k = j * W + i; return (A[k] * (1 - a) + A[k + 1] * a) * (1 - b) + (A[k + W] * (1 - a) + A[k + W + 1] * a) * b; };
export const shore = (x, z) => { const v = bil(S, x, z); return v == null ? (x > beachEdge(z) ? 30 : -31) : v / 4; };
export const kind = (x, z) => { const i = Math.floor((x - X0) / ST), j = Math.floor((z - Z0) / ST); return i < 0 || j < 0 || i >= W || j >= H ? LAWN : K[j * W + i]; };
export const road = (x, z) => { const v = bil(R, x, z); return v == null ? 16 : v / 7; };
export const sandy = (x, z) => x < beachEdge(z) + 14;
export function terrain(x, z) {
  const s = shore(x, z); if (sandy(x, z)) { if (s > 34) return 0; if (s >= 0) { const t = s / 34; return lerp(SEA - .02, 0, 1 - (1 - t) ** 1.7); } return SEA - .02 + Math.max(s, -31) * .085 + (s < -30 ? -1.5 : 0); } return s > 0 ? 0 : -4.2;
}
// ---- bridges: the road leaves the ground, streets below it are cut loose from it
function bridges() {
  for (const B of BRIDGES) {
    const ok = e => e.name == B.name && e.c == 3, q = net.near(...B.a, 60, ok), r = net.near(...B.b, 60, ok); B.P = []; let e = q.e, d = 1, n; { const pb = net.at(e, q.s + 5), pa = net.at(e, q.s - 5); d = Math.hypot(pb.x - B.b[0], pb.z - B.b[1]) < Math.hypot(pa.x - B.b[0], pa.z - B.b[1]) ? 1 : -1; }
    const E = []; let s0 = q.s; for (let g = 0; g < 60; g++) { const end = e === r.e, s1 = end ? r.s : d > 0 ? e.len : 0; for (const p of net.piece(e, s0, s1)) { const l = B.P[B.P.length - 1]; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1]) > .05) B.P.push(p); } E.push([e, d, s0, s1]); if (end) break; n = d > 0 ? e.b : e.a; const f = net.on(n, e).find(([k]) => ok(k)); if (!f) break; [e, d] = f; s0 = d > 0 ? 0 : e.len; }
    B.S = [0]; for (let i = 1; i < B.P.length; i++) B.S.push(B.S[i - 1] + Math.hypot(B.P[i][0] - B.P[i - 1][0], B.P[i][1] - B.P[i - 1][1])); B.len = B.S[B.S.length - 1]; B.w = E[0][0].w; const at = p => { let m = 1e9, o = 0; for (let i = 0; i < B.P.length - 1; i++) { const [ax, az] = B.P[i], [bx, bz] = B.P[i + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1e-9, t = clamp(((p[0] - ax) * dx + (p[1] - az) * dz) / L), D = Math.hypot(ax + dx * t - p[0], az + dz * t - p[1]); if (D < m) { m = D; o = B.S[i] + t * Math.sqrt(L); } } return o; };
    B.s1 = at(B.up); B.s2 = at(B.dn); B.mid = at(B.open); B.leaf = 13.5; B.ang = 0; B.box = [Math.min(...B.P.map(p => p[0])) - 14, Math.max(...B.P.map(p => p[0])) + 14, Math.min(...B.P.map(p => p[1])) - 14, Math.max(...B.P.map(p => p[1])) + 14];
    let run = 0; for (const [e, d, a, b] of E) { e.br = B; e.brs = d > 0 ? run - a : run + a; e.brd = d; run += Math.abs(b - a); }
    // junctions up in the air: the streets below get a node of their own
    for (const [e, d] of E) for (const n of [e.a, e.b]) { const N = net.N[n], h = deckAt(B, at([N.x, N.z])); if (h < 1.1 || Math.hypot(N.x - pt(B, at([N.x, N.z])).x, N.z - pt(B, at([N.x, N.z])).z) > 6) continue; const low = net.E.filter(k => (k.a == n || k.b == n) && !E.some(q => q[0] === k)); if (!low.length) continue; const m = net.N.length; net.N.push({ i: m, x: N.x, z: N.z, E: [], light: 0 }); for (const k of low) { if (k.a == n) k.a = m; if (k.b == n) k.b = m; } }
  } net.link();
}
export const deckAt = (B, s) => s <= 0 || s >= B.len ? 0 : B.H * (s < B.s1 ? ease(s / B.s1) : s > B.s2 ? ease((B.len - s) / (B.len - B.s2)) : 1); const ease = t => t < .12 ? t * t / .24 / .88 : t > .88 ? 1 - (1 - t) ** 2 / .24 / .88 : (t - .06) / .88;
export function pt(B, s) { const S = B.S; let i = 1; while (i < S.length - 1 && S[i] < s) i++; const a = B.P[i - 1], b = B.P[i], l = S[i] - S[i - 1] || 1e-6, t = clamp((s - S[i - 1]) / l), dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l; return { x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, dx, dz }; }
export function onBridge(x, z) { // { B, s, o } when the spot lies over or under a bridge
  for (const B of BRIDGES) { const q = B.box; if (!q || x < q[0] || x > q[1] || z < q[2] || z > q[3]) continue; let m = 1e9, r = null; for (let i = 0; i < B.P.length - 1; i++) { const [ax, az] = B.P[i], [bx, bz] = B.P[i + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1e-9, t = ((x - ax) * dx + (z - az) * dz) / L, u = clamp(t), D = Math.hypot(ax + dx * u - x, az + dz * u - z); if (D < m) { m = D; const l = Math.sqrt(L); r = { B, s: B.S[i] + u * l, o: ((z - az) * dx - (x - ax) * dz) / l, t }; } } if (r && Math.abs(r.o) < B.w / 2 + 2.6 && m < B.w / 2 + 3) return r; } return null;
}
// the road surface up there, or null where the bridge is open and there is nothing to stand on
export function deck(q) {
  const { B, s } = q, h = deckAt(B, s); if (B.ang < .01) return h; const u = Math.abs(s - B.mid); if (u > B.leaf) return h; const run = B.leaf * Math.cos(B.ang), from = B.leaf - u; return from < run ? h + from * Math.tan(B.ang) : null; // the leaves swing up from the outer ends
}
export function floor(x, z, y = 0) {
  let h = raised(x, z) || terrain(x, z); const q = onBridge(x, z); if (q) { const d = deck(q); if (d != null && d > h && y > d - 1.7) h = Math.abs(q.o) > q.B.w / 2 - .2 && Math.abs(q.o) < q.B.w / 2 + 2.1 ? d + .16 : d; } return h;
}
// ---- how far every spot is from the road
function roads() {
  const n = W * H, A = new Float32Array(n).fill(16), T = new Float32Array(n).fill(99), seen = new Int32Array(262144); for (const e of net.E) {
    let c = 0; const hw = e.w / 2, r = hw + 9; for (let i = 0; i < e.P.length - 1; i++) { const [ax, az] = e.P[i], [bx, bz] = e.P[i + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1e-9; if (e.br && deckAt(e.br, e.brs + e.brd * e.S[i]) > .25) continue; const i0 = Math.max(0, Math.floor((Math.min(ax, bx) - r - X0) / ST)), i1 = Math.min(W - 1, Math.ceil((Math.max(ax, bx) + r - X0) / ST)), j0 = Math.max(0, Math.floor((Math.min(az, bz) - r - Z0) / ST)), j1 = Math.min(H - 1, Math.ceil((Math.max(az, bz) + r - Z0) / ST)); for (let j = j0; j <= j1; j++) { const z = Z0 + (j + .5) * ST; for (let k = i0; k <= i1; k++) { const x = X0 + (k + .5) * ST, t = clamp(((x - ax) * dx + (z - az) * dz) / L), ex = ax + dx * t - x, ez = az + dz * t - z, d = Math.sqrt(ex * ex + ez * ez) - hw, q = j * W + k; if (d < 9 && d < T[q]) { if (T[q] == 99 && c < seen.length) seen[c++] = q; T[q] = d; } } } }
    const kk = e.c == 0 ? 2 : 5; for (let i = 0; i < c; i++) { const q = seen[i], a = A[q], b = T[q]; T[q] = 99; const g = Math.max(kk - Math.abs(a - b), 0) / kk; A[q] = Math.min(a, b) - g * g * kk * .25; } // streets melt together at corners, which rounds the kerb
  } R = new Int8Array(n); for (let i = 0; i < n; i++) R[i] = clamp(Math.round(A[i] * 7), -127, 127); RF = A;
}
let RF = null; export const roadField = () => { const a = RF; RF = null; return a; }; // the exact distances, handed over once to the texture maker
// ---- raised pavements: along the shopping streets, where the map shows a footway
export const WALKS = []; const WG = new Map(), WC = 16; export const KERB = .14;
function pavements() {
  for (const e of net.E) { if (!e.walk || e.br) continue; for (const [bit, sd] of [[1, 1], [2, -1]]) { if (!(e.walk & bit)) continue; const m = net.at(e, e.len / 2, sd * (e.w / 2 + 4)), town = [PAVE, LOT].includes(kind(m.x, m.z)); const cut = n => { let r = 1.2; for (const q of net.N[n].E) if (q !== e) r = Math.max(r, q.w / 2 + 1.6 + (q.c ? 2.2 : .4)); return net.N[n].E.length > 1 ? r : 0; }; const s0 = cut(e.a), s1 = e.len - cut(e.b); if (s1 - s0 < 3) continue; const w = { e, sd, s0, s1, up: town, o0: town ? e.w / 2 + .02 : e.w / 2 + 1.7, o1: town ? e.w / 2 + (e.name == 'West Venice Avenue' && m.x > -10 && m.x < 565 && Math.abs(m.z) < 30 ? 5.1 : 3.3) : e.w / 2 + 3.2, y: town ? KERB : 0 }; WALKS.push(w); if (town) strip(w); } }
}
function strip(w) { const { e, sd, s0, s1 } = w; for (let i = 0; i < e.P.length - 1; i++) { const a = Math.max(e.S[i], s0), b = Math.min(e.S[i + 1], s1); if (b - a < .05) continue; const l = e.S[i + 1] - e.S[i], dx = (e.P[i + 1][0] - e.P[i][0]) / l, dz = (e.P[i + 1][1] - e.P[i][1]) / l, x = e.P[i][0] + dx * (a - e.S[i]), z = e.P[i][1] + dz * (a - e.S[i]); addFlat({ x, z, dx, dz, l: b - a, a: sd > 0 ? w.o0 : -w.o1, b: sd > 0 ? w.o1 : -w.o0, y: w.y }); } }
export function addFlat(q) { const c = [[0, q.a], [0, q.b], [q.l, q.a], [q.l, q.b]].map(([u, v]) => [q.x + q.dx * u - q.dz * v, q.z + q.dz * u + q.dx * v]), i0 = Math.floor(Math.min(...c.map(p => p[0])) / WC), i1 = Math.floor(Math.max(...c.map(p => p[0])) / WC), j0 = Math.floor(Math.min(...c.map(p => p[1])) / WC), j1 = Math.floor(Math.max(...c.map(p => p[1])) / WC); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const k = i * 4096 + j; (WG.get(k) || WG.set(k, []).get(k)).push(q); } }
export function raised(x, z) { const g = WG.get(Math.floor(x / WC) * 4096 + Math.floor(z / WC)); if (g) for (const q of g) { const u = (x - q.x) * q.dx + (z - q.z) * q.dz; if (u < 0 || u > q.l) continue; const v = (z - q.z) * q.dx - (x - q.x) * q.dz; if (v > q.a && v < q.b) return q.y; } return 0; }

// what is under a wheel or a shoe
export const loose = (x, z, y = 0) => { if (y > .6 || road(x, z) < .3) return false; const k = kind(x, z); return !(k == LOT || k == PAVE || k == RUNWAY || k == COURT) && raised(x, z) < .01; };
export const surf = (x, z, y = 0) => { const h = terrain(x, z); if (y > h + 1.2) return 'wood'; if (h < SEA + .15) return 'water'; if (road(x, z) < 0 || raised(x, z) > .01) return 'stone'; const k = kind(x, z); return k == SAND || k == DUNE ? 'sand' : k == LOT || k == PAVE || k == RUNWAY || k == COURT ? 'stone' : 'grass'; };

// the back of the beach at height z: where bare sand ends
export const sandLine = z => { let x = beachEdge(z) - 150; for (let k = 0; k < 90 && !(shore(x, z) > 3 && kind(x, z) == SAND); k++) x += 2; for (let k = 0; k < 110; k++, x += 2) if (kind(x, z) != SAND && kind(x + 4, z) != SAND) return x; return x; };
