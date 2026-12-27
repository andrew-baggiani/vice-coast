// Real trees. Near ones are light versions of photo-scanned trees: trunk, limbs, and sprays of the scan's own leaves (gen/scan/trees.py).
// Far ones are pictures of the same tree taken from eight sides, on a single quad that turns to the camera.
import { THREE, U, mat } from './core.js'; import T from './scan/trees.js';
const dec = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
export const pic = (n, srgb, flip = true) => { const t = new THREE.Texture(), im = new Image(); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; t.flipY = flip; im.onload = () => { t.image = im; t.needsUpdate = true; }; im.src = `tex/scan/${n}.webp`; return t; };
const near = d => {
  const n = d.n, q = new Uint16Array(dec(d.pos).buffer), P = new Float32Array(n * 3), g = new THREE.BufferGeometry(); for (let i = 0; i < n * 3; i++) P[i] = d.lo[i % 3] + q[i] / 65535 * (d.hi[i % 3] - d.lo[i % 3]);
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(dec(d.nor).buffer), 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(dec(d.uv).buffer), 2, true)); g.setAttribute('aC', new THREE.BufferAttribute(dec(d.c), 1, true)); g.setAttribute('aS', new THREE.BufferAttribute(dec(d.s), 1)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(dec(d.idx).buffer), 1)); return g;
};
const TINT = `vec2 ip_=vec2(0.);
#ifdef USE_INSTANCING
ip_=instanceMatrix[3].xz;
#endif
float h_=fract(sin(dot(floor(ip_),vec2(12.99,78.23)))*43758.5);`;
// light that comes through the leaves when the sun is behind them
const THRU = k => `{vec3 L_=normalize((viewMatrix*vec4(uSunDir,0.)).xyz),V_=normalize(vViewPosition);float b_=pow(max(dot(-V_,L_)*.55+.45,0.),3.)*vLf;reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.08,1.06,.58)*uSunCol*b_*${k}*farSh(vWP)*cloudSh(vWP);}`;
// cut-outs thin away as they shrink; give some of it back
const FAT = (m, w, h) => { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <alphamap_fragment>', `#include <alphamap_fragment>\n{vec2 d_=fwidth(vAlphaMapUv)*vec2(${w}.,${h}.);diffuseColor.a*=1.+.30*max(0.,log2(max(max(d_.x,d_.y),1e-3)));}`); }; return m; };
export function trees(lite) {
  const O = {}; for (const k in T) {
    const d = T[k], s = lite ? '512' : '', w = lite ? 1024 : 2048, gain = { broad: 1.55, gnarl: 1.5, isle: 1.5, slim: 1.5 }[k] || 1.5;
    const m = FAT(mat({ key: 'flora', map: pic(k + '_c' + s, 1), alphaMap: pic(k + '_m' + s), alphaTest: .45, alphaToCoverage: true, side: THREE.DoubleSide, roughness: .74, envMapIntensity: .45, uniforms: { uGain: { value: gain } }, v: { head: 'attribute float aS,aC;varying float vC,vLf;varying vec3 vT;', begin: TINT + `vC=aC*1.2;vLf=aS;vT=mix(vec3(1.),mix(vec3(.86,1.,.82),vec3(1.10,1.02,.86),h_),aS);
float w1=sin(uTime*(1.1+uWind)+ip_.x*.13+ip_.y*.17),w2=sin(uTime*(3.1+uWind*2.)+ip_.x+position.x*1.3+position.z*1.1);float be=.0011*position.y*position.y*(uWind*(1.+.6*w1)+.12*w1);transformed.x+=be;transformed.z+=be*.4*w1;transformed+=vec3(w2*.5,w2*.7,cos(uTime*2.7+position.z*1.4))*aS*(.02+.07*uWind);` }, f: { head: 'varying float vC,vLf;varying vec3 vT;uniform float uGain;', normal: 'normal*=faceDirection;', color: 'diffuseColor.rgb*=vC*vT*mix(1.35,uGain,vLf);', lights: 'reflectedLight.directSpecular*=.5;' + THRU('.15') } }), w, w / 2);
    // ---- the far picture
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, d.h / 2, 0), d.w * .75);
    const turn = `mat3 im_=mat3(instanceMatrix);float sc_=length(im_[1]);vec2 dc_=normalize(cameraPosition.xz-instanceMatrix[3].xz+1e-4);vec3 D_=vec3(dc_.x,0.,dc_.y),R_=vec3(dc_.y,0.,-dc_.x);`, loc = v => `vec3(dot(${v},im_[0]),dot(${v},im_[1]),dot(${v},im_[2]))/sc_`;
    const fm = FAT(mat({ key: 'florafar', map: pic(k + '_fc', 1), alphaMap: pic(k + '_fm'), alphaTest: .42, alphaToCoverage: true, roughness: .8, envMapIntensity: .4, uniforms: { uGain: { value: gain }, uH: { value: d.h }, uW: { value: d.w } }, v: { head: 'uniform float uH,uW;varying float vLf;varying vec3 vT;', normal: turn + `{vec3 n_=normalize(R_*position.x*1.7+vec3(0.,1.,0.)*((position.y-.5)*1.3+.30)+D_*.62);objectNormal=${loc('n_')};}`,
      begin: TINT + `{vec3 w_=R_*position.x*uW+vec3(0.,1.,0.)*(uH*.5+(position.y-.5)*uW);transformed=${loc('w_')};vec2 lo_=vec2(dot(D_,im_[0]),dot(D_,im_[2]))/sc_;float a_=floor(atan(lo_.x,lo_.y)/6.2831853*8.+.5);vMapUv=vec2((mod(a_+8.,8.)+.5+position.x*.994)/8.,uv.y);vAlphaMapUv=vMapUv;}vLf=1.;vT=mix(vec3(.86,1.,.82),vec3(1.10,1.02,.86),h_);` }, f: { head: 'varying float vLf;varying vec3 vT;uniform float uGain;', color: 'diffuseColor.rgb*=vT*uGain;', lights: 'reflectedLight.directSpecular*=.4;' + THRU('.12') } }), 2048, 256);
    O[k] = { near: [[near(d), m]], far: [[g, fm]], h: d.h, w: d.w };
  } return O;
}
