"""把独立标定数据转成每通道分段曲线，按保留组检验。输入格式见 records/calibration.csv。"""
from pathlib import Path
import argparse, csv, json, math, statistics as st, bisect
def predict(x,xs,ys):
    if not xs[0]<=x<=xs[-1]:return None
    i=min(len(xs)-1,max(1,bisect.bisect_left(xs,x)))
    return ys[i-1]+(x-xs[i-1])*(ys[i]-ys[i-1])/(xs[i]-xs[i-1])
def fit(path):
    groups={}
    with open(path,encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            if not row['raw'].strip():continue
            key=row['sensor'].strip()
            assert key and row['direction'] in ['up','down'] and row['split'] in ['fit','test'],row
            m=float(row['mass_g']);x=float(row['raw'])
            if m<0 or not (math.isfinite(x) and math.isfinite(m)):raise ValueError('请检查质量与读数')
            groups.setdefault(key,[]).append((row['split'],row['direction'],m,x))
    if not groups:raise ValueError('尚未输入读数。请填写真实标定表，或传入 synthetic.csv 练习。')
    report={}
    for key,rows in groups.items():
        levels=sorted({m for split,d,m,x in rows if split=='fit'})
        if len(levels)<4:raise ValueError('每个通道至少需要四个标定质量')
        def avg(m,direction):
            a=[x for s,d,g,x in rows if s=='fit' and g==m and d==direction]
            if not a:raise ValueError(f'{key} 缺少 {m} g {direction}')
            return st.mean(a)
        up=[avg(m,'up') for m in levels];down=[avg(m,'down') for m in levels]
        xs=[(a+b)/2 for a,b in zip(up,down)];ys=[m*.00981 for m in levels]
        if xs[0]>xs[-1]:xs.reverse();ys.reverse()
        if any(a>=b for a,b in zip(xs,xs[1:])):raise ValueError('标定点不单调，请排查饱和、装配或漂移')
        valid=[];outside=0
        for s,d,m,x in rows:
            if s!='test':continue
            value=predict(x,xs,ys)
            if value is None:outside+=1
            else:valid.append(abs(value-m*.00981))
        if not valid:raise ValueError('没有量程内的独立检验点，请检查 test 组')
        report[key]=dict(raw_knots=xs,force_N=ys,max_hysteresis_raw=max(abs(a-b) for a,b in zip(up,down)),valid=len(valid),out_of_range=outside,MAE_N=round(st.mean(valid),5),max_error_N=round(max(valid),5))
    return report
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('file',type=Path);a=ap.parse_args()
    print(json.dumps(fit(a.file),ensure_ascii=False,indent=2))
