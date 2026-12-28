import {open} from './browser.mjs';
const x=await open('/',+process.env.W||960,+process.env.H||540,process.env.T?{hasTouch:true,isMobile:true}:{});await x.p.waitForFunction('window.G&&(G.ready||!document.getElementById("err").hidden)',null,{timeout:280000});
await x.p.evaluate(()=>{G.hold=1;G.quick=1;window.run=(s,f)=>{const n=Math.round(s*40);for(let i=0;i<n;i++){f&&f(i);G.step(1/40)}};window.draw=()=>{G.R.dirtyRefl=1;G.R.envT=-1;G.R.render(G.cam);G.R.r.getContext().finish()}});
export const {p}=x;export const ev=(f,a)=>p.evaluate(f,a).catch(e=>console.log('EV',e.message.slice(0,900)));export const shot=async n=>{await ev(()=>draw());await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>r(1))));await p.screenshot({path:n+'.png',timeout:120000})};export const close=x.close;
