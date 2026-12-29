// Run with node gen/facades.mjs. All dimensions in metres, wall at Z=0.
// Each surface code is its game material id followed by six sRGB digits.
import {mkdirSync, writeFileSync} from 'node:fs';
const {sin,cos,PI:pi}=Math;
const iron="3324344",black="31f2a2c",teal="0367374",brass="3bb8c50",copper="3966543",zinc="3889390",ivory="0eee0bc",enamel="0d8d6c5",stone="13d4b997",terra="37b25136",linen="37f3dfb6",sides=[-1,1];
const range=n=>Array.from({length:n},(_,i)=>i),sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a],unit=a=>a.map(x=>x/Math.hypot(...a));
let faces=[];
function face(points,color){
 const [a,b,c]=points,normal=unit(cross(sub(b,a),sub(c,a)));
 faces.push({points,color,normal});
}
function bridge(rings,c,cap=true){
 if(cap)face([...rings[0]].reverse(),c);
 for(let j=1;j<rings.length;j++){
  const a=rings[j-1],b=rings[j];
  for(let i=0;i<a.length;i++)face([a.at(i-1),a[i],b[i],b.at(i-1)],c);
 }
 if(cap)face(rings.at(-1),c);
}
function box(x,y,z,w,h,d,c){
 bridge(sides.map(s=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[x+s*w/2,y+a*h/2,z+b*d/2])),c);
}
function rod(a,b,r,c,n=8){
 const axis=unit(sub(b,a)),u=unit(cross(axis,Math.abs(axis[0])<.9?[1,0,0]:[0,1,0])),v=cross(axis,u);
 bridge([a,b].map(p=>range(n).map(i=>p.map((x,j)=>x+r*(u[j]*cos(i*2*pi/n)+v[j]*sin(i*2*pi/n))))),c);
}
function tube(path,r,c,n){
 bridge(path.map(([x,y,z],i)=>{
 const [,dy,dz]=sub(path[Math.min(path.length-1,i+1)],path[Math.max(0,i-1)]),l=Math.hypot(dy,dz);
 return range(n).map(j=>{const a=j*2*pi/n;return [x+r*cos(a),y+r*sin(a)*dz/l,z-r*sin(a)*dy/l]})
 }),c,false);
}
function balcony(){
 box(0,.135,.59,3.38,.17,1.18,stone);
 box(0,.045,.565,3.26,.09,1.13,ivory);
 box(0,.225,.59,3.38,.035,1.18,"4ae845b");
 for(const s of sides){
  for(const z of [.053,1.115]){
   box(s*1.62,.775,z,.056,1.11,.056,iron);
   box(s*1.62,.29,z,.106,.10,.106,brass);
  }
  for(const y of [.355,1.22,1.32])box(s*1.62,y,.58,.049,.045,1.12,iron);
  for(const i of range(4))box(s*1.62,.78,.246+.222*i,.023,.87,.023,iron);
  bridge(sides.map(t=>{const x=s*1.32+t*.075;return [[x,0,0],[x,0,.88],[x,-.49,0]]}),stone);
 }
 for(const [y,c] of [[.355,iron],[1.22,iron],[1.32,"48e5330"]])box(0,y,1.115,3.31,.054,.077,c);
 for(let i=1;i<16;i++){
  const x=-1.62+i*.2025;
  box(x,.786,1.115,.025,.86,.025,iron);
  if(i%2){
   const pts=[[x,.514],[x+.126,.79],[x,1.066],[x-.126,.79]];
   pts.forEach(([u,v],j)=>{const [a,b]=pts.at(j-1);face([[a,b,1.134],[u,v,1.134],[x+.81*(u-x),.79+.81*(v-.79),1.134],[x+.81*(a-x),.79+.81*(b-.79),1.134]],brass)});
  }
 }
}
function condenser(){
 for(const s of sides){
  const x=s*.35;
  box(x,.255,.019,.056,.51,.038,zinc);
  box(x,.24,.24,.056,.045,.48,zinc);
  rod([x,.03,.028],[x,.224,.378],.025,zinc,4);
  box(x,.284,.247,.122,.045,.28,black);
 }
 const ring=(y,w,d)=>[[w-.032,d],[w,d-.032],[w,-d+.032],[w-.032,-d],[-w+.032,-d],[-w,-d+.032],[-w,d-.032],[-w+.032,d]].map(([x,z])=>[x,y,z+.256]);
 bridge([ring(.3,.462,.162),ring(.33,.477,.176),ring(.941,.477,.176),ring(.961,.464,.161)],enamel);
 box(0,.97,.25,.985,.029,.39,ivory);
 const cx=-.124,cy=.632,circle=(r,z)=>range(24).map(i=>[cx+r*cos(i*pi/12),cy+r*sin(i*pi/12),z]);
 face(circle(.296,.435),black);
 bridge([circle(.296,.435),circle(.291,.464),circle(.268,.464)],zinc,false);
 for(const i of range(5)){
  const a=i*.4*pi;
  face([[.043,0],[.198,-.16],[.251,.09],[.238,.51],[.154,.61],[.045,.32]].map(([r,t])=>[cx+r*cos(a+t),cy+r*sin(a+t),.445]),"3546262");
 }
 rod([cx,cy,.438],[cx,cy,.472],.064,zinc,12);
 for(let i=-7;i<=7;i++){
  const v=i*.036,w=Math.sqrt(.274**2-v*v);
  box(cx,cy+v,.475,2*w,.009,.009,iron);
 }
 for(const s of sides)box(cx+s*.103,cy,.48,.009,.52,.009,iron);
 box(.318,.63,.438,.243,.591,.012,"0c5c5b9");
 box(.318,.812,.448,.186,.063,.015,teal);
}
function downpipe(){
 tube([[0,.125,.386],[0,.125,.342],[0,.145,.272],[0,.202,.214],[0,.282,.188],[0,.48,.188],[0,2.5,.188],[0,2.63,.212],[0,2.79,.348],[0,2.92,.376],[0,3.19,.376]],.084,copper,10);
 for(const y of [.47,1.49,2.37]){
  box(0,y,.018,.255,.094,.036,iron);
  rod([0,y,.03],[0,y,.154],.032,iron,6);
  rod([0,y-.036,.188],[0,y+.036,.188],.099,"3457267",8);
  for(const s of sides)rod([s*.101,y,.035],[s*.101,y,.055],.017,brass,4);
 }
 for(const [y,z] of [[.68,.188],[2.98,.376]])rod([0,y,z],[0,y+.078,z],.094,copper,8);
 tube([[0,3.174,.376],[0,3.205,.376]],.099,"3457267",12);
 rod([0,.125,.32],[0,.125,.328],.082,black,10);
 bridge([.084,.073].map(r=>range(12).map(i=>[r*cos(i*pi/6),.125+r*sin(i*pi/6),.386])),"3457267",false);
}
function ladder(){
 for(const s of sides){
  const x=.282*s;
  box(x,1.5,.227,.052,3,.067,iron);
  for(const y of [.17,1.5,2.83]){
   box(x,y,.015,.124,.171,.03,zinc);
   box(x,y,.126,.041,.049,.23,iron);
   for(const dy of [-.052,.052])rod([x,y+dy,.026],[x,y+dy,.049],.019,brass,4);
  }
 }
 for(const i of range(10)){
  const y=.15+i*.3;
  rod([-.266,y,.228],[.266,y,.228],.022,zinc,7);
 }
}
function awning(){
 for(const s of sides){
  const x=1.475*s;
  box(x,.596,.024,.073,.47,.048,iron);
  rod([x,.43,.03],[x,.331,1.095],.023,iron,6);
  rod([x,.852,.03],[x,.331,1.095],.022,iron,6);
 }
 box(0,.87,.035,3.15,.072,.07,teal);
 rod([-1.552,.304,1.061],[1.552,.304,1.061],.031,brass,8);
 const profile=[[.88,.028],[.84,.285],[.736,.577],[.562,.858],[.349,1.112]];
 function panel(points,c){face(points,c);face([points[0],...points.slice(1).reverse()],c)}
 for(const i of range(11)){
  const a=-1.54+.28*i,b=a+.28,c=i%2?linen:terra;
  for(let j=1;j<profile.length;j++){
   const [y,z]=profile[j-1],[Y,Z]=profile[j];
   panel([[a,y,z],[a,Y,Z],[b,Y,Z],[b,y,z]],c);
  }
  const hem=range(4).map(j=>[a+.28*j/3,.17-.065*sin(pi*j/3),1.112]);
  panel([[a,.349,1.112],...hem,[b,.349,1.112]],c);
  for(let j=1;j<4;j++){
   const u=hem[j-1],v=hem[j];
   panel([u,sub(u,[0,.019,0]),sub(v,[0,.019,0]),v],"37d8ab6f");
  }
 }
}
function portal(){
 for(const s of sides){
  for(const [x,w,h,z,c] of [[.729,.238,2.6,.118,stone],[.665,.11,2.49,.167,ivory],[.625,.03,2.45,.187,brass],[.785,.053,2.6,.15,teal],[.851,.046,2.69,.095,ivory],[.726,.25,.317,.225,teal],[.726,.263,.054,.24,brass]])box(s*x,h/2,z/2,w,h,z,c);
  for(const x of [.745,.806])box(s*x,1.45,.155,.012,2.19,.027,brass);
  for(const j of range(3))box(s*.733,.314+j*.04,.098,.276,.025,.196,ivory);
 }
 for(const [y,w,h,d,c] of [[2.55,1.75,.21,.156,stone],[2.464,1.51,.052,.208,brass],[2.72,1.86,.14,.205,ivory],[2.81,1.97,.058,.252,teal],[2.866,1.78,.057,.207,ivory],[2.918,1.53,.05,.157,stone]])box(0,y,d/2,w,h,d,c);
 for(let i=-5;i<=5;i++)box(i*.109,2.562,.171,.049,.16-.016*Math.abs(i),.029,teal);
 for(const s of sides)for(const j of range(3))box(s*(.071+j*.09),2.775,.22,.057,.43-j*.072,.083,brass);
 box(0,2.78,.23,.097,.48,.114,teal);
}

