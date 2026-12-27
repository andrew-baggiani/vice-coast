// Recorded sound effects. Every sound was made in ElevenLabs, chosen by gen/sound/pick.py and packed by gen/sound/pack.py into js/sfx/<bank>.js.
// Banks load in the background once the game is running. play() and hold() answer 0 until a sound is there, and audio.js then uses its old computer-made version.
import { G } from './state.js'; import { clamp } from './core.js';
const BANKS = ['guns', 'moves', 'cars', 'engines', 'places', 'people', 'air'], EARLY = ['guns', 'moves', 'cars'], PAD = .12, SPEED = 343; // PAD: see loop() in pack.py. SPEED: of sound, metres a second
const R = {}, live = [], loops = new Map(); let C, OUT, K;
const rnd = (a = 1) => (Math.random() * 2 - 1) * a, wait = t => new Promise(r => setTimeout(r, t));
const bytes = b => { const s = atob(b), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u.buffer; };
const decode = b => new Promise(ok => { const go = (c, next) => { try { const p = c.decodeAudioData(bytes(b), ok, next); p?.then?.(ok, next); } catch (e) { next(); } }; go(K, () => go(C, () => ok(null))); });
export const sfx = {
  R, live, loops, banks: 0, bad: [],
  start(ctx, out) { // K decodes at a lower rate than the speakers use, which halves the memory
    if (C) return; C = ctx; OUT = out; const small = (navigator.deviceMemory || 8) <= 4; try { K = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, small ? 24000 : 32000); } catch (e) { K = C; } this.load();
  },
  async load() {
    for (const b of BANKS) { const D = await import(`./sfx/${b}.js`).then(m => m.default, () => null); if (!D) { this.bad.push(b); continue; } for (const n in D) { const v = D[n], L = !Array.isArray(v); R[n] = { src: L ? [v.d] : v, buf: [], last: -1, at: -9, p: v.p, hz: v.hz }; } this.banks++; if (EARLY.includes(b)) for (const n in D) await this.warm(n); await wait(30); }
    this.done = 1;
  },
  has(n) { return !!R[n]; },
  warm(n) { const r = R[n]; if (!r) return Promise.resolve(); return r.job ||= (async () => { for (let i = 0; i < r.src.length; i++) { const b = await decode(r.src[i]); if (b) r.buf.push(b); else this.bad.push(n); r.src[i] = null; } r.ok = 1; })(); },
  // how something at x,z sounds from where the camera is: g loudness, pan left/right, lp dullness with distance, t delay
  ear(x, z, ref = 12, d) { const p = G.cam?.position; if (!p) return { g: 1, pan: 0, lp: 0, t: 0, d: 0 }; const dx = x - p.x, dz = z - p.z; d = d ?? Math.hypot(dx, dz, p.y > 30 ? p.y - 6 : 0); return { d, g: 1 / (1 + (d / ref) ** 1.7), pan: -Math.sin(Math.atan2(dx, dz) - (G.camc?.yaw || 0)) * clamp(d / 5) * .75, lp: d > 16 ? 17000 * Math.exp(-d / 75) + 500 : 0, t: d > 25 ? d / SPEED : 0 }; },
  // one sound. v loudness, r speed and pitch, jit random pitch, at delay, x/z where (ref = distance at which it has dropped to half), gap = shortest time between two
  play(n, v = 1, o = {}) {
    const r = R[n]; if (!r || !C || C.state != 'running') return 0; const now = C.currentTime; if (now - r.at < (o.gap ?? .035)) return 1; let { pan = 0, lp = 0, at = 0 } = o;
    if (o.x !== undefined) { const e = this.ear(o.x, o.z, o.ref, o.d); v *= e.g; pan = e.pan; if (e.lp) lp = lp ? Math.min(lp, e.lp) : e.lp; at += e.t * (o.travel ?? 1); }
    if (v < .012) return 1; if (!r.buf.length) { const t0 = now; this.warm(n).then(() => { if (r.buf.length && C.currentTime - t0 < .35) this.fire(r, v, o.r, o.jit, pan, lp, Math.max(0, at - C.currentTime + t0)); }); r.at = now; return 1; }
    r.at = now; this.fire(r, v, o.r, o.jit, pan, lp, at, o.to); return 1;
  },
  fire(r, v, rate = 1, jit = .05, pan, lp, at, to) {
    if (G.kc || G.slow > 0) rate *= .7; // slow motion sounds slow too
    if (live.length > 42) { let k = 0; for (let i = 1; i < live.length; i++) if (live[i].v < live[k].v) k = i; if (live[k].v > v) return; const q = live.splice(k, 1)[0]; try { q.g.gain.setTargetAtTime(0, C.currentTime, .015); q.s.stop(C.currentTime + .08); } catch (e) { } }
    let i = Math.random() * r.buf.length | 0; if (i == r.last && r.buf.length > 1) i = (i + 1) % r.buf.length; r.last = i; const s = C.createBufferSource(), g = C.createGain(), q = { s, g, v }; s.buffer = r.buf[i]; s.playbackRate.value = clamp(rate * (1 + rnd(jit)), .3, 4); g.gain.value = v; let e = s;
    if (lp && lp < 15000) { const f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = lp; f.Q.value = .4; e.connect(f); e = f; } e.connect(g); e = g; if (pan && C.createStereoPanner) { const p = C.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); e.connect(p); e = p; } e.connect(to || OUT); live.push(q); s.onended = () => { const k = live.indexOf(q); if (k >= 0) live.splice(k, 1); e.disconnect(); }; s.start(C.currentTime + at);
  },
  // a sound that goes on for as long as you call this every frame, and fades out by itself when you stop. id = when the same loop is needed in more than one place
  hold(n, v, o = {}) {
    if (!R[n]) return 0; const id = o.id || n; let { r = 1, pan = 0, lp = 0 } = o, L = loops.get(id);
    if (o.x !== undefined) { const e = this.ear(o.x, o.z, o.ref, o.d); v *= e.g; pan = e.pan; if (e.lp) lp = lp ? Math.min(lp, e.lp) : e.lp; }
    if (v < .002) { if (L) { L.f = G.fr; L.set(0, r, pan, lp, o.tc); if (!L.s) loops.delete(id); } return 1; } // silent on purpose
    if (!L) loops.set(id, L = new Loop(n, o.wide, o.to)); L.f = G.fr; L.set(v, r, pan, lp, o.tc); return L.s ? 1 : 0; // 0: still being unpacked
  },
  tick() { for (const [k, L] of loops) if ((G.fr || 0) - L.f > 2) { L.set(0, 0, 0, 0, .12); if (!L.s) loops.delete(k); } }, // after everything has had its say this frame
  quiet() { for (const L of loops.values()) if (!L.wide) L.set(0, 0, 0, 0, .08); } // menus and photos: engines and sirens stop, the sea does not
};
class Loop {
  constructor(n, wide, to) { this.n = n; this.wide = wide; this.to = to; this.f = 0; this.v = this.r = this.p = this.l = -1; this.idle = 0; }
  open() { // wide = the same loop twice, half a turn apart, left and right: broad stereo from one small recording
    const r = R[this.n]; if (!r) return 0; if (!r.buf.length) { sfx.warm(this.n); return 0; } const b = r.buf[0], P = r.p; this.g = C.createGain(); this.g.gain.value = 0; this.fl = C.createBiquadFilter(); this.fl.type = 'lowpass'; this.fl.frequency.value = 18000; this.fl.Q.value = .3; this.fl.connect(this.g); this.pn = C.createStereoPanner ? C.createStereoPanner() : C.createGain(); this.g.connect(this.pn); this.pn.connect(this.to || OUT); const at = Math.random() * P;
    this.s = (this.wide ? [-.8, .8] : [0]).map((side, i) => { const s = C.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + P; if (side && C.createStereoPanner) { const p = C.createStereoPanner(); p.pan.value = side; s.connect(p); p.connect(this.fl); } else s.connect(this.fl); s.start(0, PAD + (at + i * P * .47) % P); return s; }); this.v = this.r = this.p = this.l = -1; return 1;
  }
  set(v, r, p, l, tc = .06) {
    if (v < .0015) v = 0; if (!this.s) { if (!v || !this.open()) return; } const t = C.currentTime, near = (a, b, k) => Math.abs(a - b) <= k * Math.abs(b) + 1e-5; if (!near(v, this.v, .015)) { this.g.gain.setTargetAtTime(v, t, tc); this.v = v; } if (v) { if (!near(r, this.r, .003)) { for (const s of this.s) s.playbackRate.setTargetAtTime(r, t, tc * .7); this.r = r; } l = l || 18000; if (!near(l, this.l, .03)) { this.fl.frequency.setTargetAtTime(Math.min(l, 18000), t, tc); this.l = l; } if (this.pn.pan && Math.abs(p - this.p) > .015) { this.pn.pan.setTargetAtTime(clamp(p, -1, 1), t, tc); this.p = p; } this.idle = 0; } else if (++this.idle > 40) this.close();
  }
  close() { for (const s of this.s || []) try { s.stop(); } catch (e) { } this.pn?.disconnect(); this.s = null; }
}
// ---- engines. Each has a few loops recorded at different revs. F is how often the engine fires each second: idle and flat out below, straight line in between.
// The two loops nearest to F are mixed and both are tuned to F, so there is no jump when one takes over from the other.
const MOTOR = { v8: ['v8', 41, 300], super: ['v8', 48, 410], i4: ['i4', 24, 215], diesel: ['diesel', 35, 172], moto: ['moto', 38, 380], boat: ['boat', 36, 190] }, KIND = { marlin: 'super', brawler: 'v8', calypso: 'i4', gator: 'diesel', manatee: 'diesel', wasp: 'moto', barracuda: 'boat' };
export const motorOf = c => c.cop ? 'v8' : KIND[c.kind] || 'i4';
export function motor(id, k, n, gas, v, o = {}) { // n: 0 idle, 1 flat out
  const [set, lo, hi] = MOTOR[k] || MOTOR.i4; if (!R[set + 0]) return 0; const F = (lo + clamp(n, 0, 1.08) * (hi - lo)) * (o.dop || 1), L = []; for (let i = 0; R[set + i]; i++) L.push([set + i, R[set + i].hz]); let ok = 1; let j = 0; while (j < L.length - 2 && F > L[j + 1][1]) j++; const t = clamp((Math.log(F / L[j][1]) / Math.log(L[j + 1][1] / L[j][1]) - .22) / .56), w = [Math.cos(t * Math.PI / 2), Math.sin(t * Math.PI / 2)];
  const lp = (1100 + 2600 * n + 10500 * gas * (.35 + .65 * n)) * (o.muf || 1); for (let i = 0; i < 2; i++) { const [m, f] = L[j + i]; if (w[i] > .03 || loops.has(id + m)) ok = sfx.hold(m, v * w[i] * (.42 + .58 * gas), { id: id + m, r: clamp(F / f, .4, 2.7), pan: o.pan, lp: o.lp ? Math.min(lp, o.lp) : lp, tc: .035 }) && ok; else sfx.warm(m); } return ok;
}
