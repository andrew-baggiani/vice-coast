// Reproduce an aim release during the 780 ms dodge, before traffic audio samples distance.
import assert from 'node:assert/strict';
import { p, close } from './play.mjs';

try {
  await p.waitForFunction(() => window.G?.ready, null, {timeout: 180000});
  const result = await p.evaluate(() => {
    document.getElementById('play').click();
    run(1);
    G.travel(-45, 110);
    const player = G.player;
    Object.assign(G.input, { mx: .7, my: .7, jump: 1 });
    player.aiming = true;
    player.update(.05);
    if (!(player.roT > 0)) return 'roll did not start';
    if (![player.x, player.z, player.h].every(Number.isFinite)) return 'invalid start';
    G.input.jump = 0;
    player.aiming = false;
    // Include the first update above. Sample the whole 780 ms action and one recovery tick.
    for (let i = 0; i < 16; i++) {
      player.update(.05);
      if (![player.x, player.z, player.h].every(Number.isFinite)) return 'invalid position';
    }
    return player.roT <= 0 ? 'finished' : 'roll did not complete';
  });
  assert.equal(result, 'finished');
  console.log('PASS release aim mid-roll');
} finally {
  await close();
}