function make(build){
 faces=[];build();
 const name=build.name,pts=faces.flatMap(f=>f.points),floor=Math.min(...pts.map(p=>p[1]));
 const groups=new Map(),key=p=>p.map(v=>Math.round(v*1e6)).join();
 for(const f of faces)for(const p of f.points){
  const k=key(p);
  if(!groups.has(k))groups.set(k,[]);
  groups.get(k).push(f.normal);
 }
 const bytes=[],accessors=[],bufferViews=[],materials=[],primitives=[];
 function add(values,dim){
  const arr=dim===3?new Float32Array(values):new Uint16Array(values);
  if(!arr.every(Number.isFinite))throw Error('nonfinite');
  const id=accessors.length;
  bufferViews.push({buffer:0,byteOffset:bytes.length,byteLength:arr.byteLength,target:dim===3?34962:34963});
  bytes.push(...new Uint8Array(arr.buffer));
  while(bytes.length%4)bytes.push(0);
  const bound=fn=>range(dim).map(j=>fn(...arr.filter((v,i)=>i%dim===j)));
  accessors.push({bufferView:id,componentType:dim===3?5126:5123,type:dim===3?'VEC3':'SCALAR',count:arr.length/dim,min:bound(Math.min),max:bound(Math.max)});
  return id;
 }
 for(const c of new Set(faces.map(f=>f.color))){
  const hex=c.slice(-6),finish=c.slice(0,-6),material=materials.length;
  materials.push({name:'m'+finish+'_'+hex,pbrMetallicRoughness:{baseColorFactor:[...hex.match(/../g).map(s=>(parseInt(s,16)/255)**2.2),1],metallicFactor:finish==='3'?.42:0,roughnessFactor:finish==='3'?.52:.84}});
  const pos=[],nor=[],idx=[];
  for(const {points,normal,color} of faces){
   if(color!==c)continue;
   const offset=pos.length/3;
   for(const p of points){
    pos.push(p[0],p[1]-floor,p[2]);
    const close=groups.get(key(p)).filter(n=>n.reduce((a,v,j)=>a+v*normal[j],0)>.56);
    nor.push(...unit(range(3).map(j=>close.reduce((a,n)=>a+n[j],0))));
   }
   for(let j=1;j<points.length-1;j++)idx.push(offset,offset+j,offset+j+1);
  }
  primitives.push({attributes:{POSITION:add(pos,3),NORMAL:add(nor,3)},indices:add(idx,1),material,mode:4});
 }
 const doc={asset:{version:'2.0',generator:'Last Resort facade kit'},scene:0,scenes:[{nodes:[0]}],nodes:[{name,mesh:0}],meshes:[{name,primitives}],materials,buffers:[{byteLength:bytes.length}],bufferViews,accessors};
 const json=Array.from(JSON.stringify(doc),c=>c.charCodeAt(0));
 while(json.length%4)json.push(32);
 const data=new Uint8Array(28+json.length+bytes.length);
 new Uint32Array(data.buffer,0,5).set([0x46546c67,2,data.length,json.length,0x4e4f534a]);
 data.set(json,20);
 new Uint32Array(data.buffer,20+json.length,2).set([bytes.length,0x004e4942]);
 data.set(bytes,28+json.length);
 return data;
}

const folder=new URL('../blender/facades/',import.meta.url);
mkdirSync(folder,{recursive:true});
for(const build of [balcony,condenser,downpipe,ladder,awning,portal]){
 const bytes=make(build);
 const triangles=faces.reduce((n,f)=>n+f.points.length-2,0);
 if(triangles>=600||Math.abs(Math.min(...faces.flatMap(f=>f.points.map(p=>p[2]))))>.001)throw Error(build.name);
 writeFileSync(new URL(build.name+'.glb',folder),bytes);
 console.log(build.name,triangles);
}
