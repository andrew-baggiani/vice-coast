// Reproduce an aim release during the 620 ms dodge, before traffic audio samples distance.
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
    const started = player.roT > 0;
    G.input.jump = 0;
    player.aiming = false;
    for (let i = 0; i < 14; i++) {
      player.update(.05);
      if (![player.x, player.z, player.h].every(Number.isFinite)) return 'invalid position';
    }
    return started && player.roT <= 0 ? 'finished' : 'roll did not complete';
  });
  assert.equal(result, 'finished');
  console.log('PASS release aim mid-roll');
} finally {
  await close();
}
