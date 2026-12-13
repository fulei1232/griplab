"""Controlled comparisons, including deliberately underpowered cases."""
from itertools import product
import math,csv
from concurrent.futures import ProcessPoolExecutor
from twin import run,CFG,OUT,metrics

def evaluate(case):
    group,control,m,mu,x,L,W,P,dt=case
    c=dict(CFG,mass_g=m,mu=mu,link_mm=L,shank_mm=W,pad_mm=P,step_s=dt)
    if control=='scheduled': c['target_N']=min(5.,max(2.5,1.2*m*.00981/(2*mu)))
    a=run(c,closed=control!='open',offset=x)
    r=metrics(a,c)
    q=math.asin((c['base_half_span_mm']-W/2-P-c['cube_mm']/2)/L)
    # Per-finger variable mass of two pairs of strips, shank and elastomer. Common parts omitted.
    strips=4*3*(11*L+math.pi*(5.5**2-2*2.1**2))*.0027
    g=strips+W*c['depth_mm']*52*.0027+P*c['depth_mm']*c['pad_height_mm']*.0011
    return dict(group=group,target_N=round(c['target_N'],4),control=control,mass_g=m,mu=mu,offset_mm=x,L_mm=L,W_mm=W,P_mm=P,dt_ms=1000*dt,
                angle_deg=round(math.degrees(q),3),ideal_N=round(m*.00981/(2*mu),4),
                variable_mass_g=round(g,4),**r)
if __name__=='__main__':
    d=[CFG[i] for i in ('link_mm','shank_mm','pad_mm','step_s')]
    cases=[('load',ctrl,m,u,0,*d) for ctrl,m,u in product(['feedback','open','scheduled'],[100,150,200,250,300,400],[.25,.4,.55,.7,.8,1.0])]
    cases+=[('offset',ctrl,200,.8,x,*d) for ctrl,x in product(['feedback','open'],[-3,-1,1,3])]
    cases+=[('geometry','feedback',200,.8,0,l,w,p,.001) for l,w,p in product([42,50,58],[6,8,10],[3,4,5])]
    cases+=[('step','feedback',200,.8,0,50,8,4,t) for t in [.001,.0005]]
    with ProcessPoolExecutor(6) as ex: rows=list(ex.map(evaluate,cases))
    with (OUT/'sweep.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
    print('Cases',len(rows),'passed',sum(r['success'] for r in rows))
    for r in rows[-2:]: print(r)
