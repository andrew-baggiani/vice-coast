// Photo-scanned material layers (CC0, see tex/CREDITS.txt) and the rooms behind the windows (rendered by gen/scan/shops.py).
import { THREE, U } from './core.js';
import AVG from './texinfo.js';
const layer = (kind, i, s) => new Promise((ok, no) => { const m = new Image(); m.onload = () => ok(m); m.onerror = () => no(new Error('texture ' + kind + i)); m.src = `tex/${kind}${i}_${s}.webp`; });
export async function loadTextures(size, aniso, progress) {
  const n = AVG.length, c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d', { willReadFrequently: true }); let done = 0;
  const pack = async (kind, srgb) => { const d = new Uint8Array(size * size * 4 * n); await Promise.all(AVG.map(async (_, i) => { const im = await layer(kind, i, size); g.drawImage(im, 0, 0, size, size); d.set(g.getImageData(0, 0, size, size).data, i * size * size * 4); progress?.(++done / (n * 2)); })); const t = new THREE.DataArrayTexture(d, size, size, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
  U.uTA.value = await pack('t', true); U.uTN.value = await pack('n', false); U.uShop.value = await rooms(size > 512 ? 'shops' : 'shops_512', aniso); U.uRooms.value = await rooms('rooms', 0);
}
export const avgGLSL = `const vec3 TAVG[${AVG.length}]=vec3[${AVG.length}](${AVG.map(a => `vec3(${a.map(x => x.toFixed(4)).join(',')})`).join(',')});`;
// aniso 0: not a picture but distances, which nobody may smooth or correct
const rooms = (s, aniso) => new Promise((ok, no) => { const m = new Image(); m.onerror = () => no(new Error('texture shops')); m.onload = () => { const t = new THREE.Texture(m); t.flipY = false; if (aniso) { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; t.minFilter = THREE.LinearMipmapLinearFilter; } else { t.colorSpace = THREE.NoColorSpace; t.format = THREE.RGFormat; t.minFilter = THREE.NearestMipmapNearestFilter; t.magFilter = THREE.NearestFilter; t.unpackAlignment = 1; } t.needsUpdate = true; ok(t); }; m.src = `tex/scan/${s}.webp`; });
