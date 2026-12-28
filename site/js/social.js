// Street life. Everybody out there is somebody: a name, a voice, a temper, and a memory of how you treated them.
// Walk up to anyone and two choices appear (greet or taunt, calm down or provoke, rob or let go). There is no menu and nothing stops: you talk as you walk.
// What happens next depends on who they are, what you did before, what is in your hand and who is with them.
// Words: lines.js. Recordings: js/voice/st_<who>.js. Movement: clips.js. A person busy with you is in state 'soc' and p.so says how; drive() moves them.
import { U, clamp, damp, wrap, sstep, pick, rng } from './core.js';
import { G, on } from './state.js'; import { FOLKS, LEADS, NAMES, MIX } from './lines.js'; import { vkey, lip } from './story.js'; import { Foe, GUNS } from './combat.js'; import { groundH, near, touch, rayBlock } from './world.js'; import { VENICE } from './place.js'; import { Audio } from './audio.js';
const R = () => Math.random(), SHY = 0, EASY = 1, PROUD = 2, HOT = 3, PACK = 4, ALIKE = { cop1: 'bouncer', cop2: 'office', pelican: 'street' }, BUSY = { fly: 1, down: 1, ko: 1, fuse: 1, act: 1, ride: 1, swim: 1, pop: 1 }, CROSS = { tense: 1, square: 1, fight: 1 };
const VO = {}, job = {}, last = {}, voice = w => { if (VO[w]) return VO[w]; job[w] ||= import(`./voice/st_${w}.js`).then(m => VO[w] = m.default, () => VO[w] = {}); return null; };
// nobody says good morning at night or enjoys the sun in the rain
const fits = t => { const h = G.R?.time ?? 12, dull = U.uNight.value > .5 || U.uRain.value > .3; return !(/\bmorn|nine a\.m|coffee kicked/i.test(t) && (h < 5 || h > 11.5) || /afternoon/i.test(t) && (h < 12 || h > 18) || /\bevening|quiet night/i.test(t) && h > 5 && h < 17 || dull && /sun’s out|sunshine|gorgeous out|beautiful day|water’s perfect|great day|hot one|in my light|blocking the sun/i.test(t)); };
const line = (T, w, c) => { let L = T[w]?.[c]; if (!L) return ''; const F = L.filter(fits); if (F.length) L = F; const k = w + c; let i = R() * L.length | 0; if (L.length > 1 && i == last[k]) i = (i + 1) % L.length; last[k] = i; return L[i]; };
const at = (p, q) => Math.atan2(q.x - p.x, q.z - p.z), gap = (p, q) => Math.hypot(q.x - p.x, q.z - p.z), wt = (r, W) => { let s = r * W.reduce((a, b) => a + b, 0); for (let i = 0; i < W.length; i++) if ((s -= W[i]) < 0) return i; return 1; };
const clear = (a, b) => { const dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz) || 1; return rayBlock(a.x, a.y + 1.5, a.z, dx / d, 0, dz / d, d) > d - .5; };

export class Social {
  constructor(sv) { // sv: the people you know, from the save: [id, who, dye, name, temper, like, x, z]
    this.mem = new Map(); for (const m of sv || []) this.mem.set(m[0], m); this.timers = []; this.live = []; this.t = this.t2 = 0; this.q = null; this.cool = 0; this.n = 0; this.busy = 0; this.tip = 0;
    on('popped', (p, by) => { if (p.soul && by === G.player) { p.soul.like = -1; this.remember(p); } });
  }
  after(s, f) { this.timers.push([G.t + s, f]); }

  // ---- who they are
  soul(p) {
    if (p.soul) return p.soul; const w = p.p.who, k = FOLKS[w] ? w : ALIKE[w] || (p.p.sex == 'f' ? 'jogger' : 'worker'), m = p.sid && this.mem.get(p.sid), r = p.sid ? rng([...p.sid].reduce((h, c) => h * 31 + c.charCodeAt(0) | 0, 7) >>> 0 || 1) : R;
    const s = p.soul = { w: k, name: m ? m[3] : pick(r, NAMES[k] || ['Friend']), temper: m ? m[4] : wt(r(), MIX[k] || [2, 5, 2, 1, 0]), like: m ? m[5] : 0, met: m ? 1 : 0, hi: 0, step: 0, heat: 0, calm: 0, pit: .97 + r() * .06 }; if (m) p.known = 1; return s;
  }
  remember(p) { const s = p.soul; if (!s || p.o.mission || p.o.role && p.o.role != 'town') return; p.sid ||= 'r' + (Date.now() % 1e9).toString(36) + (++this.n); s.met = 1; this.mem.delete(p.sid); this.mem.set(p.sid, [p.sid, p.p.who, p.p.dye || 0, s.name, s.temper, Math.round(s.like * 100) / 100, Math.round(p.x), Math.round(p.z)]); while (this.mem.size > 48) { let b = null, v = 9; for (const m of this.mem.values()) { const q = Math.abs(m[5]); if (q < v) { v = q; b = m[0]; } } this.mem.delete(b); } }
  like(p, k) { const s = this.soul(p); s.like = clamp(s.like + k, -1, 1); if (Math.abs(s.like) > .12) this.remember(p); }
  pack() { return [...this.mem.values()]; }
  note() { // for the pause page: who thinks what of you
    const L = [...this.mem.values()].reverse(), a = L.filter(m => m[5] >= .2).map(m => m[3]), b = L.filter(m => m[5] <= -.25).map(m => m[3]), list = N => N.slice(0, 6).join(', ') + (N.length > 6 ? ` and ${N.length - 6} more` : ''); return a.length || b.length ? 'People remember you.' + (a.length ? ' Glad to see you: ' + list(a) + '.' : '') + (b.length ? ' Holding a grudge: ' + list(b) + '.' : '') : ''; }
  again(x, z) { // somebody you have met round here comes by again
    if (!this.mem.size || R() > .3) return null; const L = []; for (const m of this.mem.values()) if (Math.hypot(m[6] - x, m[7] - z) < 190 && Math.abs(m[5]) > .2 && !(m.gone > G.t) && !G.peds.some(p => p.sid == m[0])) L.push(m); if (!L.length) return null; const m = pick(R, L); m.gone = G.t + 45; return { sid: m[0], who: m[1], dye: m[2] };
  }
  friend(p) { const ok = q => q && !q.dead && !q.gone && q !== p && gap(p, q) < 5 ? q : null; return ok(p.bud) || ok(p.mate) || ok(p.seat?.mate) || G.peds.find(q => q.mate === p && ok(q)) || null; }

