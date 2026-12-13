"""课内样件。单位 mm。独立使用 CadQuery 2.6.1 环境。"""
import cadquery as cq
from pathlib import Path
import json,math
from cadquery import exporters as ex
dest=Path(__file__).resolve().parents[1]/'patterns'
dest.mkdir(exist_ok=True)
def save(s,key):
    assert s.val().isValid()
    f=str(dest/key)
    ex.export(s,f+'.step');ex.export(s,f+'.stl',tolerance=.01,angularTolerance=.1)
    a=cq.importers.importStep(f+'.step')
    assert len(a.solids().vals())==1 and abs(a.val().Volume()-s.val().Volume())<.001
    return round(a.val().Volume(),4)
def bar(L):
    # 两端半圆，用孔距作唯一驱动长度
    b=cq.Workplane("XY").box(L,11,3).translate((L/2,0,1.5))
    for x in (0,L):
        b=b.union(cq.Workplane("XY").center(x,0).circle(5.5).extrude(3))
        b=b.cut(cq.Workplane("XY").center(x,0).circle(2.1).extrude(3))
    return b
def make():
    volumes={}
    # 削掉左下角，辨认小孔端，五孔直径从左到右逐步增加
    sample=cq.Workplane("XY").polyline([(3,0),(60,0),(60,16),(0,16),(0,3)]).close().extrude(3)
    for i in range(5):
        sample=sample.cut(cq.Workplane("XY").center(6+12*i,8).circle(2+.05*i).extrude(3))
    volumes['pin_fit']=save(sample,'pin_fit')
    # 两孔距规只做相对比较。打印后须用卡尺核对实际中心距
    tool=cq.Workplane('XY').box(66,18,5).translate((25,0,-2.5))
    for x in (0,50):
        tool=tool.union(cq.Workplane('XY').center(x,0).circle(1.95).extrude(5))
    volumes['pitch_check']=save(tool,'pitch_check')
    for L in (44,50,32):
        v=save(bar(L),'bar_'+str(L))
        assert abs(v-(L*11+math.pi*(5.5**2-2*2.1**2))*3)<.001
        volumes[f'bar_{L}']=v
    (dest/'volumes_mm3.json').write_text(json.dumps(volumes,indent=2))
    print(volumes)
if __name__=='__main__':make()
