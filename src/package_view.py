"""Bake body poses from actual mjData and the CAD placements into an offline WebGL viewer."""
import base64,json,csv
from pathlib import Path
import numpy as np
import mujoco as mj
from twin import ROOT,OUT
ui=ROOT/'ui'
def enc(a):return base64.b64encode(a.tobytes()).decode('ascii')
def stl(path,scale=1.):
    a=np.fromfile(path,dtype='3f4,(3,3)f4,u2',offset=84)['f1'].reshape(-1,3)
    v,t=np.unique(np.round(a*scale*100).astype('<i2'),axis=0,return_inverse=True)
    assert len(v)<65535
    return [enc(v),enc(t.astype('<u2'))]
def assets():
    data={'palm':{},'base':{},'light':{}}
    for f in sorted((ROOT/'hand/meshes/dexhand021_simplified').glob('*.STL')):
        data['palm'][f.stem]=stl(f,1000)
    for name in ('base','light'):
        for f in sorted((ROOT/'cad'/name).glob('*.stl')):
            data[name][f.stem]=stl(f)
    return data

def bake(name,geo):
    hand=name.startswith('five')
    kind='palm' if hand else ('light' if name=='light' else 'base')
    xml=ROOT/'hand/scenes'/('pads.xml' if name=='five_pads' else 'pinch.xml') if hand else ROOT/'models'/(name+'.xml')
    m=mj.MjModel.from_xml_path(str(xml))
    d=mj.MjData(m);mj.mj_forward(m,d)
    if hand:
        objs=[dict(part=g,body=g,mm=[0,0,0],color='#426488' if g.startswith('right') else ('#16a69b' if g[-1]=='4' and g[8] in '12' else '#c5d6e3')) for g in geo[kind]]
        order=list(geo[kind])+['box']
    else:
        objs=json.loads((ROOT/'cad'/kind/'placement.json').read_text())
        order=list(dict.fromkeys(o['body'] for o in objs))+['block']
        for o in objs:o['mm']=(o['mm']-1000*d.body(o['body']).xpos).round(5).tolist()
    positions=np.load(OUT/(name+'.npz'))['qpos']
    ids=[m.body(n).id for n in order];frames=[]
    for q in positions[::2]:
        d.qpos[:]=q;mj.mj_kinematics(m,d)
        frames.append(np.column_stack((d.xpos[ids]*1e3-[0,0,760 if hand else 0],d.xquat[ids][:,[1,2,3,0]])))
    a=np.loadtxt(OUT/(name+'.csv'),delimiter=',',skiprows=1)
    if name=='five_pads':
        v=np.loadtxt(OUT/(name+'_TS.csv'),delimiter=',',skiprows=1)
        assert len(v)==len(a)//5
        signals=np.c_[v[:,0],v[:,2],v[:,13],a[::5,9],v[:,3],v[:,14]]
    elif hand:
        signals=a[:,[0,5,6,9,3,4]]
    else:signals=a[:,[0,1,2,3,9,10]]
    # 200 Hz for the chart, 50 Hz for animation. Preserve extrema in the CSVs.
    signals=signals[::1 if name=='five_pads' else 5]
    return dict(order=order,kind=kind,parts=objs,tracks=enc(np.asarray(frames,dtype='<f4')),signals=signals.round(5).tolist(),edge=60 if name=='five_demo' else (50 if hand else m.geom('block').size[0]*2000))
if __name__=='__main__':
    geos=assets()
    cases={k:bake(k,geos) for k in ['five_aligned','twin','light','five_pads','five_demo','five_article','open','slip','rescue']}
    with (OUT/'sweep.csv').open() as f:tab=[r for r in csv.DictReader(f) if r['group']=='load']
    grid={k:[int(r['success']) for r in tab if r['control']==k] for k in ('feedback','open','scheduled')}
    js=json.dumps(dict(geo=geos,cases=cases,grid=grid),separators=(',',':'))
    html=(ui/'lab.html').read_text().replace('/*LIB*/',(ui/'three.min.js').read_text()).replace('/*DATA*/','const DB='+js+';')
    html=html.replace('FIELD_IMAGE','data:image/png;base64,'+enc(np.fromfile(ROOT/'fea/summary.png',dtype='u1')))
    (ROOT/'打开实验台.html').write_text(html,encoding='utf-8')
