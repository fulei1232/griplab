"""F1 几何近似。水平面取 x、z，比较合成法线与三个支座方向。"""
from pathlib import Path
import numpy as np
import csv
REF=Path(__file__).resolve().parent/'reference'
ANGLES=[15,40,55]
def compare(key):
    a=np.loadtxt(REF/(key+'.csv'),delimiter=',',skiprows=1)
    # 只研究圆柱、接触点处法向。忽略切向力和力矩。逐帧求矢量后再对保持窗求均值。
    f=[]
    for row in a[(a[:,0]>=1.70)&(a[:,0]<2)]:
        v=np.zeros(2);p=np.zeros(2)
        for q,L,N in zip(np.cumsum(np.deg2rad(row[2:4])),[44,32],row[7:9]):
            axis=np.array([np.sin(q),-np.cos(q)])
            c=np.array([32.,-30.])-p
            n=c-np.clip(c@axis,0,L)*axis
            v+=N*n/np.linalg.norm(n)
            p+=axis*L
        f.append(v)
    direction=np.rad2deg(np.arctan2(*np.mean(f,axis=0)[::-1]))
    return [key,*np.round([direction,*[abs(direction-angle) for angle in ANGLES]],3)]
if __name__=='__main__':
    with (REF/'opposition.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['case','normal_deg',*[f'error_{angle}_deg' for angle in ANGLES]])
        for k in ['round','both','stiff','short']:
            row=compare(k);w.writerow(row);print(*row)
