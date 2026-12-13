"""运行 python verify.py 核对课程基准，另用 --rerun 测试本机模型。"""
from pathlib import Path
import argparse
import numpy as np
from calibrate import fit
from finger import step,HERE
def main(recompute):
    ref={}
    for name,kw in {'free':dict(shape='air'),'round':{},'flat':dict(shape='flat'),'both':dict(k2=.09),'stiff':dict(k2=.13),'short':dict(r2=2.),'blind':dict(small=True)}.items():
        a=np.loadtxt(HERE/'reference'/(name+'.csv'),delimiter=',',skiprows=1)
        assert a.shape==(600,11) and np.isfinite(a).all() and np.all(np.diff(a[:,0])>0)
        if recompute:
            _,p=step(**kw)
            assert np.allclose(a,p,atol=.0001,rtol=.0001),name
        ref[name]=a
    def avg(k):return ref[k][340:400].mean(0)
    assert np.allclose(avg('free')[2:4],np.degrees([1.2,.8]),atol=.1)
    assert avg('round')[5]<.01 and avg('round')[6]>1
    assert min(avg('both')[5:7])>.2
    assert avg('stiff')[5]>1 and avg('stiff')[6]<.01
    assert np.allclose(ref['round'][:,[2,3,7,8]],ref['blind'][:,[2,3,7,8]])
    assert avg('blind')[6]<.01 and avg('blind')[8]>1.
    assert all(r['valid']>=3 and r['out_of_range']==0 for r in fit(HERE.parent/'records/synthetic.csv').values())
    print('PASS | 7 F1 cases, free bend, two-site contact, coverage and sensor calibration')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--rerun',action='store_true')
    main(ap.parse_args().rerun)
    from opposition import compare
    for case,angle in [('round',55),('both',40),('stiff',15)]:
        errors=compare(case)[2:]
        assert (15,40,55)[np.argmin(errors)]==angle
    print('PASS | opposition direction')
