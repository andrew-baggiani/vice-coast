// Explosions: simulated fire and smoke sheets, shock waves that bend the picture, sparks, scorched ground, bullet holes. Nothing here comes out of people.
import { THREE, U, GL_COMMON, clamp, lerp } from './core.js';
import { G } from './state.js';
import { groundH, SEA } from './world.js';
const R = Math.random;
const tex = u => new Promise(ok => { const m = new Image(); m.onload = () => { const t = new THREE.Texture(m); t.flipY = false; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; ok(t); }; m.onerror = () => ok(null); m.src = u; });

export class Boom {
  static async load(hi) { const r = hi ? 2048 : 1024; Boom.tx = await Promise.all([`boom0_${r}`, `boom1_${r}`, 'puff_1024', 'flame_1024'].map(n => tex(`tex/fx/${n}.webp`))); }
  constructor(scene, q) {
    this.scene = scene; this.lite = !!q.lite; this.t = 0; this.shocks = []; this.initFlips(this.lite ? 44 : 80); this.initMarks(this.lite ? 90 : 190); this.initStreaks(this.lite ? 70 : 150);
  }
  // ---- flipbook billboards. sheet: 0/1 fireball, 2 dust, 3 looping flame
  initFlips(n) {
    const q = new THREE.PlaneGeometry(1, 1), g = this.fg = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); this.fl = []; this.fn = n;
    for (const k of ['a', 'b', 'c']) { const at = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); at.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, this['f' + k] = at); }
    const m = this.fm = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { ...U, s0: { value: Boom.tx[0] }, s1: { value: Boom.tx[1] }, s2: { value: Boom.tx[2] }, s3: { value: Boom.tx[3] } },
      vertexShader: `attribute vec4 a,b,c;varying vec2 v;varying vec4 B,C;varying vec3 vWP;
void main(){vec3 rt=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),cu=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);vec3 up=normalize(mix(vec3(0.,1.,0.),cu,b.y>1.5&&b.y<2.5?.7:.4));
float fl=sign(b.z);v=vec2(position.x*fl+.5,position.y+.5);B=b;C=c;float cd=length(cameraPosition-a.xyz);B.w*=smoothstep(a.w*.32,a.w*.85+1.2,cd);vec3 w=a.xyz+rt*position.x*a.w+up*position.y*a.w;vec3 tc=cameraPosition-a.xyz;w+=normalize(tc)*min(a.w*.22,length(tc)*.4);vWP=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
      fragmentShader: GL_COMMON + `uniform sampler2D s0,s1,s2,s3;varying vec2 v;varying vec4 B,C;
vec3 S(float f){float sh=B.y;float rows=sh>2.5?4.:8.;vec2 u=clamp(v,.006,.994);vec2 st=(vec2(mod(f,8.),floor(f/8.))+vec2(u.x,1.-u.y))/vec2(8.,rows);if(sh<.5)return texture2D(s0,st).rgb;if(sh<1.5)return texture2D(s1,st).rgb;if(sh<2.5)return texture2D(s2,st).rgb;return texture2D(s3,st).rgb;}
void main(){float n=B.y>2.5?32.:64.,f=B.y>2.5?mod(B.x*n,n):clamp(B.x,0.,1.)*(n-1.),f0=floor(f),f1=B.y>2.5?mod(f0+1.,n):min(f0+1.,n-1.);vec3 s=mix(S(f0),S(f1),f-f0);
float al=s.b*B.w*smoothstep(0.,B.y>1.5&&B.y<2.5?.24:.15,v.y);if(al<.008)discard;float h=clamp(s.r*C.a,0.,1.6);
vec3 smk=C.rgb*(s.g*(uSunCol*(.10+.30*max(uSunDir.y,0.))+uAmb*.85)+uAmb*.42*(1.-s.g)+lampLight(vWP)*.6);
vec3 fr=mix(vec3(.42,.015,.0),vec3(1.9,.26,.012),smoothstep(.04,.30,h));fr=mix(fr,vec3(3.0,.86,.05),smoothstep(.26,.58,h));fr=mix(fr,vec3(4.6,2.3,.42),smoothstep(.55,.95,h));fr=mix(fr,vec3(7.,5.,2.2),smoothstep(1.,1.5,h));
vec3 k=mix(smk,fr,clamp(h*2.3,0.,1.));gl_FragColor=vec4(applyFog(k,vWP),min(al,1.));}` }));
    m.frustumCulled = false; m.renderOrder = 9; this.scene.add(m);
  }
  flip(sheet, x, y, z, size, dur, o = {}) { // returns the live record so callers can move it
    if (!Boom.tx[sheet]) return null; const p = { sheet, x, y, z, s: size, t: -(o.delay || 0), dur, f: R() < .5 ? -1 : 1, a: o.a ?? 1, r: .2, g: .19, b: .2, heat: 1, vx: 0, vy: 0, vz: 0, grow: 0, loop: 0, ...o };
    if (o.tint) { p.r = o.tint.r; p.g = o.tint.g; p.b = o.tint.b; } if (this.fl.length >= this.fn) this.fl.shift(); this.fl.push(p); return p;
  }
  // ---- marks on any surface: scorched ground (k 0), a bullet hole in a wall (k 1)
  initMarks(n) {
    const q = new THREE.PlaneGeometry(2, 2), g = this.sg = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); this.sn = n; this.si = 0; for (const k of ['a', 'b', 'c']) g.setAttribute(k, this['s' + k] = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4));
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6, side: THREE.DoubleSide, uniforms: U,
      vertexShader: `attribute vec4 a,b,c;uniform float uTime;varying vec2 v;varying vec3 vWP,vN,vT,vB;varying vec4 C;varying float sd,ag;void main(){vec3 n=b.xyz;vec3 up=abs(n.y)>.7?vec3(0.,0.,1.):vec3(0.,1.,0.);vec3 t=normalize(cross(up,n)),bt=cross(n,t);vN=n;vT=t;vB=bt;C=c;sd=b.w;ag=uTime-abs(c.w);v=position.xy;float gr=c.x>.5?1.:min(1.,.35+ag*9.);vec3 w=a.xyz+(t*position.x+bt*position.y)*a.w*gr+n*.022;vWP=w;gl_Position=a.w<=0.?vec4(9.):projectionMatrix*viewMatrix*vec4(w,1.);}`,
      fragmentShader: GL_COMMON + `varying vec2 v;varying vec3 vN,vT,vB;varying vec4 C;varying float sd,ag;
