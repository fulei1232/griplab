# Nested groups rotate around the joint axes. Positions use the recorded both trajectory.
from pathlib import Path
import json
def glyph():
    a=json.loads(Path('labs/reference/motion.js').read_text().split('=',1)[1].rstrip(';'))['both']
    anim=''
    for k in (2,3):
        anim+='@keyframes curl'+str(k)+'{'+''.join(f'{i/len(a)*100:.3f}%{{transform:rotate({-s[k]:.3f}deg)}}' for i,s in enumerate(a[::2]) for i in [i*2])+'100%{transform:rotate(0deg)}}'
    return '''<svg class="f1symbol" viewBox="-17 -10 103 100" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
    <defs><linearGradient id="orange" x2="0.6" y2="1"><stop stop-color="#ffd199"/><stop offset="1" stop-color="#ef833c"/></linearGradient></defs>
    <g stroke="#72959e" fill="none" stroke-width=".25" stroke-dasharray="1.6 1.8">
    <circle cx="32" cy="30" r="28"/><circle cx="32" cy="30" r="44"/><path d="M32 -10V89 M-17 30H89M0 0V85M0 0H80 M32 30L75 -6 M32 30L80 17 M32 30L59 -9"/></g>
    <g transform="translate(32 30) rotate(-40)"><rect x="20" y="-6" width="28" height="12" rx="1" fill="#37586a" stroke="#7aa2af" stroke-width=".5"/><rect x="16" y="-8" width="4" height="16" rx=".5" fill="#4fb79e"/><circle cx="28" cy="0" r="2.1" fill="#91b4c0"/><circle cx="44" cy="0" r="2.1" fill="#91b4c0"/></g>
    <circle cx="32" cy="30" r="16" fill="url(#orange)"/><circle cx="32" cy="30" r="2.1" fill="#a14c22"/>
    <g style="animation:curl2 5s linear infinite;transform:rotate(-19.72deg)">
    <rect x="-4" y="-4" width="8" height="52" rx="4" fill="#66d8ea"/>
    <circle r="2.1" fill="#14374a"/><g transform="translate(0 44)">
    <g style="animation:curl3 5s linear infinite;transform:rotate(-27.89deg)"><rect x="-4" y="-4" width="8" height="40" rx="4" fill="#bcf865"/>
    <circle r="2.1" fill="#354e23"/><circle cy="32" r="2.1" fill="#354e23"/></g></g></g>
    <text x="78" y="78" text-anchor="end" fill="#88acba" font-size="3.8" font-family="monospace">F1   /   44 + 32 mm</text></svg>''',anim
if __name__=='__main__':
    ch=Path('../docs/index.html')
    text=ch.read_text()
    art,anim=glyph()
    block='''<!-- study -->
<div class="study"><div class="studyText"><div class="label">COURSE　/　16 周 · 48 课 · 96 小时</div>
<h3>从一根连杆到触觉抓取</h3>
<p>先画出能动的平行夹爪，再试一条腱带动两个指节。用仿真结果选拇指角度，最后回到工作台，完成双指样机的装配与标定。</p>
<div class="studyLinks"><a class="btn prime" href="course/">进入课程 <b>↗</b></a><a class="btn" href="GripLab-course.pdf" download>讲义 PDF ↓</a><a class="btn" href="GripLab-course.zip" download>课程包 ZIP ↓</a></div>
<p class="tiny">课程包已含完整工程 v1.0、离线课件、STEP、实验脚本和记录表。<a href="course/#plan">排学习日程 ↗</a></p></div>
<a class="studyArt" href="course/#lab" aria-label="进入双节指实验">'''+art+'''</a></div>
<!-- /study -->'''
    import re
    if '<!-- study -->' in text:text=re.sub('<!-- study -->.*?<!-- /study -->',block,text,flags=re.S)
    else:text=text.replace('<div class="downloads">',block+'\n<div class="downloads">')
    ch.write_text(text.replace('href="#files">下载</a>','href="#files">课程与下载</a>').replace('href="style.css"','href="style.css?v=course1"'))
    f=Path('../docs/style.css')
    css=f.read_text().split('/* study */')[0].rstrip()
    f.write_text(css+'''
/* study */
.study{margin:0 0 18px;display:flex;align-items:center;justify-content:space-between;gap:20px;position:relative;border:1px solid #36565d;background:radial-gradient(ellipse 45% 80% at 84% 45%,#20455595,transparent),linear-gradient(115deg,#111d24,#0c171c);border-radius:18px;overflow:hidden;padding:32px 3.3%}
.study h3{font-size:clamp(28px,3.1vw,42px);letter-spacing:-.04em;line-height:1.35;margin:12px 0}.studyText{width:min(65%,680px)}.studyLinks{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0 13px}.studyArt{width:30%;max-width:305px}.studyArt svg{display:block;width:100%}.studyArt:hover{filter:brightness(1.2)}
@media(max-width:760px){.study{padding:20px;display:block}.studyText{width:100%}.studyLinks{gap:6px}.studyLinks .btn{font-size:13px;white-space:nowrap;flex:auto}.studyArt{display:block;width:64%;margin:20px auto 0}.study .label{font-size:11px}}
'''+anim+'\n')
