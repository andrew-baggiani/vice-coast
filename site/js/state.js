// Shared game state and tiny event helpers.
export const G = { t: 0, dt: 0, money: 400, health: 100, stamina: 100, heat: 0, cars: [], peds: [], paused: true, own: ['calypso'], done: {}, best: {}, cards: [], input: { mx: 0, my: 0, lx: 0, ly: 0, gas: 0, brake: 0, steer: 0, hand: 0, sprint: 0, crouch: 0 }, on: {}, stats: {} };
export const on = (e, f) => (G.on[e] = G.on[e] || []).push(f);
export const emit = (e, ...a) => { for (const f of G.on[e] || []) part('on ' + e, () => f(...a)); };
// A net under every part of a frame: when one of them trips over something, the others carry on and the game does not stop. The first time it is reported (reportError, so the
// test tools count it). Tests call G.step without the net and see every mistake where it happens. bye: a thing that keeps tripping is taken out of the world
export const net = { on: 0, n: {} };
export function part(k, f, q, bye) {
  if (!net.on) return f(q);
  try { return f(q); } catch (e) { if (!net.n[k]) (globalThis.reportError || console.error)(e); net.n[k] = (net.n[k] || 0) + 1; if (bye && (q.trips = (q.trips || 0) + 1) > 4) try { bye(q); } catch { } }
}
// how much goes up in smoke. Set in Settings: calm, normal or wild
export const boomK = () => ({ calm: .70, wild: 1.32 })[G.opt?.boom] || 1;
