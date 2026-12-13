"""Build static, compressed mesh and motion data for the landing page."""
from pathlib import Path
import json,re,shutil
root=Path(__file__).resolve().parents[1]; dst=root/'docs'; dst.mkdir(exist_ok=True)
s=(root/'打开实验台.html').read_text()
data=json.loads(s.split('const DB=',1)[1].split(';</script>',1)[0])
for t in ['geo','cases']:
    data[t]={k:v for k,v in data[t].items() if k in ['palm','base','five_aligned','twin','slip','rescue']}
data['budget']=json.loads((root/'ui/budget.json').read_text())
(dst/'data.js').write_text('const LAB='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';')
raw='https://raw.githubusercontent.com/fulei1232/griplab/main/'
s=s.replace('href="README.md"','href="https://github.com/fulei1232/griplab#readme"').replace('href="cad/','href="'+raw+'cad/').replace('href="results/sweep.csv"','href="sweep.csv"').replace("href='results/'","href='"+raw+"results/'")
s=s.replace('<span class="slug">','<a style="color:#71e7d3;text-decoration:none" href="./">← 项目首页</a><span class="slug">')
(dst/'lab.html').write_text(s)
for path in ['ui/three.min.js','budget.csv','results/sweep.csv','fea/summary.png','preview/GripLab.mp4','cad/base/P2_open.step']:
    shutil.copy(root/path,dst)
