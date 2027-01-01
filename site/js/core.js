// Shared plumbing: uniforms, material patching, asset decoding, math helpers.
import * as THREE from 'three';
export { THREE };
import { VENICE } from './place.js';
export const WORLD = VENICE ? { x0: -1400, z0: -1060, size: 3600, sz: 4800 } : { x0: -1100, z0: -1200, size: 2240, sz: 2240 };
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const sstep = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return a < 0 ? a + Math.PI : a - Math.PI; };
export const dampAng = (a, b, k, dt) => a + wrap(b - a) * (1 - Math.exp(-k * dt));
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const pick = (r, a) => a[Math.floor(r() * a.length)];
export const lin = hex => new THREE.Color(hex); // converts sRGB hex to linear working space

// ---- noise texture: R fbm, G fine grain, B cells, A large blotches (tileable)
function noiseTex(n = 256) {
  const r = rng(7), d = new Uint8Array(n * n * 4);
  const grid = c => { const g = new Float32Array(c * c).map(() => r()); return (u, v) => { const x = u * c, y = v * c, i = Math.floor(x), j = Math.floor(y); let a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const G = (p, q) => g[(q % c) * c + (p % c)]; return lerp(lerp(G(i, j), G(i + 1, j), a), lerp(G(i, j + 1), G(i + 1, j + 1), a), b); }; };
  const o = [4, 8, 16, 32, 64, 128].map(grid), L = [2, 4, 8].map(grid);
  const C = 9, pts = Array.from({ length: C * C }, () => [r(), r()]);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = x / n, v = y / n, k = (y * n + x) * 4; let f = 0, a = .5; for (const g of o) { f += g(u, v) * a; a *= .5; }
    let m1 = 9, m2 = 9; const cx = Math.floor(u * C), cy = Math.floor(v * C);
    for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const q = pts[((cy + j + C) % C) * C + (cx + i + C) % C], dx = cx + i + q[0] - u * C, dy = cy + j + q[1] - v * C, D = Math.hypot(dx, dy); if (D < m1) { m2 = m1; m1 = D; } else if (D < m2) m2 = D; }
    d[k] = clamp(f * 1.35 - .17) * 255; d[k + 1] = r() * 255; d[k + 2] = clamp((m2 - m1) * 1.6) * 255; d[k + 3] = clamp((L[0](u, v) * .5 + L[1](u, v) * .3 + L[2](u, v) * .2) * 1.7 - .35) * 255;
  }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
const blk = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blk.needsUpdate = true;
// The only spot light in the game is your own headlights. A plain cone burns out the first metres and leaves the road ahead dark, so this one has the pattern of real lamps:
// two pools that run into each other, even brightness on the road from 5 to 30 metres, and less light above the bonnet. Ground catches it at a grazing angle, so it gets a gain.
{ const C = THREE.ShaderChunk, a = C.lights_pars_begin, i = a.indexOf('float lightDistance = length( lVector );', a.indexOf('void getSpotLightInfo')), j = a.indexOf('light.visible', i);
  if (i > 0 && j > i) { C.lights_pars_begin = 'vec3 spD_=vec3(0.),spS_=vec3(0.);\n' + a.slice(0, i) + `vec3 hF=-spotLight.direction,hU=(viewMatrix*vec4(0.,1.,0.,0.)).xyz,hS=normalize(cross(hF,hU));float hz=-dot(lVector,hF),hx=-dot(lVector,hS),hy=-dot(lVector,hU),hw=.60+.27*hz,ha=(hx-.62)/hw,hb=(hx+.62)/hw,hq=hz/27.;
			light.color=spotLight.color*(.5*(exp(-ha*ha)+exp(-hb*hb)))*smoothstep(.3,5.5,hz)/(1.+hq*hq*hq*hq)*mix(1.,.30,smoothstep(.15,1.5,hy-hz*.015));
			` + a.slice(j); C.lights_fragment_begin = C.lights_fragment_begin.replace('getSpotLightInfo( spotLight, geometryPosition, directLight );', 'getSpotLightInfo( spotLight, geometryPosition, directLight );{float gu_=max(dot(geometryNormal,(viewMatrix*vec4(0.,1.,0.,0.)).xyz),0.);directLight.color*=mix(1.,1.+length(spotLight.position-geometryPosition)*3.6,gu_*gu_);}').replace('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )', '{float gu_=max(dot(geometryNormal,(viewMatrix*vec4(0.,1.,0.,0.)).xyz),0.);reflectedLight.directSpecular*=1.-smoothstep(.3,.8,gu_);}spD_=reflectedLight.directDiffuse;spS_=reflectedLight.directSpecular;\n#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'); } } // spD_, spS_: what the lamps gave, kept apart because the sun's shadows must not switch them off
