"""Two parallel four-bars. SI units inside MuJoCo. All files are relative to this project."""
from pathlib import Path
import json,math,sys
import numpy as np
import mujoco as mj
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'
CFG=json.loads((ROOT/'design.json').read_text())
def scene(c):
    L,D,X,W,B,P,H,A=[.001*c[n] for n in ('link_mm','pitch_mm','base_half_span_mm','shank_mm','depth_mm','pad_mm','pad_height_mm','cube_mm')]
    M=c['mass_g']*.001;mu=c['mu']
    opening=2*(X-P-W/2)
    if opening<=A or opening-A>L or not (.3<=c['step_s']*1000<=1):raise ValueError('Opening, angle or time step out of range')
    z=.069+L
    bodies=''; constraints=''; sensors=''; drives=''
    for s,label in [(-1,'L'),(1,'R')]:
        finger=f"""
        <body name="finger{label}" pos="0 0 {-L}">
          <joint name="wrist{label}" axis="0 {s} 0"/>
          <geom name="head{label}" type="box" pos="{s*D/2} 0 0" size="{(D+.012)/2} {B/2} .007" rgba=".22 .32 .42 1"/>
          <geom name="neck{label}" type="box" pos="0 0 -.033" size="{W/2} {B/2} .026" rgba=".77 .83 .9 1"/>
          <geom name="pad{label}" type="box" pos="{-s*(W+P)/2} 0 -.044" size="{P/2} {B/2} {H/2}" density="1100" rgba=".06 .69 .60 1" friction="{mu} .0005 .0001" priority="2"/>
          <site name="face{label}" pos="{-s*(W/2+P)} 0 -.044" size=".0015 {B/2+.0005} {H/2+.0005}" type="box" rgba="0 0 0 0"/>
        </body>"""
        for j in range(2):
            link='drive' if j==0 else 'return'
            rods=''
            for side in [-1,1]:
                y=side*(B/2+.002)
                rods+=f'<geom type="box" pos="0 {y} {-L/2}" size=".0055 .0015 {L/2}" rgba="{".22 .36 .55" if j else ".20 .62 .72"} 1"/>'
                for h in (0,-L):
                    rods+=f'<geom type="cylinder" pos="0 {y} {h}" zaxis="0 1 0" size=".0055 .0015" rgba=".29 .46 .62 1"/>'
            for h in (0,-L):
                rods+=f'<geom type="cylinder" size=".002 {B/2+.005}" pos="0 0 {h}" zaxis="0 1 0" density="7800" rgba="1 .61 .21 1"/>'
            bodies+=f"""
      <body name="{link}{label}" pos="{s*(X+j*D)} 0 0">
        <joint name="{link}{label}" axis="0 {s} 0" armature="{.0002 if not j else .000015}"/>
        {rods}
        {finger if not j else ''}
      </body>"""
        constraints+=f'<connect body1="return{label}" body2="finger{label}" anchor="0 0 {-L}" solref=".003 1" solimp=".999 .9999 .001"/>'
        drives+=f'<position name="motor{label}" joint="drive{label}" kp="18" kv=".18" forcerange="-.5 .5" ctrlrange="-.04 .55"/>'
        sensors+=f'<touch site="face{label}" name="touch{label}"/>'
    return f"""<mujoco model="P2">
 <compiler angle="radian" autolimits="true"/>
 <option timestep="{c['step_s']}" solver="Newton" cone="elliptic" impratio="15" integrator="implicitfast" iterations="70" noslip_iterations="2" tolerance="1e-10"/>
 <visual><global offwidth="1440" offheight="1080"/><map znear=".01" zfar="6"/></visual>
 <default>
   <joint damping=".002"/>
   <geom density="2700" contype="2" conaffinity="1" solref=".004 1" solimp=".95 .995 .001" friction=".55 .001 .0001" condim="3"/>
 </default>
 <worldbody>
    <light pos="-.2 -.4 .65" dir=".2 .45 -1" directional="true" diffuse=".82 .85 .89"/>
    <geom name="table" type="box" size=".45 .45 .012" pos="0 0 -.012" rgba=".19 .26 .34 1" contype="1" conaffinity="3"/>
    <body name="base" pos="0 0 {z}">
      <joint name="lift" type="slide" axis="0 0 1" damping="5"/>
      <geom type="box" size="{X+D+.008} {B/2} .007" rgba=".19 .27 .37 1"/>
      {bodies}
    </body>
    <body name="block" pos="0 0 {A/2}">
      <freejoint name="object"/>
      <geom name="block" type="box" size="{A/2} {A/2} {A/2}" mass="{M}" rgba=".99 .54 .15 1" contype="1" conaffinity="3"/>
    </body>
 </worldbody>
 <equality>{constraints}</equality>
 <actuator><position joint="lift" name="z" kp="60000" kv="250" forcerange="-100 100"/>{drives}</actuator>
 <sensor>{sensors}</sensor>
</mujoco>"""
def ramp(x):
    x=max(0.,min(1.,x))
    return x*x*(3-2*x)

