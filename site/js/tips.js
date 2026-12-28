// One-time hints, shown at the moment they are useful. What has been shown is saved with the game.
import { G, on } from './state.js';
const TIPS = { // id: [when, then a title and a line for touch, for keyboard, for a controller]
  people: [s => s.foot && G.social?.q && s.t > 4 && !G.arsenal.out, 'Say something', 'Greet or taunt anyone. They remember you', 'Talk to anyone', 'E is friendly, G is not. They remember you', 'Talk to anyone', '{X} is friendly, D-pad is not. They remember you'],
  duo: [s => s.foot && s.t > 16 && G.pal?.who && G.pal.st == 'away' && !G.near, 'There are two of you', 'Tap the face under the map to call your partner, or to be them', 'There are two of you', 'T calls your partner, or lets you be them', 'There are two of you', 'Down on the D-pad calls your partner, or lets you be them'],
  drive: [s => s.car && !s.car.S.heli && !s.car.S.boat && s.t > 1.2, 'Push the stick to go', 'Pull it back to brake', 'You’re driving', 'W and S go and stop. Shift is nitro', 'You’re driving', 'Right trigger goes, left trigger stops. Right bumper is nitro'],
  drift: [s => s.car?.q && s.car.speed > 17 && s.t > 9, 'Hold Drift in a corner', 'Let go for a boost. It fills your nitro too', 'Hold Space in a corner', 'Let go for a boost. It fills your nitro too', 'Hold {A} in a corner', 'Let go for a boost. It fills your nitro too'],
  hop: [s => s.car?.q && s.t > 26 && s.car.speed > 10, 'Hop jumps the whole car', 'Over traffic, spikes, even roadblocks', 'C jumps the whole car', 'Over traffic, spikes, even roadblocks', '{B} jumps the whole car', 'Over traffic, spikes, even roadblocks'],
  fly: [s => s.car?.S.heli && s.t > .8, 'Hold Up to take off', 'The stick flies it. Hold Down to land', 'Hold Space to take off', 'W, A, S, D fly it. Hold Shift to land', 'Hold the right trigger to take off', 'Left stick flies it. Left trigger lands it'],
  boat: [s => s.car?.S.boat && s.t > 1.2, 'Push the stick to go', 'Hop jumps the wakes. Nitro is under your thumb', 'You’re at the wheel', 'W and S go and stop. Shift is nitro, C hops over wakes', 'You’re at the wheel', 'Right trigger goes. Right bumper is nitro, {B} hops over wakes'],
  aboard: [s => s.car?.S.boat && s.t > 15 && G.boats, 'Pull up beside another boat', 'Tap Jump aboard and it’s yours', 'Pull up beside another boat', 'Press E to jump aboard and it’s yours', 'Pull up beside another boat', 'Press {X} to jump aboard and it’s yours'],
  dock: [s => s.foot && s.t > 5 && G.boats && G.cars.some(c => c.S.boat && !c.ai && !c.sunk && G.dist(c.x, c.z) < 40), 'Take a boat', 'There’s one at most docks. Walk up and get in', 'Take a boat', 'There’s one at most docks. Walk up and press F', 'Take a boat', 'There’s one at most docks. Walk up and press {Y}'],
  boots: [s => !s.car && s.t > 14 && s.foot, 'Jump twice', 'Spring boots. Keep holding to glide down', 'Press Space twice', 'Spring boots. Keep holding to glide down', 'Press {A} twice', 'Spring boots. Keep holding to glide down'],
  magnet: [s => !s.car && s.t > 34 && s.foot && G.cars.some(c => G.dist(c.x, c.z) < 16 && c !== s.car), 'Try the Big Magnet', 'Tap Weapons, grab a car, then throw it', 'Press 5 for the Big Magnet', 'Grab a car, then throw it', 'Try the Big Magnet', 'Bumpers switch. Grab a car, then throw it'],
  heli: [s => !s.car && s.foot && s.t > 5 && G.chase.pads.some(p => p.c && G.dist(p.x, p.z) < 45), 'That helicopter is yours to take', 'Walk up to it and get in', 'That helicopter is yours to take', 'Walk up to it and press F', 'That helicopter is yours to take', 'Walk up to it and press {Y}'],
  gum: [s => G.gad.gums.length > 0, 'Tap the pink button', 'It blows up everything you’ve stuck', 'Press B', 'It blows up everything you’ve stuck', 'Press down on the D-pad', 'It blows up everything you’ve stuck']
};
export class Tips {
  constructor(seen) { this.seen = new Set(seen || []); this.t = 0; this.w = 0; const gone = () => { /* a tip about the car goes when you get out, a tip about walking when you get in */ this.t = 0; const e = document.querySelector('#toast'); if (this.last && e.innerHTML == this.last && G.ui.tq > 0) { G.ui.tq = 0; e.classList.remove('on'); } this.last = 0; }; on('enter', gone); on('exit', gone); }
  update(dt) {
    if (!G.started || G.cine || G.paused) return; this.t += dt; if ((this.w -= dt) > 0 || G.mission || G.heat > 0 && !this.car || G.ui.tq > 0) return; const P = G.player, s = { car: P.st == 'drive' ? P.car : null, foot: P.st == 'foot' && !P.busy, t: this.t };
    for (const k in TIPS) { if (this.seen.has(k) || !TIPS[k][0](s)) continue; this.seen.add(k); this.w = 7; const T = TIPS[k], o = G.ui.touch ? 1 : G.ui.how == 'pad' ? 5 : 3; G.ui.toast(G.ui.glyph(T[o]), G.ui.glyph(T[o + 1])); G.ui.tq = 5; this.last = document.querySelector('#toast').innerHTML; break; }
  }
}
