// Be anybody. Point at somebody on the street and you are them: their body, their walk, their words, and what the rest of the town thinks of them.
// Whoever you were stays behind and gets on with the day; if the police were after that body, they still are. Go up to your old self, or use the menu, to change back.
import { ROLE } from './talk.js'; import { G, on } from './state.js'; import { LEADS } from './humans.js'; import { lead } from './lead.js'; import { ready } from './story.js'; import { Audio } from './audio.js'; import { groundH } from './world.js';
const FREE = /^(walk|idle|chat|sit|soc|lean|cross|flee|cower|watch)$/;
export class Be {
  constructor() { this.now = null; this.self = null; this.busy = 0; on('mstart', () => this.home(1)); }
  get name() { return this.now?.name || ''; }
  can(p) { const P = G.player; return !!p && !this.busy && !G.mission && !G.cine && !G.talk?.on && !p.foe && !p.dead && !p.gone && !p.room && !p.out_ && !p.o?.mission && !p.o?.giver && !p.scn && FREE.test(p.st) && P.st == 'foot' && !P.busy && !P.air && !lead.lent; }
  async into(p) {
    if (!this.can(p)) return 0; this.busy = 1; const P = G.player, H = P.hero, was = this.now || { name: LEADS[H.who]?.n || lead.name, who: H.who, lead: 1 }; try {
      const id = was.lead ? await ready(H.who) : H.who; if (!this.ok(p)) return 0; const s = G.social.soul(p), c = G.cam, to = [p.x, p.z, p.y, p.h], from = [P.x, P.z, P.h], wanted = G.heat > .3; G.arsenal.stow(); p.stand?.(); p.act?.(); G.camc.fly = { p: c.position.clone(), q: c.quaternion.clone(), t: 0, T: Math.min(.95, .45 + Math.hypot(P.x - p.x, P.z - p.z) * .03) }; Audio.fx('whoosh', .5); G.buzz?.(18);
      const back = p.sid == 'self', body = p.p, sid = p.sid; p.kill(); P.x = to[0]; P.z = to[1]; P.y = P.sy = groundH(to[0], to[1], to[2] + .4); P.h = to[3]; P.v = P.vy = 0; P.a.halt?.(); if (back) { H.become(lead.who); this.now = null; this.self = null; } else { H.wearBody(body); this.now = { name: s.name, who: body.who, dye: body.dye, soul: s, sid }; } G.camc.T = null; G.camc.yaw = to[3]; G.camc.pitch = .12; P.sync?.();
      if (id) { const q = new G.Ped(from[0], from[1], { folk: id, dye: was.dye, h: from[2], st: 'idle' }); if (was.lead) { q.sid = 'self'; q.soul = { ...G.social.soul(q), name: was.name, temper: 1, like: 1, met: 1, facts: [] }; this.self = q; } else { q.sid = was.sid; q.soul = was.soul; } q.hold = was.lead ? 1e9 : 30; q.t = 3; q.p.express('surprise', .8, 2); if (wanted) this.hunted(q, was.name); }
      G.ui.toast(back ? 'Back to being ' + lead.name : 'You are ' + s.name + ' now', back ? '' : wanted ? `The police are still after ${was.name}, not you` : `${was.name} stays here. Walk up to change back, or use the menu`); G.save(); G.paper?.saw('be', back ? `${lead.name} went back to being ${lead.name}` : `${was.name} stopped being ${was.name} and became ${s.name}, ${ROLE[body.who] || 'a local'}, in front of everybody`); return 1;
    } finally { this.busy = 0; }
  }
  ok(p) { return !p.dead && !p.gone && !G.mission && !G.cine && G.player.st == 'foot'; }
  hunted(q, n) { G.heat = 0; G.police.known = null; G.social.after(.4, () => { if (!q.dead && !q.gone) q.scare(G.player.x, G.player.z); }); void n; }
  // home, wherever you are: into your old body if it is about, otherwise right here
  home(now) { if (!this.now) return; const q = this.self; if (!now && q && !q.dead && !q.gone && G.dist(q.x, q.z) < 400) return this.into(q); G.player.hero.become(lead.who); this.now = null; if (q && !q.dead && !q.gone) { q.hold = 0; q.kill(); } this.self = null; if (!now) G.ui.toast('Back to being ' + lead.name, ''); }
  update() { const q = this.self; if (!this.now) return; if (q && (q.dead || q.gone)) this.self = null; }
}
