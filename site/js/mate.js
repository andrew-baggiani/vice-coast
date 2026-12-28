// The other half of the pair. Whichever of Cal and Wren you are not comes along on the jobs in Venice: stands in the scenes, runs after you,
// rides along, crosses from boat to boat with you, and shoots when it matters. Nothing hurts them; nothing quiets them either.
import { clamp, wrap } from './core.js'; import { G } from './state.js'; import { groundH, near, terrain, SEA } from './world.js'; import { LEADS } from './humans.js'; import { Foe } from './combat.js';
const tough = p => { p.blowUp = () => { }; p.pop = () => { }; p.blast = function (x, z) { const d = Math.hypot(this.x - x, this.z - z) || 1; this.hit((this.x - x) / d * 5, (this.z - z) / d * 5, 0); }; return p; };
class Ally extends Foe { // same skills as the people who shoot at you, other side
  constructor(x, z, who, gun) { super(x, z, { team: 'ally', gun, skill: .8, angry: 1, who, friend: 1 }); this.power = 1; }
  enemies() { return G.foes.filter(f => f.team != 'ally' && !f.gone && f.st != 'fuse' && Math.hypot(f.x - this.x, f.z - this.z) < 42); }
  alert() { }
}
export class Mate {
  constructor(M, id) { this.M = M; this.id = id; this.name = LEADS[id].n; this.p = null; this.out = null; this.mode = 'follow'; this.w = 0; M.items.push({ kill: () => this.kill() }); }
  get here() { return this.p && !this.p.dead && !this.p.gone ? this.p : null; }
  get riding() { return !!this.out; }
  dress(p) { p.p.obj.scale.setScalar(1); p.p.rest = LEADS[this.id].rest; p.a.stance = 'look'; p.a.sWalk = LEADS[this.id].f ? 'walkF' : 'walk'; p.name = this.name; return tough(p); }
  spot(r = 2.2) { // somewhere to stand near you, behind the camera if there is room
    const P = G.player, y = P.y; for (const q of [r, r + 1.5, r + 3.5]) for (const a of [2.6, -2.6, 3.14, 2, -2, 1.2, -1.2, 0]) { const h = P.h + a, x = P.x + Math.sin(h) * q, z = P.z + Math.cos(h) * q; if (terrain(x, z) < SEA + .1 && groundH(x, z, y + .5) < SEA + .5) continue; if (Math.abs(groundH(x, z, y + .5) - y) > .8 || near(x, z, .4).some(c => c.y1 > y + .5 && c.y0 < y + 1.6)) continue; return [x, z]; } return [P.x, P.z]; }
  come(x, z) { if (this.here) return this.p; const s = x === undefined ? this.spot() : [x, z], P = G.player; this.p = this.dress(new G.Ped(s[0], s[1], { who: this.id, st: 'follow', h: Math.atan2(P.x - s[0], P.z - s[1]), mission: 1, brave: 1, friend: 1 })); this.p.y = groundH(s[0], s[1], P.y + .5); this.p.t = 1e9; this.p.sync(); return this.p; }
  halt() { if (this.out) { this.out(); this.out = null; } this.held = 1; } go() { this.held = 0; if (this.here && !this.out) this.p.st = this.mode == 'follow' ? 'follow' : 'idle'; }
  stay(x, z, h = 0) { this.mode = 'stay'; if (this.out) { this.out(); this.out = null; } const p = this.come(); if (x !== undefined) { p.x = x; p.z = z; p.y = groundH(x, z, 3); p.h = h; } p.st = 'idle'; p.t = 1e9; p.sync(); } follow() { this.mode = 'follow'; this.go(); }
  leave() { this.halt(); this.held = 0; this.p?.kill(); this.p = null; this.mode = 'away'; } // off doing something else
  arm(gun = 'chatterbox') { const p = this.here; if (!p || p.foe) return; const x = p.x, z = p.z, h = p.h; if (this.out) { this.out(); this.out = null; } p.kill(); this.p = this.dress(new Ally(x, z, this.id, gun)); this.p.h = h; this.p.y = groundH(x, z, G.player.y + .5); } calm() { const p = this.here; if (!p?.foe) return; const x = p.x, z = p.z; p.kill(); this.p = null; this.come(x, z); this.mode = 'follow'; }
  near_() { const s = this.spot(), p = this.p; p.x = s[0]; p.z = s[1]; p.y = groundH(p.x, p.z, G.player.y + .5); p.vx = p.vz = p.vy = 0; p.sync(); }
  board(c) { const p = this.p; this.c = c; this.w = 0; p.a.tumble = 0; this.out = this.M.ride(p, c); }
  update(dt) {
    const p = this.here, P = G.player; if (!p || this.held) return; if (p.foe) { const h = P.h + 2.4; p.hx = P.x + Math.sin(h) * 2.6; p.hz = P.z + Math.cos(h) * 2.6; if (G.dist(p.x, p.z) > 34 || p.y < SEA - .2) this.near_(); return; } if (this.mode != 'follow') return;
    if (this.out) { if (P.car === this.c && P.st == 'drive' && !this.c.dead) return; if (G.boats?.hop) return; const was = this.c; this.out(); this.out = null; if (P.st == 'drive' && P.car) return this.board(P.car); if (was.S.boat && groundH(p.x, p.z, 2) < SEA) this.near_(); p.st = 'follow'; return; }
    if (P.st == 'swim' || P.st == 'pop' || G.down) { if (p.st == 'follow') { p.st = 'idle'; p.t = 1e9; } return; } if (p.st != 'fly' && p.st != 'down') p.st = 'follow';
    const c = P.st == 'drive' ? P.car : null, d = G.dist(p.x, p.z); if (c) { this.w += dt; if (d < c.len / 2 + 1.9 && c.speed < 5 || this.w > (d < 14 ? 3.5 : 1.2)) this.board(c); return; } this.w = 0; if (d > 24 || terrain(p.x, p.z) < SEA - .3 && p.y < SEA - .1) this.near_(); }
  kill() { if (this.out) { this.out(); this.out = null; } const p = this.here; if (p) { p.o.mission = 0; if (p.foe) p.kill(); else { p.st = 'idle'; p.t = 1e9; const f = () => { if (p.dead) return; const e = G.dist(p.x, p.z), v = new G.THREE.Vector3(p.x, p.y + 1, p.z).project(G.cam); if (e > 40 || e > 7 && (v.z > 1 || Math.abs(v.x) > 1.15) || G.mission) p.kill(); else setTimeout(f, 700); }; p.o.mission = 1; setTimeout(f, 5000); } } this.p = null; } // stays about until you look away
}
