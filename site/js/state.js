// Shared game state and tiny event helpers.
export const G = { t: 0, dt: 0, money: 400, health: 100, stamina: 100, heat: 0, cars: [], peds: [], paused: true, own: ['calypso'], done: {}, best: {}, cards: [], input: { mx: 0, my: 0, lx: 0, ly: 0, gas: 0, brake: 0, steer: 0, hand: 0, sprint: 0, crouch: 0 }, on: {}, stats: {} };
export const on = (e, f) => (G.on[e] = G.on[e] || []).push(f);
export const emit = (e, ...a) => { for (const f of G.on[e] || []) f(...a); };
// how much goes up in smoke. Set in Settings: calm, normal or wild
export const boomK = () => ({ calm: .70, wild: 1.32 })[G.opt?.boom] || 1;
