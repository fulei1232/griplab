"""F1 | 两节指平面静置试验。单电机，两转动副，固定圆柱。无硬件写入。
运行 python finger.py。可试 python finger.py --k2 0.05 --r2 3.5 --load 10
"""
import argparse,csv,json,math
from pathlib import Path
import mujoco as mj
import numpy as np
HERE=Path(__file__).resolve().parent
def xml(k2=.060,r2=4.,x=32.,z=-30.,shape='round',small=False):
    target = f'<geom name="target" pos="{x/1000} 0 {z/1000}" type="cylinder" zaxis="0 1 0" size=".016 .022" rgba=".95 .48 .14 1"/>' if shape=='round' else ''
    if shape=='flat':
        target=f'<geom name="target" pos="{x/1000} 0 {z/1000}" type="box" size=".016 .022 .016" rgba=".95 .48 .14 1"/>'
    return f"""<mujoco model="F1 - fixed test fixture">
  <compiler angle="radian" autolimits="true"/>
  <option timestep=".0005" gravity="0 0 0" integrator="implicitfast" cone="elliptic"/>
  <default>
    <joint type="hinge" axis="0 -1 0" damping=".005" armature=".00004" range="0 1.5"/>
    <geom type="capsule" size=".004" friction=".20 .001 .0001" solref=".003 1" solimp=".98 .995 .001"/>
    <site type="box" rgba="0 1 0 .15"/>
  </default>
  <worldbody>
    {target}
    <body name="proximal">
      <joint name="q1" stiffness=".060"/>
      <geom name="link1" fromto="0 0 0 0 0 -.044" mass=".016" rgba=".22 .5 .69 1"/>
      <site name="p1" pos="0 0 -.022" size=".006 .009 .027"/>
      <body name="distal" pos="0 0 -.044">
        <joint name="q2" stiffness="{k2}"/>
        <geom name="link2" fromto="0 0 0 0 0 -.032" mass=".010" rgba=".12 .72 .59 1"/>
        <site name="p2" pos="0 0 {-.029 if small else -.016}" size=".006 .009 { .003 if small else .021}"/>
      </body>
    </body>
  </worldbody>
  <tendon><fixed name="pull">
    <joint joint="q1" coef=".006"/><joint joint="q2" coef="{r2/1000}"/>
  </fixed></tendon>
  <actuator><motor name="spool" tendon="pull" ctrllimited="true" ctrlrange="0 18"/></actuator>
  <sensor><touch name="near" site="p1"/><touch name="far" site="p2"/></sensor>
</mujoco>"""
HEADER='t_s,T_N,q1_deg,q2_deg,draw_mm,near_touch_N,far_touch_N,near_contact_N,far_contact_N,tip_x_mm,tip_z_mm'
def step(load=12.,**kw):
    text=xml(**kw);m=mj.MjModel.from_xml_string(text);d=mj.MjData(m)
    rows=[];buf=np.zeros(6)
    for i in range(6000):
        t=i*m.opt.timestep
        # 升力 0.2~1.4 s，保持至 2 s，卸力到 2.75 s，余下时间回弹
        u=max(0.,min(1.,(t-.2)/1.2,(2.75-t)/.75));d.ctrl[0]=load*u
        mj.mj_step(m,d)
        if i%10: continue
        mj.mj_forward(m,d)
        totals=[0.,0.]
        for j,con in enumerate(d.contact):
            ids={int(con.geom1),int(con.geom2)}
            if kw.get('shape')=='air' or m.geom('target').id not in ids:continue
            mj.mj_contactForce(m,d,j,buf)
            totals[int(m.geom('link2').id in ids)]+=buf[0]
        tip=d.body('distal').xpos-.032*d.body('distal').xmat.reshape(3,3)[:,2]
        rows.append([d.time,d.ctrl[0],*np.rad2deg(d.qpos),1000*d.ten_length[0],*d.sensordata,*totals,tip[0]*1000,tip[2]*1000])
    return text,np.asarray(rows)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--k2',type=float);p.add_argument('--r2',type=float);p.add_argument('--load',type=float)
    args=p.parse_args()
    cases={'free':dict(shape='air'),'round':{},'flat':dict(shape='flat'),'both':dict(k2=.09),'stiff':dict(k2=.13),'short':dict(r2=2.),'blind':dict(small=True)}
    out=HERE/'reference'
    if any(v is not None for v in vars(args).values()):
        opts={k:v for k,v in vars(args).items() if v is not None}
        if not (.02<=opts.get('k2',.06)<=.25 and 1<=opts.get('r2',4)<=8 and 1<=opts.get('load',12)<=18):p.error('k2 0.02~0.25, r2 1~8 mm, load 1~18 N')
        cases={'custom':opts};out=HERE/'my_run'
    out.mkdir(exist_ok=True)
    allrows=[];series={}
    for name,kw in cases.items():
        model,a=step(**kw)
        (out/(name+'.xml')).write_text(model,encoding='utf-8')
        np.savetxt(out/(name+'.csv'),a,fmt='%.8g',header=HEADER,delimiter=',',comments='')
        hold=a[(a[:,0]>=1.7)&(a[:,0]<2)]
        entry=[name,*hold[:,1:9].mean(0)]
        print(name,np.round(entry[1:],4))
        allrows.append(entry)
        series[name]=a[::4,:9].round(5).tolist()
    with (out/'summary.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['case',*HEADER.split(',')[1:9]]);writer.writerows(allrows)
    (out/'motion.js').write_text('window.trajectories='+json.dumps(series,separators=(',',':'))+';',encoding='utf-8')
if __name__=='__main__':main()
