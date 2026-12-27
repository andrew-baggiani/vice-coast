// Loose kits for street() to instance. No placement or texture request at module load.
import { THREE, unpack, mat } from './core.js';
import kits from './streetKits.js';

const cache = new Map();
export function furnitureGeo(key) {
  if (!cache.has(key)) {
    const { m, uv } = kits[key], g = unpack(m);
    const bytes = Uint8Array.from(atob(uv), c => c.charCodeAt(0));
    g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(bytes.buffer), 2, true));
    cache.set(key, g);
  }
  return cache.get(key);
}

const materials = new Map();
export function furnitureMat(lite = false) {
  const file = lite ? 'street1.webp' : 'street.webp';
  if (!materials.has(file)) {
    const map = new THREE.TextureLoader().load(new URL('../tex/' + file, import.meta.url).href);
    map.flipY = false;
    map.colorSpace = THREE.SRGBColorSpace;
    map.anisotropy = 4;
    materials.set(file, mat({ key: 'streetFurniture', map, roughness: .74 }));
  }
  return materials.get(file);
}
