// Say anything to anybody. You type it (or speak it into the phone's keyboard) and whoever is in front of you answers: who they are, how they feel about you, what you told them last time.
// wit.js does the listening and picks the words (says.js), all of it inside the game: no model, no account, no network. The answer is what they say out loud and one thing they do about it:
// shake hands, walk off, come along, take your money, hit you, call the police. What you type only ever goes on screen as text.
import { clamp, pick, U } from './core.js'; import { G, on } from './state.js'; import { VENICE } from './place.js'; import { lip } from './story.js'; import { Audio } from './audio.js'; import { GUNS } from './combat.js'; import { lead } from './lead.js'; import { spots } from './chart.js'; import { FOLK, sexOf } from './humans.js'; import { post } from './story.js'; import { Run } from './missions.js'; import { answer, officer } from './wit.js'; import { voice as street } from './social.js'; import { vkey } from './story.js';
const $ = s => document.querySelector(s), R = () => Math.random();
// who somebody is, for whoever plays them
export const ROLE = {
  tourist: 'a sunburnt British tourist, polite and a little lost', surfer: 'a laid-back surfer who has not worn shoes in months', street: 'a sharp young local in good sneakers who knows everybody', suit: 'a stressed finance guy in an expensive suit', vaquero: 'an old Florida cattleman in a hat, few words', grandpa: 'a cheerful retired man, a bit deaf, full of stories', runner: 'a relentlessly fit fitness fanatic', worker: 'a construction worker on a break', bigman: 'a big, warm, funny man who loves food', sundress: 'a chatty young woman who came for a weekend three years ago', jogger: 'a dry-witted woman out for a run', office: 'a deadpan office worker on her lunch break', beach: 'a relaxed beachgoer', night: 'a glamorous night owl dressed for the club', abuela: 'a strict, loving Cuban grandmother', student: 'a nervous, bright marine biology student', holiday: 'a wide-eyed holidaymaker on her first day here', clerk: 'the tired, funny man behind the counter', clerkf: 'the quick, funny woman behind the counter', cop1: 'a veteran beat officer, dry and patient', cop2: 'a no-nonsense young police officer', bouncer: 'a huge, calm nightclub bouncer',
  jazz: 'an elderly jazz trumpeter with a hat and a slow smile', fed: 'a retired detective who still notices everything', boxer: 'a boxer nine days before a fight', fisher: 'an old fisherman who exaggerates', baller: 'a young basketball player with big dreams', reporter: 'a local newspaper reporter always after a story', nurse: 'an emergency room nurse after a double shift', roadcrew: 'a road worker who guards a hole in the street', marta: 'a photographer who is always waiting for the light', chef: 'a hot-blooded restaurant chef on a smoke break', velvet: 'the big, soft-spoken man who owns the club', miko: 'Miko, a small-time hustler who lost a yacht', cal: 'Cal, a charming ex-boat mechanic with bad luck', wren: 'Wren, a sharp-tongued getaway driver' };
const HEAD_ = {}, LINES = {}, TWIN = { sheriff: 'cop1', swat: 'cop2' }; let index = null;
// ---- the recordings (gen/voice/talk.py): a few packs, three kinds of people each. Only the part that belongs to who you talk to is asked for; a server that sends the whole file is fine too
const pack = w => { w = TWIN[w] || w; return LINES[w] ||= (async () => {
  const M = await (index ||= import('./voice/talk.js')), e = M.default[w]; if (!e?.[2]) return null; HEAD_.b ||= Uint8Array.from(atob(M.HEAD), c => c.charCodeAt(0)); const at = new Map(); let n = 0; for (const q of e[2].split(',')) { const [k, l] = q.split(' '), m = parseInt(l, 36); at.set(k, [n, m]); n += m; }
  const r = await fetch(new URL(`./voice/talk${e[0]}.webm`, import.meta.url), { headers: { Range: `bytes=${e[1]}-${e[1] + n - 1}` } }); if (!r.ok) return null; let b = new Uint8Array(await r.arrayBuffer()); if (r.status != 206 || b.length > n) b = b.slice(e[1], e[1] + n); if (b.length != n) return null;
  return { has: t => at.has(vkey(w, t)), cut(t) { const q = at.get(vkey(w, t)); if (!q) return null; const o = new Uint8Array(HEAD_.b.length + q[1]); o.set(HEAD_.b); o.set(b.subarray(q[0], q[0] + q[1]), HEAD_.b.length); o.fill(0, HEAD_.b.length + 10, HEAD_.b.length + 14); /* every clip starts at zero */ return o.buffer; } };
})().then(p => LINES[w].now = p, () => null); };

