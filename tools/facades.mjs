import {open} from './browser.mjs';
import {mkdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const {p,close}=await open('/t/facades.html',1200,850);
const errors=[];
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
try{
  await p.waitForFunction(()=>typeof window.show==='function',null,{timeout:150000});
  await p.addStyleTag({content:'nav{display:none}'});
  mkdirSync('review/facades',{recursive:true});
  const keys=await p.evaluate(async()=>{
    const {facadeKeys,facadeGeo,facadeMat}=await import('/js/facades.js');
    if(!facadeMat().map.image?.width)throw Error('Atlas did not load');
    for(const key of facadeKeys){
      const g=facadeGeo(key);
      g.computeBoundingBox();
      const {y,z}=g.boundingBox.min;
      if(Math.abs(y)>.001||Math.abs(z)>.001||g.index.count>=1800)throw Error(key);
      const n=g.attributes.position.count;
      if(!n||!g.index.count||g.index.count%3||g.index.array.some(i=>i>=n))throw Error(key+' indices');
      if(!g.attributes.uv?.normalized||!g.attributes.finish)throw Error(key+' texture attributes');
      for(const a of Object.values(g.attributes)){
        if(a.count!==n||!a.array.every(Number.isFinite))throw Error(key);
      }
    }
    return facadeKeys;
  });
  assert.deepEqual(keys.slice().sort(),['awning','balcony','condenser','downpipe','ladder','portal']);
  for(const key of ['street',...keys]){
    const portrait=['ladder','downpipe','portal'].includes(key);
    await p.setViewportSize(portrait?{width:640,height:960}:{width:1200,height:850});
    await p.evaluate(k=>window.show(k),key);
    await p.screenshot({path:'review/facades/'+key+'.jpg',quality:88});
  }
  assert.deepEqual(errors,[]);
}finally{await close()}