  // ---- talking. c is an occasion in lines.js, or the words themselves
  say(p, c, o = {}) {
    if (p.dead || p.gone) return 0; const d = G.dist(p.x, p.z); if (d > (o.far || 22) || !o.now && (p.sT || 0) > G.t) return 0; const s = this.soul(p), own = FOLKS[s.w]?.[c], t = own ? line(FOLKS, s.w, c) : / /.test(c) ? c : ''; if (!t) return 0;
    this.live = this.live.filter(l => l.end > G.t && !l.p.dead); if (!o.now && this.live.length > (o.soft ? 1 : 3)) return 0; const dur = .45 + t.length * .055, l = { p, end: G.t + dur }; if (p === this.wi || CROSS[p.so?.k] && d < 4) { if (p !== this.wi && !(this.wiT > G.t)) this.wi = p; if (p === this.wi) this.wiT = Math.max(this.wiT || 0, G.t + dur + 1.6); } this.live.push(l); p.sT = G.t + dur + .4; p.mouth = G.t + dur;
    const V = voice(s.w), b = own && V?.[vkey(s.w, t)]; if (b && d < 20) Audio.say(b, p, { r: s.pit, v: o.v }).then(v => { if (!v || p.dead) return; l.end = p.mouth = G.t + v.dur; p.sT = l.end + .4; if (G.dist(p.x, p.z) < 14) p.p.lip = lip(t, v.dur); }); else { Audio.person(p, /mad|fight|nope|you|back/.test(c) ? 'mad' : c == 'help' ? 'run' : 'chat'); if (d < 12) p.p.lip = lip(t, dur); }
    if (d < (o.soft ? 5.5 : 9) || o.now && d < 16) G.ui.heard(s.met || s.hi ? s.name : '', t, dur + .7, p); return dur;
  }
  me(c) { const P = G.player, w = LEADS[P.hero.who] ? P.hero.who : 'miko', t = line(LEADS, w, c); if (!t) return .8; const dur = .4 + t.length * .055, V = voice(w), b = V?.[vkey(w, t)], n = G.lead?.name || 'Miko'; P.hero.lip = lip(t, dur); if (b) Audio.say(b, P, { ref: 16, v: 1.1 }).then(v => { if (v) P.hero.lip = lip(t, v.dur); }); else Audio.person({ x: P.x, z: P.z, pitch: .5, p: { sex: w == 'wren' ? 'f' : 'm' } }, c == 'taunt' || c == 'dare' ? 'mad' : 'hey'); G.ui.heard(n, t, dur + .6, P, 1); this.talking = G.t + dur; return dur; }
  move(a, k, o = {}) { return a.play(k, { fade: .22, out: .35, mask: a.v > .35 ? 'up' : 'full', hand: /dare|fuss|shoo|calm|shrug/.test(k) ? 'open' : 'easy', id: 'mv', ...o }); }

  // ---- the two choices
  aimed() { const q = G.player.aiming && G.arsenal?.lock; return q && q.p && !q.foe && !q.room && !q.o?.mission ? q : null; }
  armed() { const A = G.arsenal; return !!A?.out && !GUNS[A.cur].melee; }
  duel() { for (const p of G.peds) if (p.st == 'soc' && p.so.k == 'fight' && !p.dead) return p; return null; }
  grab() { return !!this.q && G.player.st == 'foot' && !this.aimed(); } // holding the aim button near somebody, with empty hands, turns to them instead of drawing
  open(p) { return !(p.gone || p.dead || p.foe || p.o.giver || p.o.mission || p.room?.hold || BUSY[p.st] || p.st == 'flee' && p.fv > 3.4 || p.st == 'cower'); }
  focus() {
    const P = G.player, car = P.st == 'drive' && P.car.speed < 2 && !P.car.S.heli && !P.car.S.boat; if (G.mission || G.cine || P.busy || P.st != 'foot' && !car || G.heat > .3 && !this.aimed()) return null; const q = this.aimed(); if (q) return gap(P, q) < 10 ? q : null; if (this.hold && this.open(this.hold) && gap(P, this.hold) < 7) return this.hold; let b = null, m = 1.25; const cy = G.camc.yaw;
    for (const p of G.peds) { const d = gap(P, p); if (d > (p === this.q ? 6.4 : 5) || Math.abs(p.y - P.y) > 1.3 || !this.open(p)) continue; const h = at(P, p), a = car ? .5 : Math.min(Math.abs(wrap(h - P.h)), Math.abs(wrap(h - cy)) + .1); if (d > 1.5 && a > .95) continue; const s = d / 5 + a * .55 - (p === this.q ? .22 : 0) - (p.st == 'soc' ? .3 : 0) - (CROSS[p.so?.k] ? .4 : 0); if (s < m && clear(P, p)) { m = s; b = p; } } return b;
  }
  options(p) { const s = this.soul(p), k = p.so?.k; if (this.aimed() === p) return [['Rob', 'rob'], ['Let go', 'free']]; if (k == 'fan') return p.so.sel ? [['', ''], ['', '']] : [['Take a selfie', 'sure'], ['No pictures', 'nopic']]; if (CROSS[k]) return [['Calm down', 'calm'], ['Provoke', 'dare']]; if (s.hi > G.t && !G.player.car) return [s.step % 3 == 1 ? ['Chat', 'chat'] : s.step % 3 == 2 ? ['Compliment', 'nice'] : ['Say goodbye', 'go'], ['Taunt', 'taunt']]; return [['Greet', 'hi'], ['Taunt', 'taunt']]; }
  offer() { const p = this.q; if (!p || !this.open(p) || p.so?.sel) return null; const [a, b] = this.options(p), s = p.soul, go = k => () => this.act(p, k); return { p, t: a[0], s: s.met || s.hi ? s.name : '', f: go(a[1]), alt: { t: b[0], f: go(b[1]) } }; }
  act(p, k) { // you do something to somebody
    if (this.cool > G.t || !this.open(p)) return; const P = G.player, a = P.a, s = this.soul(p), d = gap(P, p), H = P.hero; const dur = this.me(k); this.cool = G.t + Math.min(dur, 1.1); this.wi = p; this.wiT = G.t + 4.5; if (P.v < 1.2 && !P.aiming && !P.car) this.face = { h: at(P, p), t: G.t + .7 }; p.gl = G.t + 4; p.ln = 0;
    if (P.car) H.express(k == 'taunt' || k == 'dare' ? 'smug' : 'smile', 1, 2); else if (k == 'hi') { if (d > 2.4) P.wv = 1.5; else a.play('yes', { mask: 'up', speed: 1.5, end: 1.6, fade: .15 }); H.express('smile', .9, 1.8); } else if (k == 'chat') { H.express('smile', .5, 1.6); if (P.v < .4) this.move(a, 'calm', { mask: 'up' }); } else if (k == 'nice') { H.express('smile', 1, 2); a.play('yes', { mask: 'up', speed: 1.3, end: 1.8 }); } else if (k == 'sure') H.express('smile', 1, 3); else if (k == 'nopic') { H.express('smug', .6, 1.6); this.move(a, 'shoo', { mask: 'up' }); } else if (k == 'go') P.wv = 1.4; else if (k == 'taunt') { H.express('smug', 1, 2); this.move(a, pick(R, ['shoo', 'dare', 'shrug']), { mask: 'up' }); } else if (k == 'dare') { H.express('angry', .9, 2); this.move(a, pick(R, ['dare', 'fuss']), { mask: a.v > .3 ? 'up' : 'full' }); } else if (k == 'calm') { H.express('surprise', .5, 1.4); this.move(a, 'calm', { mask: 'up' }); } else if (k == 'rob') H.express('angry', .7, 1.5);
    this.after(Math.max(.35, dur * .72), () => { if (!p.dead && !p.gone && (this.open(p) || p.st == 'soc')) this['on_' + k]?.(p, s); }); G.tips?.seen.add('people');
  }

