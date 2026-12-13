"""GripLab task runner. python run.py --help"""
from pathlib import Path
import argparse,os,subprocess,sys,json,webbrowser
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
os.environ['PYTHONUTF8']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
ap=argparse.ArgumentParser(description='GripLab | 使用 run.py demo 打开离线实验台')
ap.add_argument('task',nargs='?',default='demo',choices=['demo','quick','all','check','five','sweep','fea','cad','ts','custom','ccx','report'])
ap.add_argument('--mass',type=float,default=200,help='方盒质量 g')
ap.add_argument('--mu',type=float,default=.8,help='接触摩擦系数')
ap.add_argument('--force',type=float,default=2.5,help='每侧目标力 N')
ap.add_argument('--offset',type=float,default=0,help='初始偏心 mm')
args=ap.parse_args()
def call(name,*opts):
    print('▶',name,*opts,flush=True)
    subprocess.run([sys.executable,str(ROOT/'src'/(name+'.py')),*opts],check=True)
if args.task=='demo':
    webbrowser.open((ROOT/'打开实验台.html').as_uri())
    sys.exit(0)
if args.task=='ts':
    if sys.version_info[:2]!=(3,8):sys.exit('Use CPython 3.8 with hand/requirements.txt')
    call('vendor')
    for k in ['demo','article','aligned','pads']:call('five',k,'--ts')
    sys.exit(0)
if args.task=='cad':
    call('parts');sys.exit(0)
if args.task=='custom':
    sys.path.insert(0,str(ROOT/'src'))
    from twin import run,metrics,CFG,OUT
    if not (10<=args.mass<=600 and .1<=args.mu<=2 and .2<=args.force<=6 and abs(args.offset)<=5):sys.exit('范围请见 README.md')
    c=dict(CFG,mass_g=args.mass,mu=args.mu,target_N=args.force)
    a=run(c,save='custom',offset=args.offset)
    result=dict(settings=c,offset_mm=args.offset,results=metrics(a,c))
    print(json.dumps(result,indent=2))
    (OUT/'custom.json').write_text(json.dumps(result,indent=2))
jobs=dict(quick=['twin','five:aligned'],all=['align','patch_ts','five','twin','sweep','elastic','pad_contact','figures','check','package_view'],check=['check'],five=['five'],sweep=['sweep'],fea=['elastic','pad_contact','figures'],ccx=['verify_ccx'],report=['figures','package_view'])
for task in jobs.get(args.task,[]):call(*task.split(':'))