void main(){float d=length(v),an=atan(v.y,v.x);
 if(C.x>.5){float r=d+.05*sin(an*5.+sd)+.035*sin(an*9.+sd*2.)+.03*sin(an*14.+sd*3.);float hole=smoothstep(.27,.20,r),chip=smoothstep(.66,.50,r+.10*sin(an*4.+sd*1.7)),dust=smoothstep(1.,.35,d)*.26;float lit=.75+.5*dot(normalize(vec3(v,.55)),normalize(vec3(-.5,.7,.6)));vec3 k=mix(vec3(.50,.47,.43)*lit,vec3(.018),hole);float al=max(max(hole,chip*.88),dust);if(al<.02)discard;k=mix(vec3(.10,.095,.09),k,step(.001,max(hole,chip)));gl_FragColor=vec4(applyFog(k*(uAmb*.85+uSunCol*.10+lampLight(vWP)*.5),vWP),al);return;}
 float n=texture2D(uNoise,v*.31+sd).r*.6+texture2D(uNoise,v*.9+sd).g*.4;float ry=.12*sin(an*9.+sd)*sin(an*17.+sd*2.);float al=smoothstep(1.,.10,d+(n-.5)*.8+ry);al*=al*.86;if(al<.01)discard;float em=smoothstep(.62,.80,n+.25*(1.-d))*exp(-ag*1.1)*step(d,.8);gl_FragColor=vec4(applyFog(vec3(.018,.015,.014)*(uAmb+.3)+vec3(5.,1.1,.06)*em,vWP),al);}` }));
    m.frustumCulled = false; m.renderOrder = 2; this.scene.add(m); this.sm = m;
  }
  mark(x, y, z, nx, ny, nz, r, k = 0) { if (y < SEA + .05) return; const i = this.si = (this.si + 1) % this.sn; this.sa.setXYZW(i, x, y, z, r); this.sb.setXYZW(i, nx, ny, nz, R() * 40); this.sc.setXYZW(i, k, 0, 0, U.uTime.value + .001); this.sa.needsUpdate = this.sb.needsUpdate = this.sc.needsUpdate = true; }
  // ---- hot streaks
  initStreaks(n) {
    const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); this.kn = n; this.ks = Array.from({ length: n }, () => ({ l: 0 })); this.ki = 0; for (const k of ['a', 'b']) { const at = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); at.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, this['k' + k] = at); }
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, vertexShader: 'attribute vec4 a,b;varying vec2 v;varying float k;void main(){v=position.xy*2.;k=b.w;vec3 d=b.xyz;float L=length(d);vec3 dir=d/max(L,1e-4);vec3 s=normalize(cross(dir,cameraPosition-a.xyz));vec3 w=a.xyz+dir*(position.y-.5)*min(L*.055,1.4)+s*position.x*a.w;gl_Position=k<=0.?vec4(9.):projectionMatrix*viewMatrix*vec4(w,1.);}', fragmentShader: 'varying vec2 v;varying float k;void main(){float a=(1.-abs(v.x))*smoothstep(-1.,1.,v.y);gl_FragColor=vec4(mix(vec3(6.,1.3,.08),vec3(11.,7.,2.6),k)*a*min(k*2.,1.),1.);}' })); m.frustumCulled = false; m.renderOrder = 10; this.scene.add(m); this.km = m;
  }
  streaks(x, y, z, n, v) { if (this.lite) n = Math.ceil(n * .6); for (let i = 0; i < n; i++) { const a = R() * 6.283, e = R() * 1.5 - .25, k = v * (.4 + R() * .9); Object.assign(this.ks[this.ki = (this.ki + 1) % this.kn], { x, y, z, vx: Math.cos(a) * Math.cos(e) * k, vy: Math.sin(e) * k + 1.5, vz: Math.sin(a) * Math.cos(e) * k, l: .35 + R() * .7, L: 1, w: .03 + R() * .035 }); } }
  shock(x, y, z, r, k = 1, T = .5) { if (this.shocks.length > 2) this.shocks.shift(); this.shocks.push({ x, y, z, r, k, T, t: 0 }); }
  // ---- recipes
  fireball(x, y, z, k = 1) {
    const gy = groundH(x, z, y, .3), s = 4.7 * k, tint = new THREE.Color(.13, .12, .125), a = R() < .5 ? 0 : 1; this.flip(a, x, y + s * .22, z, s, 1.5 + k * .28, { tint, vy: .35 }); if (k > .7) this.flip(1 - a, x + (R() - .5) * k, y + s * .12, z + (R() - .5) * k, s * .74, 1.25 + k * .2, { tint, delay: .05, vy: .6, a: .92 });
    if (y - gy < 2.4) { const n = this.lite ? 4 : 7, dc = new THREE.Color(.62, .55, .46); for (let i = 0; i < n; i++) { const q = i / n * 6.283 + R() * .6; this.flip(2, x + Math.cos(q) * .7 * k, gy + .62 * k, z + Math.sin(q) * .7 * k, 1.7 * k, .95 + R() * .3, { tint: dc, vx: Math.cos(q) * 5.2 * k, vz: Math.sin(q) * 5.2 * k, drag: 3.2, a: .55, grow: 1.4 }); } this.mark(x, gy, z, 0, 1, 0, 1.75 * k); }
    this.streaks(x, y, z, 20 * k | 0, 15 * Math.sqrt(k)); this.shock(x, y, z, 7.5 * k, clamp(k, .5, 1.5) * .4); G.flash = { x, y: y + .8, z, k: clamp(k, .5, 1.6) };
  }
  update(dt) {
    this.t += dt; const wind = U.uWind.value; let n = 0; const A = this.fa.array, B = this.fb.array, C = this.fc.array; // farthest first
    const cp = G.cam.position; for (let i = this.fl.length - 1; i >= 0; i--) { const p = this.fl[i]; p.t += dt; if (!p.loop && p.t >= p.dur || p.dead) { this.fl.splice(i, 1); continue; } const d = Math.exp(-(p.drag || .6) * dt); p.vx *= d; p.vy *= d; p.vz *= d; p.x += (p.vx + (p.t > .4 ? wind * .7 : 0)) * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.s += p.grow * dt; p.d = (p.x - cp.x) ** 2 + (p.y - cp.y) ** 2 + (p.z - cp.z) ** 2; }
    this.fl.sort((a, b) => b.d - a.d); for (const p of this.fl) { if (p.t < 0) continue; const k = n * 4, u = p.loop ? p.t / p.dur : p.t / p.dur; A[k] = p.x; A[k + 1] = p.y; A[k + 2] = p.z; A[k + 3] = p.s; B[k] = u; B[k + 1] = p.sheet; B[k + 2] = p.f; B[k + 3] = p.a * (p.loop ? 1 : clamp((1 - u) * 4)); C[k] = p.r; C[k + 1] = p.g; C[k + 2] = p.b; C[k + 3] = p.heat * (p.sheet < 2 ? lerp(1.7, 1.0, clamp(u * 5)) : p.sheet == 2 ? 0 : 1.25); n++; } this.fg.instanceCount = n; this.fm.visible = n > 0; if (n) this.fa.needsUpdate = this.fb.needsUpdate = this.fc.needsUpdate = true;
    for (let i = this.shocks.length - 1; i >= 0; i--) { const s = this.shocks[i]; s.t += dt; if (s.t > s.T) this.shocks.splice(i, 1); }
    let live = 0; const Ka = this.ka.array, Kb = this.kb.array; for (let i = 0; i < this.kn; i++) { const p = this.ks[i], k = i * 4; if (p.l <= 0) { Kb[k + 3] = 0; continue; } live = 1; p.l -= dt; p.vy -= 13 * dt; const d = Math.exp(-1.1 * dt); p.vx *= d; p.vz *= d; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < 0 && p.vy < 0) { p.vy *= -.4; p.y = .02; } Ka[k] = p.x; Ka[k + 1] = p.y; Ka[k + 2] = p.z; Ka[k + 3] = p.w; Kb[k] = p.vx; Kb[k + 1] = p.vy; Kb[k + 2] = p.vz; Kb[k + 3] = clamp(p.l * 1.6); } this.km.visible = !!live; if (live) this.ka.needsUpdate = this.kb.needsUpdate = true;
  }
}