  // ---- how they take it
  on_hi(p, s) {
    s.hi = G.t + 22; s.step = 1; if (s.like <= -.45) return this.grudge(p); const T = s.temper, warm = s.like > .35 || R() < [.75, .96, .6, .5, .42][T]; this.like(p, warm ? .07 : 0); if (!warm) { this.say(p, 'cold', { now: 1 }); p.p.express('smug', .4, 1.5); s.hi = G.t + 8; return; }
    this.say(p, s.like > .35 && s.met ? 'pal' : 'hi', { now: 1 }); p.p.express('smile', T == SHY ? .5 : 1, 2.2); if (gap(p, G.player) > 2.2 || R() < .4) p.wv = 1.5; else p.a.play('yes', { mask: 'up', speed: 1.4, end: 1.7 }); if (p.st != 'sit' && (T != PACK || s.like > .2) && R() < (T == SHY ? .55 : .85)) this.take(p, 'face', { T: 5 });
  }
  on_chat(p, s) {
    s.hi = G.t + 22; s.step++; if (p.st != 'sit') this.take(p, 'face', { T: 8 }); const dur = this.say(p, 'chat', { now: 1 }) || 2; this.like(p, .1); if (p.st != 'sit') this.move(p.a, pick(R, ['talkA', 'talkB', 'talk']), { mask: 'up', at: R() * 2, end: 1e9, loop: 1, id: 'tk' }); this.after(dur, () => { p.a.halt('tk'); if (p.dead || G.dist(p.x, p.z) > 7) return; G.player.a.play('yes', { mask: 'up', speed: 1.3, end: 1.7 }); if (this.tip < G.t && R() < .3 + s.like * .5) this.hint(p); else if (R() < .3) { this.move(p.a, 'laugh', { mask: 'up' }); p.p.express('smile', 1, 2); } });
  }
  hint(p) { // people who like you know things: the nearest postcard or shark tooth goes on your map
    let b = null, m = 600; if (G.way) return; if (VENICE) b = G.things?.near(G.player); else for (const c of G.missions?.cards || []) { const d = G.dist(c.position.x, c.position.z); if (c.visible && d > 12 && d < m) { m = d; b = [c.position.x, c.position.z]; } } if (!b) return; this.tip = G.t + 150; this.after(.4, () => { if (p.dead) return; const dur = this.say(p, 'tip', { now: 1 }); this.move(p.a, 'show', { mask: 'up', speed: 1.4, end: 3 }); this.after(dur || 1, () => { G.way = b; G.ui.toast(this.soul(p).name + ' marked your map', VENICE ? 'Follow the blue line to a shark tooth' : 'Follow the blue line to a postcard'); }); });
  }
  on_nice(p, s) { s.hi = G.t + 22; s.step++; if (s.like < -.45 || s.temper == HOT && R() < .3) { this.say(p, 'cold', { now: 1 }); return this.like(p, .05); } this.like(p, .22); if (p.st != 'sit') this.take(p, 'face', { T: 5 }); this.say(p, 'nice', { now: 1 }); p.p.express('smile', 1.1, 2.6); this.after(.5, () => { if (!p.dead && p.st != 'sit') this.move(p.a, R() < .5 ? 'laugh' : 'shrug', { mask: 'up' }); }); }
  on_go(p, s) { s.hi = 0; s.step = 0; p.wv = 1.4; p.p.express('smile', .8, 1.6); if (p.st == 'soc') this.after(1, () => this.done(p)); }
  on_taunt(p, s) {
    const T = s.temper; s.hi = 0; s.step = 0; this.like(p, -.3); s.heat += [.25, .4, .7, 1, .7][T]; const pal = this.friend(p); p.stand?.(); if (T == SHY) { p.p.express('sad', 1, 3); this.say(p, R() < .6 ? 'hurt' : 'help', { now: 1 }); this.after(.7, () => this.leave(p, 2.3, 7)); }
    else if (T == EASY && s.heat < .7) { this.say(p, 'hurt', { now: 1 }); p.p.express('sad', .8, 2.4); this.take(p, 'face', { T: 2.6, then: 'leave' }); this.move(p.a, 'shrug', { mask: 'up' }); } else { this.say(p, 'mad', { now: 1 }); this.cross(p); } if (pal && this.open(pal)) this.after(1.5, () => this.backup(pal, p)); G.player.hero.express('smug', .8, 2);
  }
  on_calm(p, s) { s.calm++; const T = s.temper, ok = R() < clamp([1, .92, .62, .4, .55][T] + s.calm * .16 - (s.heat > 1.6 ? .22 : 0) + (s.like > 0 ? .1 : 0), .12, 1); if (!ok) { this.say(p, 'nope', { now: 1 }); p.p.express('angry', 1, 2); this.move(p.a, 'fuss', { mask: 'up' }); if (p.so) p.so.fuse = Math.min(p.so.fuse || 4, 4); return; } this.say(p, 'ok', { now: 1 }); s.heat = Math.max(0, s.heat - .8); this.like(p, .12); p.p.express('calm'); p.a.halt('gd'); this.take(p, 'face', { T: 1.8, then: 'leave' }); this.move(p.a, 'shrug', { mask: 'up' }); for (const q of G.peds) if (q !== p && q.st == 'soc' && CROSS[q.so.k] && gap(p, q) < 8) this.after(.8, () => this.done(q)); }
  on_dare(p, s) { const T = s.temper; s.heat += .7; this.like(p, -.25); p.p.express('angry', 1, 3); if (T == SHY) { this.say(p, 'help', { now: 1 }); return this.flee(p); } if (T == EASY && R() < .55) { this.say(p, 'hurt', { now: 1 }); this.leave(p, 2.2, 7); if (R() < .4) this.after(2.5, () => { if (!p.dead && !G.mission) G.police.crime(.2, 'Someone’s being a menace'); }); return; } if (T == PACK && s.heat > 1.2) return this.draw(p); this.square(p); }
  on_sure(p, s) { s.hi = 0; if (p.so?.k == 'fan') G.gull.selfie(p); }
  on_nopic(p, s) { s.hi = 0; this.like(p, -.05); p.p.express('sad', 1, 3); this.move(p.a, 'shrug', { mask: 'up' }); this.after(1.2, () => { if (!p.dead && p.so?.k == 'fan') this.leave(p, 1.5, 6); }); }
  on_free(p, s) { this.say(p, 'ok', { now: 1 }) || this.say(p, 'help', { now: 1 }); this.like(p, s.like < 0 ? .1 : -.1); G.arsenal.hot = 0; G.player.hero.express('calm'); this.flee(p, 3.4); }
  on_rob(p, s) {
    const T = s.temper, q = p.so || {}; if (q.robbed) return void this.say(p, 'help', { now: 1 }); if (this.aimed() !== p) return; if (!q.dared && R() < [0, .03, .12, .4, .35][T]) { q.dared = 1; this.say(p, 'nope', { now: 1 }); p.p.express('angry', 1, 2); this.like(p, -.3); if (T == PACK && R() < .6) this.after(1.1, () => { if (!p.dead) this.draw(p); }); return; }
    this.say(p, 'rob', { now: 1 }); p.p.express('scared', 1, 5); q.robbed = 1; q.give = G.t + 1.9; this.like(p, -1); this.after(.55, () => { if (p.dead || p.st != 'soc') return; p.a.play('give', { mask: 'up', fade: .15, speed: 2, end: 3.2, out: .3 }); }); this.after(1.5, () => { if (p.dead || p.st != 'soc') return; const n = Math.round({ suit: 130, night: 70, holiday: 60, tourist: 60, student: 9, surfer: 8, runner: 5, jogger: 6 }[s.w] || 34) + (R() * 22 | 0); G.money += n; Audio.coin(); G.ui.toast(s.met || s.hi ? `${s.name}’s wallet` : 'A stranger’s wallet', `+$${n}`); }); this.after(.9, () => { if (!p.dead) G.gull.shoot('mug', p); }); if (!G.mission) this.after(2.2, () => G.police.crime(.5, 'Mugging reported'));
  }

