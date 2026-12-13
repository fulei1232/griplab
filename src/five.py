"""DexHand021: reference trajectory, article protocol reconstruction, aligned pinch."""
import sys, os, argparse, json
from pathlib import Path
import numpy as np
import mujoco as mj
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'
def ramp(t,a,b):
    u=np.clip((t-a)/(b-a),0,1)
    return u*u*(3.-2.*u)

def run(mode,ts=False):
    m=mj.MjModel.from_xml_path(str(ROOT/('hand/scenes/pads.xml' if mode=='pads' else 'hand/scenes/pinch.xml')))
    d=mj.MjData(m)
    ctl=m.actuator_trnid[:,0]
    assert np.array_equal(np.sort(ctl),np.arange(26))
    orig=np.array([-.16,-.05,-.30,0,0,0,1.25,.25,.25,.25,0,1.15,.3,.3])
    target=np.zeros(26)
    target[:14]=orig
    cube=m.body('box').id
    cg=m.geom('cube').id
    mask=np.zeros(m.ngeom,dtype=int)
    for i in (1,2):
        for j in (2,3,4): mask[m.geom('col_r_f_link%d_%d'%(i,j)).id]=i
        if mode=='pads':
            for j in range(1,8): mask[m.geom('zone%d_%d'%(i,j)).id]=i
    if mode!='demo':
        m.geom_size[cg]=.025
        m.body_mass[cube]=.2
        m.body_inertia[cube]=.2*.05**2/6
        mj.mj_setConst(m,d)
        if mode in ('aligned','pads'):
            target[:14]=np.loadtxt(ROOT/'hand/aligned_rad_m.txt')
            # Wider virtual detection zones on both terminal links; collision geometry unchanged.
            for i in (1,2): m.site('site_r_f_link%d_pad'%i).size[:]=[.010,.004,.007]
            m.opt.cone=mj.mjtCone.mjCONE_ELLIPTIC
            m.opt.impratio=20
            m.geom_solref[:]=[.006,1.]
            m.geom_solimp[:,:3]=[.93,.995,.003]
            m.geom_friction[:]=[1.5,.003,.0001]
            m.geom_condim[:]=4
            m.opt.noslip_iterations=2
            m.dof_armature[6:26]=.001
        d.qpos[:26]=target
        mj.mj_forward(m,d)
        mid=(d.site('site_r_f_link1_pad').xpos+d.site('site_r_f_link2_pad').xpos)/2
        d.qpos[26:29]=[0,0,.785] if mode in ('aligned','pads') else [mid[0],mid[1],.785]
        if mode in ('aligned','pads'): d.qpos[[7,11]]-=.070
    mj.mj_forward(m,d)
    x0=d.qpos[26:29].copy()
    comp=d.qfrc_bias[:26].copy()/np.r_[np.full(6,10000.),np.full(20,1000.)]
    duration={'demo':8.5,'article':13.,'aligned':6.,'pads':6.}[mode]
    delta=np.zeros(2); filt=np.zeros(2)
    force=np.zeros(6); log=[]; poses=[]; senses=[]
    for k in range(round(duration/m.opt.timestep)):
        t=k*.001
        if mode=='demo':
            q=target*min(t/2,1.)
            q[[7,8,9,11,12,13]]+=.1*min(1,max(0,(t-3)/2),max(0,(8.5-t)/2))
        elif mode=='article':
            q=target.copy()
            if 1<=t<3: delta=np.minimum(.1, delta+.000020*np.maximum(0,2.5-filt))
            q[7:10]+=delta[0];q[11:14]+=delta[1]
            q[2]+=.002*(ramp(t,6,9)-ramp(t,9,12))
        else:
            q=target+comp
            if .7<=t<5:
                delta=np.clip(delta+.000005*(2.5-filt),-.008,.018)
            q[[7,11]]+=-.070*(1-ramp(t,.1,.75)+ramp(t,5,5.8))+delta*(1-ramp(t,5,5.8))
            q[2]+=.04*(ramp(t,1.6,2.6)-ramp(t,3.6,4.6))
        d.ctrl[:]=q[ctl]
        mj.mj_step(m,d)
        force_sum=np.zeros((2,3)); normal=np.zeros(2)
        for idx,con in enumerate(d.contact):
            if cg not in (con.geom1,con.geom2):continue
            finger=mask[con.geom2 if con.geom1==cg else con.geom1]-1
            if finger<0: continue
            mj.mj_contactForce(m,d,idx,force)
            normal[finger]+=force[0]
            force_sum[finger]+=(1 if con.geom2==cg else -1)*(con.frame.reshape(3,3).T@force[:3])
        net=np.linalg.norm(force_sum,axis=1)
        touch=d.sensordata[:2].copy()
        filt+=.08*((normal if mode=='pads' else touch if mode in ('aligned','pads') else net)-filt)
        log.append([d.time,*net,*touch,*normal,*((d.qpos[26:29]-x0)*1000),*d.qpos[26:29],*delta,*d.qpos[[7,11]]])
        if ts and k%5==0:
            raw=d.sensordata[10:].reshape(5,11)
            ang=np.deg2rad(raw[:,3])
            senses.append([d.time,*raw.flatten(),*np.column_stack((raw[:,2]*np.cos(ang),raw[:,2]*np.sin(ang),raw[:,1])).flatten()])
        if k%10==0: poses.append(d.qpos.copy())
    A=np.asarray(log)
    name='five_'+mode
    if ts:
        labels=['f%d_'%i +s for i in range(1,6) for s in ['prox','normal_N','tangent_N','angle_deg']+['C%d'%j for j in range(1,8)]]
        labels+=['f%d_'%i +s for i in range(1,6) for s in ['Fx_N','Fy_N','Fz_N']]
        np.savetxt(OUT/(name+'_TS.csv'),senses,fmt='%.8g',delimiter=',',header='t_s,'+','.join(labels),comments='')
        print('TS normal peaks',np.max(np.array(senses)[:,[2,13]],axis=0))
    else:
        np.savetxt(OUT/(name+'.csv'),A,fmt='%.8g',delimiter=',',header='t_s,thumb_net_N,index_net_N,thumb_touch_N,index_touch_N,thumb_n_N,index_n_N,dx_mm,dy_mm,dz_mm,x_m,y_m,z_m,thumb_bias_rad,index_bias_rad,thumb_q2_rad,index_q2_rad',comments='')
        np.savez_compressed(OUT/(name+'.npz'),qpos=poses)
    print(mode,'max net/touch, max displacement xyz, end',A[:,1:5].max(axis=0),abs(A[:,7:10]).max(axis=0),A[-1,7:10])
    print(A[499::500,:10].round(3))
    return A
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=['all','demo','article','aligned','pads'],nargs='?',default='all')
    ap.add_argument('--ts',action='store_true',help='Use vendor module only in a separate CPython 3.8 process.')
    args=ap.parse_args()
    if args.ts:
        if sys.version_info[:2]!=(3,8) or mj.__version__!='3.2.3':raise SystemExit('Plugin needs Python 3.8 and MuJoCo 3.2.3')
        sys.path.insert(0,str(ROOT/'hand/ts_sensor_lib'/('win' if os.name=='nt' else 'linux')))
        import TSensor
        TSensor.register_sensor_callback()
    for mode in (['demo','article','aligned','pads'] if args.mode=='all' else [args.mode]):run(mode,args.ts)
