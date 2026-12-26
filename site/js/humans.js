// People: loads baked characters, their textures and shading, detail levels and faces.
import { THREE, U, mat, unpack, paint, clamp, lerp, damp, sstep, rng, pick, wrap, GL_BUMP } from './core.js';
import { BONES, BI, NB, inflate, makeRig, newAnim, animate, loadClips } from './motion.js';
import INFO from './folk/info.js';
export { newAnim, animate, makeRig }; const V3 = THREE.Vector3;
export const MORPHS = ['blink', 'jaw', 'smile', 'frown', 'browUp', 'browDown', 'oo', 'ee', 'press', 'teeth', 'squint', 'wide', 'sneer'], MI = Object.fromEntries(MORPHS.map((m, i) => [m, i]));
const PART = ['skin', 'eye', 'mouth', 'brow', 'hair', 'top', 'bottom', 'accent', 'shoes', 'metal', 'hat', 'glass', 'extra', 'under', 'sole'];
// surface per part: roughness, metalness, kind (0 cloth 1 skin 2 hair 3 eye 4 shiny 5 mouth)
const SURF = { skin: [.50, 0, 1], eye: [.06, 0, 3], mouth: [.28, 0, 5], brow: [.8, 0, 2], hair: [.48, 0, 2], top: [.86, 0, 0], bottom: [.88, 0, 0], accent: [.7, 0, 0], shoes: [.5, 0, 4], metal: [.22, 1, 4], hat: [.85, 0, 0], glass: [.05, .3, 4], extra: [.5, 0, 4], under: [.9, 0, 0], sole: [.75, 0, 4] };
export const skinMat = tex => mat({
  key: 'folk', uniforms: { uPA: { value: tex.a }, uPN: { value: tex.n }, uHurt: { value: 0 } }, rim: .42, roughness: 1, metalness: 1, envMapIntensity: 1, side: THREE.DoubleSide, alphaToCoverage: true,
  v: { head: 'attribute vec4 aC;attribute vec4 aS;attribute vec2 aU;varying vec3 vC;varying vec4 vS;varying vec2 vU;flat varying float vLy;', begin: 'vC=aC.rgb;vS=aS;vU=aU;vLy=floor(aC.a*65535.+.5);' },
  f: {
    head: GL_BUMP + `uniform highp sampler2DArray uPA,uPN;varying vec3 vC;varying vec4 vS;varying vec2 vU;flat varying float vLy;vec4 pn_;vec3 hT_;`,
    color: `float kd=floor(vS.z*16.+.5);bool ty=kd>7.5;if(ty)kd-=8.;pn_=texture(uPN,vec3(vU,vLy));{vec2 sz=vec2(textureSize(uPN,0).xy);vec2 dx=dFdx(vU)*sz,dy=dFdy(vU)*sz;float mip=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy))));float o=pn_.b*(1.+mip*.22);float fw=max(fwidth(o),.02);o=clamp((o-.5)/fw+.5,0.,1.);if(o<.05)discard;diffuseColor.a=o;}
vec3 tc=texture(uPA,vec3(vU,vLy)).rgb;diffuseColor.rgb=tc*vC*(ty?2.:1.);float ao_=vS.w;
if(kd==0.){float w=texture2D(uNoise,vU*61.).g;diffuseColor.rgb*=.94+.12*w;}`,
    rough: 'roughnessFactor=vS.x;if(kd==1.){float l=dot(diffuseColor.rgb,vec3(.33));roughnessFactor=clamp(.56-.10*texture2D(uNoise,vU*23.).r+(.5-ao_)*.2,.3,.8);}if(kd==2.)roughnessFactor=.62;', metal: 'metalnessFactor=vS.y;',
    normal: `{vec3 p=-vViewPosition;vec3 q0=dFdx(p),q1=dFdy(p);vec2 s0=dFdx(vU),s1=dFdy(vU);vec3 N=normal,a1=cross(q1,N),a0=cross(N,q0),T=a1*s0.x+a0*s1.x,B=a1*s0.y+a0*s1.y;float d=max(dot(T,T),dot(B,B));float sc=d==0.?0.:faceDirection*inversesqrt(d);vec2 t=pn_.xy*2.-1.;if(kd==3.)t*=0.;if(kd==0.)t+=(vec2(texture2D(uNoise,vU*47.).g,texture2D(uNoise,vU.yx*47.+.3).g)-.5)*.10;normal=normalize(T*(t.x*sc)+B*(t.y*sc)+N*sqrt(max(.05,1.-dot(t,t))));hT_=normalize(B+1e-5);}`,
    lights: `reflectedLight.indirectDiffuse*=ao_;reflectedLight.indirectSpecular*=ao_*ao_;reflectedLight.directDiffuse*=mix(1.,ao_,.6);reflectedLight.directSpecular*=ao_;
if(kd==1.){vec3 L=normalize((viewMatrix*vec4(uSunDir,0.)).xyz);float nl=dot(normal,L);float w=smoothstep(-.40,.10,nl)*smoothstep(.42,.02,nl);reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.62,.15,.07)*w*uSunCol*.17*ao_;vec3 Vv=normalize(vViewPosition);float bk=pow(max(dot(Vv,-normalize(L+normal*.45)),0.),4.);reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.9,.22,.10)*bk*uSunCol*.07;}
if(kd==2.){vec3 L=normalize((viewMatrix*vec4(uSunDir,0.)).xyz),Vv=normalize(vViewPosition),Hh=normalize(L+Vv);float sh=(texture2D(uNoise,vU*31.).r-.5)*.35;float th=dot(normalize(hT_+normal*(sh+.12)),Hh),t2=dot(normalize(hT_+normal*(sh-.22)),Hh);float s1=pow(max(1.-th*th,0.),42.),s2=pow(max(1.-t2*t2,0.),12.);float vis=smoothstep(-.25,.5,dot(normal,L));reflectedLight.directSpecular*=.25;reflectedLight.directSpecular+=(vec3(.10)*s1+diffuseColor.rgb*s2*.42)*uSunCol*vis*ao_*.30;reflectedLight.indirectDiffuse+=diffuseColor.rgb*(uAmb+lampLight(vWP))*pow(max(1.-abs(dot(hT_,Vv)),0.),3.)*.35*ao_;}
if(kd==3.){reflectedLight.indirectDiffuse+=diffuseColor.rgb*uAmb*.35;}`
  }
});
// ---- textures: one layer per character
const img = u => new Promise((ok, no) => { const m = new Image(); m.onload = () => ok(m); m.onerror = () => no(new Error('texture ' + u)); m.src = u; });
export async function sheets(count, size, aniso) { // crowd textures come as 4 x 2 sheets
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d', { willReadFrequently: true }), D = [new Uint8Array(size * size * 4 * count), new Uint8Array(size * size * 4 * count)]; await Promise.all(Array.from({ length: Math.ceil(count / 8) }, (_, h) => Promise.all([0, 1].map(async k => { const m = await img(`tex/p/crowd${h}_${'an'[k]}_${size}.webp`); for (let i = h * 8; i < Math.min(count, h * 8 + 8); i++) { g.drawImage(m, (i % 4) * size, ((i % 8) >> 2) * size, size, size, 0, 0, size, size); D[k].set(g.getImageData(0, 0, size, size).data, i * size * size * 4); } })))); return arrays(D, size, count, aniso);
}
function arrays(D, size, n, aniso) { const mk = (d, srgb) => { const t = new THREE.DataArrayTexture(d, size, size, n); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t; }; return { a: mk(D[0], true), n: mk(D[1], false) }; }
export async function layers(names, size, aniso) {
  const n = names.length, c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d', { willReadFrequently: true }), D = [new Uint8Array(size * size * 4 * n), new Uint8Array(size * size * 4 * n)]; await Promise.all(names.map(async (w, i) => { for (let k = 0; k < 2; k++) { const m = await img(`tex/p/${w}_${'an'[k]}_${size}.webp`); g.drawImage(m, 0, 0, size, size); D[k].set(g.getImageData(0, 0, size, size).data, i * size * size * 4); } }));
  return arrays(D, size, n, aniso);
}
// ---- geometry
const und = (u, o, n, w, bits) => { const r = new Array(w); for (let c = 0; c < w; c++) { const a = bits == 16 ? new Uint16Array(n) : new Uint8Array(n); let v = 0; if (bits == 16) { for (let i = 0; i < n; i++) { v = v + (u[o.p + i] | u[o.p + n + i] << 8) & 65535; a[i] = v; } o.p += n * 2; } else { for (let i = 0; i < n; i++) { v = v + u[o.p + i] & 255; a[i] = v; } o.p += n; } r[c] = a; } return r; };
export async function kit(name, morphs = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) {
  const h = (await import(`./folk/${name}.js`)).default, u = await inflate(h.z); h.z = null; const o = { p: 0 }, n = h.n, P = new Float32Array(n * 3), N = new Int8Array(n * 4), T = new Uint16Array(n * 2), SI = new Uint8Array(n * 4), SW = new Uint8Array(n * 4); und(u, o, n, 3, 16).forEach((a, c) => { const s = (h.hi[c] - h.lo[c]) / 65535; for (let i = 0; i < n; i++) P[i * 3 + c] = h.lo[c] + a[i] * s; }); und(u, o, n, 3, 8).forEach((a, c) => { for (let i = 0; i < n; i++) N[i * 4 + c] = a[i] << 24 >> 24; }); und(u, o, n, 2, 16).forEach((a, c) => { for (let i = 0; i < n; i++) T[i * 2 + c] = a[i]; }); und(u, o, n, 4, 8).forEach((a, c) => { for (let i = 0; i < n; i++) SI[i * 4 + c] = a[i]; }); und(u, o, n, 4, 8).forEach((a, c) => { for (let i = 0; i < n; i++) SW[i * 4 + c] = a[i]; });
  const part = und(u, o, n, 1, 8)[0], ao = und(u, o, n, 1, 8)[0], ni = h.lod.reduce((a, b) => a + b, 0), I = und(u, o, ni, 1, 16)[0], ids = und(u, o, h.m, 1, 16)[0], md = und(u, o, h.m, 39, 8), B = THREE.BufferAttribute, at = { position: new B(P, 3), normal: new B(N, 4, true), aU: new B(T, 2, true), skinIndex: new B(SI, 4), skinWeight: new B(SW, 4, true) }; const mo = morphs.map(k => { const d = new Float32Array(n * 3), s = h.ms[k] / 127; for (let i = 0; i < h.m; i++) for (let c = 0; c < 3; c++) d[ids[i] * 3 + c] = (md[k * 3 + c][i] << 24 >> 24) * s; return new B(d, 3); });
  return { name, h, n, part, ao, at, index: new B(I, 1), lod: h.lod, J: Float32Array.from(h.J.flat()), mo, morphs, geo: {}, tint: new Set(h.tint) };
}
const lin = new THREE.Color();
export function dress(k, dye, id, layer) { // colour a kit; geometry is shared by everyone wearing the same thing
  if (k.geo[id]) return k.geo[id]; const n = k.n, C = new Uint16Array(n * 4), S = new Uint8Array(n * 4), pal = PART.map((p, i) => { const s = SURF[p], t = k.tint.has(i); lin.set(t && dye[p] ? dye[p] : '#ffffff'); return [Math.min(lin.r, 1) * 65535, Math.min(lin.g, 1) * 65535, Math.min(lin.b, 1) * 65535, s[0] * 255, s[1] * 255, (s[2] + (t ? 8 : 0)) / 16 * 255 + .5]; });
  for (let i = 0; i < n; i++) { const p = pal[k.part[i]]; C[i * 4] = p[0]; C[i * 4 + 1] = p[1]; C[i * 4 + 2] = p[2]; C[i * 4 + 3] = layer; S[i * 4] = p[3]; S[i * 4 + 1] = p[4]; S[i * 4 + 2] = p[5]; S[i * 4 + 3] = k.ao[i]; } const aC = new THREE.BufferAttribute(C, 4, true), aS = new THREE.BufferAttribute(S, 4, true); let o = 0;
  return k.geo[id] = k.lod.map((c, l) => { const g = new THREE.BufferGeometry(); for (const a in k.at) g.setAttribute(a, k.at[a]); g.setAttribute('aC', aC); g.setAttribute('aS', aS); g.setIndex(k.index); g.setDrawRange(o, c); o += c; g.boundingSphere = new THREE.Sphere(new V3(0, .95, 0), 1.5); if (!l && k.mo.length) { g.morphTargetsRelative = true; g.morphAttributes.position = k.mo; } return g; });
}
class Body { // shared by the hero, the cast and the crowd
  setup(k, geos, m) { this.k = k; this.geos = geos; this.R = makeRig(k.J); this.a = newAnim(); this.obj = this.R.group; const s = this.mesh = new THREE.SkinnedMesh(geos[0], m); s.bindMode = 'detached'; s.bind(this.R.sk, new THREE.Matrix4()); s.boundingSphere = geos[0].boundingSphere; s.computeBoundingSphere = () => { }; s.castShadow = s.receiveShadow = true; this.obj.add(s); this.mood = new Float32Array(13); this.moodT = new Float32Array(13); this.rest = {}; this.blink = Math.random() * 4; this.gx = this.gy = this.sx = this.sy = 0; this.sacT = 0; this.lod = 0; this.vis = null; }
  level(l) { l = Math.min(l, this.geos.length - 1); if (l == this.lod) return; this.lod = this.R.lod = l; this.mesh.geometry = this.geos[l]; this.mesh.updateMorphTargets(); }
  express(k, amt = 1, hold = 1.4) { const M = { smile: { smile: .9, squint: .25 }, shout: { jaw: .75, wide: .9, browUp: .7 }, grit: { teeth: .8, browDown: .9, squint: .5 }, sad: { frown: .9, browUp: .5 }, angry: { browDown: 1, sneer: .6, frown: .3 }, scared: { wide: 1, browUp: 1, jaw: .35, ee: .5 }, smug: { smile: .5, browDown: .25, squint: .5 }, surprise: { wide: 1, browUp: 1, oo: .6, jaw: .3 }, calm: {} }[k] || {}; this.moodT.fill(0); for (const q in M) this.moodT[MI[q]] = M[q] * amt; this.hold = hold; }
  face(dt) {
    if (this.lod > 0) return; const a = this.a; if ((this.hold = (this.hold || 0) - dt) < 0) { this.moodT.fill(0); for (const q in this.rest) this.moodT[MI[q]] = this.rest[q]; } const T = this.moodT, F = this.mood, V = this.vis; for (let i = 0; i < 13; i++) F[i] = damp(F[i], T[i], 9, dt);
    this.blink -= dt; if (this.blink < -.17) this.blink = Math.random() < .15 ? .12 : 1.6 + Math.random() * 3.6; const bl = this.blink < 0 ? Math.sin(clamp(-this.blink / .17) * Math.PI) : 0; if ((this.sacT -= dt) < 0) { this.sacT = .4 + Math.random() * 1.9; this.sx = (Math.random() - .5) * .22; this.sy = (Math.random() - .5) * .10; } const gx = clamp(a.look * .45 + this.sx, -.45, .45), gy = clamp(-a.lookP * .2 + this.sy, -.25, .25); this.gx = damp(this.gx, gx, 26, dt); this.gy = damp(this.gy, gy, 26, dt); const e = this.R.eye; e[0] = Math.sin(this.gy / 2); e[1] = Math.sin(this.gx / 2); e[2] = Math.cos(Math.hypot(this.gx, this.gy) / 2);
    const m = this.mesh.morphTargetInfluences; if (!m) return; this.k.morphs.forEach((k, i) => { let v = F[k]; if (k == 0) v = Math.max(bl, v); m[i] = v; }); if (V) { const at = (k, x) => { const i = this.k.morphs.indexOf(MI[k]); if (i >= 0) m[i] = clamp(m[i] + x, 0, 1.1); }; at('jaw', V.jaw); at('oo', V.oo); at('ee', V.ee); at('press', V.press); at('teeth', V.teeth); } else if (a.talk > .1) { const j = this.k.morphs.indexOf(1); if (j >= 0) m[j] = clamp(m[j] + a.talk * (.12 + .16 * Math.sin(a.t * 17) * Math.sin(a.t * 5.3) + .10 * Math.sin(a.t * 29))); }
  }
  update(dt) { this.face(dt); animate(this.R, this.a, dt); this.R.carry(); }
}
// ---- the lead
let HK; export const HERO_LOOK = { hair: '#3a241b', print: '#ffffff', tee: '#f4f1ea', pants: '#33456b', shoe: '#17a69a', metal: '#f2b636', shades: false };
const heroDye = L => ({ hair: L.hair, brow: '#1c1210', under: L.tee, bottom: L.pants, shoes: L.shoe, sole: '#f6f2ea', metal: L.metal, extra: '#1b1b20' });
export class Hero extends Body {
  constructor() { super(); this.look = { ...HERO_LOOK }; this.setup(HK, dress(HK, heroDye(this.look), 'h0', 0), HK.mat); this.mat = HK.mat; this.rest = { smile: .22, browUp: .10 }; this.head = { visible: true }; this.n = 0; }
  setLook(l) { Object.assign(this.look, l); const id = 'h' + (++this.n), old = this.geos; const s = heroDye(this.look); this.geos = dress(HK, s, id, 0); if (this.look.print && this.look.print != '#ffffff' && this.look.print != '#e8553d') { const c = new THREE.Color(this.look.print), a = this.geos[0].attributes.aC.array; for (let i = 0; i < HK.n; i++) if (HK.part[i] == 5) { a[i * 4] = clamp(c.r * 1.2 + .12) * 65535; a[i * 4 + 1] = clamp(c.g * 1.2 + .12) * 65535; a[i * 4 + 2] = clamp(c.b * 1.2 + .12) * 65535; } } this.mesh.geometry = this.geos[this.lod]; this.mesh.updateMorphTargets(); for (const g of old) { g.dispose(); } }
}
// ---- everyone else
export const FOLK = {}; let CM = null; export const crowd = () => CM; const ROLE = {}; for (const k in INFO) (ROLE[INFO[k].role || 'town'] = ROLE[INFO[k].role || 'town'] || []).push(k);
export const roleKits = r => (ROLE[r] || []).filter(k => FOLK[k]);
export class Person extends Body {
  constructor(r = Math.random, o = {}) {
    super(); const role = o.who ? 'cast' : o.role || (o.kind == 5 && o.top == '#2b4a7c' ? 'cop' : 'town'); const w = o.who && FOLK[o.who] ? o.who : pick(r, roleKits(role).length ? roleKits(role) : roleKits('town')), k = FOLK[w], I = INFO[w], d = I.dyes, v = Math.floor(r() * d.length); this.who = w; this.sex = I.sex; this.setup(k, dress(k, d[v], v, k.layer), k.mat || CM); const s = .97 + r() * .06; this.obj.scale.set(s, s, s); if (I.sex == 'f') this.a.narrow = .19; this.a.stance = r() < .45 ? 'look' : 'idle'; this.a.stW = 1; this.a.sWalk = r() < .4 ? 'walkF' : r() < .5 ? 'walk2' : 'walk'; this.rest = r() < .5 ? { smile: .15 + r() * .3 } : r() < .5 ? { browDown: .2 } : {}; this.pal = { 1: [d[v].top || '#e8553d'], 4: [d[v].shoes] };
  }
}
export async function loadCast(name, aniso = 8, size = 1024) { if (FOLK[name]) return FOLK[name]; const [k, t] = await Promise.all([kit(name), layers([name], size, aniso)]); k.mat = skinMat(t); k.layer = 0; k.tex = t; return FOLK[name] = k; }
export function dropCast(name) { const k = FOLK[name]; if (!k) return; k.tex.a.dispose(); k.tex.n.dispose(); k.mat.dispose(); delete FOLK[name]; }
export async function loadPeople(q, prog = () => { }) { // boot: clips, hero, first half of the town; the rest streams in after
  const town = Object.keys(INFO).filter(k => INFO[k].role != 'cast'), [hk, ht] = await Promise.all([kit('miko'), layers(['miko'], 1024, 8), loadClips()]); HK = hk; HK.mat = skinMat(ht); prog(.35); const tx = await sheets(town.length, q.folk || 512, 8); CM = skinMat(tx); prog(.7); const one = async w => { const k = await kit(w, [0, 1, 2, 4, 5, 11]); k.layer = town.indexOf(w); FOLK[w] = k; }; const first = q.lite ? town.slice(0, 8).concat(['cop1', 'pelican', 'clerk']) : town; await Promise.all([...new Set(first)].map(one)); prog(1); return Promise.all(town.filter(w => !FOLK[w] && !first.includes(w)).map(one));
}
// plain painted surface for weapons and small props
let PM; export const charMat = () => mat({ key: 'prop', vertexColors: true, ao: true, rim: .3, roughness: 1, metalness: 1, v: { head: 'attribute vec3 aPM;varying vec3 vPM;', begin: 'vPM=aPM;' }, f: { head: 'varying vec3 vPM;', rough: 'roughnessFactor=vPM.x;', metal: 'metalnessFactor=vPM.y;' } }); export const charMaterial = () => PM || (PM = charMat());
export const SKIN = ['#8a5232', '#c98a5e', '#e8b48c', '#5e3822', '#f1c7a5', '#a86a42', '#734428'];
