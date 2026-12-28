// Blades of grass round the camera, wherever the ground is lawn or marsh. One draw call: a square of slots that wraps
// round as you move, so only the edge that comes into view is worked out again.
import { THREE, U, mat, lin } from './core.js'; import { terrain, near, onRoad, KEYS, ZN, SEA } from './world.js'; import { G } from './state.js'; import { VENICE } from './place.js'; import { pic, FAT } from './flora.js';
const rnd = (i, j) => { let h = (Math.imul(i, 374761393) + Math.imul(j, 668265263)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// what lies on the ground: 0 nothing recorded, 1 paved, 2 and up a lawn whose top is (v - 2) cm high
export const LAND = { x0: -1012, z0: -1104, c: .75, w: 1800, h: 1990 };
export function lay(M, x0, x1, z0, z1, v) { const c = LAND.c, a = Math.max(0, Math.round((x0 - LAND.x0) / c)), b = Math.min(LAND.w, Math.round((x1 - LAND.x0) / c)), e = Math.max(0, Math.round((z0 - LAND.z0) / c)), f = Math.min(LAND.h, Math.round((z1 - LAND.z0) / c)); if (b > a) for (let j = e; j < f; j++) M.fill(v, j * LAND.w + a, j * LAND.w + b); }
export function layDisc(M, x, z, r, v) { const c = LAND.c; for (let q = -r; q < r; q += c) { const w = Math.sqrt(r * r - q * q); lay(M, x - w, x + w, z + q, z + q + c, v); } }
const at = (M, x, z) => { const i = Math.floor((x - LAND.x0) / LAND.c), j = Math.floor((z - LAND.z0) / LAND.c); return i < 0 || j < 0 || i >= LAND.w || j >= LAND.h ? 0 : M[j * LAND.w + i]; };
export class Turf {
  constructor(scene, map, lite) {
    this.map = map; this.s = .42; this.n = lite ? 60 : 96; const N = this.n * this.n, g = new THREE.InstancedBufferGeometry(), p = [], uv = [], nn = [], I = [];
    for (let k = 0; k < 3; k++) { const a = k * 1.0472, x = Math.cos(a) * .5, z = Math.sin(a) * .5, o = p.length / 3; p.push(-x, 0, -z, x, 0, z, x, 1, z, -x, 1, -z); uv.push(0, 0, 1, 0, 1, 1, 0, 1); for (let q = 0; q < 4; q++) nn.push(0, 1, 0); I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(I); this.T = new Float32Array(N * 4); this.at = new THREE.InstancedBufferAttribute(this.T, 4); this.at.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aT', this.at); g.instanceCount = N; this.cell = new Int32Array(N * 2).fill(1e8); this.foot = { value: new THREE.Vector4(0, 0, 1, 0) };
    const R = (this.n * this.s / 2 - 1).toFixed(1), m = FAT(mat({ key: 'turf', map: pic('turf_c', 1), alphaMap: pic('turf_m'), alphaTest: .40, side: THREE.DoubleSide, alphaToCoverage: true, roughness: .9, envMapIntensity: .3, uniforms: { uFoot: this.foot }, v: { head: 'attribute vec4 aT;uniform vec4 uFoot;varying float vH;', begin: `vH=position.y;float hs=fract(sin(dot(aT.xz,vec2(12.9898,78.233)))*43758.5453),an_=hs*6.283,sc=aT.w;vec3 q_=vec3(position.x*cos(an_)-position.z*sin(an_),position.y,position.x*sin(an_)+position.z*cos(an_));q_.xz*=.46+sc*.9;q_.y*=sc*(.75+.5*fract(hs*17.));
 float gu=.5+.5*sin(dot(aT.xz,vec2(.31,.17))+uTime*(1.6+uWind)),bn=position.y*position.y*sc*(uWind*(.25+.9*gu)+.10);q_.x+=bn;q_.z+=bn*.45*sin(uTime*2.3+hs*9.);vec2 dq=aT.xz-uFoot.xy;float fl=smoothstep(uFoot.z,uFoot.z*.35,length(dq));q_.y*=1.-.78*fl;q_.xz+=normalize(dq+1e-4)*fl*sc*position.y*.8;float rr=${R}*(.58+.42*fract(hs*31.)),dd=distance(aT.xz,cameraPosition.xz);q_.y*=smoothstep(rr,rr*.82,dd)*(aT.y<.1?mix(1.,.45,smoothstep(.45,.75,texture2D(uNoise,aT.xz*.045).r)):1.);transformed=q_+aT.xyz;` }, f: { head: 'varying float vH;', color: 'vec4 nz=texture2D(uNoise,vWP.xz*.11);diffuseColor.rgb*=1.85*(.72+.6*nz.a)' + (VENICE ? '*vec3(1.22,1.66,1.05)' : '') + ';diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.4,.5,.1)))*vec3(1.25,1.05,.58),.22+smoothstep(.40,.8,nz.r)*.5);', normal: 'normal=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);', lights: 'reflectedLight.directSpecular*=.1;reflectedLight.indirectSpecular*=.2;reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.2,1.1,.4)*uSunCol*.06*vH*pow(max(dot(normalize(vWP-cameraPosition),uSunDir),0.),2.);' } }), 512, 256);
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.receiveShadow = true; this.mesh.matrixAutoUpdate = false; this.mesh.name = 'turf'; scene.add(this.mesh);
  }
  // ground height and blade length at a spot, or null where nothing grows
  grow(x, z, h) {
    const v = at(this.map, x, z); let y, s; if (v == 1) return null; if (v) { y = (v - 2) / 100; s = .075 + h * .085; }
    else { if (x > -326 && x < 330 && z > ZN && z < 368) return null; if (x > 322) { let ok = 0; for (const k of KEYS) if (Math.hypot(x - k.x, z - k.z) < k.r * .54) ok = 1; if (!ok) return null; } if (x < -982 || onRoad(x, z, -1.4)) return null; y = terrain(x, z); if (y < SEA - .35) return null; s = y < -.45 ? .75 + h * .7 : .22 + h * .34; }
    for (const c of near(x, z, .1)) if (c.y1 > y + .08 && c.y0 < y + .3) return null; return [y - .01, s];
  }
  update(cam) {
    const { s, n } = this, i0 = Math.floor(cam.x / s) - (n >> 1), j0 = Math.floor(cam.z / s) - (n >> 1), P = G.player; if (P) { const c = P.car; this.foot.value.set(c ? c.x : P.x, c ? c.z : P.z, c ? 2.1 : .62, 0); }
    if (this.i0 !== undefined && Math.abs(i0 - this.i0) < 2 && Math.abs(j0 - this.j0) < 2) return; this.i0 = i0; this.j0 = j0; const { T, cell } = this; let ch = 0, live = 0;
    for (let a = 0, k = 0; a < n; a++) { const i = i0 + (((a - i0) % n) + n) % n; for (let b = 0; b < n; b++, k++) { const j = j0 + (((b - j0) % n) + n) % n; if (cell[k * 2] != i || cell[k * 2 + 1] != j) { cell[k * 2] = i; cell[k * 2 + 1] = j; ch = 1; const h = rnd(i, j), x = (i + .15 + .7 * h) * s, z = (j + .15 + .7 * rnd(j + 7, i - 3)) * s, q = this.grow(x, z, rnd(i + 5, j + 11)); T[k * 4] = x; T[k * 4 + 2] = z; T[k * 4 + 1] = q ? q[0] : -50; T[k * 4 + 3] = q ? q[1] : 0; } if (T[k * 4 + 3]) live++; } }
    if (ch) this.at.needsUpdate = true; this.mesh.visible = live > 0;
  }
}
