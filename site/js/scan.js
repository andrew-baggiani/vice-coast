// Street furniture made from photo scans (gen/scan/props.py): one material and one pair of sheets for all of it.
import { THREE, mat } from './core.js'; import P from './scan/props.js'; import { pic } from './flora.js';
const dec = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
// street furniture is there from the start; the furniture for the rooms is a second library with sheets of its own
const C = {}, M = {}; let F = null, wait; const find = k => P[k] || F?.[k]; export const furniture = () => wait ||= import('./scan/furn.js').then(m => { F = m.default; });
export const has = k => !!find(k); export const size = k => { const d = find(k); return d.hi.map((v, i) => v - d.lo[i]); };
export function scanMat(lite, sheet = 'props') {
  if (M[sheet]) return M[sheet]; const s = lite ? '1' : ''; return M[sheet] = mat({ key: 'scan', roughness: .8, metalness: 0, envMapIntensity: .9, uniforms: { uPC: { value: pic(sheet + '_c' + s, 1, false) }, uPN: { value: pic(sheet + '_n' + s, 0, false) } }, v: { head: 'attribute float aK;varying float vK;varying vec2 vSU;', begin: 'vK=aK;vSU=uv;' }, f: {
    head: `varying float vK;varying vec2 vSU;uniform sampler2D uPC,uPN;vec3 sN;
vec3 pN(vec3 n,vec2 u,vec2 m){vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition);vec2 s=dFdx(u),t=dFdy(u);vec3 q=cross(b,n),r=cross(n,a),T=q*s.x+r*t.x,B=q*s.y+r*t.y;float d=max(dot(T,T),dot(B,B));return normalize((T*m.x+B*m.y)*(d==0.?0.:inversesqrt(d))+n);}`,
    color: 'diffuseColor.rgb*=texture2D(uPC,vSU).rgb;sN=texture2D(uPN,vSU).xyz;', rough: 'roughnessFactor=clamp(sN.z,.12,1.);', normal: 'normal=pN(normal,vec2(vSU.x,-vSU.y),sN.xy*2.-1.);', emissive: 'if(vK>.5)totalEmissiveRadiance+=vec3(1.,.72,.40)*uNight*(vK>1.5?1.6:5.);' } });
}
export function scanGeo(k, o = {}) { // o: s scale, y lift, a turn, x, z
  const id = k + JSON.stringify(o); if (C[id]) return C[id]; const d = find(k), n = d.n, q = new Uint16Array(dec(d.pos).buffer), p = new Float32Array(n * 3), g = new THREE.BufferGeometry(); for (let i = 0; i < n * 3; i++) p[i] = d.lo[i % 3] + q[i] / 65535 * (d.hi[i % 3] - d.lo[i % 3]);
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(dec(d.nor).buffer), 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(dec(d.uv).buffer), 2, true)); g.setAttribute('aK', new THREE.BufferAttribute(dec(d.k), 1)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(dec(d.idx).buffer), 1));
  if (o.s || o.a || o.x || o.y || o.z) g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(o.x || 0, o.y || 0, o.z || 0), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), o.a || 0), new THREE.Vector3().setScalar(o.s || 1))); return C[id] = g;
}
export function scanSet(list) { // several scans as one geometry: [[name, options], ...]
  const G = list.map(([k, o]) => scanGeo(k, o)), nv = G.reduce((a, g) => a + g.attributes.position.count, 0), ni = G.reduce((a, g) => a + g.index.count, 0), g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'uv', 'aK']) { const a0 = G[0].attributes[k], A = new a0.array.constructor(nv * a0.itemSize); let o = 0; for (const x of G) { A.set(x.attributes[k].array, o); o += x.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(A, a0.itemSize, a0.normalized)); }
  const I = new Uint32Array(ni); let o = 0, b = 0; for (const x of G) { for (const v of x.index.array) I[o++] = v + b; b += x.attributes.position.count; } g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
}
// everything scanned that stands in one room, as one mesh per library: [[name, x, y, z, turn, scale or [x, y, z]], ...]
export function roomSet(list, lite) {
  const out = []; for (const [sheet, L] of [['props', list.filter(e => P[e[0]])], ['furn', list.filter(e => !P[e[0]] && F?.[e[0]])]]) {
    if (!L.length) continue; const G = L.map(e => scanGeo(e[0])), nv = G.reduce((a, g) => a + g.attributes.position.count, 0), ni = G.reduce((a, g) => a + g.index.count, 0), p = new Float32Array(nv * 3), n = new Int8Array(nv * 3), uv = new Uint16Array(nv * 2), k = new Uint8Array(nv), I = new Uint32Array(ni); let v = 0, i = 0;
    L.forEach(([, x, y, z, a, s], q) => { const A = G[q].attributes, c = Math.cos(a), d = Math.sin(a), [sx, sy, sz] = Array.isArray(s) ? s : [s, s, s], m = A.position.count, ps = A.position.array, ns = A.normal.array; for (let j = 0; j < m; j++) { const X = ps[j * 3] * sx, Z = ps[j * 3 + 2] * sz, o = (v + j) * 3; p[o] = x + X * c + Z * d; p[o + 1] = y + ps[j * 3 + 1] * sy; p[o + 2] = z - X * d + Z * c; const N = ns[j * 3], Q = ns[j * 3 + 2]; n[o] = Math.round(N * c + Q * d); n[o + 1] = ns[j * 3 + 1]; n[o + 2] = Math.round(-N * d + Q * c); } uv.set(A.uv.array, v * 2); k.set(A.aK.array, v); for (const e of G[q].index.array) I[i++] = e + v; v += m; });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(n, 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true)); g.setAttribute('aK', new THREE.BufferAttribute(k, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); const o = new THREE.Mesh(g, scanMat(lite, sheet)); o.castShadow = o.receiveShadow = true; o.matrixAutoUpdate = false; out.push(o);
  } return out;
}
// soft dark patches on the floor where furniture stands: [[x, z, half width, half depth, turn, strength], ...]
let CS; export function contact(list, y) {
  CS ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'attribute vec2 aP;attribute vec3 aH;varying vec2 p;varying vec3 h;void main(){p=aP;h=aH;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 p;varying vec3 h;void main(){float d=length(max(abs(p)-h.xy,0.));gl_FragColor=vec4(0.,0.,0.,h.z*exp(-d*7.)*smoothstep(.34,.18,d));}' });
  const v = [], q = [], b = [], I = []; for (const [x, z, w, d, a, k] of list) { const c = Math.cos(a), s = Math.sin(a), n = v.length / 3; for (const [i, j] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) { const X = i * (w + .34), Z = j * (d + .34); v.push(x + X * c + Z * s, y, z - X * s + Z * c); q.push(X, Z); b.push(w, d, k); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('aP', new THREE.Float32BufferAttribute(q, 2)); g.setAttribute('aH', new THREE.Float32BufferAttribute(b, 3)); g.setIndex(I); g.computeBoundingSphere(); const o = new THREE.Mesh(g, CS); o.renderOrder = 1; o.matrixAutoUpdate = false; return o;
}
