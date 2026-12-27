// Checks the smoothness governor against made-up devices: no browser needed. usage: node tools/pace.mjs
import {Pace} from '../site/js/pace.js';const bad=[];
const COST={ultra:2.2,high:1.5,med:1,low:.6};
function run(name,{gpu,cpu=6,cap=0,start='med',auto=true,hz=60,sec=90},want){let s=1,q=start,moves=0;const P=new Pace({scale:()=>s,setScale:v=>{s=v;moves++},level:()=>q,setLevel:k=>{q=k},auto:()=>auto});let t=0,k=0,last=0;while(t<sec*1000){const g=gpu*COST[q]*(.25+.75*s*s),c=cpu*(q=='low'?.7:q=='med'?.85:1),v=Math.max(1000/hz,g,c,cap);const f=v*(1+.04*Math.sin(k*.7));t+=f;k++;P.tick(f,c);last=v;if(k>1e6)break}
const o={fps:Math.round(1000/last),level:q,scale:+s.toFixed(2),moves},ok=want(o);console.log((ok?'ok   ':'BAD  ')+name.padEnd(46)+JSON.stringify(o));if(!ok)bad.push(name)}
run('fast phone stays on Medium at full size',{gpu:9},o=>o.fps>=59&&o.level=='med'&&o.scale==1);
run('phone a little too slow drops resolution only',{gpu:22},o=>o.fps>=47&&o.level=='med'&&o.scale<1);
run('old phone ends on Low and gets playable',{gpu:48},o=>o.fps>=38&&o.level=='low');
run('weak laptop on High settles lower',{gpu:26,start:'high',cpu:9},o=>o.fps>=47&&o.level!='high');
run('battery saver at 30 Hz keeps the good picture',{gpu:9,cap:33.3},o=>o.fps==30&&o.level=='med'&&o.scale==1&&o.moves<12);
run('slow processor keeps full resolution',{gpu:8,cpu:42},o=>o.scale==1&&o.moves<16);
run('a level the player picked is never changed',{gpu:48,auto:false},o=>o.level=='med'&&o.scale==.7);
run('gaming PC at 144 Hz is left alone',{gpu:4,start:'high',cpu:4,hz:144},o=>o.fps==144&&o.level=='high'&&o.scale==1);
{const P=new Pace({});let n=0;for(let i=0;i<600;i++)if(!P.skip(8.33,true))n++;const ok=n>300&&n<420;console.log((ok?'ok   ':'BAD  ')+'120 Hz phone draws about 60',n+'/600');if(!ok)bad.push('120');let m=0;const Q=new Pace({});for(let i=0;i<600;i++)if(!Q.skip(11.1,true))m++;const ok2=m==600;console.log((ok2?'ok   ':'BAD  ')+'90 Hz phone draws every refresh',m+'/600');if(!ok2)bad.push('90')}
console.log(bad.length?'FAIL '+bad.join('; '):'PASS pace');process.exit(bad.length?1:0);
