"""从主工程原始 CSV 独立计算 P2 保持和释放判据。仅适用于标准 40 mm 行程。"""
from pathlib import Path
from statistics import mean
import csv,sys
folder=Path(__file__).resolve().parents[2]
source=(folder if (folder/'results/twin.csv').is_file() else folder/'GripLab')/'results'
def summarize(path):
    with open(path,encoding='utf-8-sig') as f:
        data=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
    h=[r for r in data if 2.80<=r['t_s']<=3.55]
    if not h or data[-1]['t_s']<5.99:raise ValueError('缺少完整的保持或回位段')
    z=[r['lift_mm'] for r in h]
    dual=min(min(r['L_N'],r['R_N']) for r in h)>.1
    raised=min(z)>=36 and max(z)-min(z)<1
    clear=max(max(r['table_N'],r['other_N']) for r in h)<.001
    end=data[-1]
    released=abs(end['lift_mm'])<.5 and max(end['L_N'],end['R_N'])<.01
    means=[mean(r[k] for r in h) for k in ['L_N','R_N','stage_mm','lift_mm','table_N']]
    up=mean(r['L_up_N']+r['R_up_N'] for r in h)
    return [path.stem,*[round(v,4) for v in means+[up]],dual,raised,clear,released,all((dual,raised,clear,released))]
if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('case,L_N,R_N,stage_mm,lift_mm,table_N,up_N,dual,raised,no_support,released,pass'.split(','))
    for path in (list(map(Path,sys.argv[1:])) or [source/(s+'.csv') for s in ('twin','open','slip','rescue','light')]):
        out.writerow(summarize(path))