  // ---- what they do about it
  rest(p) { const a = p.a; for (const k of ['gd', 'mv', 'tk']) a.halt(k); a.hands = 'relax'; if (p.stn) { a.stance = p.stn; p.stn = null; } }
  take(p, k, o = {}) { if (p.dead || p.gone || BUSY[p.st]) return null; if (p.room) { k = 'face'; o = { T: 5 }; } // whoever is behind a counter stays there
    if (p.st != 'soc') { p.act?.(); p.stand?.(); p.so0 = p.st == 'cross' ? 'walk' : p.st; p.a.halt('cower'); p.a.up = 0; } else if (p.so.k != k && !(k == 'fight' || k == 'square')) { this.rest(p); p.a.phone = 0; } p.a.halt('tk'); p.st = 'soc'; p.md = 0; p.tv = 0; p.th = p.h; return p.so = { k, t: 0, ...o }; }
  done(p) { if (!p.so && p.st != 'soc') return; const a = p.a; this.rest(p); a.phone = 0; a.strafe = 0; a.dir = 1; a.up = 0; p.md = 0; p.so = null; if (p.st != 'soc') return; const b = p.bud; if (p.so0 == 'chat' && b && !b.dead && gap(p, b) < 2.4) { p.st = 'chat'; p.face = at(p, b); } else { p.st = p.loop ? 'walk' : 'idle'; p.t = 2 + R() * 4; } }
  leave(p, v = 2.1, T = 6) { if (p.dead || BUSY[p.st]) return; this.done(p); if (p.room) return; p.act?.(); p.stand?.(); p.st = 'flee'; p.t = T; p.fv = v; p.h = at(G.player, p) + (R() - .5) * .7; }
  flee(p, v) { if (p.dead) return; this.done(p); p.o.brave = 0; p.scare(G.player.x, G.player.z, v ? v / 5.3 : 1); }
  cross(p) { const T = this.soul(p).temper; this.take(p, 'tense', { fuse: [4, 5.5, 8, 4.5, 7][T] + R() * 2, g: 1.4 }); p.p.express('angry', 1, 3); this.move(p.a, pick(R, ['fuss', 'dare'])); }
  backup(q, p) { const T = this.soul(q).temper; if (q.st == 'soc' && CROSS[q.so.k] || !CROSS[p.so?.k] && p.st != 'ko') return; if (T == SHY) return; this.say(q, 'back', { now: 1 }); q.p.express('angry', 1, 2.5); if (T == EASY && p.st != 'ko') this.take(q, 'face', { T: 4 }); else { this.take(q, 'tense', { fuse: 7 + R() * 3, g: 2 }); this.soul(q).heat += .4; } }
  grudge(p) { const s = this.soul(p), T = s.temper; this.say(p, 'you', { now: 1 }); p.gl = G.t + 5; if (T == SHY) { p.p.express('scared', 1, 3); this.after(.6, () => this.flee(p, 4)); } else if (T == EASY) { p.p.express('angry', .6, 2); this.after(1.2, () => this.leave(p, 2.3, 8)); } else { s.heat += .5; this.cross(p); if (T == PACK && s.like < -.8) this.after(3, () => { if (!p.dead && CROSS[p.so?.k]) this.draw(p); }); } }
  square(p) { if (p.room) return void this.say(p, 'fight'); if (p.so?.k == 'square' || p.so?.k == 'fight') return; const s = this.soul(p); this.say(p, 'fight', { now: 1 }); p.p.express('angry', 1, 5); this.take(p, 'square', {}); s.heat += .3; this.crowd(p); }
  crowd(p) { // people stop to watch a fight, or make themselves scarce
    let n = 0; for (const q of G.peds) { if (q === p || q.o.mission || q.foe || q.room || BUSY[q.st] || q.st == 'soc' || q.st == 'flee' || q.st == 'sit') continue; const d = gap(p, q); if (d > 17) continue; const T = this.soul(q).temper; if (q === this.friend(p)) this.after(1, () => this.backup(q, p)); else if (T == SHY) this.after(.4 + R(), () => { if (q.st != 'soc') this.leave(q, 2.4, 8); }); else if (n < 6) { n++; this.after(.5 + R() * 1.4, () => { if (this.open(q) && q.st != 'soc') this.take(q, 'watch', { film: R() < .55, r: 3.6 + R() * 1.8, a: R() * 6.28, f: p }); }); } }
  }
  draw(p) { // this one was carrying
    if (p.dead || p.room || G.mission) return; const s = this.soul(p), P = G.player; this.say(p, 'fight', { now: 1 }); this.like(p, -.4); const f = new Foe(p.x, p.z, { folk: p.p.who, dye: p.p.dye, h: p.h, team: 'street', gun: 'inflator', skill: .3, angry: 1, role: undefined }); f.p.obj.scale.copy(p.p.obj.scale); f.a.stance = p.a.stance; f.a.sWalk = p.a.sWalk; f.soul = s; f.sid = p.sid; f.street = 1; f.tg = P; f.sT = p.sT; f.mouth = p.mouth; f.p.lip = p.p.lip; p.kill(); G.ui.toast(s.name + ' has a gun', 'Take cover, or take off'); for (const q of [...G.peds]) if (gap(q, f) < 16 && this.soul(q).temper != HOT) q.scare(f.x, f.z); return f;
  }
  // ---- fists. Returns 1 when it has dealt with the punch
  struck(p, X, Z, fin) {
    const s = this.soul(p), T = s.temper, on = p.st == 'soc' && p.so.k == 'fight'; if (p.st == 'ko') return 1; p.stand(); p.hits = (p.hits || 0) + (fin ? 3 : 1); this.like(p, -.5); p.p.express('grit', 1, .7); if (!on && !this.hitT) { this.hitT = 1; this.after(6, () => this.hitT = 0); if (!G.mission) this.after(1.2, () => G.police.crime(.3, 'Fight reported')); }
    if (fin || p.hits > (T == HOT ? 8 : T == PROUD ? 6 : 4)) { this.ko(p, X, Z, fin ? 3.4 : 2.2); return 1; } p.x += X * .2; p.z += Z * .2; p.a.play(R() < .5 ? 'hitH' : 'hitC', { fade: .05, out: .2, id: 'hit' }); if (on) { p.so.cd = Math.max(p.so.cd || 0, .55); return 1; }
    if (T == SHY || T == EASY && R() < .6) { this.after(.35, () => { if (!p.dead && p.st != 'ko') { this.say(p, 'help', { now: 1 }); this.flee(p); } }); this.crowd(p); } else if (T == PACK && R() < .6) this.after(.7, () => { if (!p.dead && p.st != 'ko') this.draw(p); }); else { this.square(p); if (p.so) p.so.t = .5; } return 1;
  }
  swing(p) { const P = G.player, k = pick(R, ['jab', 'cross', 'jab', 'hook']); p.a.play(k, { fade: .07, out: .16, speed: 1.3, hand: 'fist', id: 'hit' }); Audio.fx('swing', .35, { x: p.x, z: p.z, ref: 6 }); this.after({ jab: .17, cross: .25, hook: .16 }[k], () => { if (p.dead || p.st != 'soc' || P.st != 'foot' || P.car || P.roT > 0 || G.cine || gap(p, P) > 1.75) return; const h = at(p, P), n = Math.min(k == 'jab' ? 4 : 7, G.health - 6); P.x += Math.sin(h) * .14; P.z += Math.cos(h) * .14; P.a.play(R() < .5 ? 'hitH' : 'hitC', { mask: P.v > .5 ? 'up' : 'full', fade: .05, out: .2, id: 'hit' }); if (n > 0) { P.hurt(n); G.hurtT = Math.min(G.hurtT, .38); } G.shake = Math.max(G.shake || 0, .28); Audio.fx('punch', .9, { x: P.x, z: P.z, ref: 9, jit: .1 }); G.boom.streaks(P.x, P.y + 1.5, P.z, 4, 5); G.buzz?.(35); if (G.health <= 14) this.floored(p); }); }
  floored(p) { // you lost this one: down, up again, and they have had the last word
    const P = G.player; if (P.busy || G.down) return; P.busy = 1; P.v = 0; P.h = at(P, p); P.a.halt(); P.a.play('knock', { fade: .08, hold: 1, id: 'ko' }); Audio.fx('body', .7); this.after(.5, () => this.say(p, 'ha', { now: 1 })); for (const q of G.peds) if (q.st == 'soc' && CROSS[q.so.k]) this.after(1.1 + R(), () => { this.soul(q).heat = 0; this.leave(q, 1.7, 7); }); this.after(1.7, () => P.a.play('getup', { fade: .3, out: .35, speed: 1.9, id: 'gu' })); this.after(2.2, () => P.a.halt('ko')); this.after(3.8, () => { P.busy = 0; G.health = Math.max(G.health, 26); });
  }
  ko(p, X, Z, s = 2.4, T = 1.6 + R() * 1.6) { this.done(p); p.act?.(); p.stand?.(); p.a.up = 0; p.st = 'ko'; p.h = Math.atan2(-X, -Z); p.v = p.a.v = 0; p.ko = { t: 0, T, x: X, z: Z, s }; p.a.halt(); p.a.play('knock', { fade: .07, hold: 1, speed: 1.25, id: 'ko', hand: 'easy' }); if (gap(p, G.player) < 4) { this.wi = p; this.wiT = G.t + 2.6; } this.after(.5, () => Audio.fx('body', .55, { x: p.x, z: p.z, ref: 9 })); this.crowd(p); this.posted(p); }
  posted(p) { // somebody had their phone out
    if (gap(p, G.player) < 6) G.gull.shoot('fight', p, { by: G.peds.find(q => q.st == 'soc' && q.so.k == 'watch' && q.so.film && gap(p, q) < 14) }); }
  out(p, dt) { // lying there, then getting up the way people do
    const k = p.ko, a = p.a; k.t += dt; a.look = damp(a.look, 0, 6, dt); a.talk = 0; if (k.s > .05) { p.x += k.x * k.s * dt; p.z += k.z * k.s * dt; k.s *= Math.exp(-3.4 * dt); for (const c of near(p.x, p.z, .4)) { if (c.y1 < p.y + .4 || c.y0 > p.y + 1.6) continue; const h = touch(c, p.x, p.z, .4); if (h) { p.x += h.nx * (.4 - h.d); p.z += h.nz * (.4 - h.d); } } }
    p.y = damp(p.y, groundH(p.x, p.z, p.y + .3), 14, dt); if (!k.up && k.t > k.T) { k.up = 1; k.t = 0; k.m = 0; a.play('getup', { fade: .3, out: .4, speed: 1.6, id: 'gu', hand: 'easy' }); } if (k.up) { if (k.t > .45) a.halt('ko'); const u = k.t * 1.6 / 4.19, m = sstep(.36, .76, u); p.x += Math.sin(p.h) * .7 * (m - k.m); p.z += Math.cos(p.h) * .7 * (m - k.m); k.m = m; if (u > .95) { const s = this.soul(p); p.ko = null; p.hits = 0; p.st = 'idle'; p.t = 1; if (k.end) k.end(p); else if (s.temper >= PROUD && R() < .3 && G.dist(p.x, p.z) < 9 && !this.armed()) this.square(p); else { if (R() < .6) this.say(p, s.temper >= PROUD ? 'you' : 'help'); this.leave(p, 3 + R(), 8); } } }
    p.sync(); p.p.update(dt);
  }
  // you walked into somebody
  bump(p, v) {
    if ((p.bT || 0) > G.t || BUSY[p.st] || p.st == 'sit' || p.foe || v < 1.1) return; p.bT = G.t + 1.6; const P = G.player, s = this.soul(p), T = s.temper, h = P.h; s.heat += v > 4 ? .45 : .18; p.gl = G.t + 2.5; const fight = p.st == 'soc' && CROSS[p.so.k]; if (fight) return;
    if (v > 6.6 && R() < .55) { this.like(p, -.25); this.say(p, 'help', { now: 1 }); this.ko(p, Math.sin(h), Math.cos(h), 2.6, .5 + R() * .7); p.ko.end = q => { this.say(q, 'mad'); T >= PROUD && !G.mission ? this.cross(q) : this.leave(q, 2, 5); }; P.v *= .45; return; }
    if (v > 3.6) { p.act?.(); p.h = Math.abs(wrap(p.h - h)) < 1.7 ? h : p.h; p.shove = { x: Math.sin(h), z: Math.cos(h), s: 1.5 }; p.a.play('bump', { fade: .08, out: .3, id: 'mv', hand: 'easy' }); P.a.play('hitS', { mask: 'up', fade: .06, out: .25, id: 'hit' }); P.v *= .7; Audio.fx('cloth', .7); this.like(p, -.08); this.after(.5, () => { if (p.dead || BUSY[p.st]) return; this.say(p, T == SHY ? 'oops' : 'mad'); if (T >= HOT && !G.mission || s.heat > 1.1 && T > SHY && !G.mission) this.cross(p); }); if (R() < .3) this.after(.35, () => this.me('sorry')); return; }
    p.shove = { x: Math.sin(h), z: Math.cos(h), s: .8 }; p.a.play('hitS', { mask: 'up', fade: .1, out: .3, speed: .8, id: 'mv' }); Audio.fx('cloth', .45); if (R() < .75) this.after(.3, () => { if (!p.dead) this.say(p, T < PROUD ? 'oops' : 'mad'); }); if (s.heat > 1.1 && T > EASY && !G.mission) this.after(.8, () => { if (this.open(p)) this.cross(p); }); else if (R() < .25 && this.sr !== p) { this.sr = p; this.after(.5, () => this.me('sorry')); }
  }

