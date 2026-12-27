// Render the game geometry after import and packing. Fail on missing assets or shader errors.
import {open} from './browser.mjs';
import assert from 'node:assert/strict';
const {p,close}=await open('/t/furniture.html',820,820);
const errors=[];
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
try {
  await p.waitForFunction(()=>window.show!==undefined);
  await p.addStyleTag({content:'header,footer{display:none}'});
  const keys=await p.locator('option').allTextContents();
  assert.deepEqual(keys.sort(),['Boards','Cabana','Cooler','Flag','Parasol','Scooter']);
  for(const key of keys) {
    await p.evaluate(name=>window.show(name),key.toLowerCase());
    await p.screenshot({path:'review/street/'+key+'.jpg',quality:92});
  }
  assert.deepEqual(errors,[]);
} finally {
  await close();
}
