// Plays every mission start to finish. usage: node tools/bot.mjs [missionId...]
import {p,ev,shot,close} from './play.mjs';
await ev(()=>document.getElementById('play').click());await ev(()=>run(1.5));
const ids=process.argv.slice(2).length?process.argv.slice(2):['cooler','heist','heist:quiet,sal,nacho','heist:smooth,own,own','causeway','eel','riptide','map','repo','midnight','sunset','air','tail','switch','getaway','pelicans','arena'];let bad=0;
for(const id of ids){const r=await ev(async id=>{const [i0,pl]=id.split(':');id=i0;if(pl){const [plan,driver,hand]=pl.split(',');G.plan={plan,driver,hand}}const log=[];const M=(await import('/js/missions.js')).MISSIONS.find(m=>m.id==id);const P=G.player;if(P.car)P.exit(1);run(1);G.mission&&G.mission.fail('x');await new Promise(r=>setTimeout(r,5));run(.1);G.heat=0;G.police.clear();P.st='foot';G.travel(M.at[0],M.at[1]);G.blind=id=='switch';G.missions.start(M);for(let k=0;k<400&&!G.mission;k++)await new Promise(r=>setTimeout(r,25));let last='';const t0=G.t;let won=null;G.on.mend=(G.on.mend||[]).slice(0,G.endN??(G.endN=(G.on.mend||[]).length));G.on.mend.push((ok)=>won=ok);
for(let k=0;k<1400&&won===null;k++){for(let i=0;i<10;i++)G.step(1/40);await new Promise(r=>setTimeout(r,0));const m=G.mission;if(!m)break;const t=document.getElementById('obj').textContent;if(t!=last&&!/%|Position|air time/i.test(t)&&log.length<14){log.push((G.t-t0|0)+':'+t.slice(0,90))}last=t;if(k%4||G.cine)continue;
 const q=m.pts[0];if(P.car&&!P.car.S.boat&&P.st=='drive'&&/Get to the boat/.test(t))P.exit();else if(!P.car&&/Get in|Take the|Find the orange|Find something|Get to the boat/i.test(t)){const c=G.cars.filter(c=>(c.keep||/something/.test(t)&&c.q&&!c.cop)&&!c.racer&&c.hp>0&&(!/boat/i.test(t)||c.S.boat)).sort((a,b)=>G.dist(a.x,a.z)-G.dist(b.x,b.z))[0];if(c&&(P.st=='foot'||P.st=='swim')){P.x=c.x+Math.cos(c.yaw)*(c.r+.6);P.z=c.z-Math.sin(c.yaw)*(c.r+.6);P.y=c.y+.3;P.enter(c)}}
 else if(id=='eel'&&/Ram/.test(t)){const v=G.cars.find(c=>c.keep&&c.kind=='manatee');v.hp-=20}
 else if(id=='eel'&&/Grab/.test(t)){if(P.car)P.exit(1);else if(P.st=='foot'){P.x=q.x+2;P.z=q.z+2}}
 else if(id=='heist'&&/Lose the police/.test(t))G.police.clear();
 else if(id=='heist'&&m.near?.())m.near().f();
 else if(id=='heist'&&/Go inside|Get out|Leave when/.test(t)&&!q){const h=(await import('/js/heist.js')).bank(),d=/inside/.test(t)?-2.5:4,n=[Math.round(Math.sin(h.q*Math.PI/2)),Math.round(Math.cos(h.q*Math.PI/2))];P.x=h.door[0]+n[0]*d;P.z=h.door[1]+n[1]*d}
 else if(id=='map'){const C=[[90,-30],[771,-84],[-452,-160],[358,-175]];const n=+(/Clue (\d)/.exec(t)||[])[1];if(n&&P.st=='foot'){P.x=C[n-1][0]+2;P.z=C[n-1][1]+2;P.y=P.sy=2.5;P.vy=0}}
 else if(id=='tail'&&/Follow the white/.test(t)){const v=G.cars.find(c=>c.keep&&c.kind=='manatee');if(P.car){const s=Math.sin(v.yaw),k=Math.cos(v.yaw);P.car.x=v.x-s*40;P.car.z=v.z-k*40;P.car.vx=P.car.vz=0;P.car.y=.1}}
 else if(id=='pelicans'&&/Clear out the/.test(t)){const f=G.foes.find(f=>f.team=='gang');if(f){f.lastBy=P;f.takeDown(P,[0,.5,1])}G.health=100}
 else if(id=='arena'&&/First to/.test(t)){const f=G.foes.find(f=>!f.gone);if(f){f.lastBy=P;f.takeDown(P,[0,.5,1])}G.health=100}
 else if(id=='air'){if(/Air time/.test(t))for(const f of G.on.land)f(P.car,2,.9)}
 else if(q&&P.car&&P.st=='drive'){P.car.x=q.x;P.car.z=q.z;P.car.vx=P.car.vz=0;P.car.gy=null;P.car.y=P.car.S.boat?-1:(await import('/js/world.js')).groundH(q.x,q.z,20)+.05}else if(q&&P.st=='foot'){P.x=q.x;P.z=q.z}}
return [id,won,'t='+(G.t-t0|0),'$'+G.money,...log]},id);console.log(r?.[1]===true?'PASS':'FAIL',r?.[0],r?.[1]===true?'':JSON.stringify(r));if(r?.[1]!==true)bad++}
await close();process.exit(bad?1:0);