COLUMNS='t_s,L_N,R_N,lift_mm,x_mm,y_mm,stage_mm,L_rad,R_rad,L_Nm,R_Nm,L_tilt_deg,R_tilt_deg,L_up_N,R_up_N,table_N,other_N,L_ref_rad,R_ref_rad'
def run(c=CFG,closed=True,save=None,offset=0.):
    xml=scene(c)
    m=mj.MjModel.from_xml_string(xml); d=mj.MjData(m)
    d.qpos[-7]=offset*.001
    dt=c['step_s']; rate=c['target_N']
    q0=math.asin((c['base_half_span_mm']-c['shank_mm']/2-c['pad_mm']-c['cube_mm']/2)/c['link_mm'])
    feed=m.body_subtreemass[m.body('base').id]*9.81/60000
    touch=np.zeros(2); bias=np.zeros(2);log=[]; poses=[]
    bid=m.geom('block').id;table=m.geom('table').id
    pids=[m.geom('pad'+s).id for s in ['L','R']]
    gf=np.zeros(6)
    lost=0.;abort=None
    for i in range(round(6/dt)):
        t=i*dt
        z=c['lift_mm']*.001*(ramp((t-1.6)/1.)-ramp((t-3.6)/1.))
        approach=ramp((t-.1)/.75)
        if closed and .83<t<4.95:
            bias=np.clip(bias+.077*dt*(rate-touch),-.04,.047)
        if not closed:bias[:]=.012*approach
        d.ctrl[0]=z+feed
        d.ctrl[1:]=(q0*approach+bias)*(1-ramp((t-5)/.75))
        if 1.8<t<3.55:
            lost=lost+dt if min(touch)<.12 else 0.
            if lost>.035 and abort is None: abort=(t,d.ctrl[1:].copy())
        if abort: d.ctrl[1:]=abort[1]*(1-ramp((t-abort[0])/.32))
        mj.mj_step(m,d)
        touch+=(dt/.012)*(d.sensordata[:2]-touch)
        if save and i%round(.01/dt)==0: poses.append(d.qpos.copy())
        if i%round(.001/dt):continue
        ups=[0.,0.];support=other=0.
        for j,con in enumerate(d.contact):
            if bid not in (con.geom1,con.geom2):continue
            g=con.geom1 if con.geom2==bid else con.geom2
            mj.mj_contactForce(m,d,j,gf)
            if g in pids:
                ups[pids.index(g)]+=(1 if con.geom2==bid else -1)*np.dot(con.frame.reshape(3,3)[:,2],gf[:3])
            elif g==table: support+=gf[0]
            else: other+=gf[0]
        log.append([d.time,*d.sensordata,(d.qpos[-5]*1000-c['cube_mm']/2),d.qpos[-7]*1000,d.qpos[-6]*1000,d.qpos[0]*1000,d.qpos[1],d.qpos[4],*d.actuator_force[1:],math.degrees(d.qpos[1]+d.qpos[2]),math.degrees(d.qpos[4]+d.qpos[5]),*ups,support,other,*d.ctrl[1:]])
    A=np.asarray(log)
    if save:
        (ROOT/'models'/(save+'.xml')).write_text(xml)
        np.savez_compressed(OUT/(save+'.npz'),qpos=poses)
        np.savetxt(OUT/(save+'.csv'),A,fmt='%.9g',delimiter=',',header=COLUMNS,comments='')
    return A
def metrics(a,c):
    h=a[(a[:,0]>=2.8)&(a[:,0]<=3.55)]
    n=h[:,1:3]
    result=dict(lift_min_mm=h[:,3].min(),lift_mean_mm=h[:,3].mean(),drift_mm=np.ptp(h[:,3]),
        L_N=n[:,0].mean(),R_N=n[:,1].mean(),force_RMSE_N=np.mean((n-c['target_N'])**2)**.5,
        peak_N=a[:,1:3].max(),torque_Nm=abs(a[:,9:11]).max(),tilt_deg=abs(a[:,11:13]).max(),
        weight_error_N=abs(h[:,13:15].sum(1).mean()-c['mass_g']*.00981),release_mm=a[-1,3])
    result['success']=int(np.min(n)>.1 and h[:,3].min()>=c['lift_mm']*.9 and np.ptp(h[:,3])<1. and
        h[:,15:17].max()<.001 and abs(a[-1,3])<.5 and a[-1,1:3].max()<.01)
    return {k:round(float(v),7) if k!='success' else v for k,v in result.items()}
if __name__=='__main__':
    for closed in [True,False]:
        a=run(save='twin' if closed else 'open',closed=closed)
        print('feedback',closed,metrics(a,CFG))
        print(a[499::500,:16].round(4))
    run(dict(CFG,link_mm=42,shank_mm=6,pad_mm=3),save='light')
    run(dict(CFG,mass_g=300,mu=.4),save='slip')
    run(dict(CFG,mass_g=300,mu=.4,target_N=1.2*.3*9.81/.8),save='rescue')
