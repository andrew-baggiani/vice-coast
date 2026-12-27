// Street furniture made from photo scans (gen/scan/props.py): one material and one pair of sheets for all of it.
import { THREE, mat } from './core.js'; import P from './scan/props.js'; import { pic } from './flora.js';
const dec = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
const C = {}; let M; export const has = k => !!P[k]; export const size = k => P[k].hi.map((v, i) => v - P[k].lo[i]);
export function scanMat(lite) {
  if (M) return M; const s = lite ? '1' : ''; M = mat({ key: 'scan', roughness: .8, metalness: 0, envMapIntensity: .9, uniforms: { uPC: { value: pic('props_c' + s, 1, false) }, uPN: { value: pic('props_n' + s, 0, false) } }, v: { head: 'attribute float aK;varying float vK;varying vec2 vSU;', begin: 'vK=aK;vSU=uv;' }, f: {
    head: `varying float vK;varying vec2 vSU;uniform sampler2D uPC,uPN;vec3 sN;
vec3 pN(vec3 n,vec2 u,vec2 m){vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition);vec2 s=dFdx(u),t=dFdy(u);vec3 q=cross(b,n),r=cross(n,a),T=q*s.x+r*t.x,B=q*s.y+r*t.y;float d=max(dot(T,T),dot(B,B));return normalize((T*m.x+B*m.y)*(d==0.?0.:inversesqrt(d))+n);}`,
    color: 'diffuseColor.rgb*=texture2D(uPC,vSU).rgb;sN=texture2D(uPN,vSU).xyz;', rough: 'roughnessFactor=clamp(sN.z,.12,1.);', normal: 'normal=pN(normal,vec2(vSU.x,-vSU.y),sN.xy*2.-1.);', emissive: 'if(vK>.5)totalEmissiveRadiance+=vec3(1.,.72,.40)*uNight*(vK>1.5?1.6:5.);' } }); return M;
}
export function scanGeo(k, o = {}) { // o: s scale, y lift, a turn, x, z
  const id = k + JSON.stringify(o); if (C[id]) return C[id]; const d = P[k], n = d.n, q = new Uint16Array(dec(d.pos).buffer), p = new Float32Array(n * 3), g = new THREE.BufferGeometry(); for (let i = 0; i < n * 3; i++) p[i] = d.lo[i % 3] + q[i] / 65535 * (d.hi[i % 3] - d.lo[i % 3]);
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(dec(d.nor).buffer), 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(dec(d.uv).buffer), 2, true)); g.setAttribute('aK', new THREE.BufferAttribute(dec(d.k), 1)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(dec(d.idx).buffer), 1));
  if (o.s || o.a || o.x || o.y || o.z) g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(o.x || 0, o.y || 0, o.z || 0), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), o.a || 0), new THREE.Vector3().setScalar(o.s || 1))); return C[id] = g;
}
export function scanSet(list) { // several scans as one geometry: [[name, options], ...]
  const G = list.map(([k, o]) => scanGeo(k, o)), nv = G.reduce((a, g) => a + g.attributes.position.count, 0), ni = G.reduce((a, g) => a + g.index.count, 0), g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'uv', 'aK']) { const a0 = G[0].attributes[k], A = new a0.array.constructor(nv * a0.itemSize); let o = 0; for (const x of G) { A.set(x.attributes[k].array, o); o += x.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(A, a0.itemSize, a0.normalized)); }
  const I = new Uint32Array(ni); let o = 0, b = 0; for (const x of G) { for (const v of x.index.array) I[o++] = v + b; b += x.attributes.position.count; } g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
}
