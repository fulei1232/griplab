"""Build the offline course from the published P2 release and the curriculum."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import os,hashlib
os.chdir(Path(__file__).resolve().parents[1])
docs=Path('../docs')
core=docs/'GripLab-v1.0.zip'
pdf=docs/'GripLab-course.pdf'
z=docs/'GripLab-course.zip'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(core)=='cb73bf29e73eda3ef52ec4b9c25030fb7deb49cf2f3e9a7a1bbe36d8574c007e'
offline=(docs/'course/index.html').read_text()
offline=offline.replace('href="../#files"','href="https://fulei1232.github.io/griplab/#files"').replace('../GripLab-course.pdf','GripLab-course.pdf').replace('download href="../GripLab-course.zip"','href="GripLab/打开实验台.html"').replace('href="../GripLab-course.zip" download','href="GripLab/打开实验台.html"').replace('全套课程 ZIP ↓','打开主实验台 ↗').replace('课程包 ↓','主实验台 ↗')
assert '../GripLab' not in offline
folder='GripLab-study/'
with ZipFile(z,'w',compression=ZIP_DEFLATED,compresslevel=7) as out:
    out.writestr(folder+'打开课程.html',offline)
    out.write(pdf,folder+pdf.name)
    out.writestr(folder+'先读我.txt','''从一根连杆到触觉抓取  |  GripLab
完整解压后双击「打开课程.html」。先做第 1 周，不用安装软件。
打印版在 GripLab-course.pdf。第 2 页是课表，第 8 页是第一周。
GripLab 文件夹是原始工程。离线五指和 P2 回放请打开其中的「打开实验台.html」。
course 文件夹是新增的双节指课程。patterns 存放 STEP 和 STL，records 存放学习与实验记录表，labs 存放仿真和标定程序。
第 1 周请先准备一支笔、一张方格纸和计算器。暂时不需要购买任何零件。
软件在 Linux 环境验证，未完成实物装配和现场测力。实物部分请先看讲义第 7 页。
项目站 https://fulei1232.github.io/griplab/#files
'''.encode('utf-8-sig'))
    with ZipFile(core) as orig:
        for key in orig.namelist():
            assert key.startswith('GripLab/') and '..' not in Path(key).parts
            out.writestr(folder+key,orig.read(key))
    for p in sorted(Path('.').rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if str(p) in ['README.md','requirements.txt'] or p.parts[0] in ['web','patterns','records'] or (p.parts[0]=='labs' and ('reference' in p.parts or p.suffix=='.py')):
            out.write(p,folder+'course/'+str(p))
with ZipFile(z) as chk:
    assert chk.testzip() is None
    print(len(chk.namelist()),'files including volume',z.stat().st_size)
(docs/'SHA256.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in [core,pdf,z]))
