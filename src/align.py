"""Solve a pre-grasp for the manufacturer collision model. No forces or poses are injected during the grasp."""
from pathlib import Path
import numpy as np
import mujoco as mj
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[1]

def solve():
    m=mj.MjModel.from_xml_path(str(ROOT/'hand/scenes/pinch.xml'))
    d=mj.MjData(m)
    ref=np.array([-.16,-.05,-.30,0.,0.,0.,1.25,.25,.25,.25,.04,1.15,.3,.3])
    print([m.joint(i).name for i in range(14)])
    def err(q,show=False):
        d.qpos[:14]=q
        mj.mj_forward(m,d)
        v=[]
        for i,s in [(1,-1),(2,1)]:
            g=d.geom('col_r_f_link%d_4'%i)
            a=g.xmat.reshape(3,3)[:,2]*m.geom(g.id).size[1]
            end,start=g.xpos-a,g.xpos+a
            site=d.site('site_r_f_link%d_pad'%i)
            n=site.xmat.reshape(3,3)[:,1]
            v.extend((end-[s*.0345,0,.785])*1000)
            v.extend([(start[0]*s-.040)*220,(start[1]-.0)*75])
            v.extend((n-[-s,0,0])*1.8)
            if show: print('start end',start,end, 'normal',n,'pad',site.xpos)
        v.extend((q-ref)*[4,4,4,1.6,1.6,1.6,.6,.5,.5,.5,.5,.6,.5,.5])
        return v
    lo,hi=m.jnt_range[:14].T
    lo,hi=lo.copy(),hi.copy();lo[7]=.12; hi[11]=1.18
    fit=least_squares(err,ref,bounds=(lo+.0001,hi-.0001),ftol=1e-11,max_nfev=300)
    err(fit.x,True)
    print('solved',fit.x)
    np.savetxt(ROOT/'hand/aligned_rad_m.txt',fit.x,fmt='%.12g')
if __name__=='__main__': solve()
