// Hero + townspeople: skinned meshes and one procedural animator (IK gait, look-at, springs).
import { THREE, mat, unpack, decI16, mergeGeo, paint, shareGeo, clamp, lerp, damp, sstep, rng, pick, wrap, GL_BUMP } from './core.js';
import A from './people.js';
const V3 = THREE.Vector3, Q = THREE.Quaternion, X = new V3(1, 0, 0), Y = new V3(0, 1, 0), Z = new V3(0, 0, 1);
const B = Object.fromEntries(A.bones.map((b, i) => [b, i]));
// kinds: 0 plain, 1 skin, 2 printed shirt, 3 hair, 4 eye/gloss, 5 denim/fabric
export const charMat = () => mat({
  key: 'char', uniforms: { uInf: { value: 0 } }, vertexColors: true, ao: true, rim: .55, roughness: 1, metalness: 1, envMapIntensity: 1,
  v: { head: 'attribute vec3 aPM;varying vec3 vPM;varying vec3 vBP;uniform float uInf;', begin: `vPM=aPM;vBP=position;if(uInf>.001){float tw=smoothstep(.60,.92,position.y)*(1.-smoothstep(1.37,1.47,position.y))*(1.-smoothstep(.30,.40,abs(position.x)));vec3 c=vec3(0.,1.12,.02);vec3 dd=transformed-c;float wob=.02*uInf*sin(uTime*23.+position.y*9.);transformed=mix(transformed,c+normalize(dd+1e-4)*(.24+.40*uInf+wob),tw*min(1.,uInf*1.25));transformed+=normal*uInf*(.050+wob)*(1.-tw)*(1.-smoothstep(1.44,1.52,position.y)*.65);}` },
  f: {
    head: GL_BUMP + `varying vec3 vPM;varying vec3 vBP;
float petal(vec2 p,float r){float a=atan(p.y,p.x),d=length(p);return smoothstep(.06,-.02,d-r*(.62+.38*abs(cos(a*2.5))));}
vec3 floral(vec3 base,vec3 bp,float side){vec2 uv=vec2(bp.x+bp.z*.8*side,bp.y)*8.5;vec2 i=floor(uv);vec3 c=base;
 for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=i+vec2(x,y);float h=hash1(g);vec2 o=vec2(hash1(g+3.1),hash1(g+7.7));vec2 p=uv-g-.2-.6*o;float a=h*6.28;p=mat2(cos(a),-sin(a),sin(a),cos(a))*p;
  vec2 q=p-vec2(.28,.1);float lf=smoothstep(.04,-.02,length(q*vec2(1.,2.8))-.36)*step(.25,h);c=mix(c,mix(vec3(.01,.16,.15),vec3(.02,.33,.27),step(.0,q.y)),lf);
  if(h>.42){float f=petal(p,.40);c=mix(c,mix(vec3(.95,.72,.38),vec3(.98,.93,.84),smoothstep(.05,.3,length(p))),f);c=mix(c,vec3(.85,.10,.12),smoothstep(.09,.06,length(p)));}}
 return c;}`,
    color: `float kd=floor(vPM.z*12.75+.5);
if(kd==2.)diffuseColor.rgb=floral(diffuseColor.rgb,vBP,sign(vBP.x));
if(kd==1.){float fr=smoothstep(.03,.0,abs(length(vec2(abs(vBP.x)-.074,vBP.y-1.592))-.0)-.028)*step(.05,vBP.z)*step(1.5,vBP.y);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.12,.80,.76),fr*.75);float nt=smoothstep(.035,.0,length(vBP-vec3(0.,1.612,.19)));diffuseColor.rgb*=mix(vec3(1.),vec3(1.1,.84,.8),nt*.6);}
if(kd==5.||kd==2.)diffuseColor.rgb*=.86+.28*texture2D(uNoise,vec2(vBP.x+vBP.z,vBP.y)*9.).r;
if(kd==3.)diffuseColor.rgb*=.72+.5*texture2D(uNoise,vec2(vBP.x*7.+vBP.z*7.,vBP.y*2.)).r;`,
    rough: 'roughnessFactor=vPM.x;', metal: 'metalnessFactor=vPM.y;',
    normal: 'if(kd==5.||kd==2.)normal=bumpN(normal,vec2(vBP.x+vBP.z,vBP.y)*22.,.22,vec4(1,0,0,0));',
    lights: `if(kd==1.){vec3 L=normalize((viewMatrix*vec4(uSunDir,0.)).xyz);float nl=dot(normal,L);float w=smoothstep(-.35,.15,nl)*smoothstep(.45,.05,nl);reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.55,.14,.07)*w*uSunCol*.16;}`
  }
});
let CM; export const charMaterial = () => CM || (CM = charMat());