export class Talk {
  constructor() {
    this.on = null; this.ok = 1; this.last = [];
    on('popped', (p, by) => this.note(by === G.player ? 'You shot somebody right here' : 'Somebody got shot right here', p.x, p.z)); on('blast', (x, y, z) => this.note('Something blew up over there', x, z));
    const f = $('#ask'), i = $('#ask input'); f.onsubmit = e => { e.preventDefault(); const t = i.value.trim(); i.value = ''; if (!t) return i.focus(); if (this.want) return this.got(t); this.say(t); }; f.onclick = e => { if (e.target.closest('[data-a=bye]')) this.want ? this.got('') : this.end(1); }; i.onkeydown = e => { e.stopPropagation(); if (e.key == 'Escape') this.want ? this.got('') : this.end(1); }; i.onkeyup = e => e.stopPropagation();
  }
  note(t, x, z) { this.last.push([G.t, t, x, z]); if (this.last.length > 6) this.last.shift(); }
  can(p) { return !this.on && !!p && !p.foe && !p.o?.mission && !G.mission && !G.cine; }

  begin(p) {
    if (!this.can(p)) return; const S = G.social, s = S.soul(p); p.stand?.(); if (!p.room && p.st != 'sit') { S.take(p, 'face', { T: 1e4 }); } p.gl = G.t + 9; this.on = { p, s, log: p.said ||= [], n: 0 }; G.input.lx = G.input.ly = 0; document.exitPointerLock?.(); document.body.classList.add('asking'); const f = $('#ask'), i = $('#ask input'); f.hidden = false; i.disabled = false; i.placeholder = 'Say something to ' + s.name; $('#say').innerHTML = ''; s.hi0 = s.met; pack(s.w); this.known(p, s); i.focus({ preventScroll: true }); G.buzz?.(8);
  }
  // somebody you have met, over the phone. p stands in for a body that is somewhere else in town
  call(id) {
    const L_ = G.pal, m = id == 'pal' ? L_?.who && ['pal', L_.who, 0, L_.name, 2, .85, 0, 0, G.opt.palFacts || []] : G.social.mem.get(id), P = G.player; if (!m || this.on || G.mission || G.cine) return 0; const sex = FOLK[m[1]] ? sexOf(m[1]) : 'm', s = { w: ROLE[m[1]] ? m[1] : 'street', name: m[3], temper: m[4], like: m[5], met: 1, hi: 0, step: 0, heat: 0, calm: 0, pit: 1, facts: m[8] || [] }, p = { far: 1, sid: id, who: m[1], dye: m[2], soul: s, said: (this.calls ||= {})[id] ||= [], p: { sex, who: m[1], express() { } }, a: { play() { }, halt() { } }, o: {}, st: 'call', get x() { return P.x; }, get z() { return P.z; }, y: 0 }; this.on = { p, s, log: p.said, n: 0 }; pack(s.w); Audio.fx('buzz', .4); if (P.st == 'foot') P.phT = 1; document.exitPointerLock?.(); document.body.classList.add('asking'); const f = $('#ask'), i = $('#ask input'); f.hidden = false; i.disabled = false; i.placeholder = 'Say something to ' + s.name; $('#say').innerHTML = ''; setTimeout(() => i.focus({ preventScroll: true }), 60); return 1;
  }
  known(p, s) { s.hi = G.t + 40; if (!s.met) { s.met = 1; } }
  end(bye) {
    const o = this.on; if (!o) return; this.on = null; document.body.classList.remove('asking'); const f = $('#ask'); f.hidden = true; $('#ask input').blur(); const p = o.p; if (p.far) { G.player.phT = 0; const m = G.social.mem.get(p.sid); if (p.sid == 'pal') G.opt.palFacts = p.soul.facts; if (m) { m[5] = Math.round(p.soul.like * 100) / 100; m[8] = p.soul.facts; } G.save(); G.ui.ctl.lock(); return; } if (bye) { if (!p.dead && p.st == 'soc') { p.wv = 1.4; G.player.wv = 1.2; G.social.after(1.1, () => G.social.done(p)); } } G.social.remember(p); G.save(); G.ui.ctl.lock();
  }

