// Eight reference frames (v0..v7.png) for before/after visual review.
import {p,ev,shot,close} from './play.mjs';const w=()=>p.waitForTimeout(900);
await ev(()=>document.getElementById('play').click());
await ev(()=>{run(1);G.R.time=20.6;G.setWeather('rain',1);G.U.uWet.value=.9;G.travel(130,93);G.camc.yaw=Math.PI/2;run(2)});
await ev(async()=>{const {Car}=await import('/js/vehicles.js');const c=new Car('brawler',140,96,Math.PI/2,{hi:true});c.live=true;c.owned=1;G.player.x=138;G.player.z=94;G.player.enter(c);run(1);G.ui.poll=()=>{};G.input.gas=.8;run(1);G.camc.view=1;run(.6)});await w();await shot('v0');
await ev(()=>{G.camc.view=0;G.police.crime(3,'t');G.input.gas=0;run(14,()=>{G.player.car.vx*=.9;G.police.bust=0});const c=G.police.cars[0];console.log('cops',G.police.cars.length,G.police.cars.map(c=>G.dist(c.x,c.z)|0).join());if(c)G.camc.yaw=Math.atan2(c.x-G.player.x,c.z-G.player.z);G.camc.idle=0;run(.3)});await shot('v1');
await ev(async()=>{G.setWeather('clear',1);G.U.uWet.value=0;G.R.time=9;G.police.clear();G.player.exit(1);run(1);const {Car}=await import('/js/vehicles.js');const b=new Car('barracuda',430,60,.6,{hi:true});b.live=true;b.owned=1;b.y=-1;G.player.x=431;G.player.z=60;G.player.st='foot';G.player.enter(b);run(1);G.input.gas=1;run(3);G.input.steer=.5;run(1);G.camc.yaw+=1.4;G.camc.idle=0;run(.6)});await shot('v2');
await ev(()=>{G.input.gas=0;G.input.steer=0;G.player.exit(1);G.player.st='foot';G.R.time=10;G.travel(-225,-275);G.camc.yaw=2.6;G.camc.pitch=.05;G.input.my=1;G.input.sprint=1;run(2.2)});await w();await shot('v3');
await ev(()=>{G.input.my=0;G.travel(-548,30);G.R.time=17.3;G.camc.yaw=-1.9;run(2)});await w();await shot('v4');
await ev(()=>{G.travel(90,-20);G.R.time=13;G.camc.yaw=Math.PI;G.camc.pitch=-.12;run(2);console.log(JSON.stringify(G.R.stats))});await w();await shot('v5');console.log(await ev(()=>JSON.stringify(G.R.stats)));
await ev(()=>{G.travel(700,-60);G.R.time=17.75;G.camc.yaw=-1.75;G.camc.pitch=.05;run(1.5)});await w();await shot('v6');
await ev(()=>{G.travel(-45,300);G.R.time=16;G.camc.yaw=-2.2;run(1);G.ui.open('wardrobe')});await p.waitForTimeout(700);await shot('v7');
await close();
