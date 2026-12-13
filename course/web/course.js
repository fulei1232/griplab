const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s))
const ticks=$$('.taskcheck'),entry='griplab.study.v1'
function dateAt(i){
  const t=new Date($('#date').value+'T12:00:00')
  if(!Number.isFinite(+t))return ''
  t.setDate(t.getDate()+i)
  return [t.getFullYear(),String(t.getMonth()+1).padStart(2,'0'),String(t.getDate()).padStart(2,'0')].join('-')
}
function sync(){
  const count=ticks.filter(el=>el.checked).length
  $('#progress').textContent=count+' / 48'
  $('#track i').style.width=(100*count/48)+'%'
  $$('[data-wn]').forEach((l,i)=>{
    let n=ticks.slice(i*3,i*3+3).filter(el=>el.checked).length
    l.querySelector('small').textContent=n+'/3'
    l.classList.toggle('done',n===3)
    $('[data-week="'+(i+1)+'"]').classList.toggle('done',n===3)
  })
  try{localStorage.setItem(entry,JSON.stringify({checked:ticks.map(x=>x.checked),date:$('#date').value}))}
  catch{$('#memo').textContent='此浏览器未允许保存，请在关闭前导出 CSV。'}
}
let state={}
try{state=JSON.parse(localStorage.getItem(entry)||'{}')||{}}catch{}
const now=new Date()
$('#date').value=state.date||new Date(+now-now.getTimezoneOffset()*60000).toISOString().slice(0,10)
ticks.forEach((x,i)=>{x.checked=!!state.checked?.[i];x.onchange=sync})
$('#date').onchange=sync;sync()
$('#export').onclick=()=>{
  if(!dateAt(0)){ $('#date').focus();return}
  const rows=[['计划日期','第几周','周主题','第几课','时长_h','内容','步骤','交付物','完成','笔记']]
  ticks.forEach((t,i)=>{
    const w=t.closest('section')
    rows.push([dateAt(Math.floor(i/3)*7+i%3*2),1+Math.floor(i/3),w.querySelector('h2').textContent,i%3+1,2,t.parentNode.querySelector('b').textContent,t.closest('.task').querySelector('p').textContent,w.querySelector('.accept p').textContent,t.checked?'已完成':'待学习',''])
  })
  const csv=rows.map(r=>r.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n')
  const a=document.createElement('a');a.download='GripLab-'+dateAt(0)+'.csv'
  a.href=URL.createObjectURL(new Blob(['\uFEFF'+csv],{type:'text/csv;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
$('#go').onchange=e=>{location.hash=e.target.value}
$$('.reveal').forEach(b=>b.onclick=()=>{const open=b.parentNode.classList.toggle('open');b.textContent=open?'收起答案 −':'看答案 ＋';b.setAttribute('aria-expanded',String(open))})
const panels=$$('article > [id]')
function update(){
  let id='start'
  for(const s of panels)if(s.getBoundingClientRect().top<window.innerHeight*.36)id=s.id
  if(document.documentElement.scrollHeight-window.scrollY-window.innerHeight<6)id='review'
  if($('#go').value!==id)$('#go').value=id
  $$('aside a').forEach(l=>l.classList.toggle('active',l.hash==='#'+id))
}
addEventListener('scroll',update,{passive:true}); update()
const angle=$('#angleInput')
function move(){
  const a=angle.value*Math.PI/180,dx=100*Math.sin(a),dy=100*(1-Math.cos(a))
  $('#angle').textContent=Number(angle.value).toFixed(3)+'°'
  $('#opening').textContent=(74-dx).toFixed(2)
  $('#rise').textContent=(dy/2).toFixed(2)
  $$('.liveJaw').forEach(g=>g.setAttribute('transform','translate('+(-g.dataset.d*dx)+' '+(-dy)+')'))
  $$('.liveRod').forEach((p,i)=>{
    const d=i<2?-1:1,x=256+d*(i%2?126:90)
    p.setAttribute('d','M'+x+' 28L'+(x-d*dx)+' '+(128-dy))
  })
  $('#before').textContent=dx>24.02?'已越过 50 mm 方盒。这里只画几何轨迹，真实接触后要考虑变形和力。':dx<23.98?'仍有间隙。试着让开口恰好为 50.00 mm。':'接近首次接触。几何位置还不能给出夹持力。'
}
angle.oninput=move;move()
let trial='both',running=false,start=0,request
const why={free:'没有物体。注意第二节角度是相对于第一节测量的。',round:'k₂ = 0.060，保持段只有远节压住圆柱。',flat:'把直径 32 mm 的圆换成边长 32 mm 的方块，观察第一次接触的时间。',both:'k₂ = 0.090，保持段近节和远节都分担了力。',stiff:'k₂ = 0.130，远节较难弯曲，保持段主要靠近节接触。',short:'只把远节力臂由 4 mm 减至 2 mm，观察远节的转角。',blind:'远节测区只覆盖末端 6 mm。保持段平均接触约 1.31 N，瞬时值随时间变化，测区读数仍为零。'}
function render(){
  const [t,T,a,b,draw,n,f,N,F]=trajectories[trial][+$('#scrub').value]
  const s=2.65,q=a*Math.PI/180,r=(a+b)*Math.PI/180,x=54,z=32,X=x+44*s*Math.sin(q),Z=z+44*s*Math.cos(q),u=X+32*s*Math.sin(r),v=Z+32*s*Math.cos(r)
  const C=x+32*s,D=z+30*s,R=16*s
  const line=(x,y,X,Y,color,w)=>'<line x1="'+x+'" y1="'+y+'" x2="'+X+'" y2="'+Y+'" stroke="'+color+'" stroke-width="'+w+'" stroke-linecap="round"/>'
  const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
  let svg=trial==='free'?'':trial==='flat'?'<rect fill="#eb9954" x="'+(C-R)+'" y="'+(D-R)+'" width="'+(2*R)+'" height="'+(2*R)+'"/>':dot(C,D,R,'#ed9951')
  if(trial!=='free')svg+=dot(C,D,4,'#8b482d')
  svg+=line(x,z,X,Z,'#69cfe3',8*s)+line(X,Z,u,v,trial==='blind'?'#477487':'#b4ee75',8*s)
  if(trial==='blind')svg+=line(u-6*s*Math.sin(r),v-6*s*Math.cos(r),u,v,'#b4ee75',6)
  for(const [xx,yy] of [[x,z],[X,Z],[u,v]])svg+=dot(xx,yy,6,'#102633')+dot(xx,yy,2.5,'#afc6da')
  $('#motion').innerHTML=svg
  $('#timer').textContent=t.toFixed(2)+' s'
  $('#drive').textContent='输入 '+T.toFixed(1)+' N　'+draw.toFixed(1)+' mm'
  $('#joints').textContent='q₁ '+a.toFixed(1)+'°　q₂ '+b.toFixed(1)+'°'
  const scale=Math.max(2,N,F,n,f)
  $('#meters').innerHTML=[['近节',n,N],['远节',f,F]].map(([k,y,p])=>'<div class="meter">'+k+'　接触 '+p.toFixed(2)+' N<br>测区 '+y.toFixed(2)+' N<b><em style="width:'+100*y/scale+'%"></em><i style="left:'+100*p/scale+'%"></i></b></div>').join('')
  $('#why').textContent=why[trial]
  $$('[data-case]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.case===trial)))
}
function pause(){running=false;cancelAnimationFrame(request);$('#play').textContent='播放'}
function tick(){
  if(!running)return
  let i=Math.floor((performance.now()-start)/20)
  $('#scrub').value=Math.min(149,i);render()
  if(i>=149)pause();else request=requestAnimationFrame(tick)
}
$('#play').onclick=()=>{
  if(running){pause();return}
  running=true;$('#play').textContent='暂停'
  let i=+$('#scrub').value
  start=performance.now()-(i>=149||i===90?0:i)*20;tick()
}
$('#scrub').oninput=()=>{pause();render()}
$$('[data-case]').forEach(b=>b.onclick=()=>{pause();trial=b.dataset.case;$('#scrub').value=90;render()})
render()
