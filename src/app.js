import {bridge,pyramid,bar} from './models.js';
import {solve,csv,nodeCSV} from './solver.js';
import {viewer} from './viewer.js';

const el=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), editor=el('editor');
const field=document.querySelector('textarea');
const view=viewer(canvas,i=>{el('member').value=String(i);refresh();});
let model, result, multiplier;
const fmt=x=>x===null?'∞':x===0?'0':Math.abs(x)<0.001||Math.abs(x)>=10000?x.toExponential(2):Number(x.toPrecision(5));
function loadModel(m,title) {
  const candidate=solve(m);
  model=m; result=candidate;
  el('load').value=multiplier=1;
  el('name').textContent=title;
  el('meta').textContent=m.nodes.length+' nodes · '+m.bars.length+' bars · '+result.freeDOF+' free DOF';
  const critical=result.members.reduce((a,e,i)=>Math.abs(e.stress)>Math.abs(result.members[a].stress)?i:a,0);
  el('member').replaceChildren(...m.bars.map(([i,j],k)=>new Option('M'+k+'   /   Node '+i+' → '+j,k)));
  el('member').selectedIndex=critical;
  view.reset();
  refresh();
}
function refresh(){
  const i=Number(el('member').value),e=result.members[i];
  const peak=Math.max(...result.members.map(m=>Math.abs(m.stress)))/1e6;
  const min=Math.min(...result.members.map(m=>m.fos??Infinity));
  const disp=Math.max(...result.displacement.map(v=>Math.hypot(...v)))*1000;
  const amp=Number(el('amp').value);
  el('mult').textContent=multiplier.toFixed(2)+'×';
  el('zoom').textContent=amp+'×';
  el('detail').innerHTML=[['Stress',e.stress/1e6,'MPa'],['Strain',e.strain*1e6,'με'],
    ['Axial force',e.force/1000,'kN'],['Yield factor',e.fos,'']].map(([s,v,u])=>
      '<div class="pair">'+s+'<strong>'+fmt(v)+' '+u+'</strong></div>').join('');
  el('metrics').innerHTML=[['Peak displacement',disp,'mm'],['Peak |stress|',peak,'MPa'],
    ['Min. yield factor',Number.isFinite(min)?min:null,''],['Strain energy',result.energy,'J']].map(([s,v,u])=>
      '<div><small>'+s.toUpperCase()+'</small><strong>'+fmt(v)+'</strong> <em>'+u+'</em></div>').join('');
  el('health').textContent=(min<1?'Yield limit exceeded · ':'')+'Solved · Free residual '+
    result.residual.toExponential(2)+' N · Force imbalance '+Math.hypot(...result.balance).toExponential(2)+' N';
  el('neg').textContent='−'+fmt(peak)+' C';
  el('pos').textContent='T +'+fmt(peak);
  view.draw({model,result,amp,i,ghost:el('ghost').checked,ids:el('ids').checked});
}
function selectExample(){
  const menu=el('example');
  if(menu.selectedIndex<0)return;
  loadModel([bridge,pyramid,bar][menu.selectedIndex](),menu.selectedOptions[0].textContent);
}
el('example').onchange=selectExample;
el('load').oninput=()=>{
  try {
    const s=Number(el('load').value);
    result=solve(model,s);multiplier=s;refresh();
  } catch(err){el('load').value=multiplier;el('health').textContent=err.message;}
};
for(const id of ['amp','ids','ghost','member']) el(id).oninput=refresh;
el('reset').onclick=()=>{view.reset();refresh();};
el('edit').onclick=()=>{
  field.value=JSON.stringify(model,null,2).replace(/\[\s*([0-9eE+.,\-\s]+)\]/g,(_,a)=>'['+a.replace(/\s/g,'')+']');
  el('error').textContent='';editor.showModal();
};
el('apply').onclick=()=>{
  try{
    const input=JSON.parse(field.value);
    loadModel(input?.model??input,'Custom truss');el('example').selectedIndex=-1;
    editor.close();
  }catch(err){el('error').textContent=err.message;}
};
function download(name,data,type){
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([data],{type}));
  link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
}
el('json').onclick=()=>download('analysis.json',JSON.stringify({model,multiplier,result},null,2),'application/json');
el('csv').onclick=()=>download('members.csv',csv(result),'text/csv');
el('nodal').onclick=()=>download('nodes.csv',nodeCSV(result),'text/csv');
selectExample();
