"""python web/build.py from course, writes the static standalone course."""
from pathlib import Path
from html import escape as e
from lessons import weeks,phases
from cards import *
from icon import glyph
from os import chdir
import csv
chdir(Path(__file__).resolve().parents[1])
web=Path('web')
dest=Path('../docs/course')
dest.mkdir(exist_ok=True,parents=True)
weekmap=['p2','sheet-a','sheet-a','sheet-a','assembly','run','run','run','sheet-c','lab','sheet-c','assembly','run','assembly','assembly','review']
labels={'p2':'开口计算器','sheet-a':'重画图 A、B','sheet-c':'布局图 C','lab':'F1 动画','run':'运行卡','assembly':'装机核对卡','review':'结课评审'}
with open('records/plan.csv','w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f);out.writerow(['周','阶段','主题','第几课','时长_h','标题','要做什么','本周交付','参考文件','计划日期','已完成','备注'])
    for i,d in enumerate(weeks):
        for j,(title,text) in enumerate(d['steps']):out.writerow([i+1,phases[i//4],d['name'],j+1,2,title,text,d['accept'],d['files'],'','',''])
nav=[]
def item(n,s):
    nav.append((n,s))
    return f'<a href="#{n}">{s}</a>'
def page(n,k,title,body,cls=''):
    return f'<section id="{n}" class="page {cls}"><div class="kicker">{k}</div><h2>{title}</h2>{body}</section>'
toc='';chapters=''
for i,d in enumerate(weeks):
    n=i+1;w=f'week-{n}';idx=f'{n:02}';link=weekmap[i]
    if not i%4:toc+=f'<div class="phase"><b>{i//4+1:02}　{phases[i//4]}</b>'
    toc+=f'<a data-wn="{n}" href="#{w}"><span>{idx}</span>{d["name"]}<small>0/3</small></a>'
    if i%4==3:toc+='</div>'
    lines=''
    for j,(task,do) in enumerate(d['steps']):
        lines+=f'<div class="task"><label><input class="taskcheck" type="checkbox" id="s{n}-{j}" data-index="{i*3+j}"><span class="num">{j+1:02}</span><b>{task}</b><small>2 h</small></label><p>{do}</p></div>'
    tail=f'<a href="#{link}">{labels[link]} ↗</a>'+ (f'<a href="#week-{n+1}">第 {n+1} 周 →</a>' if n<16 else '<a href="#review">去评审 →</a>')
    chapters+=page(w,f'WEEK　{idx}　 /　 16　　　 {phases[i//4]}　 ·　 6 h',d['name'],
        f'''<p class="lead">{d['why']}</p><div class="paths">{d['files']}</div>
        {lines}<div class="accept"><b>本周交付</b><p>{d["accept"]}</p></div><div class="fix"><b>卡住时先查这里</b><p>{d["wrong"]}</p></div>
        <div class="exam"><b>自测　</b>{d["quiz"]}<button class="screen reveal" aria-expanded="false">看答案 ＋</button><p class="answer">{d["answer"]}</p></div>
        <div class="pager screen"><a href="#plan">↖ 课表</a>{tail}</div>''','week')
hero='''<div class="lab-grid"><div><svg viewBox="0 0 300 281" role="img" aria-label="双节指和物体位置的仿真回放" id="finger"><defs><pattern id="grid" x="50" y="28" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#7ac3cc26"/></pattern></defs><rect width="300" height="281" rx="12" fill="url(#grid)"/><g id="motion"></g></svg></div><div class="readouts"><div class="read" id="drive"></div><div class="read" id="joints"></div><div id="meters"></div></div></div>'''
lab=f'''<section class="demo screen" id="lab"><div class="kicker">F1　 /　 MUJOCO REPLAY　　 01 – 07</div><h2>同一条腱，哪一节会先碰到？</h2>
<p>试着依次点三个刚度，再切到「测区漏读」。白色竖线代表指节承受的法向接触力，亮色条代表传感器测到的力。回放来自本地数值求解，单位 N。</p>
<div id="cases">{''.join(f'<button data-case="{k}" aria-pressed="false">{s}</button>' for k,s in [('round','0.060'),('both','0.090'),('stiff','0.130'),('blind','测区漏读'),('free','空载'),('flat','方块'),('short','短力臂')])}</div>
{hero}<div class="transport"><button id="play">播放</button><input id="scrub" type="range" min="0" max="149" value="90" aria-label="仿真回放帧"><output id="timer">1.80 s</output></div>
<p id="why" class="caption"></p><p class="muted">k₂ 单位 N·m/rad，q₂ 是相对转角。读数为瞬时值，图中不含拇指和重力。<a href="#week-10">做第 10 周实验 ↗</a></p></section>'''
art,anim=glyph()
entry=f'''<div class="cover" id="start"><div class="screen glyph">{art}</div><div class="kicker">GRIPLAB　 /　 DESIGN STUDIO　　 01</div>
<h1>从一根连杆<br>到<span>触觉抓取</span></h1>
<p class="lead">自己画一遍夹爪，把力算清楚，再装起来。</p>
<div class="counts"><div><strong>16</strong> 周</div><div><strong>48</strong> 课</div><div><strong>96</strong> 小时</div></div>
<div class="actions screen"><a class="prime" href="#week-1">开始第 1 周 →</a><a href="#plan">查看课表</a><a href="#lab">试试双节指</a></div>
<div class="print">{layout()}</div>
<div class="intro"><b>一套真机主线，两组进阶对照</b><p>P2 用平行四连杆夹方盒，适合第一次从零建模和装机。F1 用单根理想腱驱动两节手指，研究接触分配与被动拇指方向。五指模型单独用来对照触觉读数。</p>
<p>每周建议上三次，每次两小时。先预测，再操作，最后留 15 分钟归档。等加工件时先做第 6 至 11 周。建议用 SolidWorks，也可用 FreeCAD。首次上课只要纸笔和计算器。</p></div>
<div class="actions screen downloads"><a download href="../GripLab-course.pdf">讲义 PDF ↓</a><a download href="../GripLab-course.zip">全套课程 ZIP ↓</a></div>
<p class="caption">独立教学项目　/　数值实验已复算　/　真机尚未验证</p><div class="print">{a(root+'#files','下载课程文件与交互回放')}　 {root}#files</div></div>'''
plan=page('plan','SYLLABUS　 /　 4 × 4','按周学习，按成果过关',f'''<p>每个阶段四周。先按重画图建模，交作业前再打开 STEP 核对。勾选仅表示你完成了学习任务，实物验证另看记录表。</p><div class="toc">{toc}</div>
<div class="screen dates"><label>第一课日期 <input type="date" id="date"></label><button id="export">导出 48 课日程 ↓</button></div>
<p class="screen muted" id="memo">每周按首日、第 3 天和第 5 天排课，可在 CSV 中调整。日期与完成状态只存在当前浏览器。换设备前请导出。</p>
<div class="note"><b>选适合你的进度</b><p>每周能学 3 小时就拆成 32 周。没有硬件时，先完成图纸、仿真与纸板试摆。第 12 周起可走离线推演，保留真实测量栏。复习时用每周末尾的问题检查自己能否解释结果。</p></div>
<div class="print"><h3>读图和运行卡放在课表之后</h3><p>先看参考方案和两页重画图，再按需查命令与装机条件。每周独立一页，方框用来记录进度。末页附自评和可点击的技术资料。包内 records/plan.csv 可另排日期。</p></div>''')
links=item('start','课程首页')+item('plan','16 周课表')+item('lab','F1 回放')
extra=[('sources','设计参考'),('sheet-a','重画 A、B'),('sheet-c','布局 C'),('run','运行卡'),('assembly','装机卡'),('review','结课评审')]
links+=''.join(item(k,t) for k,t in extra)
nav=nav[:3]+[(f'week-{n+1}',f'{n+1:02}　{d["name"]}') for n,d in enumerate(weeks)]+nav[3:]
options=''.join(f'<option value="{k}">{s}</option>' for k,s in nav)
aside=''.join(f'<a data-week="{i+1}" href="#week-{i+1}"><span>{i+1:02}</span>{d["name"]}</a>' for i,d in enumerate(weeks))
resource=page('sources','FIELD NOTES　 /　 01','五种做法，挑哪些带回来',sources)+page('sheet-a','DRAWING　 /　 A + B','先画零件，再看装配',draw1)+page('sheet-c','DRAWING　 /　 C','一块底板，三种对置角',draw2)+page('run','WORKBENCH　 /　 01','本地运行卡',commands)+page('assembly','WORKBENCH　 /　 02','装机前，逐项核对',assembly)
html=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0a0e11"><title>GripLab · 从一根连杆到触觉抓取</title><style>{(web/'course.css').read_text()}{anim}</style></head>
<body><header class="screen"><div><a class="brand" href="../#files">↖ GripLab</a><select aria-label="跳转到" id="go">{options}</select><a class="download" href="../GripLab-course.zip" download>课程包 ↓</a><span id="progress">0 / 48</span></div><div id="track"><i></i></div></header>
<main><aside class="screen"><nav>{links}</nav><div class="weeks">{aside}</div></aside><article>{entry}{lab}{plan}{resource}{chapters}{page('review','REVIEW　 /　 RESOURCES','把结论留在证据之内',end)}
<div class="screen pager"><a href="#start">↑ 返回首页</a><a href="../#files">全部下载 ↗</a></div></article></main>
<script>{Path('labs/reference/motion.js').read_text()}</script><script>{(web/'course.js').read_text()}</script></body></html>'''
(dest/'index.html').write_text(html)
