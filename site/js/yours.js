// A job in your own words. You say what you feel like doing, Claude writes it down as a short list of steps this file knows how to play,
// and the job runs like any other: somebody hires you in a staged scene, markers, timers, crews, chases, a choice, a call afterwards, pay.
// Nothing Claude sends is ever run as code or put on the page as HTML. write() goes through the answer field by field and only keeps what it understands.
import { clamp, wrap } from './core.js'; import { G, on } from './state.js'; import { VENICE } from './place.js'; import { RX, RZ, J0, groundH, SEA } from './world.js'; import { cruise, routeTo, VN } from './ai.js'; import { CARS } from './automodels.js'; import { Foe, GUNS } from './combat.js'; import { scene, post, WHO, me } from './story.js'; import { ROLE } from './talk.js'; import { spots } from './chart.js'; import { FOLK } from './humans.js'; import { Audio } from './audio.js'; import { WX } from './render.js';
const R = Math.random, KEY = 'vicecoast_yours', $ = s => document.querySelector(s), str = (v, n = 90) => String(v ?? '').replace(/<[^>]*>|[<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, n), num = (v, a, b, d) => { const n = Number(v); return Number.isFinite(n) ? clamp(Math.round(n), a, b) : d; };
const HOUR = { dawn: 6.6, morning: 9, noon: 12.5, afternoon: 15.5, sunset: 18.3, evening: 20, night: 22.6 }, ARMS = ['fists', 'pistol', 'smg', 'shotgun', 'rifle'];
const cars = () => Object.keys(CARS).filter(k => !CARS[k].boat && !CARS[k].heli), boats = () => Object.keys(CARS).filter(k => CARS[k].boat), norm = s => String(s || '').toLowerCase().replace(/^the /, '').replace(/[^a-z0-9 ]/g, '');
const pickOf = (L, v, d) => { const n = norm(v); return L.find(k => norm(k) == n) || L.find(k => norm(CARS[k]?.name) == n || n && norm(CARS[k]?.name).includes(n)) || L.find(k => n.includes(norm(k)) && norm(k)) || d; };
// ---- the map, in words
export const place = v => { const L = spots(), n = norm(v); return L.find(q => norm(q[0]) == n) || L.find(q => n && (norm(q[0]).includes(n) || n.includes(norm(q[0])))) || null; };
const some = (far = 0) => { const L = spots().filter(q => { const d = G.dist(q[1], q[2]); return d > 60 + far && d < 900; }); return L[R() * L.length | 0] || spots()[0]; };
export const road = (x, z) => { if (VENICE) { const k = VN.kerb?.(x, z); return k || [x, z, 0]; } if (x > 336 || x < -326) { x = clamp(x, -318, 318); } let b = null, m = 1e9; for (let i = 0; i <= 7; i++) { const d = Math.abs(RX(i) - x); if (d < m) { m = d; const s = x > RX(i) || i == 0 ? 1 : -1; b = [RX(i) + s * 4.4, clamp(z, RZ(J0) + 14, RZ(8) - 14), s > 0 ? Math.PI : 0]; } } for (let j = J0; j <= 8; j++) { const d = Math.abs(RZ(j) - z); if (d < m) { m = d; const s = z > RZ(j) ? 1 : -1; b = [clamp(x, RX(0) + 14, RX(7) - 14), RZ(j) + s * 4.4, s > 0 ? Math.PI / 2 : -Math.PI / 2]; } } return b; };
const near_ = (x, z, r) => { const a = R() * 6.28, d = r * (.35 + R() * .65), q = post(x + Math.sin(a) * d, z + Math.cos(a) * d); return [q.x, q.z, q.h]; };

// ---- what a step may be, for Claude: name, fields, what it is
const STEPS = `{"do":"talk","with":"NAME","lines":[["NAME","..."],["YOU","..."]]} a staged conversation, 2 to 5 lines
{"do":"go","to":"PLACE","text":"..."} get there, any way you like
{"do":"meet","who":"NAME","look":"ROLE","at":"PLACE","lines":[...],"joins":true} somebody new waits there; "joins": they come along
{"do":"steal","car":"CAR","at":"PLACE","guards":0-4,"text":"..."} take that car
{"do":"deliver","to":"PLACE","seconds":0 or 40-240,"careful":true,"text":"..."} drive what you have there; "careful": it must not get wrecked
{"do":"fight","at":"PLACE","crew":"crew name","count":2-8,"weapon":"pistol|smg|shotgun|rifle","text":"..."} beat a crew
{"do":"grab","what":"thing","at":"PLACE","guards":0-5,"sneak":true,"text":"..."} pick something up; "sneak": unarmed guards who must not see you
{"do":"collect","what":"things","count":3-6,"around":"PLACE","text":"..."} find several
{"do":"chase","car":"CAR","driver":"NAME","from":"PLACE","text":"..."} ram a fleeing car until it stops
{"do":"tail","car":"CAR","from":"PLACE","to":"PLACE","text":"..."} follow without being noticed
{"do":"race","through":["PLACE","PLACE","PLACE"],"rivals":0-3,"text":"..."} first through all of them
{"do":"blow","what":"CAR","at":"PLACE","guards":0-4,"text":"..."} blow up a parked car with the charges you are given
{"do":"escape","stars":1-4,"text":"..."} lose the police
{"do":"choose","ask":"question","a":{"say":"...","steps":[...]},"b":{"say":"...","steps":[...]}} one real decision, each side 1 to 3 steps, no choose inside`;
const prompt = t => `You write one playable job for an open-world crime game set in ${VENICE ? 'Venice, Florida (beach town, fishing pier, waterway, drawbridges, shark teeth in the sand)' : 'Last Resort, an invented beach city in Florida'}. The player says what they feel like doing. Turn it into a job with a hook, a complication and an ending they did not see coming. Dry humour, sharp dialogue, no clichés.

THE PLAYER WANTS: ${t}

They play ${G.lead.name}. People who can hire them: ${Object.keys(WHO).filter(n => !['Cal', 'Wren', 'Chrome Club'].includes(n)).join(', ')}.
PLACE, only these: ${spots().map(q => q[0]).join('; ')}.
CAR, only these: ${cars().join(', ')}.
ROLE, only these: ${Object.keys(ROLE).filter(k => FOLK[k]).join(', ')}.

Steps you can use:
${STEPS}

Answer with JSON only:
{"title":"2 to 4 words","kind":"2 words, like Getaway drive","who":"NAME who hires you","blurb":"one sentence, 18 words at most","pay":800 to 9000,"time":"${Object.keys(HOUR).join('|')}","weather":"${Object.keys(WX).join('|')}","intro":[["NAME","..."],["YOU","..."]] 3 to 5 lines,"steps":[4 to 7 steps],"outro":[["NAME","..."]] 1 to 3 lines on the phone afterwards}
"text" is the instruction on screen: 3 to 9 words, plain, says what to do. A spoken line is 22 words at most. Write "YOU" for the player. Follow what they asked for as closely as the steps allow. Keep it PG-13: no gore, no slurs, nothing sexual, no real people, brands or characters from other games or films.`;

// ---- from what came back to a job we can play
const lines = (L, n = 6) => (Array.isArray(L) ? L : []).filter(q => Array.isArray(q) && q.length > 1).slice(0, n).map(([w, t]) => [/^(you|player)$/i.test(String(w).trim()) ? 'YOU' : str(w, 28), str(t, 190)]).filter(q => q[1]);
const step = (s, deep) => {
  if (!s || typeof s != 'object') return null; const at = v => (place(v) || some())[0], text = d => str(s.text, 80) || d, guards = num(s.guards, 0, 5, 0), car = v => pickOf(cars(), v, cars()[0]); switch (String(s.do)) {
    case 'talk': { const L = lines(s.lines); return L.length ? { do: 'talk', with: str(s.with, 28), lines: L } : null; }
    case 'go': { const to = at(s.to); return { do: 'go', to, text: text('Go to ' + to) }; }
    case 'meet': return { do: 'meet', who: str(s.who, 28) || 'Somebody', look: FOLK[s.look] ? s.look : 'night', at: at(s.at), lines: lines(s.lines), joins: s.joins === true, text: text('Meet ' + (str(s.who, 28) || 'them')) };
    case 'steal': return { do: 'steal', car: car(s.car), at: at(s.at), guards, text: text('Take the ' + CARS[car(s.car)].name) };
    case 'deliver': { const to = at(s.to), n = num(s.seconds, 0, 240, 0); return { do: 'deliver', to, seconds: n && Math.max(n, 40), careful: s.careful === true, text: text('Bring it to ' + to) }; }
    case 'fight': return { do: 'fight', at: at(s.at), crew: str(s.crew, 30) || 'the crew', count: num(s.count, 1, 8, 4), weapon: ARMS.includes(s.weapon) ? s.weapon : 'pistol', text: text('Deal with them') };
    case 'grab': return { do: 'grab', what: str(s.what, 40) || 'the bag', at: at(s.at), guards, sneak: s.sneak === true, text: text('Get ' + (str(s.what, 40) || 'the bag')) };
    case 'collect': return { do: 'collect', what: str(s.what, 40) || 'packages', count: num(s.count, 2, 6, 4), around: at(s.around), text: text('Collect the ' + (str(s.what, 40) || 'packages')) };
    case 'chase': return { do: 'chase', car: car(s.car), driver: str(s.driver, 28), from: at(s.from), text: text('Ram them until they stop') };
    case 'tail': return { do: 'tail', car: car(s.car), from: at(s.from), to: at(s.to), text: text('Follow them') };
    case 'race': { const P = [...new Set((Array.isArray(s.through) ? s.through : []).map(at))].slice(0, 6); while (P.length < 3) P.push(some()[0]); return { do: 'race', through: P, rivals: num(s.rivals, 0, 3, 2), text: text('Checkpoint') }; }
    case 'blow': return { do: 'blow', what: car(s.what), at: at(s.at), guards, text: text('Blow it up') };
    case 'escape': return { do: 'escape', stars: num(s.stars, 1, 4, 2), text: text('Lose the police') };
    case 'choose': { if (deep) return null; const side = q => ({ say: str(q?.say, 60), steps: (Array.isArray(q?.steps) ? q.steps : []).map(k => step(k, 1)).filter(Boolean).slice(0, 3) }), a = side(s.a), b = side(s.b); return a.say && b.say && (a.steps.length || b.steps.length) ? { do: 'choose', ask: str(s.ask, 120) || 'What now?', a, b } : null; }
  } return null;
};
export const write = (j, wish = '') => {
  if (!j || typeof j != 'object') return null; const S = (Array.isArray(j.steps) ? j.steps : []).map(k => step(k)).filter(Boolean).slice(0, 8); if (!S.length) return null; const who = Object.keys(WHO).find(n => norm(n) == norm(j.who)) || (VENICE ? 'Dot' : 'Marlowe');
  return { id: 'y' + Date.now().toString(36), town: VENICE ? 'venice' : 'coast', name: str(j.title, 34) || 'Your job', who, kind: str(j.kind, 24) || 'Your idea', blurb: str(j.blurb, 150), pay: num(j.pay, 300, 9000, 2000), time: HOUR[j.time] ? j.time : '', weather: WX[j.weather] ? j.weather : '', intro: lines(j.intro, 5), outro: lines(j.outro, 3), steps: S, wish: str(wish, 200) };
};

// ---- playing one
const you = L => L.map(([w, t]) => [w == 'YOU' ? me() : w, t.replace(/\bYOU\b/g, me())]);
const spot = n => { const q = place(n) || some(); return [q[1], q[2]]; };
const foes = (M, x, z, n, gun, name, r = 11) => { const L = []; for (let i = 0; i < n; i++) { const [a, b, h] = near_(x, z, r), f = new Foe(a, b, { team: 'gang', gun: gun == 'fists' ? 'pistol' : gun || 'pistol', skill: .12 + i * .05, h: h + R() * 2, name }); f.o.bound = [x - 60, x + 60, z - 60, z + 60]; M.items.push({ kill() { if (!f.gone) f.kill(); } }); L.push(f); } return L; };
const left = L => L.filter(f => !f.gone && !f.dead).length;
const thing = (M, x, z, big) => { const m = M.mark(x, z, big ? 2.2 : 1.3, '#ffd23d'); return m; };
const DO = {
  async talk(M, s) { const q = M.own?.[s.with] || (WHO[s.with] && M.d.who == s.with && M.giver && G.dist(M.giver.x, M.giver.z) < 30 ? M.giver : null); if (q && !q.dead) await scene(M, you(s.lines), { with: q }); else await M.talk(you(s.lines)); },
  async go(M, s) { const [x, z] = post3(spot(s.to)); await M.goto(x, z, s.text, { r: 5 }); },
  async meet(M, s) {
    const [x, z] = spot(s.at), q0 = post(x, z), p = M.ped(q0.x, q0.z, { folk: s.look, h: q0.h, st: 'idle' }); p.t = 1e9; p.name = s.who; (M.own ||= {})[s.who] = p; await M.goto(q0.x, q0.z, s.text, { r: 5, stop: 1 }); if (p.dead) M.fail(s.who + ' is gone'); if (s.lines.length) await scene(M, you(s.lines), { with: p }); if (!s.joins || p.dead) return; p.st = 'follow'; let out = null, car = null; M.bg(() => { if (p.dead) return void (M.over_ || M.fail(s.who + ' didn’t make it')); const P = G.player, c = P.car; if (out && P.car !== car) { out(); out = null; p.st = 'follow'; } else if (!out && c && P.st == 'drive' && !c.S.moto && !c.S.heli && !c.S.boat && c.speed < 3 && G.dist(p.x, p.z) < 9) { car = c; out = M.ride(p, c); } });
  },
  async steal(M, s) { const [x, z] = spot(s.at), k = road(x, z), c = M.car(s.car, k[0], k[1], k[2]); c.owned = 0; const L = s.guards ? foes(M, k[0], k[1], s.guards, 'pistol', 'Guard', 9) : [], m = M.mark(c.x, c.z, 3); M.text(s.text); await M.wait(() => { if (c.dead || c.hp <= 0) M.fail('The car is wrecked'); return G.player.car == c && G.player.st == 'drive'; }); M.drop(m); M.prize = c; if (!L.length) G.police.crime(.9, 'Car taken'); },
  async deliver(M, s) { const [x, z] = spot(s.to), k = road(x, z), c = M.prize && !M.prize.dead ? M.prize : null; if (s.seconds) M.clock(Math.max(s.seconds, Math.hypot(k[0] - G.player.x, k[1] - G.player.z) / 13 + 25)); const hp0 = c?.hp || 100, off = M.bg(() => { if (c && s.careful) { M.text(`${s.text} · Condition ${Math.max(0, Math.round(c.hp / hp0 * 100))}%`); if (c.hp < hp0 * .3) M.fail('Too wrecked to be worth anything'); } }); await M.goto(k[0], k[1], s.text, c ? { r: 6, stop: 1, car: c } : { r: 6 }); off(); M.clock(null); if (c) { G.player.exit(1); M.prize = null; await M.sleep(.6); } },
  async fight(M, s) { const [x, z] = spot(s.at), q = post(x, z), m = M.mark(q.x, q.z, 10); M.text(s.text); await M.wait(() => G.dist(q.x, q.z) < 48); const L = foes(M, q.x, q.z, s.count, s.weapon, s.crew); G.noHeat = 1; let hot = 0; await M.wait(dt => { const n = left(L); if (!hot && G.dist(q.x, q.z) < 24) { hot = 1; L[0]?.alert(G.player); } M.text(`${s.text} · ${s.count - n} of ${s.count} ${s.crew}`); return !n; }); G.noHeat = 0; M.drop(m); },
  async grab(M, s) {
    const [x, z] = spot(s.at), q = post(x, z), m = thing(M, q.x, q.z); M.text(s.text); await M.wait(() => G.dist(q.x, q.z) < 55); let L = []; if (s.guards && s.sneak) for (let i = 0; i < Math.min(3, s.guards); i++) { const a = near_(q.x, q.z, 9), b = near_(q.x, q.z, 12); M.guard([[a[0], a[1]], [b[0], b[1]]], { range: 8.5 }); } else if (s.guards) { L = foes(M, q.x, q.z, s.guards, 'pistol', 'Guard', 8); }
    await M.wait(() => { const P = G.player; if (s.guards && s.sneak) M.text(`${s.text} · ${M.alert > .05 ? 'They hear something' : 'Stay low, nobody has seen you'}`); return P.st == 'foot' && G.dist(q.x, q.z) < 1.9; }); M.drop(m); G.player.a.play('use', { mask: 'up', fade: .12, end: 1 }); Audio.fx('bag', .5); Audio.coin(); if (s.sneak && M.guards) { for (const g of M.guards) g.told = 1; } G.ui.toast('You have ' + s.what, ''); await M.sleep(.5);
  },
  async collect(M, s) { const [x, z] = spot(s.around), L = []; for (let i = 0; i < s.count; i++) { const [a, b] = near_(x, z, 26 + i * 9); L.push(thing(M, a, b)); } let n = 0; await M.wait(() => { for (const m of [...L]) if (G.dist(m.x, m.z) < (G.player.car ? 3.2 : 1.9)) { M.drop(m); L.splice(L.indexOf(m), 1); n++; Audio.coin(); } M.text(`${s.text} · ${n} of ${s.count}`); return !L.length; }); },
  async chase(M, s) {
    const [x, z] = spot(s.from), k = road(x, z); await M.goto(k[0], k[1], s.text, { r: 30 }); const f = road(G.player.x + Math.sin(k[2]) * 32, G.player.z + Math.cos(k[2]) * 32), v = M.car(s.car, f[0], f[1], f[2]); v.owned = 0; v.S = { ...v.S, top: 31, acc: 9, grip: 1.1 }; G.noHeat = 1; let W = null, i = 0, far = 0; const mk = { get x() { return v.x; }, get z() { return v.z; }, col: '#ff4a4a', kill() { } }; M.pts.push(mk); on('carhit', (a, b, q) => { if ((a == v || b == v) && G.mission == M) v.hp = Math.max(0, v.hp - 9 - q * .6); });
    if (!G.player.car) { const c = road(G.player.x, G.player.z), mine = M.car('marlin', c[0], c[1], c[2]); mine.owned = 1; } const T0 = G.t; await M.wait(dt => { if (!W || i >= W.length) { const to = some(120); W = routeTo(v.x, v.z, to[1], to[2]) || [[to[1], to[2]]]; i = 0; } if (Math.hypot(W[i][0] - v.x, W[i][1] - v.z) < 12) { i++; return 0; } const d = G.dist(v.x, v.z); cruise(v, W[i][0], W[i][1], dt, G.t - T0 < 5 ? 11 : d < 30 ? 27 : d < 70 ? 22 : 14); far = d > 190 ? far + dt : 0; if (far > 12) M.fail((s.driver || 'They') + ' got away'); M.text(`${s.text} · ${Math.ceil(v.hp)}%${d > 120 ? ' · Losing them' : ''}`); return v.hp <= 0 || v.dead; }); v.gas = 0; v.brake = 1; v.steer = 0; G.noHeat = 0; M.pts = M.pts.filter(q => q !== mk); await M.goto(v.x, v.z, 'Check the car', { r: 5.5, foot: 1 });
  },
  async tail(M, s) { const [x, z] = spot(s.from), k = road(x, z), v = M.car(s.car, k[0], k[1], k[2]); v.owned = 0; await M.goto(k[0], k[1], s.text, { r: 26 }); const [a, b] = spot(s.to), e = road(a, b), W = (routeTo(v.x, v.z, e[0], e[1]) || []).filter(q => Math.hypot(q[0] - v.x, q[1] - v.z) > 14); W.push([e[0], e[1]]); await M.tail(v, W, { text: s.text, min: 9, max: 110 }); },
  async race(M, s) { if (!G.player.car) { const c = road(G.player.x, G.player.z), v = M.car('marlin', c[0], c[1], c[2]), m = M.mark(c[0], c[1], 3); M.text('Get in the car'); await M.wait(() => G.player.car && G.player.st == 'drive'); M.drop(m); void v; } const P = G.player, L = s.through.map(n => { const [x, z] = spot(n), k = road(x, z); return [k[0], k[1]]; }), S = Math.sin(P.car.yaw), K = Math.cos(P.car.yaw), riv = Array.from({ length: s.rivals }, (_, i) => { const l = i % 2 ? 3.2 : -3.2, u = -5 - i * 4; return { k: ['wasp', 'marlin', 'brawler'].filter(k => CARS[k])[i % 3] || 'marlin', x: P.car.x + K * l + S * u, z: P.car.z - S * l + K * u, a: P.car.yaw }; }), r = await M.race(L, { rivals: riv, r: 10, car: 1, label: s.text }); if (s.rivals && r.pl > 1) M.fail('You came in ' + ['', 'first', 'second', 'third', 'last'][r.pl]); },
  async blow(M, s) { const [x, z] = spot(s.at), k = road(x, z), c = M.car(s.what, k[0], k[1], k[2]); c.owned = 0; if (s.guards) foes(M, k[0], k[1], s.guards, 'smg', 'Guard', 9); if (!G.arsenal.own.includes('charge')) G.arsenal.own.push('charge'); G.arsenal.ammo && (G.arsenal.ammo.charge = GUNS.charge.mag); const m = M.mark(c.x, c.z, 3.4); M.text(s.text); await M.wait(() => c.dead || c.hp <= 0 || c.burnt); M.drop(m); await M.sleep(1); },
  async escape(M, s) { G.noHeat = 0; G.police.crime(s.stars, 'All units', 1); G.heat = Math.max(G.heat, s.stars); M.text(s.text); await M.sleep(3); await M.wait(() => G.heat <= 0); },
  async choose(M, s) {
    const w = $('#wheel'); G.ui.letter(0); G.player.busy = 1; G.slow = .5; document.body.dataset.ask = '1'; w.className = 'ask'; w.textContent = ''; const p = document.createElement('p'); p.textContent = s.ask; w.append(p); let got = null; for (const k of ['a', 'b']) { const b = document.createElement('button'); b.textContent = s[k].say; b.dataset.n = k; b.onclick = () => { Audio.ui(); got = k; }; w.append(b); } w.hidden = false; document.exitPointerLock?.(); try { await M.wait(() => got || M.over); } finally { w.hidden = true; w.className = ''; w.textContent = ''; document.body.dataset.ask = ''; G.player.busy = 0; G.slow = 0; G.ui.ctl.lock(); } for (const q of s[got || 'a'].steps) await DO[q.do](M, q);
  }
};
const post3 = ([x, z]) => { const q = post(x, z); return [q.x, q.z]; };
export class Yours {
  constructor() { try { this.L = (JSON.parse(localStorage.getItem(KEY)) || []).filter(j => j && Array.isArray(j.steps)).slice(0, 12); } catch (e) { this.L = []; } this.busy = 0; this.bad = ''; }
  keep() { try { localStorage.setItem(KEY, JSON.stringify(this.L)); } catch (e) { } }
  get here() { return this.L.filter(j => j.town == (VENICE ? 'venice' : 'coast')); }
  async make(t) { // -> the job, or null with the reason in this.bad
    const T = G.talk; this.bad = ''; t = str(t, 300); if (!T?.ask_ || this.busy || !t) return null; this.busy = 1; const c = new AbortController(), k = setTimeout(() => c.abort(), 90000); try { if (!G.opt.asked && document.fullscreenElement) await document.exitFullscreen?.().catch(() => { }); const out = await T.ask_(prompt(t), { signal: c.signal, modelTier: 'default', cache: false }); G.opt.asked = 1; const s = out.text || '', a = s.indexOf('{'), b = s.lastIndexOf('}'); let j = null; try { j = JSON.parse(s.slice(a, b + 1)); } catch (e) { } const d = write(j, t); if (!d) { this.bad = 'That one didn’t work out. Say it differently and try again.'; return null; } this.L.unshift(d); this.L = this.L.slice(0, 12); this.keep(); return d; }
    catch (e) { this.bad = e?.code == 'not_granted' ? 'Making jobs needs your OK to use Claude.' : e?.code == 'rate_limited' ? 'Too many questions at once. Try again in a minute.' : 'No answer this time. Try again.'; return null; } finally { clearTimeout(k); this.busy = 0; }
  }
  drop(id) { this.L = this.L.filter(j => j.id != id); this.keep(); }
  play(id) { const j = this.L.find(q => q.id == id); if (!j || G.mission) return; const P = G.player, s = post(P.x, P.z); G.missions.start({ id: j.id, name: j.name, who: j.who, kind: j.kind, blurb: j.blurb, pay: j.pay, at: [s.x, s.z], own: 1, intro: you(j.intro), outro: you(j.outro), cast: [], prep() { if (j.time) G.R.time = HOUR[j.time]; if (j.weather) G.setWeather(j.weather, 1); }, async run(M) { for (const s of j.steps) await DO[s.do](M, s); if (M.over_) return; } }); }
}
void wrap; void groundH; void SEA;