  // ---- what whoever answers has to know
  scene(p, s) {
    const A = G.arsenal, h = G.R.time, near = this.last.filter(e => G.t - e[0] < 45 && Math.hypot(e[2] - p.x, e[3] - p.z) < 45).map(e => e[1]), j = G.missions.list.find(m => !G.done[m.id] && (!m.need || G.done[m.need])), P_ = LINES[TWIN[s.w] || s.w]?.now;
    return { hour: h, sky: { rain: 'rain', storm: 'storm', fog: 'fog', cloudy: 'cloudy' }[G.wx] || (h > 6.5 && h < 19 ? 'sunny' : 'clear'), zone: G.ui.zone(), town: VENICE ? 'Venice' : 'Last Resort', near, news: G.paper.log.filter(q => q.s && G.t - q.t < 400).map(q => q.s.replace(/[.]$/, '')), gun: !p.far && A?.out && !GUNS[A.cur].melee, money: G.money, places: spots(), job: j && { who: j.who, name: j.name, at: j.at }, far: p.far, pal: p.sid == 'pal', cop: !!p.cop, has: P_ && !p.far ? P_.has : P_?.has };
  }
  think(t, p, s, o) { return answer(t, s, o.m ||= {}, this.scene(p, s)); }
  async say(t) {
    const o = this.on; if (!o || o.busy) return; const { p, s } = o, P = G.player, i = $('#ask input'), dur = .5 + t.length * .055; o.busy = 1; i.disabled = true; i.placeholder = '…'; if (G.ui.touch) i.blur(); P.hero.lip = lip(t, dur); P.tk = dur; if (P.st == 'foot' && P.v < .5) G.social.move(P.a, pick(R, ['talkA', 'talkB', 'talk']), { mask: 'up', at: R() * 2, end: dur, id: 'tk' }); G.ui.heard(lead.name, t, Math.max(3, dur + 2), P, 1); G.social.talking = G.t + dur;
    o.log.push(t); const line = G.ui.hold(s.name, p), t0 = performance.now(); line.set('…'); await Promise.race([pack(s.w), new Promise(r => setTimeout(r, 1800))]); let r; try { r = this.think(t, p, s, o); } catch (e) { console.error(e); r = { say: 'Huh.', vo: [null], act: 'stay', feel: 0 }; }
    await new Promise(q => setTimeout(q, Math.max(0, Math.min(1500, 350 + t.length * 26) - (performance.now() - t0)))); /* they let you finish */ if (p.dead || p.gone || this.on !== o) { line.set(''); line.end(0); o.busy = 0; return; }
    line.set(r.say); const d = await this.voice(p, s, r); line.end(d + 1.4); if (r.unfact) s.facts = (s.facts || []).filter(f => !/^owes me/.test(f)); if (r.fact) { const k = r.fact.split(' ').slice(0, 2).join(' '), one = /^(is called|comes from|works as|owes me|says they|was having|had a)/.test(r.fact); s.facts = [...(s.facts || []).filter(f => f != r.fact && !(one && f.startsWith(k))), r.fact].slice(-5); } if (r.feel) { if (p.far) s.like = clamp(s.like + r.feel * .11, -1, 1); else G.social.like(p, r.feel * .11); }
    const L = r.act && r.act != 'stay' ? [r.act + ' ' + (r.arg || '')] : []; L.push(...(r.acts || [])); L.forEach((q, n) => G.social.after(Math.min(d * .55, 2.2) + n * 1.1, () => { const [k, ...a] = q.trim().split(' '), e = { ...r, act: k, arg: a.join(' ') }; if (p.far) this.hung(p, s, e, o); else if (!p.dead && !p.gone) this.act(p, s, e, o); })); if (!L.length && !p.far) this.act(p, s, { ...r, act: 'stay' }, o); if (!p.far) G.social.remember(p); if (this.on === o) { o.busy = 0; o.n++; i.disabled = false; i.placeholder = 'Answer ' + s.name; if (!G.ui.touch) i.focus({ preventScroll: true }); }
  }
  // one answer in your own words, outside a conversation: resolves with it, or '' if you would rather not
  one(ph) { const f = $('#ask'), i = $('#ask input'); f.hidden = false; i.disabled = false; i.value = ''; i.placeholder = ph; document.exitPointerLock?.(); document.body.classList.add('asking'); setTimeout(() => i.focus({ preventScroll: true }), 40); return new Promise(r => this.want = r); }
  got(t) { const r = this.want; this.want = null; $('#ask').hidden = true; $('#ask input').blur(); document.body.classList.remove('asking'); r?.(t); }
  // an officer at your window, and you talk. Answers with what they decide (law.js knows the rest) and how long they take to say it, or null
  async plead(s, name, hot) {
    const w = TWIN[s.who] || s.who; pack(w); const t = await this.one('What do you tell the officer?'), P = G.player, q = s.p; if (!t || !q) return null; const d = .6 + t.length * .055; P.hero.lip = lip(t, d); s.on = 'me'; G.ui.sub(lead.name, t); const r = officer(t, { mood: s.mood ?? .5, hot, fans: G.gull?.fans || 0 }); await new Promise(r => setTimeout(r, Math.min(d, 2.6) * 1000)); s.on = 'law'; G.ui.sub(name, r.say); const L = .4 + await this.voice(q, { ...G.social.soul(q), w }, { say: r.say, vo: [r.say] }); setTimeout(() => G.ui.sub(), L * 1000 + 200); return { act: r.act, say: r.say, d: L + .2 };
  }
  // out loud, from the recordings, and the mouth moves with it. What nobody could record (your name, your own words back) is mumbled. Answers with how long it takes
  async voice(p, s, r) {
    const t = r.say; let d = .5 + t.length * .056, buf = null; const quiet = G.opt.vol < .03 || G.opt.voices === false;
    if (!quiet) try { if (r.rec) { const w = TWIN[s.w] || s.w, V = street(w) || (await new Promise(q => setTimeout(q, 250)), street(w)), b = V?.[vkey(w, t)]; if (b) buf = await Audio.clip(b); } else if (r.vo?.some(Boolean)) { const V = LINES[TWIN[s.w] || s.w]?.now, B = await Promise.all(r.vo.map(q => q && V ? Audio.clip(V.cut(q)) : null)); if (B.some(Boolean)) buf = Audio.join(B, .14, .55); } } catch (e) { buf = null; }
    const M = r.vo && r.vo[0] === null; if (buf) { d = buf.duration; if (p.far) Audio.voice(buf, 1); else Audio.say(buf, p, { r: s.pit || 1, v: 1.1 }); } if (!quiet && (!buf && r.vo?.length !== 0 || M)) Audio.person(p, 'chat');
    p.mouth = G.t + d; p.sT = G.t + d; p.p.lip = lip(t, d); if (p.st != 'sit' && t.length > 24 && !p.far) G.social.move(p.a, pick(R, ['talkA', 'talkB', 'talk']), { mask: 'up', at: R() * 2, end: d, id: 'tk' }); return d;
  }
  // ---- what they do about it
  act(p, s, r, o) {
    const S = G.social, P = G.player, a = p.a, k = r.act, mv = (n, q) => S.move(a, n, { mask: 'up', ...q }), over = () => { if (this.on === o) this.end(); }; p.p.express(r.feel > 0 ? 'smile' : r.feel < -1 ? 'angry' : r.feel < 0 ? 'sad' : 'calm', clamp(.4 + Math.abs(r.feel) * .3), 3);
    if (k == 'laugh' || k == 'shrug') mv(k); else if (k == 'nod') a.play('yes', { mask: 'up', speed: 1.3, end: 1.7 }); else if (k == 'no') mv('shoo'); else if (k == 'dance') { a.play('dance', { fade: .3, out: .4, end: 6, id: 'mv' }); }
    else if (k == 'bye') { over(); p.wv = 1.4; S.after(1, () => S.done(p)); } else if (k == 'leave') { over(); S.leave(p, 1.9, 8); } else if (k == 'run') { over(); S.flee(p); } else if (k == 'cops') { over(); S.flee(p, 3.4); S.after(1.6, () => { if (!p.dead && !G.mission) { G.police.crime(1.3, s.name + ' called the police', 1); } }); } else if (k == 'fight') { over(); s.temper == 4 && s.like < -.6 ? S.draw(p) : S.square(p); }
    else if (k == 'shake') { if (P.st == 'foot' && p.st == 'soc') G.meet.shake(P, p, { long: 3.5 }); } else if (k == 'photo') { over(); if (P.st == 'foot') { S.take(p, 'fan', {}); G.gull.selfie(p); } } else if (k == 'follow') { over(); this.come(p, s); }
    else if (k == 'give') { const n = clamp(parseInt(r.arg) || 20, 1, 200); if (s.gave) return; s.gave = 1; a.play('give', { mask: 'up', fade: .15, speed: 1.8, end: 3, out: .3 }); S.after(1.1, () => { G.money += n; Audio.coin(); G.ui.toast('From ' + s.name, '+$' + n); }); }
    else if (k == 'take') { const n = Math.min(parseInt(r.arg) || 0, Math.max(0, Math.floor(G.money))); if (n > 0) { G.money -= n; if (P.st == 'foot') P.a.play('give', { mask: 'up', fade: .15, speed: 1.8, end: 3, out: .3 }); Audio.coin(); G.ui.toast('To ' + s.name, '−$' + n); } }
    else if (k == 'point' && r.arg == '@job') { const j = this.scene(p, s).job; mv('show', { speed: 1.3, end: 3 }); if (j?.at) { G.way = [j.at[0], j.at[1]]; S.after(.8, () => G.ui.toast(j.name, j.who + ' is on your map')); } }
    else if (k == 'point') { const q = spots().find(q => r.arg && (q[0].toLowerCase().includes(r.arg.replace(/^the /, '')) || r.arg.includes(q[0].toLowerCase()))); mv('show', { speed: 1.3, end: 3 }); if (q) { G.way = [q[1], q[2]]; S.after(.8, () => G.ui.toast(s.name + ' showed you the way', q[0] + ' is on your map')); } }
  }
  // the end of a phone call: they turn up, send a car, or call somebody else
  hung(p, s, r, o) {
    const k = r.act, P = G.player; if (k == 'stay' || !/^(bye|cops|ride|come)$/.test(k)) return; if (this.on === o) this.end(); if (k == 'cops') { G.social.after(3, () => G.police.crime(1.2, s.name + ' reported you', 1)); return; } if (k == 'ride') { G.social.after(2, () => { if (!G.mission) G.summon(s.like > .6 ? 'marlin' : 'calypso'); }); return; }
    if (k == 'come' && p.sid == 'pal') { G.social.after(1.5, () => { if (G.pal.st == 'away') G.pal.offer?.()?.f?.(); }); return; }
    if (k == 'come') G.social.after(4, () => { if (G.mission) return; const a = G.camc.yaw + Math.PI + (R() - .5), q = post(P.x + Math.sin(a) * 26, P.z + Math.cos(a) * 26), n = new G.Ped(q.x, q.z, { folk: p.who, dye: p.dye, h: q.h, st: 'idle' }); n.sid = p.sid; n.soul = G.social.soul(n); n.known = 1; this.come(n, n.soul); G.social.after(1, () => G.social.say(n, 'pal', { now: 1, far: 40 })); });
  }
  // somebody who comes along: on foot behind you, and in the car if there is a seat
  come(p, s) { this.mates = (this.mates || []).filter(m => !m.dead && !m.gone); while (this.mates.length > 1) this.loose(this.mates.shift()); G.social.done(p); p.st = 'follow'; p.guide = null; p.hold = 1e9; p.o.keep = 1; p.along = G.t + 240; this.mates.push(p); G.ui.toast(s.name + ' is coming along', 'On foot and in your car, for a while'); }
  loose(p) { if (p.out_) { p.out_(); p.out_ = null; } p.along = 0; p.o.keep = 0; p.hold = 0; if (!p.dead && p.st != 'ko' && p.st != 'down') { p.st = p.loop ? 'walk' : 'idle'; p.t = 2; } }
  update(dt) {
    const o = this.on, P = G.player; if (o) { const p = o.p, d = G.dist(p.x, p.z); if (p.far) { if (G.mission || G.cine || G.paused || P.st == 'pop') this.end(); return void this.ride(P); } if (p.dead || p.gone || d > 8 || G.mission || G.cine || G.paused || P.st == 'pop' || p.st == 'flee' || p.foe) this.end(); else { p.gl = G.t + 2; if (p.so?.k == 'face') p.so.t = 0; G.social.hold = p; } }
    this.ride(P);
  }
  ride(P) {
    if (!this.mates?.length) return; const c = P.car; for (const m of [...this.mates]) {
      if (m.dead || m.gone || G.mission || G.t > m.along || G.dist(m.x, m.z) > 90) { this.mates.splice(this.mates.indexOf(m), 1); if (!m.dead && !m.gone) { this.loose(m); if (G.dist(m.x, m.z) < 12) m.wv = 1.5; } continue; }
      if (m.out_ && (P.car !== m.inCar || m.inCar.dead)) { m.out_(); m.out_ = null; m.st = 'follow'; } else if (!m.out_ && c && P.st == 'drive' && !c.S.heli && !c.S.moto && !c.S.boat && c.speed < 2.5 && G.dist(m.x, m.z) < 8 && !G.pal?.m?.riding && !this.mates.some(q => q.out_)) { m.out_ = Run.prototype.ride.call({ items: [] }, m, c); m.inCar = c; }
    }
  }
}
