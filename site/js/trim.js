// What turns a box into a building: pilasters, cornices, striped awnings, flower boxes, blade signs, fire escapes, drainpipes.
// Uses its own random numbers, so adding a detail here never moves a street, a door or a job.
import { lin, pick, rng, clamp } from './core.js';
const AW = ['#2c3d52', '#34503f', '#5f2c33', '#26292d', '#b9a684', '#8f573f', '#d9d0bc'], NEON = ['#ff3d9a', '#22d8ff', '#ffc53d', '#7cff6b', '#ff7a2a', '#a45bff'],
  BLADE = ['CAFE', 'TACOS', 'VINYL', 'PIZZA', 'GELATO', 'TATTOO', 'ARCADE', 'SUSHI', 'DISCO', 'HOTEL', 'RAMEN', 'BAGELS', 'JUICE', 'BOOKS'].map((t, i) => [t, NEON[i % 6]]); // one colour per word keeps the lettering sheet small
const mix = (h, k) => '#' + lin(h).lerp(lin(k > 0 ? '#ffffff' : '#1a1420'), Math.abs(k)).getHexString();
// st: [floor height, bay width, window width, window height] as given to wall(); y0: where the upper floors start
export function trim(C, x, z, w, d, h, col, st, y0, o = {}) {
  const r = rng((Math.abs(x * 7919 + z * 104729) | 0) + 17), cx = Math.round((x - 45 + 315) / 90) * 90 - 270, cz = Math.round((z - 45 + 360) / 90) * 90 - 315, lx = x - cx, lz = z - cz, F = [];
  if (Math.abs(lz) + d / 2 > 28) F.push([0, Math.sign(lz), w, d / 2]); if (Math.abs(lx) + w / 2 > 28) F.push([1, Math.sign(lx), d, w / 2]); if (!F.length) F.push([0, o.back ? -1 : 1, w, d / 2]);
  const brick = !!o.brick, tr = brick ? pick(r, ['#e9dcc4', '#d9c9ae', '#b8694c']) : pick(r, ['#ffffff', '#fff3dd', mix(col, .55), mix(col, -.25)]), aw = pick(r, AW), aw2 = pick(r, AW), n0 = pick(r, NEON), fl = Math.max(1, Math.round((h - y0) / st[0])), fh = (h - y0) / fl, boxes = r() < .16, shade = r() < .22, wood = pick(r, ['#8a5a38', '#fbf6ea', '#3f5b52']);
  F.forEach(([ax, s, L, off], fi) => {
    const P = (u, out) => ax ? [x + s * (off + out), z + u] : [x + u, z + s * (off + out)], bx = (u, y, out, l, hh, dp, c, m = 0, q = {}) => { const p = P(u, out); C.box(p[0], y, p[1], ax ? dp : l, hh, ax ? l : dp, c, m, q); };
    const slope = (u, y, l, out, drop, c, m) => { const B = C.cur.s, L_ = lin(c), a = P(u - l / 2, .03), b = P(u + l / 2, .03), e = P(u - l / 2, out), g = P(u + l / 2, out), k = 1 / Math.hypot(out, drop), N = ax ? [s * drop * k, out * k, 0] : [0, out * k, s * drop * k], fl_ = (ax ? -s : s) < 0, Q = (p0, p1, p2, p3, n, ao) => fl_ ? B.quad(p1, p0, p3, p2, n, L_, m, ao) : B.quad(p0, p1, p2, p3, n, L_, m, ao); Q([e[0], y, e[1]], [g[0], y, g[1]], [b[0], y + drop, b[1]], [a[0], y + drop, a[1]], N, [1, 1, .8, .8]); const nv = ax ? [s, 0, 0] : [0, 0, s]; Q([e[0], y - .26, e[1]], [g[0], y - .26, g[1]], [g[0], y, g[1]], [e[0], y, e[1]], nv, [1, 1, 1, 1]); Q([a[0], y + drop, a[1]], [b[0], y + drop, b[1]], [g[0], y, g[1]], [e[0], y, e[1]], [0, -1, 0], [.45, .45, .6, .6]); };
    // posts, floor lines and a proper top
    const np = Math.max(2, Math.round(L / 7.5) + 1); for (let i = 0; i < np; i++) bx(-L / 2 + .3 + i * (L - .6) / (np - 1), y0, .11, .58, h - y0 - .3, .24, tr); for (let k = 1; k < fl; k += brick ? 1 : 2) bx(0, y0 + k * fh - .1, .07, L + .05, .2, .16, tr); bx(0, h - .52, .16, L + .4, .32, .36, tr); bx(0, h - .2, .27, L + .7, .24, .58, mix(tr, .3));
    if (!brick && L > 14 && r() < .55) { const c = r() < .5 ? tr : col; bx(0, h + .6, -.2, L * .34, 1.0, .4, c); bx(0, h + 1.6, -.2, L * .20, .62, .4, c); bx(0, h + 2.22, -.2, L * .08, .5, .4, c); if (r() < .18) bx(0, h + .72, .04, L * .28, .1, .08, n0, 6); }
    // canvas over the shop windows, in two or three pieces
    const na = L > 20 ? 3 : L > 11 ? 2 : 1, sl = (L - 1.2) / na; for (let i = 0; i < na; i++) if (r() < .86) slope(-L / 2 + .6 + sl * (i + .5), 3.28, sl - .5, 1.55, .72, i % 2 ? aw2 : aw, r() < .16 ? 30 : 37);
    // windows: flowers below, little awnings above, the odd air conditioner
    const nb = Math.max(1, Math.round(L / st[1])), bw = L / nb, ww = bw * st[2], hh = fh * st[3]; for (let k = 0; k < fl; k++) for (let i = 0; i < nb; i++) { const u = -L / 2 + (i + .5) * bw, sill = y0 + k * fh + fh / 2 - hh / 2; if (boxes && k < 3 && r() < (k ? .34 : .66)) { bx(u, sill - .30, .20, ww * .92, .22, .30, wood, 4, { nb: 1 }); bx(u, sill - .09, .20, ww * .88, .20, .34, '#ffffff', 31, { nb: 1 }); } else if (shade && k < 2 && r() < .8) slope(u, sill + hh - .12, ww + .3, .62, .46, aw2, 37); else if (r() < (brick ? .14 : .05)) { bx(u + ww * .2, sill, .26, .74, .5, .5, '#d5d8d6', 3); } }
    // a sign that sticks out into the street
    if (L > 10 && h > 9 && r() < .62) { const sd = r() < .5 ? -1 : 1, u = sd * (L / 2 - 1.1), H = Math.min(4.6, h - 6.2), y = 5.3, [t, nc] = pick(r, BLADE); bx(u, y, .92, .2, H, 1.15, '#1d1630'); for (const e of [.36, 1.48]) bx(u, y, e, .26, H, .07, nc, 6); bx(u, y + H, .92, .26, .07, 1.2, nc, 6); bx(u, y + .5, .2, .08, .08, .5, '#8d9498', 3); const p = P(u, .92); for (const q of [-1, 1]) C.sign(t, p[0] + (ax ? 0 : q * .13), y + H / 2, p[1] + (ax ? q * .13 : 0), .72, ax ? (q > 0 ? 0 : Math.PI) : q * Math.PI / 2, nc, { vert: 1, max: H - .5, dim: 1 }); C.light(...P(u, 2), 9, nc, .5); }
    // iron stairs down the front of old brick
    if (brick && fl > 1 && r() < .75) { const u = (r() - .5) * (L - 7), ir = '#22262b'; for (let k = 1; k < fl; k++) { const y = y0 + k * fh - .35; bx(u, y, .72, 3.6, .07, 1.25, ir, 3); bx(u, y + .07, 1.33, 3.6, .92, .05, ir, 18, { ao: .3 }); for (const e of [-1.8, 1.8]) bx(u + e, y + .07, .72, .05, .92, 1.2, ir, 18, { ao: .3 }); if (k > 1) for (let q = 0; q < 7; q++) bx(u - 1.3 + q * .4 * (k % 2 ? 1 : 1), y - fh + .2 + q * (fh - .1) / 7, 1.0, .34, .05, .5, ir, 3, { nb: 1 }); } }
    bx((r() < .5 ? -1 : 1) * (L / 2 - .75), .2, .12, .11, h - .8, .11, mix(col, -.3), 3, { nb: 1 });
    // a planting bed against the wall between the shop doors
    if (o.beds !== 0) for (let i = 0; i < 2; i++) if (r() < .5) { const u = (r() - .5) * (L - 5), p = P(u, .45); if (!C.way(p[0], p[1], 1.9)) { bx(u, .15, .42, 2.2, .42, .62, pick(r, ['#cfc6b5', '#8a5a38', '#3a4046']), 0); bx(u, .55, .42, 2.05, .34, .5, '#ffffff', 31, { nb: 1 }); } }
  });
}