  // ---- once a frame for everybody who is busy with you: where they face (th), how fast they go (tv) and which way (md, measured from where they face)
  drive(p, dt, d) {
    const P = G.player, s = p.so, a = p.a; if (!s) { p.st = p.loop ? 'walk' : 'idle'; return; } s.t += dt; p.tv = 0; p.md = 0; p.th = at(p, P); const f = this['go_' + s.k]; if (f) f.call(this, p, s, dt, d, P); else this.done(p); if (p.st == 'soc') { a.dir = Math.abs(p.md) > 1.9 ? -1 : 1; a.strafe = damp(a.strafe, p.md && a.dir > 0 ? clamp(p.md, -1.4, 1.4) : 0, 9, dt); }
  }
  go_face(p, s, dt, d) { if (d > 7 || s.t > s.T && (p.mouth || 0) < G.t) { if (s.then == 'leave' && d < 7) this.leave(p, 1.7, 5); else this.done(p); } }
  go_tense(p, s, dt, d, P) { // words, for now
    const S = this.soul(p), T = S.temper; if (d > 7.5 || P.car && d > 4 || G.mission) { if (d < 20 && !G.mission) this.say(p, 'ha', { now: 1 }); return this.done(p); } if (T >= PROUD && d > 1.7) p.tv = d > 3.4 ? 2.3 : 1.35; else if (T < PROUD && d < 1.3) { p.tv = .9; p.md = Math.PI; }
    if ((s.g -= dt) < 0) { s.g = 2.6 + R() * 1.6; p.p.express('angry', 1, 2.6); const k = pick(R, ['argue', 'fuss', 'dare', 'shoo', 'argue']); this.move(p.a, k, { mask: p.v > .3 ? 'up' : k == 'argue' || k == 'shoo' ? 'up' : 'full', end: k == 'argue' ? 2.6 : undefined }); if ((p.sT || 0) < G.t) this.say(p, 'mad'); } if (this.armed() && T < HOT) { this.say(p, 'gun', { now: 1 }); return this.flee(p, 4.4); }
    if ((s.fuse -= dt) < 0) { if (T == HOT || T == PROUD && S.heat > .9 && R() < .6) this.square(p); else if (T == PACK && S.heat > 1.6) this.draw(p); else { this.say(p, 'ha', { now: 1 }); this.leave(p, 1.7, 6); } }
  }
  guard(p) { if (!p.stn) { p.stn = p.a.stance; p.a.stance = 'guard'; } p.a.hands = 'fist'; if (!p.a.playing('gd')) p.a.play('guard', { mask: 'up', loop: 1, end: 1e9, fade: .2, out: .3, id: 'gd', hand: 'fist' }); }
  go_square(p, s, dt, d, P) { if (d > 9 || P.car || G.mission) return this.done(p); this.guard(p); if (d > 2) p.tv = 1.5; if (this.armed()) { this.say(p, 'gun', { now: 1 }); return this.flee(p); } if (s.t > 1.25) this.take(p, 'fight', { cd: .3 + R() * .5, sd: 1, w: 0 }); }
  go_fight(p, s, dt, d, P) {
    this.guard(p); const S = this.soul(p), out = P.busy || P.st == 'pop' || G.down || G.mission; if (d > 13 || P.car && d > 3 || out && s.t > 1) { if (d > 13 && d < 26) this.say(p, 'ha', { now: 1 }); return out ? this.done(p) : this.leave(p, 1.6, 5); } if (this.armed() && S.temper != HOT) { this.say(p, 'gun', { now: 1 }); return this.flee(p); }
    if (d > 1.65) { p.tv = d > 4 ? 4.4 : 2.4; } else if (d < .95) { p.tv = 1; p.md = Math.PI; } else { if ((s.w -= dt) < 0) { s.w = 1 + R() * 1.6; s.sd = R() < .3 ? 0 : R() < .5 ? 1 : -1; } p.tv = s.sd ? .75 : 0; p.md = s.sd * 1.45; } if ((s.cd -= dt) < 0 && d < 1.75 && !p.a.playing('hit')) { s.cd = (S.temper == HOT ? .9 : 1.25) + R() * 1.1; this.swing(p); } if ((p.sT || 0) < G.t && R() < dt * .12) this.say(p, 'fight'); p.p.express('angry', 1, .6);
  }
  go_held(p, s, dt, d, P) { // hands up while you point something at them
    const a = p.a, on = this.aimed() === p; if (on) s.off = 0; else s.off = (s.off || 0) + dt; const give = s.give > G.t; a.up = damp(a.up, on && !give && !s.dared ? 1 : 0, 7, dt); if (on && s.t > .8 && !s.said) { s.said = 1; if (R() < .7) this.say(p, this.soul(p).temper >= HOT ? 'gun' : 'help', { now: 1 }); } p.p.express('scared', 1, .4); if (d < 1.2) { p.tv = .8; p.md = Math.PI; }
    if (s.off > .8 && !give) { const S = this.soul(p); a.up = 0; if (s.robbed && S.temper >= PROUD && S.temper != PACK && d < 9 && !G.mission) return void this.take(p, 'lurk', {}); this.flee(p); }
  }
  go_lurk(p, s, dt, d, P) { // robbed, and not going to take it: waits until you look the other way
    const back = Math.abs(wrap(at(P, p) - P.h)) > 1.75; p.tv = d < 2.4 && !back ? .7 : 0; p.md = Math.PI; if (this.aimed() === p) return void this.take(p, 'held', { robbed: 1 }); if (d > 12 || s.t > 9) return this.leave(p, 2, 6); if (back && s.t > .7 && d < 9) { this.square(p); if (p.so) p.so.t = .9; }
  }
  go_film(p, s, dt, d, P) { // phone up, following you with it. gull.js takes the pictures
    const r = G.gull.rec, me = r?.w.p === p; p.th = me ? Math.atan2(r.tx - p.x, r.tz - p.z) : Math.atan2(s.x - p.x, s.z - p.z); if (!s.said && s.t > .9) { s.said = 1; this.say(p, 'film', { soft: 1 }); } if (!me && s.t > s.T || this.armed() && P.aiming && d < 14) { if (d < 18 && R() < .5) this.move(p.a, pick(R, ['laugh', 'yes']), { mask: 'up', end: 2 }); this.done(p); } }
  go_fan(p, s, dt, d, P) { // knows you from a clip. Comes over, asks, and stands still for the picture (gull.js)
    if (s.sel) { if (s.still || !s.to) { p.th = s.to ? s.to[2] : p.h; return; } const x = s.to[0] - p.x, z = s.to[1] - p.z, q = Math.hypot(x, z); if (q > .1) { p.th = Math.atan2(x, z); p.tv = clamp(q * 3.2, .7, 2.4); } else p.th = s.to[2]; return; }
    if (d > 11 || P.car || G.mission || s.t > 14 && (p.mouth || 0) < G.t) { p.p.express('sad', .6, 2); return this.leave(p, 1.5, 6); } if (d > 1.7) p.tv = d > 4 ? 2.4 : 1.35; else if (d < .9) { p.tv = .7; p.md = Math.PI; } p.gl = G.t + 1; }
  go_watch(p, s, dt, d, P) {
    const f = this.duel() || (s.f && !s.f.dead && (s.f.st == 'ko' || CROSS[s.f.so?.k]) ? s.f : null); if (f) { s.f = f; s.end = 0; } else if (!s.end) { s.end = G.t + 1.5 + R() * 2.5; if (R() < .35) this.move(p.a, 'laugh', { mask: 'up' }); } if (s.end && s.end < G.t || s.t > 45 || this.armed() && P.aiming) { p.a.phone = 0; return this.done(p); }
    const m = s.f && !s.f.dead ? { x: (s.f.x + P.x) / 2, z: (s.f.z + P.z) / 2 } : P, q = gap(p, m); p.th = at(p, m); p.a.phone = damp(p.a.phone, s.film && !s.end ? 1 : 0, 6, dt); if (q > s.r + .5) p.tv = q > 8 ? 2.6 : 1.5; else if (q < s.r - .5) { p.tv = 1.3; p.md = Math.PI; } if (!s.end && (s.c = (s.c ?? 1 + R() * 4) - dt) < 0) { s.c = 4 + R() * 5; this.say(p, 'film', { soft: 1 }); if (!s.film) this.move(p.a, pick(R, ['laugh', 'argue']), { mask: 'up', end: 2.6 }); }
  }