export function makeRig(joints) {
  const bones = joints.map(() => new THREE.Bone()); joints.forEach((j, i) => { const p = A.parents[i]; if (p < 0) bones[i].position.set(...j); else { bones[i].position.set(j[0] - joints[p][0], j[1] - joints[p][1], j[2] - joints[p][2]); bones[p].add(bones[i]); } });
  const g = new THREE.Group(); g.add(bones[0]); g.updateMatrixWorld(true);
  const R = { group: g, bones, joints, sk: new THREE.Skeleton(bones), q0: {}, L: {} };
  for (const s of ['L', 'R']) {
    const u = new V3(...joints[B['uarm' + s]]), f = new V3(...joints[B['farm' + s]]), h = new V3(...joints[B['hand' + s]]), sg = s == 'L' ? 1 : -1;
    const a = f.clone().sub(u).normalize(), b = h.clone().sub(f).normalize(), hang = new V3(.10 * sg, -1, 0).normalize();
    const q0 = new Q().setFromUnitVectors(a, hang), straight = new Q().setFromUnitVectors(b, a); R.q0[s] = { q0, inv: q0.clone().invert(), st: straight };
    R.L[s] = { hip: new V3(...joints[B['thigh' + s]]), l1: joints[B['thigh' + s]][1] - joints[B['shin' + s]][1], l2: joints[B['shin' + s]][1] - joints[B['foot' + s]][1], ank: joints[B['foot' + s]][1] };
  }
  return R;
}
export const newAnim = () => ({ ph: Math.random(), v: 0, run: 0, air: 0, crouch: 0, sit: 0, swim: 0, lean: 0, roll: 0, look: 0, lookP: 0, land: 0, vy: 0, wave: 0, talk: 0, tumble: 0, cheer: 0, ride: 0, t: Math.random() * 9, hem: 0, hemV: 0, pv: 0, step: 0, idle: Math.random() * 9, steer: 0, flee: 0, aim: 0, aimP: 0, strafe: 0, dir: 1, kick: 0, one: 0, lastFoot: 0 });
const q1 = new Q(), q2 = new Q(), q3 = new Q(), eu = new THREE.Euler(), rot = (b, x, y = 0, z = 0) => b.quaternion.setFromEuler(eu.set(x, y, z, 'YXZ'));
function arm(R, s, swing, bend, abd = 0, twist = 0) {
  const o = R.q0[s], sg = s == 'L' ? 1 : -1;
  q1.setFromEuler(eu.set(-swing, twist * sg, abd * sg, 'YXZ')); R.bones[B['uarm' + s]].quaternion.copy(q1).multiply(o.q0);
  q2.setFromAxisAngle(X, -bend); q3.copy(o.inv).multiply(q2).multiply(o.q0).multiply(o.st); R.bones[B['farm' + s]].quaternion.copy(q3);
}
function leg(R, s, ty, tz, tx, pitch, hy, hp) { // target ankle offset from hip joint
  const L = R.L[s], l1 = L.l1, l2 = L.l2; let d = Math.hypot(ty, tz); const m = (l1 + l2) * .9985; if (d > m) { ty *= m / d; tz *= m / d; d = m; }
  const base = Math.atan2(-tz, -ty), a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), k = Math.PI - Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1));
  const th = base - a, z = Math.atan2(tx, -ty) * 1;
  rot(R.bones[B['thigh' + s]], th - hp, 0, z); rot(R.bones[B['shin' + s]], k); rot(R.bones[B['foot' + s]], -(th + k) + pitch, 0, -z);
}
const gr0 = a => (1 - a.sit) * (1 - a.swim) * (1 - a.tumble);
export function animate(R, a, dt) {
  a.t += dt; const b = R.bones, v = a.v, run = a.run = damp(a.run, sstep(2.6, 5.2, v), 9, dt), mv = sstep(.05, .9, v), t = a.t;
  const L = .5 + .16 * v, T = 2 * L / Math.max(v, .6), duty = lerp(.60, .28, run); a.ph = (a.ph + dt / T * mv * a.dir + 1) % 1; a.kick = damp(a.kick, 0, 16, dt); const am = a.aim, sf = a.strafe * gr0(a);
  const amp = Math.min(v * duty * T / 2, .47) * mv, lift = lerp(.085, .25, run) * mv, air = a.air, sit = a.sit, cr = a.crouch, sw = a.swim, tm = a.tumble, gr = (1 - air) * (1 - sit) * (1 - sw) * (1 - tm);
  a.land = damp(a.land, 0, 7, dt); const idle = 1 - mv, br = Math.sin(t * 1.7), wS = Math.sin(t * .55 + a.idle) * idle;
  const bob = Math.cos(a.ph * 4 * Math.PI) * lerp(.018, -.036, run) * mv, drop = lerp(.028, .075, run) * mv + cr * .30 + a.land * .26 + .012 * idle;
  const hyaw = Math.sin(a.ph * 2 * Math.PI) * lerp(.10, .16, run) * mv, hroll = Math.cos(a.ph * 2 * Math.PI) * lerp(.055, .05, run) * mv;
  const H = R.joints[0]; const hy = H[1] + (bob - drop) * gr + br * .003; const hx = wS * .028 * gr + Math.cos(a.ph * 2 * Math.PI) * -.018 * mv * (1 - run) * gr;
  b[0].position.set(hx, lerp(hy, H[1] - .0, sit), sit * 0); let hp = (lerp(.02, .10, run) * mv + cr * .35 + a.land * .3) * gr;
  // whole-body states
  const sp = Math.sin(t * 3.1);
  const flail = Math.sin(t * 13), fl2 = Math.cos(t * 11);
  rot(b[0], hp + sw * (1.32 + .06 * sp) + a.ride * .18, hyaw * gr + sf, -hroll * gr + wS * -.035 * gr - a.roll * gr);
  rot(b[1], a.lean * .5 + cr * .25 * gr + run * .04 * gr - sit * .10 + a.ride * .18, -hyaw * .8 * gr - sf * .5, hroll * .7 * gr + wS * .03);
  rot(b[2], a.lean * .5 + cr * .10 * gr + br * .012 + a.land * .15 - sit * .05 - sw * .15 + a.ride * .15 + a.cheer * -.12, -hyaw * 1.35 * gr * (1 - am) - sf * .5 + a.steer * -.10 * sit - am * .22 - a.kick * .10, hroll * .5 * gr + wS * .02 + Math.sin(t * 9) * .05 * a.cheer);
  const lk = a.look, lp = a.lookP - (hp + a.lean + cr * .35 * gr) * .75 - sw * 1.0 - a.ride * .45 - a.land * .3;
  rot(b[3], lp * .4, lk * .35 + hyaw * .4 * gr, 0); rot(b[4], lp * .6 + a.talk * Math.sin(t * 5.3) * .05, lk * .6 + a.talk * Math.sin(t * 2.1) * .12, wS * -.05 + a.talk * Math.sin(t * 3.3) * .05 - a.steer * .06 * sit);
  for (const s of ['L', 'R']) {
    const sg = s == 'L' ? 1 : -1, p = (a.ph + (s == 'L' ? 0 : .5)) % 1; let z, y, pt;
    if (p < duty) { const u = p / duty; z = lerp(amp, -amp, u); const he = sstep(.62, 1, u); y = he * lerp(.055, .075, run) * mv; pt = (lerp(-.30, 0, sstep(0, .22, u)) * lerp(1, .3, run) + he * .75) * mv; }
    else { const u = (p - duty) / (1 - duty), e = u * u * (3 - 2 * u); z = lerp(-amp, amp, e) + Math.sin(u * Math.PI) * .06 * run * (u - .35); y = lerp(.055 * mv, 0, u) + Math.pow(Math.sin(Math.PI * Math.pow(u, .75)), 1.2) * lift; pt = lerp(.75, -.30 * lerp(1, .3, run), sstep(.0, .8, u)) * mv; }
    if (s == 'L') { const f = a.ph < duty ? 0 : 1; if (f != a.lastFoot && mv > .3) a.step = 1; a.lastFoot = f; }
    const J = R.L[s], hipY = hy - (H[1] - J.hip.y);
    let ty = J.ank + y - hipY, tz = z + hp * .05 + (idle * .02 * sg), tx = (-.012 * run + .022 * idle) * sg - hx;
    // airborne tuck
    const up = clamp(a.vy / 6, -1, 1); const ay = -(J.l1 + J.l2) * (s == 'L' ? lerp(.94, .72, up * .5 + .5) : lerp(.80, .93, up * .5 + .5)), az = s == 'L' ? .22 : -.12;
    ty = lerp(ty, ay, air); tz = lerp(tz, az, air); pt = lerp(pt, .45, air);
    leg(R, s, ty, tz, tx, pt, hy, hp);
    const th = b[B['thigh' + s]], sh = b[B['shin' + s]], ft = b[B['foot' + s]];
    const W = Math.max(sit, sw, tm); if (W > .001) {
      const k = Math.sin(t * 7 + (sg > 0 ? 0 : Math.PI));
      const rd = a.ride; const tx_ = sit * lerp(-1.42, -1.12, rd) + sw * k * .32 + tm * (flail * .6 * sg - .4), sx = sit * lerp(1.02, 1.55, rd) + sw * (.25 + .2 * k) + tm * (.7 + fl2 * .5), tz_ = sg * (sit * lerp(.13, .20, rd) + tm * .25);
      q1.setFromEuler(eu.set(tx_, 0, tz_, 'YXZ')); th.quaternion.slerp(q1, W); q1.setFromEuler(eu.set(sx, 0, 0)); sh.quaternion.slerp(q1, W); q1.setFromEuler(eu.set(sit * -.05 + sw * .8, 0, 0)); ft.quaternion.slerp(q1, W);
    }
    // arms
    const c = -Math.cos((p - .02) * 2 * Math.PI); let swg = c * lerp(.42, .95, run) * mv * (1 - .4 * cr) + idle * (.04 + .02 * br), bd = lerp(lerp(.20, .35, mv) + Math.max(c, 0) * .25 * mv, 1.5 + c * .25, run), ab = lerp(.10, .13, run) + idle * .02 * br, tw = run * .15;
    swg = lerp(swg, s == 'L' ? .5 : -.35, air); bd = lerp(bd, .75, air); ab = lerp(ab, .75 + .15 * Math.sin(t * 9 + sg), air);
    swg = lerp(swg, lerp(.98, 1.05, a.ride) + a.steer * sg * .20, sit); bd = lerp(bd, lerp(.62, .35, a.ride), sit); ab = lerp(ab, lerp(-.02, .22, a.ride), sit); tw *= 1 - sit;
    if (sw > .01) { const k = t * 4.2 + (sg > 0 ? 0 : Math.PI); swg = lerp(swg, 1.5 + Math.sin(k) * 1.5, sw); ab = lerp(ab, .25 + .35 * Math.max(Math.cos(k), 0), sw); bd = lerp(bd, .4, sw); }
    if (a.wave > .01 && s == 'R') { swg = lerp(swg, .35, a.wave); ab = lerp(ab, 2.35 + Math.sin(t * 9) * .28, a.wave); bd = lerp(bd, .55, a.wave); }
    if (a.talk > .01) { const g = Math.sin(t * 2.7 + sg * 1.3) * .5 + .5; swg = lerp(swg, .45 + .3 * g, a.talk * .8); bd = lerp(bd, 1.35 + .4 * g, a.talk * .8); ab = lerp(ab, .18, a.talk); }
    if (a.cheer > .01) { swg = lerp(swg, .5, a.cheer); ab = lerp(ab, 2.6 + Math.sin(t * 9 + sg) * .15, a.cheer); bd = lerp(bd, .5, a.cheer); }
    if (a.flee > .01) { swg = lerp(swg, .6, a.flee); ab = lerp(ab, 2.5 + Math.sin(t * 14 + sg) * .3, a.flee); bd = lerp(bd, .6, a.flee); }
    if (tm > .01) { swg = lerp(swg, 1 + flail, tm); ab = lerp(ab, 1.3 + fl2 * .7, tm); bd = lerp(bd, .6, tm); }
    if (am > .01) { const u = 1.53 - a.aimP * .95 - (hp + a.lean) * 1 + a.kick * .55; if (s == 'R') { swg = lerp(swg, u, am); bd = lerp(bd, .10 + a.kick * .5, am); ab = lerp(ab, -.02, am); tw = lerp(tw, -.10, am); } else if (!a.one) { swg = lerp(swg, u - .10, am); bd = lerp(bd, .42 + a.kick * .4, am); ab = lerp(ab, -.02, am); tw = lerp(tw, -.62, am); } }
    arm(R, s, swg, bd, ab, tw); rot(b[B['hand' + s]], sit * -.25, 0, 0);
  }
  // jacket spring
  const acc = (v - a.pv) / Math.max(dt, .001); a.pv = v; const tgt = clamp(v * .055 + acc * .012 + Math.sin(a.ph * 4 * Math.PI) * .06 * mv - a.vy * .05 * air, -.5, .6) * (1 - sit) + .02 * Math.sin(t * 2.3);
  a.hemV += ((tgt - a.hem) * 120 - a.hemV * 13) * Math.min(dt, .033); a.hem += a.hemV * Math.min(dt, .033);
  rot(b[17], a.hem * .18 - .02 + Math.max(-a.hem, 0) * -.4 - hp * .5); rot(b[18], Math.max(a.hem, -.05) * .9 + .02);
}
export const SKIN = ['#8a5232', '#c98a5e', '#e8b48c', '#5e3822', '#f1c7a5', '#a86a42', '#734428'];
const HAIRC = ['#17110e', '#2b1a12', '#5a3218', '#a8702f', '#d9b36a', '#8c8a88', '#7d2417', '#1d1b22'];
export const HERO_LOOK = { skin: '#a9683f', hair: '#1c1210', print: '#e8553d', tee: '#f4f1ea', pants: '#2d3a55', shoe: '#17a69a', metal: '#f2b636', shades: false };
const heroPal = L => ({ 0: [L.skin, .52, 0, 1], 1: [L.tee, .86, 0, 5], 2: [L.print, .72, 0, 2], 3: [L.pants, .88, 0, 5], 4: [L.shoe, .55, 0, 5], 5: ['#f3f0ea', .6, 0, 0], 6: [L.hair, .62, 0, 3], 7: [L.metal, .22, 1, 0], 10: [new THREE.Color(L.skin).multiply(new THREE.Color('#e08878')).getStyle(), .42, 0, 0], 11: ['#3a0f12', .5, 0, 0], 12: ['#fbf8f0', .22, 0, 0], 13: ['#f6f2ea', .75, 0, 0], 15: ['#1a0d2a', .06, .6, 0] });
function eyeTex(col) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#f7f3ee'; g.fillRect(0, 0, 512, 256);
  const cx = 256, cy = 128; let r = g.createRadialGradient(cx, cy, 30, cx, cy, 100); r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(1, 'rgba(205,150,140,.5)'); g.fillStyle = r; g.fillRect(0, 0, 512, 256);
  g.save(); g.translate(cx, cy); g.fillStyle = '#1a0f0a'; g.beginPath(); g.arc(0, 0, 43, 0, 7); g.fill(); const ic = new THREE.Color(col); for (let i = 0; i < 90; i++) { const a = i / 90 * 6.283, k = .6 + Math.random() * .9; g.strokeStyle = `rgba(${Math.min(ic.r ** .45 * 255 * k, 255) | 0},${Math.min(ic.g ** .45 * 255 * k, 255) | 0},${Math.min(ic.b ** .45 * 255 * k, 255) | 0},.9)`; g.lineWidth = 3; g.beginPath(); g.moveTo(Math.cos(a) * 16, Math.sin(a) * 16); g.lineTo(Math.cos(a) * 39, Math.sin(a) * 39); g.stroke(); }
  g.fillStyle = '#060404'; g.beginPath(); g.arc(0, 0, 21, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.arc(-14, -16, 9, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.arc(14, 15, 5, 0, 7); g.fill(); g.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export class Hero {
  constructor() {
    const h = A.hero; this.R = makeRig(h.joints); this.a = newAnim(); this.obj = this.R.group; this.geos = []; this.look = { ...HERO_LOOK };
    const sk = o => { const g = unpack(o); this.geos.push(g); return g; }, m = this.mat = charMat(), heroMesh = g => { const s = new THREE.SkinnedMesh(g, m); s.castShadow = s.receiveShadow = true; s.frustumCulled = false; this.obj.add(s); s.bind(this.R.sk, new THREE.Matrix4()); return s; };
    const bg = sk(h.body), hg = sk(h.head); paint(bg, heroPal(this.look)); paint(hg, heroPal(this.look)); heroMesh(bg); heroMesh(hg);
    const hb = this.R.bones[B.head], j = h.joints[B.head]; const [hc, hs, hd] = h.headX; this.head = new THREE.Group(); this.head.scale.setScalar(hs); this.head.position.set(-j[0], hc * (1 - hs) + hd - j[1], -j[2]); hb.add(this.head);
    const fg = sk(h.face); paint(fg, heroPal(this.look)); fg.morphTargetsRelative = true; fg.morphAttributes.position = ['smile', 'shout', 'grit'].map(k => { const s = decI16(h.faceM[k]); return new THREE.BufferAttribute(Float32Array.from(s, x => x / 200000), 3); });
    this.face = new THREE.Mesh(fg, m); this.head.add(this.face);
    const em = mat({ key: 'eye', map: eyeTex('#6b3f1c'), roughness: .08, envMapIntensity: 1.2 }); this.eyes = []; this.lids = [];
    for (const s of [1, -1]) {
      const e = new THREE.Mesh(new THREE.SphereGeometry(.0405, 32, 20), em); e.rotation.y = -Math.PI / 2; const eg = new THREE.Group(); eg.add(e); eg.position.set(.0605 * s, 1.662, .108); this.head.add(eg); this.eyes.push(eg);
      const lg = new THREE.SphereGeometry(.0438, 26, 12, 0, Math.PI * 2, 0, Math.PI / 2); lg.userData.part = new Uint8Array(lg.attributes.position.count); const ao = new Float32Array(lg.attributes.position.count).fill(.92); lg.setAttribute('aAO', new THREE.BufferAttribute(ao, 1)); paint(lg, heroPal(this.look)); this.geos.push(lg);
      const up = new THREE.Mesh(lg, m), lo = new THREE.Mesh(lg, m); const LG = new THREE.Group(); LG.position.copy(eg.position); LG.add(up, lo); LG.rotation.z = -.10 * s; this.head.add(LG); this.lids.push([up, lo]);
    }
    const sg = sk(A.hero_shades || h.shades || A.shades); paint(sg, heroPal(this.look)); this.shades = new THREE.Mesh(sg, m); this.shades.castShadow = true; this.shades.visible = false; this.head.add(this.shades);
    this.blink = 2; this.mood = { smile: 0, shout: 0, grit: 0 }; this.moodT = { smile: .35, shout: 0, grit: 0 }; this.sq = 0; this.ex = 0; this.ey = 0;
  }
  setLook(l) { Object.assign(this.look, l); const p = heroPal(this.look); for (const g of this.geos) paint(g, p); this.shades.visible = !!this.look.shades; }
  express(k, amt = 1, hold = 1.4) { this.moodT = { smile: 0, shout: 0, grit: 0, [k]: amt }; this.hold = hold; }
  update(dt) {
    animate(this.R, this.a, dt); if ((this.hold = (this.hold || 0) - dt) < 0) this.moodT = { smile: .3 + .25 * Math.sin(this.a.t * .3), shout: 0, grit: 0 };
    const f = this.face.morphTargetInfluences;['smile', 'shout', 'grit'].forEach((k, i) => { this.mood[k] = damp(this.mood[k], this.moodT[k], 11, dt); f[i] = this.mood[k]; });
    this.blink -= dt; if (this.blink < -.16) this.blink = 1.5 + Math.random() * 3.5; const bl = this.blink < 0 ? Math.sin(clamp(-this.blink / .16) * Math.PI) : 0;
    const op = 1 - bl, sq = this.mood.smile * .10 + this.mood.grit * .22 - this.mood.shout * .22; this.ex = damp(this.ex, clamp(this.a.look * .5 + Math.sin(this.a.t * .7) * .12, -.4, .4), 14, dt); this.ey = damp(this.ey, clamp(this.a.lookP * .3, -.2, .2), 14, dt);
    for (const e of this.eyes) e.rotation.set(this.ey + .02, this.ex, 0, 'YXZ');
    for (const [u, l] of this.lids) { u.rotation.x = lerp(.5, -.50 + sq * 1.3 + this.ey * .5, op); l.rotation.x = Math.PI + lerp(.42, .72 - sq * .9, op); }
  }
}
// ---- townspeople
const kits = []; export function npcKits() { if (!kits.length) for (const k of A.npc) { kits.push({ j: k.joints, g: mergeGeo([unpack(k.body), unpack(k.head)]) }); } return kits; }
const TOPS = ['#f4a19a', '#5cc2b4', '#f5d565', '#ffffff', '#3b6fb6', '#e4572e', '#8bb174', '#d77fb4', '#23283a', '#f08a4b', '#b9d6ef'], BOT = ['#28324a', '#d9c7a3', '#6e7f58', '#1f1f24', '#c9d3dc', '#8a5a44', '#e9e4da', '#3d5a80'], SHOE = ['#f4f1ea', '#1c1c20', '#d8443c', '#d9a441', '#3a7ca5'];
export function npcPal(r, o = {}) { const sk = o.skin || pick(r, SKIN); return { 0: [sk, .56, 0, 1], 1: [o.top || pick(r, TOPS), .85, 0, o.kind ?? (r() < .3 ? 2 : 5)], 3: [o.bot || pick(r, BOT), .88, 0, 5], 4: [pick(r, SHOE), .6, 0, 0], 5: ['#ece8e0', .7, 0, 0], 6: [o.hair || pick(r, HAIRC), .65, 0, 3], 8: ['#f7f3ee', .15, 0, 4], 9: ['#080606', .1, 0, 4], 10: ['#a8564c', .5, 0, 0], 11: ['#3a0f12', .5, 0, 0], 12: ['#fbf8f0', .3, 0, 0], 13: [o.hat || pick(r, ['#e4c98f', '#d8443c', '#25304a', '#f4f1ea']), .85, 0, 5], 14: [pick(r, ['#5a3418', '#2f5d3a', '#2a5b86', '#3a2414']), .1, 0, 4] }; }
export class Person {
  constructor(r = Math.random, o = {}) {
    const K = npcKits(), k = K[o.kit ?? Math.floor(r() * K.length)]; this.R = makeRig(k.j); this.a = newAnim(); this.obj = this.R.group; const pal = npcPal(r, o), g = paint(shareGeo(k.g), pal);
    this.pal = pal; const m = this.mesh = new THREE.SkinnedMesh(g, charMaterial()); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; this.obj.add(m); m.bind(this.R.sk, new THREE.Matrix4()); const s = .93 + r() * .13; this.obj.scale.set(s * (.96 + r() * .1), s, s);
  }
  update(dt) { animate(this.R, this.a, dt); }
  puff(k) { if (this.mesh.material === charMaterial()) this.mesh.material = charMat(); this.mesh.material.userData.u.uInf.value = k; }
}
