'use strict';
const $=id=>document.getElementById(id),T=window.THREE,reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const clip=(a,l,r)=>Math.min(r,Math.max(l,a));
function recalc(){
 let lo=0,hi=0;const lift=$('lift').checked;
 document.querySelectorAll('#parts .brow').forEach((r,i)=>{
  const active=i<8||lift;r.classList.toggle('off',!active);
  const [n,l,h]=Array.from(r.querySelectorAll('input')).map(e=>{e.disabled=!active;return clip(Number(e.value),0,99999)});
  if(active){lo+=n*Math.min(l,h);hi+=n*Math.max(l,h)}
 });
 $('total').textContent='¥'+Number(lo.toFixed(2))+' – '+Number(hi.toFixed(2))
}
function restore() {
 $('lift').checked=false;$('parts').innerHTML=LAB.budget.map(([name,n,l,h,desc,url])=>'<div class="brow" title="'+desc+'">'+(url?'<a target="_blank" rel="noopener" href="'+url+'">'+name+' ↗</a>':'<span>'+name+'</span>')+[n,l,h].map((v,j)=>'<input type="number" min="0" max="99999" step="'+(j?'.01':'1')+'" value="'+v+'" aria-label="'+name+['数量','低价','高价'][j]+'">').join('')+'</div>').join('');
 recalc();
}
restore();$('restore').onclick=restore;$('parts').oninput=$('lift').onchange=recalc;
$('export').onclick=()=>{
 let rows=[['配件','数量','低单价(元)','高单价(元)','低合计(元)','高合计(元)','备注','来源']];let lo=0,hi=0;
 document.querySelectorAll('#parts .brow').forEach((r,i)=>{
 if(r.classList.contains('off'))return;
 let [n,a,b]=Array.from(r.querySelectorAll('input')).map(e=>clip(+e.value,0,99999));
 let l=Math.min(a,b),h=Math.max(a,b);lo+=n*l;hi+=n*h;
 rows.push([LAB.budget[i][0],n,l,h,(n*l).toFixed(2),(n*h).toFixed(2),...LAB.budget[i].slice(4)])});
 rows.push(['合计','','','',lo.toFixed(2),hi.toFixed(2),'人民币，教学样机预估','']);
 let blob=new Blob(['\ufeff'+rows.map(r=>r.map(v=>'"'+v+'"').join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
 let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='GripLab-budget.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
};
function unpack(str,type){const s=atob(str),b=new Uint8Array(s.length);for(let j=0;j<s.length;j++)b[j]=s.charCodeAt(j);return new type(b.buffer)}
const geomCache={};
function geo(kind,k){
 const id=kind+k;if(geomCache[id])return geomCache[id];let [v,f]=LAB.geo[kind][k],g=new T.BufferGeometry();
 g.setAttribute('position',new T.BufferAttribute(Float32Array.from(unpack(v,Int16Array),x=>x*.01),3));
 g.setIndex(new T.BufferAttribute(unpack(f,Uint16Array),1));
 if(kind!=='palm')g=g.toNonIndexed();g.computeVertexNormals();geomCache[id]=g;return g;
}
function stage(el,parts){
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
 renderer.setPixelRatio(Math.min(1.65,devicePixelRatio));el.appendChild(renderer.domElement);
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(33,1,1,2400);cam.up.set(0,0,1);
 const addLight=(hex,power,x,y,z)=>{const l=new T.DirectionalLight(hex,power);l.position.set(x,y,z);scene.add(l)};
 scene.add(new T.HemisphereLight(0xd4f0ff,0x5c7389,2.05));addLight(0xedf7ff,2.6,-160,150,320);addLight(0x67dff9,3.25,100,-170,80);addLight(0xbcff68,1.3,240,10,120);
 if(!parts){
 const grid=new T.GridHelper(440,22,0x68b8d1,0x5c9bab);grid.rotation.x=Math.PI/2;grid.material.transparent=true;grid.material.opacity=.21;scene.add(grid);
 for(let i of [60,115,175]){let ring=new T.Mesh(new T.RingGeometry(i-.44,i,120),new T.MeshBasicMaterial({color:i===60?0xbaff53:0x6099ab,transparent:true,opacity:i===60?.62:.44,side:T.DoubleSide}));ring.position.z=.1;scene.add(ring)}
 }
 let grab=null,dirty=true;
 const s={scene,cam,renderer,el,az:0,elv:.3,zoom:1,mark(){dirty=true},draw(rad,z,offset=0){const w=el.clientWidth,h=el.clientHeight;
 if(!w||!h)return;
 if(dirty){renderer.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();dirty=false}
 const r=rad*s.zoom*Math.max(1,(parts?1.55:1.16)/cam.aspect),a=s.az+offset,e=s.elv;
 cam.position.set(Math.sin(a)*Math.cos(e)*r,Math.cos(a)*Math.cos(e)*r,z+Math.sin(e)*r);cam.lookAt(0,0,z);renderer.render(scene,cam)}};
 new ResizeObserver(()=>{s.mark();requestRender()}).observe(el);
 el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);grab=[e.clientX,e.clientY,s.az,s.elv]};
 el.onpointermove=e=>{if(!grab)return;s.az=grab[2]+(e.clientX-grab[0])*.011;s.elv=clip(grab[3]+(e.clientY-grab[1])*.01,.035,1.5);requestRender()};
 el.onlostpointercapture=el.onpointerup=()=>grab=null;
 if(!parts)el.onwheel=e=>{e.preventDefault();s.zoom=clip(s.zoom*Math.exp(.0011*e.deltaY),.43,2.2);requestRender()};
 return s
}
function build(kind,obj){
 let color=obj.color;
 if(kind==='palm')color=obj.part==='right_hand_base'?'#486584':obj.color==='#16a69b'?'#b3fa47':'#d3e1ec';
 else if(obj.part==='04_pad'||obj.color==='#329BAF')color='#b0eb4d';
 const m=new T.Mesh(geo(kind,obj.part),new T.MeshStandardMaterial({color,metalness:.34,roughness:.37}));m.position.set(...obj.mm);if(obj.flip)m.rotation.z=Math.PI;return m
}
let main=null,detail=null,items=[],model,mode='five_aligned',data,track,bodies,play=!reduce,sec=2.72,need=true,vis=true,showParts=false;
function requestRender(){need=true}
try{main=stage($('view'),false);$('fallback').hidden=true}catch(e){console.warn('Use the rendered video in this browser.')}
function addDetail(){
 if(detail)return;
 try{
 detail=stage($('exploded'),true);detail.az=2.56;detail.elv=.38;
 for(const o of LAB.cases.twin.parts){
   const mesh=build('base',o),s=o.body.endsWith('L')?-1:1,base=mesh.position;
   const j=LAB.cases.twin.order.indexOf(o.body),v=unpack(LAB.cases.twin.tracks,Float32Array);
   if(!o.body.startsWith('base'))base.add(new T.Vector3().fromArray(v,7*j));else base.z+=119;
   let ax=Math.sign(base.x),ay=Math.sign(base.y);
   const delta={
   '01_bridge':[0,0,20],'02_jaw':[ax*8,0,-5],'03_bar':[ax*6,ay*32,10],
   '04_pad':[-ax*18,-20,-19],'05_pin':[ax*6,-24,base.z>100?20:-5],
   '06_ring':[ax*6,ay*61,base.z>100?20:-5],'07_motor_space':[ax*20,80,30]}[o.part];
   items.push({mesh,pos:base.clone(),d:new T.Vector3(...delta)});detail.scene.add(mesh)
 }
 }catch(e){$('exploded').innerHTML='<a href="P2_open.step">下载三维装配体 ↓</a>'}
}
function drawParts(){
 if(!detail)return;
 const t=+$('gap').value;for(const {mesh,pos,d} of items)mesh.position.copy(pos).addScaledVector(d,t);
 detail.draw(325+t*160,74)
}
$('gap').oninput=drawParts;
new IntersectionObserver(entries=>{showParts=entries[0].isIntersecting;if(showParts){addDetail();drawParts()}},{rootMargin:'100px'}).observe($('exploded'));
new IntersectionObserver(entries=>{vis=entries[0].isIntersecting;requestRender()}).observe($('view'));
function home(){
 if(main){main.az=mode==='five_aligned'?.24:2.79;main.elv=mode==='five_aligned'?.24:.28;main.zoom=1}
 requestRender()
}
function select(k,initial=false){
 mode=k;data=LAB.cases[k];track=unpack(data.tracks,Float32Array);let hand=k==='five_aligned';
 if(main){
 if(model){main.scene.remove(model);model.traverse(o=>{if(o.isMesh){o.material.dispose();if(o.geometry.type==='BoxGeometry')o.geometry.dispose()}})}
 model=new T.Group();main.scene.add(model);bodies=data.order.map(()=>new T.Group());bodies.forEach(b=>model.add(b));
 for(let p of data.parts)bodies[data.order.indexOf(p.body)].add(build(data.kind,p));
 let block=new T.Mesh(new T.BoxGeometry(50,50,50),new T.MeshStandardMaterial({color:0xff8425,roughness:.53,metalness:.07}));
 bodies.at(-1).add(block)}
 $('lname').textContent=hand?'拇指':'左指';$('rname').textContent=hand?'食指':'右指';
 $('desc').textContent=hand?'DEXHAND021 · 200 g':(k==='twin'?'P2 · 200 g':'P2 · 300 g');
 document.querySelectorAll('[data-id]').forEach(b=>{b.classList.toggle('on',b.dataset.id===k);b.setAttribute('aria-pressed',b.dataset.id===k)});
 if(!initial)sec=reduce?3:0;home();setPlay(!reduce);render()
}
function render(){
 const x=data.signals[Math.min(Math.floor(sec*200),data.signals.length-1)];
 $('left').textContent=x[1].toFixed(2);$('right').textContent=x[2].toFixed(2);$('height').textContent=(Math.abs(x[3])<.05?0:x[3]).toFixed(1);
 $('timer').textContent=sec.toFixed(2)+' / 6 s';$('time').value=sec;
 $('phase').textContent=mode==='slip'&&sec>2.4?'接触丢失':sec<.85?'合拢':sec<1.6?'夹持':sec<2.6?'抬升':sec<3.6?'保持':sec<4.6?'放回':sec<5?'停稳':'松开';
 if(!main)return;
 const f=Math.min(299,Math.floor(sec*50));
 for(let i=0;i<bodies.length;i++){let start=(f*bodies.length+i)*7;bodies[i].position.fromArray(track,start);bodies[i].quaternion.fromArray(track,start+3).normalize()}
 const palm=mode==='five_aligned';main.draw(palm?536:400,palm?114:84,!reduce?.13*Math.sin(sec*Math.PI/3):0)
}
function setPlay(v){play=v;$('toggle').textContent=v?'Ⅱ':'▶';requestRender()}
$('time').oninput=e=>{sec=+e.target.value;setPlay(false);render()};
$('toggle').onclick=()=>setPlay(!play);$('reset').onclick=home;document.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>select(b.dataset.id));
document.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>{select(b.dataset.go);$('view').scrollIntoView({block:'center'})});
let last=0;function animate(t){
 let delta=t-last;
 if(need||delta>32){
   if(vis&&play&&!document.hidden)sec=(sec+.001*Math.min(delta,90))%6;
   if(vis&&(play||need))render();if(need&&showParts)drawParts();
   need=false;last=t;
 }
 requestAnimationFrame(animate)
}
select(mode,true);requestAnimationFrame(animate)