  // ---- where people look. Not at you all the time: a glance in passing, longer when there is a reason
  gaze(p, d) {
    const P = G.player; if (p.st == 'soc' && p.so.eye) return clamp(wrap(at(p, p.so.eye) - p.h), -1.1, 1.1); if (p.st == 'soc') { const q = p.so.k == 'watch' ? p.so.f && !p.so.f.dead ? p.so.f : P : P; return clamp(wrap(at(p, q) - p.h), -1.1, 1.1); } if (p.st == 'flee') return 0; const to = q => { const l = wrap(at(p, q) - p.h); return Math.abs(l) > 1.5 ? 0 : clamp(l, -1.1, 1.1); }; if (p.gl > G.t && d < 14) return to(P);
    if ((p.glT || 0) < G.t) { p.glT = G.t + 1.6 + R() * 4; p.gx = R() < .5 ? 0 : (R() - .5) * 1.5; if (d < 6 && R() < (this.armed() ? .9 : .3)) p.gl = G.t + .7 + R() * 1.3; } return p.bud && p.st == 'chat' ? to(p.bud) : p.v > .4 ? p.gx * .6 : p.gx || 0;
  }
  // two people talking: one speaks, the other listens and answers
  pair(p, q) {
    const c = p.cv ||= { n: R() * 4 | 0, t: 0 }; if (c.t > G.t) return; const d = G.dist(p.x, p.z), A = c.n % 4 == 0 || c.n % 4 == 3 ? p : q, B = A === p ? q : p, ans = c.n % 2, dur = d < 15 ? this.say(A, ans ? 'mm' : 'chat', { soft: 1, far: 15 }) : 0; c.n++; c.t = G.t + (dur ? dur + .25 + R() * .6 : ans ? 1.2 + R() : 2.4 + R() * 3);
    B.a.halt('tk'); if (!ans) A.a.play(pick(R, ['talkA', 'talkB', 'argue', 'talk']), { fade: .4, out: .5, loop: 1, end: 1e9, at: R() * 3, id: 'tk', hand: 'easy' }); else if (R() < .25) A.a.play('laugh', { mask: 'up', fade: .3, out: .5, id: 'tk' }); else if (R() < .5) A.a.play('yes', { mask: 'up', speed: 1.3, end: 1.8, id: 'tk' }); if (!B.stn) { B.stn = B.a.stance; B.a.stance = 'listen'; }
  }

