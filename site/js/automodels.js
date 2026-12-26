// Vehicle meshes, paint/glass/lamp materials.
import { THREE, U, mat, unpack, paint, shareGeo, GL_BUMP, lerp } from './core.js';
import D from './autos.js'; import { G } from './state.js'; import { Audio } from './audio.js';
const cache = {};
const geo = (k, o, kind) => cache[k] || (cache[k] = hang(split(unpack(o)), kind));
// Doors that swing: triangles inside the panel lines (same lines as gen/cars.py) get their own vertices and turn about
// the front edge in the vertex shader. front seam [[y, z] ...], rear seam, sill height
const DOORS = { brawler: [[[.93, .70], [.6, .72], [.32, .66]], [[.93, -.66], [.6, -.70], [.32, -.60]], .31], calypso: [[[.93, .86], [.6, .92], [.32, .84]], [[.95, -.32], [.6, -.34], [.30, -.33]], .30], gator: [[[1.17, 1.04], [.8, 1.08], [.46, 1.0]], [[1.17, -.12], [.45, -.12]], .45], manatee: [[[1.10, 1.0], [.75, 1.06], [.42, .96]], [[1.12, -.12], [.40, -.12]], .40] };
function hang(G, kind) { // triangles that cross a panel line are cut along it, so the edges are clean
  const D = DOORS[kind]; if (!D) return G; const g = G.body, at = g.attributes, P = at.position.array, Nn = at.normal.array, Ao = at.aAO.array, n = P.length / 3, pt = g.userData.part, belt = D[0][0][0] + .04, extra = [], own = new Map(), seg = (L, s) => L.slice(1).map((b, k) => { const a = L[k], m = (a[1] - b[1]) / (a[0] - b[0]); return v => s * (b[1] + m * (v[1] - b[0]) - v[2]); });
  const body = [...seg(D[0], 1), ...seg(D[1], -1), v => v[1] - D[2], v => belt - v[1]], pane = [v => D[0][0][1] + .25 - v[2], v => v[2] - D[1][0][1]], vert = i => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2], Nn[i * 3], Nn[i * 3 + 1], Nn[i * 3 + 2], Ao[i], i], mid = (a, b, t) => [...a.slice(0, 7).map((v, k) => v + (b[k] - v) * t), -1];
  const put = (v, part, d) => { if (!d && v[7] >= 0) return v[7]; const key = v[7] >= 0 ? v[7] * 2 + (d > 0 ? 1 : 0) : -1; if (key >= 0 && own.has(key)) return own.get(key); extra.push([v, part, d]); const id = n + extra.length - 1; if (key >= 0) own.set(key, id); return id; };
  const cut = (I, F, lim, skip) => { const o = []; for (let q = 0; q < I.length; q += 3) { const pr = pt[I[q]]; let poly = [vert(I[q]), vert(I[q + 1]), vert(I[q + 2])]; const x = (poly[0][0] + poly[1][0] + poly[2][0]) / 3; const keep = () => o.push(I[q], I[q + 1], I[q + 2]); const [A, B, C] = poly, e = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], h = [C[0] - A[0], C[1] - A[1], C[2] - A[2]], ny = e[2] * h[0] - e[0] * h[2], nl = Math.hypot(e[1] * h[2] - e[2] * h[1], ny, e[0] * h[1] - e[1] * h[0]) || 1, flat = Math.abs(ny) > .72 * nl && (A[1] + B[1] + C[1]) / 3 < belt - .3; // floor pans stay with the car
    if (flat || Math.abs(x) < lim || skip.includes(pr) || F.some(f => poly.every(v => f(v) <= 1e-4))) { keep(); continue; } const rest = []; for (const f of F) { const a = [], b = []; poly.forEach((v, k) => { const w = poly[(k + 1) % poly.length], p = f(v), r = f(w); (p >= 0 ? a : b).push(v); if (p >= 0 != r >= 0) { const m = mid(v, w, p / (p - r)); a.push(m); b.push(m); } }); if (b.length > 2) rest.push(b); poly = a; if (poly.length < 3) break; } if (poly.length < 3) { keep(); continue; } const fan = (p, d) => { const id = p.map(v => put(v, pr, d)); for (let k = 1; k < id.length - 1; k++) o.push(id[0], id[k], id[k + 1]); }; fan(poly, Math.sign(x)); for (const r of rest) fan(r, 0); } return o; };
  const bi = cut(g.index.array, body, .60, [7, 12]), gi = G.glass && cut(G.glass.index.array, pane, .45, []), N = n + extra.length, Ix = N < 65536 ? Uint16Array : Uint32Array, put2 = (k, w, a) => { const A = new a.constructor(N * w); A.set(a); extra.forEach(([v], j) => { for (let e = 0; e < w; e++) A[(n + j) * w + e] = v[k + e]; }); return A; };
  g.setAttribute('position', new THREE.BufferAttribute(put2(0, 3, P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(put2(3, 3, Nn), 3, true)); g.setAttribute('aAO', new THREE.BufferAttribute(put2(6, 1, Ao), 1, true)); const dr = new Int8Array(N), p2 = new pt.constructor(N); p2.set(pt); extra.forEach(([, p, d], j) => { dr[n + j] = d; p2[n + j] = p; }); g.setAttribute('aDr', new THREE.BufferAttribute(dr, 1)); g.userData.part = p2; g.setIndex(new THREE.BufferAttribute(new Ix(bi), 1));
  if (gi) { for (const k in g.attributes) G.glass.setAttribute(k, g.attributes[k]); G.glass.userData = g.userData; G.glass.setIndex(new THREE.BufferAttribute(new Ix(gi), 1)); } G.hz = D[0][1][1]; return G;
}
const SWING = { head: 'attribute float aDr;uniform vec2 uDoor,uHng;vec2 rotD(vec2 p,float d){float a=d>0.?-uDoor.x:uDoor.y,c=cos(a),s=sin(a);return vec2(c*p.x+s*p.y,-s*p.x+c*p.y);}', normal: 'if(aDr!=0.)objectNormal.xz=rotD(objectNormal.xz,aDr);', begin: 'if(aDr!=0.){vec2 h_=vec2(aDr*uHng.x,uHng.y);transformed.xz=h_+rotD(transformed.xz-h_,aDr);}' }, hinge = () => ({ uDoor: { value: new THREE.Vector2() }, uHng: { value: new THREE.Vector2(.9, .8) } });
function split(g) { // body and glass become separate index ranges
  const pt = g.userData.part, I = g.index.array, a = [], b = []; for (let i = 0; i < I.length; i += 3) (pt[I[i]] == 1 ? b : a).push(I[i], I[i + 1], I[i + 2]);
  const A = I.constructor, h = shareGeo(g); g.setIndex(new THREE.BufferAttribute(new A(a), 1)); h.setIndex(new THREE.BufferAttribute(new A(b), 1)); g.computeBoundingSphere(); h.boundingSphere = g.boundingSphere; return { body: g, glass: b.length ? h : null };
}
export const carPal = (c, o = {}) => ({ 0: [c, o.matte ? .6 : .30, o.metal ?? .35, 1], 2: ['#141518', .55, .2, 0], 3: ['#e8eaec', .10, 1, 0], 4: ['#f4f6ff', .08, .1, 4], 5: ['#a80d10', .12, 0, 5], 6: ['#1b1a1c', .8, 0, 0], 7: [o.seat || '#7a3d22', .55, 0, 0], 8: ['#0a0b0d', .5, .4, 0], 9: [o.stripe || c, .3, .3, 1], 10: ['#f3e9d2', .5, 0, 0], 11: ['#ff8a1c', .2, 0, 6], 12: ['#111214', .9, 0, 0], 13: [o.rim || '#c9ced4', .18, 1, 0], 14: ['#8d8f92', .35, .9, 0], 15: ['#ffffff', .2, 0, 7], 16: ['#8a5a30', .5, 0, 2] });
const GLASS = () => GLASS.m || (GLASS.m = mat({ key: 'glass', color: '#0c1a1e', roughness: .03, metalness: .0, envMapIntensity: 1.7, transparent: true, opacity: .42, depthWrite: false, side: THREE.DoubleSide, uniforms: hinge(), v: SWING, f: { out: 'float fg=pow(1.-saturate(abs(dot(normal,normalize(vViewPosition)))),4.);diffuseColor.a=mix(.40,.92,fg);' } }));
export function autoMat(hi) {
  const u = { uLamp: { value: new THREE.Vector4() }, uDent: { value: [0, 1, 2, 3, 4, 5].map(() => new THREE.Vector4(0, 0, 0, 0)) }, uDirt: { value: 0 }, uChar: { value: 0 }, ...hinge() };
  const m = mat({
    key: 'auto' + (hi ? 1 : 0), Type: hi ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial, vertexColors: true, ao: true, roughness: 1, metalness: 1, envMapIntensity: 1.15, ...(hi ? { clearcoat: 1, clearcoatRoughness: .04 } : {}), uniforms: u,
    v: { head: 'attribute vec3 aPM;varying vec3 vPM;varying vec3 vBP;varying vec3 vBN;uniform vec4 uDent[6];' + SWING.head, normal: SWING.normal, begin: 'vPM=aPM;vBP=position;vBN=normal;for(int i=0;i<6;i++){float w=uDent[i].w;if(w>0.){vec3 dd=position-uDent[i].xyz;float k=smoothstep(.85,.0,length(dd));transformed+=normalize(vec3(-uDent[i].x,0.,-uDent[i].z)+1e-4)*k*w*(.75+.5*sin(position.y*31.+position.z*23.));}}' + SWING.begin },
    f: {
      head: GL_BUMP + 'varying vec3 vPM;varying vec3 vBP;varying vec3 vBN;uniform vec4 uLamp;uniform float uDirt,uChar;',
      color: `float kd=floor(vPM.z*12.75+.5);if(kd==1.&&vBP.y>.55&&((vBN.y<-.35&&vBP.y>1.)||vBN.x*vBP.x<-.02*abs(vBP.x)&&vBP.y>.8&&abs(vBP.x)>.35)){diffuseColor.rgb=vec3(.045,.042,.045);kd=0.;}float dm=smoothstep(.9,.15,vBP.y)*texture2D(uNoise,vBP.zy*.6+vBP.x*.2).r;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.17,.13),clamp((uDirt*.9+.06)*dm,0.,.8));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.018,.016,.015)+.05*texture2D(uNoise,vBP.zy*.7+vBP.x).r,uChar*.94);if(kd==2.)diffuseColor.rgb*=.6+.6*texture2D(uNoise,vec2(vBP.x*3.,vBP.z*.12)).r*step(.06,fract(vBP.x*8.));`,
      rough: 'roughnessFactor=mix(mix(vPM.x,.8,uDirt*dm*.6),.95,uChar);' + (hi ? '' : 'if(kd==1.)roughnessFactor=.2;'), metal: 'metalnessFactor=vPM.y;',
      emissive: 'if(kd==4.)totalEmissiveRadiance+=vec3(1.,.95,.84)*uLamp.x*9.;if(kd==5.)totalEmissiveRadiance+=vec3(1.,.03,.02)*(uLamp.x*.5+uLamp.y*3.2);if(kd==6.)totalEmissiveRadiance+=vec3(1.,.42,.04)*(vBP.x>0.?max(uLamp.z,0.):max(-uLamp.z,0.))*5.;if(kd==7.)totalEmissiveRadiance+=vec3(1.)*uLamp.w*4.;',
    }
  });
  if (hi) { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=step(.5,kd)*step(kd,1.5)*(1.-uDirt*dm)*(1.-uChar);'); }; }
  return m;
}
const blobMat = () => blobMat.m || (blobMat.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;void main(){vec2 a=abs(u);float d=max(max(a.x,a.y),length(max(a-.45,0.))*1.75);gl_FragColor=vec4(0.,0.,0.,.72*smoothstep(1.,.42,d));}' }));
export const beamMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uNight: U.uNight }, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform float uNight;void main(){float x=(u.x-.5)*2.,y=u.y;float w=.28+.72*y;float a=smoothstep(w,w*.2,abs(x))*smoothstep(0.,.06,y)*pow(1.-y,1.6);gl_FragColor=vec4(vec3(1.,.93,.78)*a*.55*uNight,1.);}' });
const wheelGeo = (i, rim) => { const k = 'w' + i + rim; if (!cache[k]) { const g = unpack(i < 0 ? D.wheelLod : D.wheels[i]); cache[k] = paint(g, carPal('#111', { rim })); } return cache[k]; };
export const CARS = {
  marlin: { hip: .60, fig: .95, name: 'Marlin GTS', cls: 'Supercar', price: 48000, wheel: 1, rim: '#d5d9dd', top: 68, acc: 13.5, grip: 1.18, mass: 1.35, seat: [.38, .40, -.40], open: 1, col: '#18b7b0' },
  brawler: { hip: .62, fig: .87, name: 'Brawler 454', cls: 'Muscle', price: 26000, wheel: 0, rim: '#e4e4e2', top: 58, acc: 12, grip: .92, mass: 1.6, seat: [.37, .42, -.33], col: '#e2561b', stripe: '#f6efe0' },
  calypso: { hip: .64, fig: .92, name: 'Calypso', cls: 'Sedan', price: 14000, wheel: 1, rim: '#b9bec4', top: 48, acc: 8, grip: 1.0, mass: 1.45, seat: [.36, .40, .0], col: '#c9d3d6' },
  gator: { hip: .85, fig: .95, name: 'Gator HD', cls: 'Pickup', price: 21000, wheel: 2, rim: '#3a3c40', top: 46, acc: 8.4, grip: .95, mass: 2.2, seat: [.40, .64, .07], col: '#3f7d57', stripe: '#2c2e30' },
  manatee: { hip: .75, fig: .95, name: 'Manatee XL', cls: 'SUV', price: 24000, wheel: 2, rim: '#c9ced4', top: 48, acc: 8.2, grip: .97, mass: 2.0, seat: [.38, .54, .12], col: '#efe9dc' },
  wasp: { hip: .97, fig: 1, hz: .17, name: 'Wasp 900', cls: 'Motorcycle', price: 9500, moto: 1, top: 62, acc: 15, grip: 1.08, mass: .4, seat: [0, .47, -.32], col: '#f2b71c' },
  barracuda: { hip: .84, fig: 1, name: 'Barracuda 24', cls: 'Boat', price: 32000, boat: 1, top: 30, acc: 7, grip: .4, mass: 1.8, seat: [.45, .44, -.95], col: '#f7f4ec', stripe: '#e0483e' }
};
export function buildAuto(kind, color, o = {}) { // returns {obj, body, wheels[], mat, ...}
  const S = CARS[kind], lod = !!o.lod, c = color || S.col, g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const src = S.moto ? D.moto : S.boat ? D.boat : D[kind], G = geo(kind + lod, lod && src.lod ? src.lod : src.m, lod ? null : kind), m = autoMat(!lod);
  const bg = paint(shareGeo(G.body), carPal(c, { stripe: o.stripe || S.stripe, seat: o.seat })); const mesh = new THREE.Mesh(bg, m); mesh.castShadow = true; mesh.receiveShadow = true; mesh.layers.enable(1); body.add(mesh);
  if (G.glass) { const gm = new THREE.Mesh(G.glass, GLASS()); gm.renderOrder = 3; body.add(gm); if (G.hz) gm.onBeforeRender = () => { const g = GLASS.m.userData.u; g.uDoor.value.copy(m.userData.u.uDoor.value); g.uHng.value.copy(m.userData.u.uHng.value); GLASS.m.uniformsNeedUpdate = true; }; }
  const wheels = []; const R = { kind, S, obj: g, body, mesh, mat: m, wheels, color: c, geo: bg, L: src.L || (S.moto ? [-1.1, 1.1] : [-3.3, 4]), W: src.W || (S.moto ? .7 : 2.4), H: src.H || 1.1, wb: src.axles || [.72, -.72], wr: src.wr || .345, tr: src.track };
  if (G.hz) { R.door = m.userData.u.uDoor.value; m.userData.u.uHng.value.set(R.W / 2 - .05, G.hz); }
  if (!S.boat) {
    const wm = autoWheelMat(); for (const z of R.wb) for (const s of S.moto ? [0] : [1, -1]) {
      const pv = new THREE.Group(), sp = new THREE.Mesh(wheelGeo(lod ? -1 : S.wheel ?? 1, S.rim || '#2a2c30'), wm); sp.castShadow = true; const k = R.wr / .35; sp.scale.set(S.moto ? .62 : 1, k, k); if (s < 0) { const f = new THREE.Group(); f.rotation.y = Math.PI; f.add(sp); pv.add(f); } else pv.add(sp);
      pv.position.set(s * (R.tr || 0), R.wr, z); g.add(pv); wheels.push({ pv, sp, side: s || 1, front: z > 0, x: s * (R.tr || 0), z });
    }
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(R.W * 1.32, (R.L[1] - R.L[0]) * 1.14).rotateX(-Math.PI / 2), blobMat()); sh.position.y = .035; sh.renderOrder = 1; g.add(sh); R.blob = sh;
    const bm = new THREE.Mesh(new THREE.PlaneGeometry(9, 17).rotateX(-Math.PI / 2).rotateY(Math.PI), beamMat); bm.position.set(0, .05, R.L[1] + 8.3); bm.visible = false; bm.renderOrder = 2; g.add(bm); R.beam = bm;
  }
  if (!lod && !S.moto) { const w = new THREE.Group(), dk = new THREE.MeshStandardMaterial({ color: '#17181a', roughness: .55 }); w.add(new THREE.Mesh(new THREE.TorusGeometry(.165, .017, 10, 30), dk)); for (const a of [0, 2.1, 4.2]) { const s = new THREE.Mesh(new THREE.BoxGeometry(.022, .155, .014), dk); s.position.set(-Math.sin(a) * .08, -Math.cos(a) * .08, 0); s.rotation.z = -a; w.add(s); } w.add(new THREE.Mesh(new THREE.CylinderGeometry(.045, .045, .03, 16).rotateX(Math.PI / 2), dk)); const h = new THREE.Group(); h.add(w); h.rotation.x = .38; h.position.set(S.seat[0], S.hip + .255, S.seat[2] + .47); body.add(h); R.sw = w; }
  R.repaint = (cc, st) => { R.color = cc; paint(bg, carPal(cc, { stripe: st || S.stripe })); };
  return R;
}
let WM; const autoWheelMat = () => WM || (WM = autoMat(false));
export function lightbar(R) { // police roof bar
  const g = new THREE.Group(), mk = (x, c) => { const m = new THREE.Mesh(new THREE.BoxGeometry(.46, .11, .24), new THREE.MeshBasicMaterial({ color: c })); m.position.set(x, 0, 0); m.layers.enable(1); g.add(m); return m; };
  const b = new THREE.Mesh(new THREE.BoxGeometry(1.12, .05, .28), new THREE.MeshStandardMaterial({ color: '#111' })); b.position.y = -.07; g.add(b); g.position.set(0, R.H + .10, -.1); R.body.add(g); return { r: mk(-.28, '#f22'), b: mk(.28, '#24f') };
}
export function taxiSign(R) { const c = document.createElement('canvas'); c.width = 128; c.height = 40; const x = c.getContext('2d'); x.fillStyle = '#ffe28a'; x.fillRect(0, 0, 128, 40); x.fillStyle = '#1b1b1b'; x.font = '700 28px Arial'; x.textAlign = 'center'; x.fillText('TAXI', 64, 30); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.BoxGeometry(.62, .2, .2), new THREE.MeshBasicMaterial({ map: t })); m.position.set(0, R.H + .06, -.1); R.body.add(m); }

export function swing(c, side, to, rate = 9) { // open or close one front door
  if (!c.m.door || c.m.dm?.torn[side > 0 ? 'doorL' : 'doorR']) return; const k = side > 0 ? 'x' : 'y'; (c.dw ||= {})[k] = to; const f = dt => { const d = c.m.door; if (!d || c.dead || c.dw[k] != to) { G.tick.delete(f); return; } d[k] += (to - d[k]) * (1 - Math.exp(-rate * dt)); if (Math.abs(to - d[k]) < .012) { d[k] = to; G.tick.delete(f); if (!to) Audio.burst(120, .09, .5, 'lowpass'); } }; G.tick.add(f); if (to) Audio.burst(900, .04, .25);
}
