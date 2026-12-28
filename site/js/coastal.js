// Use the same photo and normal layers as the city. Lettering is one shared canvas.
import { THREE, mat, GL_MAT } from './core.js';

const names = ['lifeguard', 'fishshack', 'yacht', 'foodtruck', 'excavator', 'roller'];

function signs(lite) {
  const c = document.createElement('canvas');
  c.width = lite ? 512 : 1024;
  c.height = c.width / 2;
  const ctx = c.getContext('2d');
  ctx.scale(c.width / 512, c.height / 1280);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const titles = ['OCEAN RESCUE', 'BAIT  &  TACKLE', 'MARISOL', 'COSTA  TACOS', 'EX  480', 'RD  12', '02', 'FRESH  CATCH'];
  const bg = ['#932d21','#193632','#e7ddc1','#a43522','#202426','#202426','#95271c','#233e38'];
  titles.forEach((title,i) => {
    const y = i * 128;
    ctx.fillStyle = bg[i];
    ctx.fillRect(0,y,512,128);
    ctx.fillStyle = ctx.strokeStyle = i === 2 ? '#192f41' : '#fff2cf';
    ctx.lineWidth = 4;
    ctx.strokeRect(11,y+9,490,110);
    ctx.font = 'bold 90px sans-serif';
    ctx.save();
    ctx.translate(256,y+68);
    if (i === 6) ctx.scale(3,1.1);
    ctx.fillText(title,0,0,446);
    ctx.restore();
  });
  ctx.fillStyle = '#132722';
  ctx.fillRect(0,1024,512,256);
  ctx.fillStyle = '#fff0be';
  ctx.font = 'bold 36px sans-serif';
  ['MENU','FISH   $5','PORK   $4','LIME   $2'].forEach((s,i) => ctx.fillText(s,256,1056+i*60));
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  map.flipY = false;
  map.anisotropy = 4;
  return map;
}

// Sign row and coordinates relative to panel centre, in local metres.
function stamp(id,x,y,z,nx,nz) {
  if (id === 0 && nz > .99 && Math.abs(z-.848)<.004) return [6,x/.66,(3.99-y)/.56];
  if (id === 1 && nz > .99) {
    if (Math.abs(z-3.646)<.006) return [1,x/3.65,(3.76-y)/.53];
    if (Math.abs(z-1.90)<.005) return [7,(x+1.43)/.96,(2.68-y)/.23];
  }
  if (Math.abs(nx)>.99) {
    const a = Math.abs(x);
    if (id === 0 && Math.abs(a-1.725)<.005) return [0,-(z+.48)*nx/2.22,(3.06-y)/.39];
    if (id === 2 && Math.abs(a-1.95)<.005) return [2,-(z-1.4)*nx/2.96,(1.86-y)/.39];
    if (id === 3 && Math.abs(x-1.28)<.003 && nx>0) return [8,-(z+2.14)/.92,(2.11-y)/.98];
    if (id === 3 && Math.abs(a-1.195)<.005) return [3,-(z+.88)*nx/2.58,((nx>0?.825:2.2)-y)/.39];
    if (id === 4 && Math.abs(a-1.45)<.005) return [4,-(z+1.23)*nx/1.3,(2-y)/.39];
    if (id === 5 && Math.abs(a-1.2)<.005) return [5,-(z+.54)*nx/1.10,(1.27-y)/.34];
  }
  return [-1,0,0];
}

export function dressKit(g, name, palette) {
  const {position:p, normal:n, color, aMat} = g.attributes;
  const id = names.indexOf(name);
  const tags = new Float32Array(p.count * 4);
  for (let i=0; i<p.count; i++) {
    const hex = palette[g.userData.part[i]][0];
    // Private tyre flag. The global city surface table stays unchanged.
    if (hex === '#182029') aMat.setX(i,40);
    if (id >= 4 && hex === '#ffa626') color.setXYZ(i,.68,.29,.036);
    if (id >= 4 && hex === '#ffbd1f') color.setXYZ(i,.78,.39,.067);
    tags[4*i] = id;
    tags.set(stamp(id,p.getX(i),p.getY(i),p.getZ(i),n.getX(i),n.getZ(i)),4*i+1);
  }
  g.setAttribute('aKit', new THREE.BufferAttribute(tags,4));
}

