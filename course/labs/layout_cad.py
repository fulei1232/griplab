"""Teaching layout. CAD XY corresponds to simulation XZ. Units mm.
The base top is at CAD Z=0. No actuator, springs, spacers or retention.
"""
from tools_cad import cq,save,dest,math
import json
from itertools import combinations
from math import sin,cos,atan2,hypot,acos,degrees,radians
def disk(r,t,x=0,y=0,z=0):
    return cq.Workplane('XY').center(x,y).circle(r).extrude(t).translate((0,0,z))
def bore(a,x,y):return a.cut(disk(2.1,30,x,y,-10))
def link(L):
    s=cq.Workplane('XY').box(L,8,3).translate((L/2,0,1.5))
    for x in (0,L):s=bore(s.union(disk(4,3,x)),x,0)
    return s
def turn(w,a,x,y,z):
    return w.rotate((0,0,0),(0,0,1),a).translate((x,y,z))
def build():
    A=[15,40,55];C=(32,-30)
    holes=[(0,0),C]+[(32+r*cos(radians(a)),-30+r*sin(radians(a))) for a in A for r in (28,44)]
    base=cq.Workplane('XY').box(100,104,5).translate((38,-34,-2.5))
    for h in holes:base=bore(base,*h)
    thumb=cq.Workplane('XY').box(28,12,8).translate((34,0,4))
    for x in (28,44):thumb=bore(thumb,x,0)
    pad=cq.Workplane('XY').box(4,16,8).translate((18,0,4))
    target=bore(disk(16,8),0,0)
    l1=link(44);l2=link(32)
    for k,w in dict(board=base,thumb=thumb,pad=pad,target=target,near=l1,far=l2).items():save(w,'F1_'+k)
    # analytic external tangency of both link centrelines to the offset circle
    a=acos(20/hypot(32,30))-atan2(30,32);x,y=44*sin(a),-44*cos(a)
    b=2*atan2(-30-y,32-x)-a
    tests={'angles_deg':[degrees(a),degrees(b-a)],'board_holes_mm':holes,'poses':[]}
    for angle in A:
        items=[('board',base,'slategray'),('thumb',turn(thumb,angle,*C,1),'steelblue'),('pad',turn(pad,angle,*C,1),'turquoise'),
               ('cylinder',target.translate((*C,1)),'orange'),('near',turn(l1,degrees(a)-90,0,0,1),'deepskyblue'),('far',turn(l2,degrees(b)-90,x,y,5),'aquamarine')]
        for i,h in enumerate(holes[:2]+holes[2+2*A.index(angle):4+2*A.index(angle)]):
            items.append((f'pin{i}',disk(2,9 if not i else 14,*h,-5),'lightgray'))
        items.append(('knuckle',disk(2,7,x,y,1),'lightgray'))
        ass=cq.Assembly(name='F1_'+str(angle))
        for key,w,col in items:ass.add(w,name=key,color=cq.Color(*dict(slategray=(.20,.26,.34),steelblue=(.27,.49,.75),turquoise=(.11,.84,.73),orange=(1,.55,.14),deepskyblue=(.15,.7,.89),aquamarine=(.55,.91,.35),lightgray=(.82,.84,.86))[col]))
        for (p,m,_),(q,n,_) in combinations(items,2):
            vol=m.val().intersect(n.val()).Volume()
            assert vol<1e-5,(p,q,vol)
        path=str(dest/f'F1_pose_{angle}.step')
        ass.export(path)
        n=len(cq.importers.importStep(path).solids().vals());assert n==len(items)
        tests['poses'].append(dict(thumb_deg=angle,solids=n,overlaps=0))
    (dest/'layout_checks.json').write_text(json.dumps(tests,indent=2))
    print(tests)
if __name__=='__main__':build()
