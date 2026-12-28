// In-game placement checks. Run with CHROME set to the local browser executable.
import {p, shot, close} from './play.mjs';
import kits from '../site/js/kit.js';

const errors = [];
p.on('pageerror', error => errors.push(error.message));
p.on('console', m => {
  if (m.type() === 'error' && /shader|WebGL/i.test(m.text())) errors.push(m.text());
});
const views = {
  lifeguard: [2.7, 10, 3, 7],
  foodtruck: [1.9, -7, 2.5, -4.5],
  yacht: [1, 9, 5, 13],
  fishshack: [2.4, 7, 2, 10],
  excavator: [2.4, 9, 3.5, 7],
  roller: [1.45, -6, 2.2, 6]
};
try {
  await p.waitForFunction(() => window.G?.ready, null, {timeout: 280000});
  await p.evaluate(() => {
    document.getElementById('play').click();
    run(2);
    G.setWeather('clear', 1);
    G.R.time = 14;
    document.querySelectorAll('body > *:not(canvas)').forEach(e => e.style.visibility = 'hidden');
  });
  for (const [name, camera] of Object.entries(views)) {
    const [x, z] = kits[name].place[0];
    await p.evaluate(async ([name, x, z, y, dx, dy, dz]) => {
      const {groundH, SEA, near} = await import('/js/world.js');
      const mesh = G.scene.getObjectByName('kit:' + name);
      if (!mesh?.count) throw Error('Missing mesh for ' + name);
      const tags = mesh.geometry.getAttribute('aKit');
      if (!tags || tags.count !== mesh.geometry.getAttribute('position').count ||
          !mesh.material.userData.u?.uLetters || !tags.array.every(Number.isFinite))
        throw Error('Missing coastal finish for ' + name);
      const [px, py, pz] = mesh.instanceMatrix.array.slice(12, 15);
      const base = name === 'yacht' ? SEA : groundH(x, z, 1, 0);
      if (Math.hypot(px - x, py - base, pz - z) > .01) throw Error('Misplaced ' + name);
      if (!near(x, z, 0).some(c => c.y1 > base + 1)) throw Error('Missing collision for ' + name);
      if (name !== 'yacht') {
        const bounds = mesh.position.clone();
        mesh.geometry.computeBoundingBox();
        const size = mesh.geometry.boundingBox.getSize(bounds);
        const [w, d] = name === 'lifeguard' ? [size.z, size.x] : [size.x, size.z];
        const trees = near(x, z, Math.max(w, d)).filter(c => c.thin && c.y1 > 3 &&
          Math.abs((c.x0 + c.x1) / 2 - x) < w / 2 && Math.abs((c.z0 + c.z1) / 2 - z) < d / 2);
        if (trees.length) throw Error('Tall obstacle inside ' + name);
      }
      G.travel(x + dx, z + dz);
      run(.8);
      G.cam.position.set(x + dx, y + dy, z + dz);
      G.cam.fov = 51;
      G.cam.updateProjectionMatrix();
      G.cam.lookAt(x, y, z);
      G.cam.updateMatrixWorld();
    }, [name, x, z, ...camera]);
    await shot(name);
    console.log('PASS', name, x, z);
  }
  if (errors.length) throw Error(errors.join('\n'));
} finally {
  await close();
}