const vary = 'varying vec4 vKit; varying vec3 vLocal,vFace; varying float vSurface;';
export function coastalMaterial(lite) {
  return mat({
    key: 'coastal', vertexColors: true, ao: true, roughness: .7,
    uniforms: { uLetters: {value:signs(lite)} },
    v: { head: vary + 'attribute float aMat; attribute vec4 aKit;',
      begin: 'vKit=aKit; vLocal=position; vFace=normal; vSurface=aMat;' },
    f: {
      head: GL_MAT() + vary + `
        uniform sampler2D uLetters;
        vec3 kitNormal;
        float kitBump, kitRough, kitMetal;
        vec2 kitUV;
      `,
      color: `
        vec3 p=vLocal, side=abs(vFace);
        float surf=floor(vSurface+.5), id=floor(vKit.x+.5);
        bool top=side.y>.65, wood=surf==4., roof=surf==12.;
        bool machine=id>=4., timber=id<2.&&surf==0., marine=id==2.;
        vec2 q=top?p.xz:vec2(side.x>side.z?p.z:p.x,-p.y);
        vec3 wear=texture(uTA,vec3(q*vec2(.126,.22)+.37,10.)).rgb*vec3(.52,.61,.84);
        vec4 speck=texture2D(uNoise,q*.25);
        float fleck=texture2D(uNoise,q*1.8).r;
        float damp=1.-smoothstep(-.1,machine?1.48:.81,p.y+.22*(speck.r-.5));
        float layer=(wood||timber)?5.:3.;
        kitUV=q*(wood||timber?vec2(.31,.55):vec2(.55));
        if(timber&&!top)kitUV=kitUV.yx;
        vec3 grain=texture(uTA,vec3(kitUV,layer)).rgb/TAVG[int(layer)];
        kitNormal=tNor(layer,kitUV);
        kitBump=wood?.65:(timber?.33:.09);
        kitRough=wood||timber?.82:.49;
        kitMetal=surf==3.?.62:0.;
        vec3 base=diffuseColor.rgb;
        if(surf==10.){
          vec3 sky=inverseTransformDirection(reflect(-normalize(vViewPosition),normalize(vNormal)),viewMatrix);
          float horizon=smoothstep(-.45,.23,sky.y);
          float cloud=texture2D(uNoise,sky.xz*.19).a;
          vec3 reflection=mix(vec3(.046,.069,.079),vec3(.14,.24,.30),horizon);
          totalEmissiveRadiance+=reflection*(.54+.32*smoothstep(-.17,-.12,sky.y+.14*cloud)+.31*cloud)*(1.-uNight);
          base=mix(vec3(.015,.025,.029),vec3(.094,.173,.21),horizon);
          kitMetal=.36; kitRough=.145+.14*wear.r; kitBump=.012;
        }else if(surf==40.){
          base=mix(vec3(.017,.019,.021),vec3(.105,.074,.048),(.23+.62*damp)*speck.a);
          kitBump=.54; kitRough=.92;
        }else if(wood||timber){
          float board=(top?q.y:q.x)*(marine?7.5:4.6);
          float joint=smoothstep(.475,.50,abs(fract(board)-.5))*clamp(1.-fwidth(board),0.,1.);
          float chip=smoothstep(.74,.88,speck.a*.52+fleck*.28+wear.b*.48+joint*.19);
          if(timber)base=mix(base,vec3(.39,.242,.126),chip);
          base*=mix(vec3(1.),clamp(grain,.4,1.65),wood?.84:.53)*(1.-.51*joint);
          base=mix(base,vec3(.33,.29,.23),.16+.13*speck.r);
          base*=1.-.48*wear.r-.22*wear.g;
        }else{
          float corrosion=wear.b*(.24+.48*speck.g)+wear.r*.46+speck.r*.26+fleck*.34+damp*.24;
          float rust=surf==7.?0.:smoothstep(.64,.90,corrosion)*(machine?1.:marine?.24:.54);
          if(roof){
            float rib=fract(q.x*4.7);
            base*=.76+.24*smoothstep(.06,.16,rib)*smoothstep(.06,.16,1.-rib);
            rust=max(rust,smoothstep(.48,.82,corrosion));
            kitMetal=.4;
          }
          if(machine&&surf!=7.){
            base=mix(base,vec3(.19,.15,.093),.09+.18*damp)*(.79+.25*speck.r);
            if(surf==0.&&side.x>.98&&base.r>.31&&p.y>1.05&&p.y<1.8){
              vec2 cell=vec2(p.z/.83,(p.y-1.12)/.62);
              vec2 margin=abs(fract(cell)-.5);
              float bolt=length(margin-vec2(.411,.38));
              float detail=1.-smoothstep(.018,.085,fwidth(cell.x)+fwidth(cell.y));
              base*=1.-.69*smoothstep(.478,.497,max(margin.x,margin.y))*detail;
              base=mix(base,vec3(.084,.072,.061),(1.-smoothstep(.018,.034,bolt))*detail);
            }
            if(surf==3.&&id==5.&&p.z>.8)base*=.45+.52*texture2D(uNoise,vec2(p.x*.83,p.y*.016)).r;
          }
          base*=mix(vec3(1.),clamp(grain,.32,1.7),marine?.23:.56);
          base=mix(base,mix(vec3(.075,.026,.012),vec3(.31,.10,.032),fleck),rust);
          kitMetal*=1.-rust;
          kitRough+=rust*.36;
          kitBump+=rust*.62;
          base*=1.-.42*wear.g-.32*wear.r;
        }
        vec2 mark=vKit.zw+.5;
        if(vKit.y>=0.&&all(greaterThan(mark,vec2(0.)))&&all(lessThan(mark,vec2(1.)))){
          vec2 uv=vec2(mark.x,(vKit.y+mark.y*(vKit.y>7.5?2.:1.))/10.);
          base=mix(base,texture2D(uLetters,uv).rgb,.95-.33*wear.r-.16*fleck);
        }
        diffuseColor.rgb=base*(1.-damp*(.31+.22*fleck)-.12*wear.g)*(1.-.1*uWet);
      `,
      rough: 'roughnessFactor=clamp(kitRough*(1.-.27*uWet),.08,1.);',
      metal: 'metalnessFactor=kitMetal;',
      normal: `
        vec3 a=dFdx(-vViewPosition), b=dFdy(-vViewPosition);
        vec2 du=dFdx(kitUV), dv=dFdy(kitUV);
        vec3 s=cross(b,normal), t=cross(normal,a);
        vec3 T=s*du.x+t*dv.x, B=s*du.y+t*dv.y;
        float size=max(dot(T,T),dot(B,B));
        normal=normalize(normal+(T*kitNormal.x-B*kitNormal.y)*kitBump*inversesqrt(max(size,1.e-16)));
      `,
      emissive: 'if(vSurface==7.)totalEmissiveRadiance+=diffuseColor.rgb*(.18+2.6*uNight);'
    }
  });
}
