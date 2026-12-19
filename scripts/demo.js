// Optional renderer. Uses the app's own camera and drawing path with a Node canvas.
import {createRequire} from 'node:module';
import {writeFileSync} from 'node:fs';
import {bridge} from '../src/models.js';
import {solve} from '../src/solver.js';
import {viewer} from '../src/viewer.js';
const {createCanvas}=createRequire(import.meta.url)('@napi-rs/canvas');
const canvas=createCanvas(1280,720);
const out=createCanvas(1280,720),ctx=out.getContext('2d');
globalThis.window={devicePixelRatio:1};
globalThis.ResizeObserver=class {observe(){}};
Object.assign(canvas,{clientWidth:1280,clientHeight:720,setPointerCapture(){}});
const camera=viewer(canvas,()=>{});
camera.reset();
const model=bridge(),result=solve(model);
const critical=result.members.reduce((j,e,i)=>Math.abs(e.stress)>Math.abs(result.members[j].stress)?i:j,0);
const state={model,result,i:critical,ghost:true,amp:85,ids:false};
camera.draw(state);
canvas.onpointerdown({clientX:0,clientY:0,pointerId:1});
function text(label,x,y,size,color='#ffffff'){
  ctx.fillStyle=color;ctx.font='bold '+size+'px DejaVu Sans';ctx.fillText(label,x,y);
}
const peak=(Math.max(...result.members.map(e=>Math.abs(e.stress)))/1e6).toFixed(2);
const tip=(Math.max(...result.displacement.map(a=>Math.hypot(...a)))*1000).toFixed(3);
const frames=process.argv.includes('--movie')?240:1;
for(let f=0;f<frames;f++){
  const angle=f/frames*2*Math.PI;
  canvas.onpointermove({clientX:Math.sin(angle)*75,clientY:Math.sin(angle*2)*18});
  if(frames>1)state.amp=Math.round(85*(1-Math.cos(angle)));
  camera.draw(state);
  ctx.fillStyle='#10293e';ctx.fillRect(0,0,1280,720);
  ctx.drawImage(canvas,64,52,1152,648);
  text('STRUCTURAL FEM ENGINE     /     001',44,46,17,'#63e0cf');
  text('Space cantilever',44,94,36);
  text('Peak displacement   '+tip+' mm',872,50,20);
  text('Visual scale   '+state.amp+'×',872,85,20,'#97c5db');
  text('Compression  −'+peak+' MPa',44,681,19,'#65b3ff');
  text('Tension  +'+peak+' MPa',1002,681,19,'#ff956c');
  text('Static solution    /    Dashed lines show the original geometry',365,681,16,'#b1c9d7');
  if(frames===1)writeFileSync('assets/cantilever.png',out.toBuffer('image/png'));
  else if(!process.stdout.write(out.toBuffer('image/png')))await new Promise(r=>process.stdout.once('drain',r));
}