  // for the camera: wq is who you are in the middle of something with, wk 1 when it is talk and 2 when it is fists
  scene_() { const P = G.player, f = this.duel(); let w = f || (this.hold && this.open(this.hold) ? this.hold : this.wiT > G.t ? this.wi : null); const k = f || w?.st == 'ko' ? 2 : 1; if (w && (w.dead || w.gone || w.st == 'fly' || P.st != 'foot' || P.aiming || P.busy && k < 2 || G.cine || G.indoor && k < 2 || P.v > (k > 1 ? 4.6 : 1.5) || gap(P, w) > (k > 1 ? 5 : 4.4))) w = null; this.wq = w; this.wk = k; }
  update(dt) {
    if (!G.started) return; const P = G.player; this.scene_(); for (let i = this.timers.length - 1; i >= 0; i--) if (this.timers[i][0] <= G.t) { const [, f] = this.timers.splice(i, 1)[0]; f(); }
    if (this.face && this.face.t > G.t && P.st == 'foot' && !P.busy) P.h += clamp(wrap(this.face.h - P.h), -6 * dt, 6 * dt); this.q = this.focus(); const I = G.input, h = this.hold = I.aim && !I.fire && !G.arsenal.out && this.grab() ? this.q : null; if (h) { this.face = { h: at(P, h), t: P.v < .6 ? G.t + .1 : 0 }; h.gl = G.t + .6; } const q = this.aimed(); if (q && this.open(q) && !(q.so?.k == 'held') && gap(P, q) < 13 && !q.o.brave) { this.done(q); this.take(q, 'held'); }
    if (this.q && P.car && !G.near && !G.mission) G.near = { ...this.offer(), soft: 1, soc: 1 }; // pulled up beside somebody
    if ((this.t -= dt) > 0) return; const e = .2 - this.t; this.t = .2; const gun = this.armed(), foot = P.st == 'foot' && !P.busy, L = []; for (const p of G.peds) if (!p.dead && !p.gone && !p.foe && !p.o.mission) { const d = gap(P, p); if (d < 26) L.push([d, p]); if (p.so && p.st != 'soc') this.done(p); }
    voice(LEADS[P.hero.who] ? P.hero.who : 'miko'); for (const [d, p] of L) {
      if (d < 15) voice(this.soul(p).w); if (BUSY[p.st] || p.st == 'flee' || p.st == 'cower') continue; if (p.st == 'chat') { let b = p.bud; if (!b || b.dead || b.st != 'chat' || gap(p, b) > 2.6) { p.bud = b = null; for (const [, o] of L) if (o !== p && o.st == 'chat' && (!o.bud || o.bud === p) && gap(o, p) < 2.2) { b = o; break; } if (b) { p.bud = b; b.bud = p; p.boss = 1; b.boss = 0; p.face = at(p, b); b.face = at(b, p); } else if ((p.al = (p.al || 0) + e) > 3) { p.al = 0; this.rest(p); p.st = p.loop ? 'walk' : 'idle'; p.t = 3; } } if (p.bud && p.boss && d < 24) this.pair(p, p.bud); }
      const s = p.soul || this.soul(p); s.heat = Math.max(0, s.heat - e * .02); if (p.st == 'soc' || G.mission || G.heat > .3 || !foot) continue;
      if (p.known && d < 8 && !p.met && Math.abs(wrap(at(p, P) - p.h)) < 1.5 && clear(p, P)) { p.met = 1; if (s.like >= .4) { this.say(p, 'pal', { now: 1 }); p.wv = 1.6; p.gl = G.t + 4; p.p.express('smile', 1, 3); s.hi = G.t + 14; s.step = 1; } else if (s.like <= -.45) this.grudge(p); continue; }
      const seen = d < 11 && Math.abs(wrap(at(p, P) - p.h)) < 1.6; if (gun && seen && !p.gn) { p.gn = 1; p.gl = G.t + 3; if (!(this.gt > G.t) && clear(p, P)) { this.gt = G.t + 5; this.say(p, 'gun'); } if (s.temper == SHY || P.aiming && s.temper < HOT) this.after(.3 + R() * .5, () => { if (this.open(p)) this.leave(p, P.aiming ? 4.6 : 2.6, 7); }); } else if (gun && P.aiming && seen && d < 9 && s.temper < HOT && this.aimed() !== p && P.a.aim > .8 && R() < e * 1.2) { p.scare(P.x, P.z); continue; }
      if (p.st == 'walk') { const u = Math.sin(p.h) * (P.x - p.x) + Math.cos(p.h) * (P.z - p.z); if (u < -1 && d < 8.5 && P.v > .6 && Math.abs(wrap(P.h - p.h)) < .9) { p.fw = (p.fw || 0) + e; if (p.fw > 7 && !p.f1) { p.f1 = 1; p.gl = G.t + 1.6; p.pace += .35; } if (p.fw > 11) { p.fw = -25; p.f1 = 0; this.say(p, 'what', { now: 1 }); s.heat += .3; if (s.temper == SHY) this.after(.8, () => this.flee(p, 3.4)); else if (s.temper >= PROUD) this.cross(p); else this.take(p, 'face', { T: 3.5 }); } } else p.fw = Math.max(p.fw < 0 ? p.fw : 0, (p.fw || 0) - e * 2) + (p.fw < 0 ? e : 0); }
      const stare = d < 2.4 && P.v < .3 && Math.abs(wrap(at(P, p) - P.h)) < .8 && !(s.hi > G.t) && (p.st == 'idle' || p.st == 'chat' || p.st == 'sit') && !p.room; p.ln = stare ? (p.ln || 0) + e : Math.max(0, (p.ln || 0) - e); if (p.ln > 5 && !p.l1) { p.l1 = 1; p.gl = G.t + 5; this.say(p, p.st == 'chat' ? 'private' : 'what', { now: 1 }); if (p.bud) { p.bud.gl = G.t + 5; p.bud.l1 = 1; if (p.cv || p.bud.cv) (p.cv || p.bud.cv).t = G.t + 4; } } else if (p.ln > 10.5) { p.ln = -8; p.l1 = 0; s.heat += .4; if (s.temper >= PROUD) { this.say(p, 'mad', { now: 1 }); this.cross(p); } else { p.stand?.(); this.leave(p, 1.8, 6); } } else if (!stare && !p.ln) p.l1 = 0;
    }
    for (const f of [...G.foes]) if (f.street && !f.gone && (gap(P, f) > 75 || G.mission || G.down)) f.kill();
  }
  // nobody walks through anybody. Called for people close enough to see it
  part(p, dt, d) { if (d > 20 || BUSY[p.st] || p.st == 'sit' || p.so?.sel) return; for (const q of G.peds) { if (q === p || q.dead || BUSY[q.st] && q.st != 'act') continue; const dx = p.x - q.x, dz = p.z - q.z; if (Math.abs(dx) > .8 || Math.abs(dz) > .8 || Math.abs(p.y - q.y) > 1) continue; const e = Math.hypot(dx, dz) || .01; if (e < .62) { const k = Math.min((.62 - e) * 6 * dt, .05); p.x += dx / e * k + dz / e * k * .4; p.z += dz / e * k - dx / e * k * .4; } } }
  // somebody coming the other way steps aside for you
  aside(p, th, d) { const P = G.player; if (d > 3.4 || P.car || P.y - p.y > 1) return th; const e = wrap(at(p, P) - th); if (Math.abs(e) > .75 || d < .6) return th; return th - (e >= 0 ? 1 : -1) * (.75 - Math.abs(e)) * clamp(1.6 - d * .35, 0, 1); }
}
