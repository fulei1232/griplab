"""Data-level acceptance tests. All outcomes refer to simulated samples."""
import numpy as np, csv, json
from twin import ROOT,OUT,CFG,metrics
def get(name):
    a=np.loadtxt(OUT/(name+'.csv'),delimiter=',',skiprows=1)
    assert np.all(np.isfinite(a)) and np.all(np.diff(a[:,0])>0),name
    return a
def window(a):return a[(a[:,0]>=2.8)&(a[:,0]<=3.55)]
if __name__=='__main__':
    report={}
    for name in ['five_demo','five_article','five_aligned','five_pads']:
        a=get(name)
        h=window(a); report[name]=dict(hold_height_mm=h[:,9].mean(),peak_net_N=a[:,1:3].max(0).tolist())
        if name in ('five_pads','five_aligned'):
            assert h[:,9].min()>38 and abs(a[-1,9])<.5 and max(a[-1,5:7])<.01 and np.min(h[:,5:7])>2.3
            assert np.max(np.abs(h[:,7:9]))<.5
            if name=='five_aligned':assert np.max(abs(h[:,3:5]-2.5))<.1
    ts=window(get('five_pads_TS'))
    assert np.min(ts[:,[2,13]])>1.5 and ts.shape[1]==71
    report['TS_mean_local_N']=ts[:,[2,13]].mean(0).tolist()
    for name in ['twin','open','light','slip','rescue']:
        a=get(name);c=dict(CFG)
        if name in ('slip','rescue'):c['mass_g']=300
        if name=='rescue':c['target_N']=4.4145
        r=metrics(a,c);report[name]=r
        assert r['success']==int(name!='slip'),(name,r)
        if name!='slip':assert r['weight_error_N']<.01 and r['tilt_deg']<.03 and a[:,16].max()<.01
    cases=list(csv.DictReader(open(OUT/'sweep.csv')))
    assert len(cases)==145
    report['sweep_success']={k:sum(int(r['success']) for r in cases if r['group']=='load' and r['control']==k) for k in ('feedback','open','scheduled')}
    for f in ['base','light','servo_space']:
        poses=json.loads((ROOT/'cad'/f/'checks.json').read_text())['poses']
        assert all(n==39 and count==0 for _,n,angle,count in poses)
    for r in csv.DictReader(open(ROOT/'fea/convergence.csv')):
        assert float(r['force_residual_N'])<1e-6
    for r in csv.DictReader(open(ROOT/'fea/ccx_check.csv')):
        assert float(r['relative_L2'])<1e-4
        assert abs(np.linalg.norm(np.load(ROOT/'fea'/(r['design']+'.npz'))['u'],axis=1).max()-float(r['ccx_max_mm']))<1e-6
    for r in csv.DictReader(open(ROOT/'fea/pad_comparison.csv')):
        a=np.loadtxt(ROOT/'fea'/(r['name']+'.csv'),skiprows=1,delimiter=',')
        assert abs(a[:,4].sum()-float(r['Fn_N']))<1e-6 and a[:,3:5].min()>-1e-7
    (OUT/'verification.json').write_text(json.dumps(report,indent=2))
    print('PASS: 9 motion records, sensor signals, 145 cases, CAD audit, structural results and CCX reference.')