export const U = {
  uTime: { value: 0 }, uNight: { value: 0 }, uWet: { value: 0 }, uRain: { value: 0 }, uWind: { value: .3 },
  uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color(1, 1, 1) },
  uFogCol: { value: new THREE.Color(.6, .7, .8) }, uFogSun: { value: new THREE.Color(1, .8, .6) }, uFogD: { value: .0016 },
  uAmb: { value: new THREE.Color(.4, .5, .6) },
  uCloudS: { value: new THREE.Vector2(.57, 0) }, uNoise: { value: noiseTex() }, uLM: { value: blk }, uRefl: { value: blk }, uReflOn: { value: 0 }, uReflM: { value: new THREE.Matrix4() },
  uGround: { value: blk }, uDist: { value: blk }, uTA: { value: null }, uTN: { value: null }, uShop: { value: blk }, uRooms: { value: blk },
  uRoom: { value: new THREE.Vector4(1e5, 1e5, 1, 1) }, uRoomC: { value: new THREE.Color(1, .93, .82) }, // the shop you are near: centre x, z, half width, half depth, and its light
  uKey: { value: new THREE.Vector4() }, uKeyC: { value: new THREE.Color(1, .87, .72) }, // a light only people feel, set by cam.js: position and strength
  uGap: { value: [0, 1, 2].map(() => new THREE.Vector4()) }, uHall: { value: [0, 1].map(() => new THREE.Vector4()) }, uHallY: { value: new THREE.Vector2() }, uRoomD: { value: new THREE.Vector2(1, 0) }, uGapD: { value: [0, 1, 2].map(() => new THREE.Vector2(1, 0)) }, uHallD: { value: [0, 1].map(() => new THREE.Vector2(1, 0)) }, /* which way their fronts run */ uGapY: { value: new THREE.Vector3(.2, .2, .2) }, uRoomH: { value: 3.95 }, // door openings and see-through ground floors near the player
  uFS: { value: blk }, uFSM: { value: new THREE.Matrix4() }, uFSN: { value: new THREE.Vector4(0, 0, 1, 0) } // wide shadow map: texture, matrix, near-map window in its uv space (w = on)
};
import { avgGLSL } from './textures.js';
export const GL_MAT = () => avgGLSL + `
// layer colour relative to its mean, with a second scale mixed in so repeats do not show
vec3 tAlb(float L,vec2 u){float m=smoothstep(.35,.65,texture2D(uNoise,u*.043).a);vec3 a=texture(uTA,vec3(u,L)).rgb,b=texture(uTA,vec3(u.yx*.61+.37,L)).rgb;return mix(a,b,m*.75)/TAVG[int(L+.5)];}
vec3 tNor(float L,vec2 u){vec3 n=texture(uTN,vec3(u,L)).xyz;return vec3(n.xy*2.-1.,n.z);}
vec3 wNor(vec3 vn,vec3 t,float s,bool top,vec3 T){vec3 w=inverseTransformDirection(vn,viewMatrix);return normalize((viewMatrix*vec4(w+(T*t.x+(top?vec3(0.,0.,-1.):vec3(0.,1.,0.))*t.y)*s,0.)).xyz);}
`;
export const GL_COMMON = `
uniform float uTime,uNight,uWet,uRain,uWind,uFogD,uReflOn; uniform vec3 uSunDir,uSunCol,uFogCol,uFogSun,uAmb; uniform sampler2D uNoise,uLM,uRefl,uGround,uDist; uniform mat4 uReflM;uniform vec2 uCloudS;uniform highp sampler2DArray uTA,uTN;uniform sampler2D uShop,uRooms;
varying vec3 vWP;uniform vec4 uKey;uniform vec3 uKeyC;uniform vec4 uRoom;uniform vec3 uRoomC;uniform float uRoomH;float gIn=0.;uniform highp sampler2D uFS;uniform mat4 uFSM;uniform vec4 uFSN;
float farSh(vec3 p){if(uFSN.w<.5)return 1.;vec3 c=(uFSM*vec4(p+uSunDir*.9,1.)).xyz*.5+.5;vec2 e=abs(c.xy-.5);if(max(e.x,e.y)>.497||c.z>1.)return 1.;vec2 d=abs(c.xy-uFSN.xy)/uFSN.z;float k=smoothstep(.84,.97,max(d.x,d.y));if(k<=0.)return 1.;float t=1.1/float(textureSize(uFS,0).x);float s=step(c.z,texture2D(uFS,c.xy+vec2(-t,-.4*t)).r)+step(c.z,texture2D(uFS,c.xy+vec2(.4*t,-t)).r)+step(c.z,texture2D(uFS,c.xy+vec2(t,.4*t)).r)+step(c.z,texture2D(uFS,c.xy+vec2(-.4*t,t)).r);return mix(1.,s*.25,k*smoothstep(.497,.46,max(e.x,e.y)));}
// shade of the clouds sliding over the city: x = how much sky must be covered, y = depth
float cloudSh(vec3 p){if(uCloudS.y<.01)return 1.;vec2 q=(p.xz-uSunDir.xz/max(uSunDir.y,.35)*p.y)*.00118+uTime*vec2(.0017,.0007);float a=texture2D(uNoise,q).r*.62+texture2D(uNoise,q*3.1+.37).r*.30+.05;return 1.-uCloudS.y*smoothstep(uCloudS.x,uCloudS.x+.11,a);}
float hash1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 worldUV(vec2 p){return (p-vec2(${WORLD.x0.toFixed(1)},${WORLD.z0.toFixed(1)}))/vec2(${WORLD.size.toFixed(1)},${WORLD.sz.toFixed(1)});}
${VENICE ? 'uniform vec2 uRoomD;vec2 rl_(vec2 p){p-=uRoom.xy;return vec2(dot(p,uRoomD),dot(p,vec2(-uRoomD.y,uRoomD.x)));}' : ''}float inRoom(vec3 p){vec2 d=abs(${VENICE ? 'rl_(p.xz)' : 'p.xz-uRoom.xy'});return step(d.x,abs(uRoom.z))*step(d.y,uRoom.w)*step(p.y,uRoomH+.28)*step(-.5,p.y);}
vec3 roomLight(vec3 p,vec3 n,float near_){vec3 c=uRoomC*(.62+.12*n.y);if(near_<.5)return c;c*=.74;c+=uRoomC*.34*max(-n.y,0.);${VENICE ? 'n=vec3(dot(n.xz,uRoomD),n.y,dot(n.xz,vec2(-uRoomD.y,uRoomD.x)));' : ''}vec2 q=${VENICE ? 'rl_(p.xz)' : 'p.xz-uRoom.xy'},e=abs(uRoom.zw);bool sw=uRoom.z<0.;if(sw){q=q.yx;e=e.yx;}float a=(fract((q.x+e.x-2.2)/3.6+.5)-.5)*3.6,b=abs(q.y)-e.y*.42;vec3 L=vec3(-a,min(uRoomH-p.y,3.4),-b*sign(q.y+1e-4));if(sw)L=L.zyx;float d2=dot(L,L);L/=sqrt(d2+1e-4);return c+uRoomC*max(dot(n,L)*.8+.2,0.)*max(L.y,0.)*5.4/(d2+1.5);}
vec3 lampLight(vec3 p){vec3 l=texture2D(uLM,worldUV(p.xz)).rgb;l*=l*.4+.6;return l*uNight*exp(-max(p.y,0.)*.16)*3.1;}
vec3 applyFog(vec3 c,vec3 wp){vec3 d=wp-cameraPosition;float L=length(d);d/=max(L,1e-3);
 float hm=exp(-max(min(wp.y,cameraPosition.y),0.)/90.);float f=1.-exp(-pow(L*uFogD,1.35)*hm);
 float s=pow(max(dot(d,uSunDir),0.),6.);return mix(c,mix(uFogCol,uFogSun,s*.75),clamp(f,0.,1.));}
`;
// Every lit material goes through here so fog, street lighting and AO are consistent.
export function mat(o = {}) {
  const { v = {}, f = {}, key = 'k', uniforms = {}, ao = false, rim = 0, lamp = 1, Type = THREE.MeshStandardMaterial, ...p } = o;
  const m = new Type(p); m.userData.u = uniforms;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;uniform float uTime,uWind;uniform sampler2D uNoise;${ao ? 'attribute float aAO;varying float vAO;' : ''}${v.head || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${ao ? 'vAO=aAO;' : ''}${v.begin || ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\nvec4 wp_=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwp_=instanceMatrix*wp_;\n#endif\nvWP=(modelMatrix*wp_).xyz;${v.end || ''}`);
    if (v.normal) s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + v.normal);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${GL_COMMON}${ao ? 'varying float vAO;' : ''}${f.head || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${f.color || ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${f.rough || ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${f.metal || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${f.normal || ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${f.emissive || ''}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n{float fs_=farSh(vWP)*cloudSh(vWP);reflectedLight.directDiffuse=spD_+(reflectedLight.directDiffuse-spD_)*fs_;reflectedLight.directSpecular=spS_+(reflectedLight.directSpecular-spS_)*fs_;}{vec3 al_=max(diffuseColor.rgb*(1.-metalnessFactor),vec3(2e-3)),e_=reflectedLight.indirectDiffuse/al_;reflectedLight.indirectDiffuse=al_*mix(dot(e_,vec3(.30,.52,.18))*vec3(1.05,1.,1.),e_,mix(.58,.92,uNight));}${lamp ? 'reflectedLight.indirectDiffuse+=diffuseColor.rgb*lampLight(vWP)*' + (+lamp).toFixed(2) + ';' : ''}
        {float nr_=inRoom(vWP),ir_=max(gIn,nr_);if(ir_>.5){vec3 wn_=inverseTransformDirection(normal,viewMatrix);reflectedLight.indirectDiffuse=diffuseColor.rgb*roomLight(vWP,wn_,nr_);reflectedLight.indirectSpecular*=mix(.14,.45,max(metalnessFactor,step(roughnessFactor,.5)));}}
        ${ao ? 'reflectedLight.indirectDiffuse*=vAO;reflectedLight.indirectSpecular*=vAO*vAO;reflectedLight.directDiffuse*=mix(1.,vAO,.55);' : ''}
        ${rim ? `if(uKey.w>.004){vec3 kd_=uKey.xyz-vWP;float k2_=dot(kd_,kd_);reflectedLight.indirectDiffuse+=diffuseColor.rgb*uKeyC*uKey.w*(max(dot(inverseTransformDirection(normal,viewMatrix),kd_)/sqrt(k2_),0.)*.9+.1)/(1.+k2_*.18);}{float fr=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.);reflectedLight.indirectDiffuse+=(uAmb*1.1+lampLight(vWP)*1.2+uSunCol*.05)*fr*${(+rim).toFixed(2)}*(.25+diffuseColor.rgb);}` : ''}${f.lights || ''}`)
      .replace('#include <opaque_fragment>', `${f.out || ''}\n#include <opaque_fragment>`)
      .replace('#include <fog_fragment>', 'gl_FragColor.rgb=applyFog(gl_FragColor.rgb,vWP);');
  };
  m.customProgramCacheKey = () => key + (ao ? 'a' : '') + rim + lamp;
  return m;
}
// small normal perturbation from the noise texture, in view space
export const GL_BUMP = `
vec3 bumpN(vec3 n,vec2 uv,float s,vec4 ch){vec2 e=vec2(1./256.,0.);float a=dot(texture2D(uNoise,uv),ch),b=dot(texture2D(uNoise,uv+e),ch),c=dot(texture2D(uNoise,uv+e.yx),ch);
 vec3 dx=dFdx(vWP),dy=dFdy(vWP);vec3 wn=inverseTransformDirection(n,viewMatrix);vec3 t=normalize(abs(wn.y)>.7?vec3(1,0,0):cross(vec3(0,1,0),wn)),bt=cross(wn,t);
 return normalize((viewMatrix*vec4(wn-(t*(b-a)+bt*(c-a))*s,0.)).xyz);}
`;
const dec = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++)u[i] = b.charCodeAt(i); return u; };
export function unpack(o) {
  const n = o.n, q = new Uint16Array(dec(o.pos).buffer), P = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++)P[i] = o.lo[i % 3] + q[i] / 65535 * (o.hi[i % 3] - o.lo[i % 3]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(dec(o.nor).buffer), 3, true));
  g.setAttribute('aAO', new THREE.BufferAttribute(dec(o.ao), 1, true));
  const ib = dec(o.idx).buffer; g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(ib) : new Uint32Array(ib), 1));
  if (o.si) { g.setAttribute('skinIndex', new THREE.BufferAttribute(dec(o.si), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(dec(o.sw), 4, true)); }
  g.userData.part = dec(o.part); return g;
}
export const decI16 = s => new Int16Array(dec(s).buffer);
export function mergeGeo(list) { // same attribute set, indexed; keeps part ids
  const g = new THREE.BufferGeometry(), nv = list.reduce((a, x) => a + x.attributes.position.count, 0), ni = list.reduce((a, x) => a + x.index.count, 0);
  for (const k of Object.keys(list[0].attributes)) { const a0 = list[0].attributes[k], A = new a0.array.constructor(nv * a0.itemSize); let o = 0; for (const x of list) { A.set(x.attributes[k].array, o); o += x.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(A, a0.itemSize, a0.normalized)); }
  const I = nv < 65536 ? new Uint16Array(ni) : new Uint32Array(ni), pt = new Uint8Array(nv); let o = 0, b = 0; for (const x of list) { const s = x.index.array; for (let i = 0; i < s.length; i++)I[o + i] = s[i] + b; o += s.length; if (x.userData.part) pt.set(x.userData.part, b); b += x.attributes.position.count; }
  g.setIndex(new THREE.BufferAttribute(I, 1)); g.userData.part = pt; return g;
}
export function paint(g, pal) { // palette: part -> [hex, rough, metal, kind]
  const pt = g.userData.part, n = pt.length, c = new Uint16Array(n * 3), m = new Uint8Array(n * 3), cache = {};
  for (let i = 0; i < n; i++) { const p = pt[i], e = pal[p] || ['#888', .8, 0, 0]; const L = cache[p] || (cache[p] = lin(e[0])); c[i * 3] = Math.min(L.r, 1) * 65535; c[i * 3 + 1] = Math.min(L.g, 1) * 65535; c[i * 3 + 2] = Math.min(L.b, 1) * 65535; m[i * 3] = e[1] * 255; m[i * 3 + 1] = (e[2] || 0) * 255; m[i * 3 + 2] = (e[3] || 0) * 20; }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3, true)); g.setAttribute('aPM', new THREE.BufferAttribute(m, 3, true)); return g;
}
export function shareGeo(g) { const h = new THREE.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(g.index); h.userData = g.userData; h.boundingSphere = g.boundingSphere; return h; }
