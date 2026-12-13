"""Parametric P2 assembly in mm, CadQuery 2.6.1. Exports assembly, printable shapes and locator data."""
import math, json, csv, itertools
from pathlib import Path
import cadquery as cq
from cadquery import exporters
import ezdxf
from collections import Counter
root=Path(__file__).resolve().parents[1]
C=json.loads((root/'design.json').read_text())
def box(w,b,h):
    return cq.Workplane('XY').box(w,b,h)
def bore(obj,X):
    for x in X:
        obj=obj.cut(cq.Workplane('XZ').center(x,0).circle(2.1).extrude(24,both=True))
    return obj
def rod(L):
    part=box(11,3,L).translate((0,0,-L/2))
    for z in (0,-L):
        part=part.union(cq.Workplane('XZ').center(0,z).circle(5.5).extrude(1.5,both=True))
        part=part.cut(cq.Workplane('XZ').center(0,z).circle(2.1).extrude(3,both=True))
    return part
def assembly(folder,c):
    X,D,L,W,B,P,H=[c[n] for n in ('base_half_span_mm','pitch_mm','link_mm','shank_mm','depth_mm','pad_mm','pad_height_mm')]
    Z=69+L
    folder.mkdir(exist_ok=True,parents=True)
    bridge=bore(box(2*(X+D+8),B,14),[-X-D,-X,X,X+D])
    for x in (-20,20):
        bridge=bridge.cut(cq.Workplane('XY').center(x,0).circle(2.25).extrude(20,both=True))
    finger=bore(box(D+12,B,14).translate((D/2,0,0)),[0,D]).union(box(W,B,52).translate((0,0,-33)))
    pad=box(P,B,H)
    pin=cq.Workplane('XZ').circle(2).extrude(B/2+5,both=True)
    cap=cq.Workplane('XZ').circle(3.6).circle(2.05).extrude(.65,both=True)
    large=folder.name=='servo_space'
    unit=box(45.2,35,24.7) if large else box(28,26,25).edges('|Y').fillet(3)
    parts={'01_bridge':(bridge,'#374F68',2.7),'02_jaw':(finger,'#CDDCE6',2.7),'03_bar':(rod(L),'#3189A1',2.7),
           '04_pad':(pad,'#11B4A1',1.1),'05_pin':(pin,'#D58D35',7.8),'06_ring':(cap,'#F6BC59',7.8),'07_motor_space':(unit,'#293D51',0.)}
    for key,(part,_,_) in parts.items():
        assert part.val().isValid()
        exporters.export(part,str(folder/(key+'.step')))
        exporters.export(part,str(folder/(key+'.stl')),tolerance=.03,angularTolerance=.12)
    def gen(theta,export):
        a=cq.Assembly(name='P2')
        entries=[];solids=[];count=Counter()
        def add(k,pos,rot=0,flip=False,body='base',tint=None):
            q,col,rho=parts[k]
            count[k]+=1
            name=k+'_'+str(count[k])
            loc=cq.Location(cq.Vector(*pos),(0,1,0),rot)
            if flip:loc=loc*cq.Location(cq.Vector(0,0,0),(0,0,1),180)
            a.add(q,name=name,color=cq.Color(*[(v/255)**2.2 for v in bytes.fromhex((tint or col)[1:])]),loc=loc)
            v=q.val().located(loc)
            solids.append((name,v,v.BoundingBox()))
            entries.append(dict(part=k,name=name,mm=pos,flip=flip,body=body,color=tint or col))
        add('01_bridge',(0,0,Z))
        for s,lab in [(-1,'L'),(1,'R')]:
            px=s*(X-L*math.sin(theta));pz=Z-L*math.cos(theta)
            add('02_jaw',(px,0,pz),flip=(s==-1),body='finger'+lab)
            add('04_pad',(px-s*(W+P)/2,0,pz-44),body='finger'+lab)
            add('07_motor_space',(s*X,B/2+(23 if large else 18.5),Z))
            for j in (0,1):
                x=s*(X+D*j)
                for u in (-1,1):
                    add('03_bar',(x,u*(B/2+2),Z),rot=s*math.degrees(theta),body=('drive' if j==0 else 'return')+lab,tint='#39718C' if j else '#329BAF')
                for t,(xx,zz) in enumerate([(x,Z),(px+s*j*D,pz)]):
                    body='finger'+lab if t else 'base'
                    add('05_pin',(xx,0,zz),body=body)
                    for u in (-1,1):
                        add('06_ring',(xx,u*(B/2+4.2),zz),body=body)
        violations=[]
        for (na,sa,ba),(nb,sb,bb) in itertools.combinations(solids,2):
            if any(getattr(ba,x+'max')<=getattr(bb,x+'min')+1e-5 or getattr(bb,x+'max')<=getattr(ba,x+'min')+1e-5 for x in 'xyz'):continue
            overlap=sa.intersect(sb).Volume()
            if overlap>1e-5:violations.append([na,nb,overlap])
        if violations:raise RuntimeError(violations)
        a.export(str(folder/(export+'.step')))
        imported=cq.importers.importStep(str(folder/(export+'.step')))
        assert len(imported.solids().vals())==len(entries)
        if export=='P2_open':
            (folder/'placement.json').write_text(json.dumps(entries,indent=2))
            with (folder/'BOM.csv').open('w',newline='',encoding='utf-8-sig') as f:
                w=csv.writer(f);w.writerow(['代号','项目','数量','建议材料或含义','单件估算质量_g','总质量_g'])
                for k,note,mat in zip(parts,['安装横梁','指体','平行连杆','粘接指腹','销轴','挡环包络','驱动器预留包络'],['铝合金','铝合金','铝合金','弹性体','钢','钢',('45.2×35×24.7 mm 外廓参考，不计质量' if large else '28×26×25 mm 占位，不计质量')]):
                    p,_,rho=parts[k];g=p.val().Volume()*rho/1000
                    w.writerow([k,note,count[k],mat,round(g,4),round(g*count[k],4)])
        return [export,len(entries),round(math.degrees(theta),4),len(violations)]
    report=[gen(0,'P2_open'),gen(math.asin((X-W/2-P-c['cube_mm']/2)/L),'P2_pinch')]
    print(folder,report,flush=True)
    (folder/'checks.json').write_text(json.dumps(dict(columns=['file','solid_count','angle_deg','overlap_pairs'],poses=report),indent=2))
    # Dimensioned front view and one isolated strip. All units mm; not a production drawing.
    doc=ezdxf.new('R2010',setup=True);doc.units=4;ms=doc.modelspace()
    for name,col in [('FRAME',7),('LINKS',4),('PADS',3),('NOTES',2),('AXES',8)]:doc.layers.add(name,color=col)
    def rect(x,y,w,h,layer='FRAME'):
        ms.add_lwpolyline([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],close=True,dxfattribs={'layer':layer})
    def txt(x,y,st,ht=2.5):ms.add_text(st,height=ht,dxfattribs={'layer':'NOTES'}).set_placement((x,y))
    def dim(x1,y1,x2,y2,xx,yy):
        ms.add_linear_dim(base=(xx,yy),p1=(x1,y1),p2=(x2,y2),angle=90 if x1==x2 else 0,dimstyle='EZDXF').render()
    rect(0,Z,2*(X+D+8),14)
    for s in [-1,1]:
        rect(s*(X+D/2),69,D+12,14)
        rect(s*X,36,W,52);rect(s*(X-(W+P)/2),25,P,H,'PADS')
        for x in (s*X,s*(X+D)):
            for z in [69,Z]:
                ms.add_circle((x,z),2.1,dxfattribs={'layer':'LINKS'})
                ms.add_arc((x,z),5.5,0 if z==Z else 180,180 if z==Z else 360,dxfattribs={'layer':'LINKS'})
            for t in [-1,1]: ms.add_line((x+t*5.5,69),(x+t*5.5,Z),dxfattribs={'layer':'LINKS'})
    dim(-X-D-8,Z+7,X+D+8,Z+7,0,Z+19);dim(-X,Z,X,Z,0,Z+12)
    dim(X,69,X+D,69,X,55);dim(X+D,69,X+D,Z,86,70)
    xx=X-W/2-P;dim(-xx,11,xx,11,0,1);dim(-X-W/2,10,-X-W/2,62,-85,18)
    txt(-86,-12,'P2  /  OPEN    |    mm    |    8 x DIA 4.2    |    Pin DIA 4    |    Strip 11 x 3    |    R5.5 ends',2.6)
    txt(-86,-19,f'Jaw {W} x {B}   /   Pad {P} x {B} x {H}   /   Mount holes DIA 4.5, pitch 40   /   CONCEPT ONLY')
    doc.saveas(folder/'P2_front.dxf')
if __name__=='__main__':
    assembly(root/'cad'/'base', C)
    assembly(root/'cad'/'light',dict(C,link_mm=42,shank_mm=6,pad_mm=3))
    assembly(root/'cad'/'servo_space',C)
