"""Small-strain elasticity of a bonded pad and clamped shank, N-mm-s.
C3D8, full Gauss integration, consistent mass. Reactions and mesh convergence exported.
"""
import itertools,csv,os
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh,splu
import meshio
from twin import ROOT,CFG,OUT
DST=ROOT/'fea'; DST.mkdir(exist_ok=True)
SIGNS=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
def element(h,E,nu,rho):
    G=E/(2*(1+nu)); lam=E*nu/((1+nu)*(1-2*nu))
    D=np.diag([2*G]*3+[G]*3);D[:3,:3]+=lam
    K=np.zeros((24,24));M=K.copy();stress=np.zeros((6,24));w=np.prod(h)/8
    for gp in SIGNS/np.sqrt(3):
        N=np.prod(1+SIGNS*gp,axis=1)/8
        dN=(N[:,None]*SIGNS/(1+SIGNS*gp)*2/h).T
        B=np.zeros((6,24))
        for i in range(3):B[i,i::3]=dN[i]
        for k,(i,j) in enumerate([(0,1),(1,2),(2,0)]):
            B[3+k,i::3]=dN[j];B[3+k,j::3]=dN[i]
        K+=B.T@D@B*w
        M+=np.kron(np.outer(N,N),np.eye(3))*rho*w
        stress+=D@B/8
    return K,M,stress
def analyze(tag,w,p,n,export):
    b=CFG['depth_mm']; h=CFG['pad_height_mm']
    mats=[(CFG['E_MPa'],CFG['nu'],2.7e-9),(5.,.45,1.1e-9)]
    log=np.loadtxt(OUT/('twin.csv' if tag=='base' else 'light.csv'),skiprows=1,delimiter=',')
    # Left jaw. Pick actual simultaneous loads maximizing the magnitude of the estimated root bending moment.
    k=np.argmax(abs(log[:,1]*37+log[:,13]*(w/2+p)))
    t,F,T=log[k,[0,1,13]]
    L=52;zs=[-L,-37-h/2,-37+h/2,0]
    def segments(a):return np.r_[np.concatenate([np.linspace(v,u,max(1,round((u-v)*n/8)),endpoint=False) for v,u in zip(a[:-1],a[1:])]),a[-1]]
    X=segments([-w/2,w/2,w/2+p]);Y=segments([-b/2,b/2]);Z=segments(zs)
    xyz=np.array(np.meshgrid(X,Y,Z,indexing='ij')).reshape(3,-1).T
    ij=np.arange(len(xyz)).reshape(len(X),len(Y),len(Z))
    cells=np.stack([ij[i:i+len(X)-1,j:j+len(Y)-1,l:l+len(Z)-1].ravel() for i,j,l in (SIGNS+1)//2],axis=1)
    q=xyz[cells].mean(1)
    cells=cells[(q[:,0]<w/2)|(abs(q[:,2]+37)<h/2)]
    ids,cells2=np.unique(cells,return_inverse=True);cells=cells2.reshape(-1,8)
    xyz=xyz[ids];q=xyz[cells].mean(1);mat=(q[:,0]>w/2).astype(int)
    fix=np.where(abs(xyz[:,2])<1e-8)[0]
    face=cells[np.isclose(xyz[cells[:,1],0],X[-1])][:,[1,2,6,5]]
    f=np.zeros_like(xyz)
    for nodes in face:
        a,b1,c,d=xyz[nodes];area=np.linalg.norm(np.cross(b1-a,d-a))
        f[nodes]+=np.array([-F,0,-T])*area/(4*b*h)
    assert np.allclose(f.sum(0),[-F,0,-T])
    def dofs(c):return (3*c[...,None]+np.arange(3)).reshape(len(c),-1)
    ds=dofs(cells)
    table,key=np.unique(np.c_[mat,xyz[cells[:,6]]-xyz[cells[:,0]]].round(9),axis=0,return_inverse=True)
    elements=[element(row[1:],*mats[int(row[0])]) for row in table]
    def matrix(j):
        vals=np.array([e[j] for e in elements])[key]
        rr=np.broadcast_to(ds[:,:,None],vals.shape);cc=np.broadcast_to(ds[:,None,:],vals.shape)
        return coo_matrix((vals.ravel(),(rr.ravel(),cc.ravel())),shape=(f.size,f.size)).tocsc()
    K=matrix(0)
    free=np.setdiff1d(np.arange(f.size),dofs(fix))
    A=K[free,:][:,free].tocsc()
    u=np.zeros(f.size);lu=splu(A);u[free]=lu.solve(f.ravel()[free]);del lu
    R=(K@u-f.ravel()).reshape(-1,3)[fix].sum(0)
    residual=np.linalg.norm(R+f.sum(0))
    stress=np.einsum('ijk,ik->ij',np.asarray([e[2] for e in elements])[key],u[ds])
    vm=np.sqrt(.5*((stress[:,:3]-np.roll(stress[:,:3],1,axis=1))**2).sum(1)+3*(stress[:,3:]**2).sum(1))
    U=u.reshape(-1,3);norm=np.linalg.norm(U,axis=1)
    result=dict(version=tag,mesh=n,time_s=t,Fn_N=F,Ft_N=T,nodes=len(xyz),elements=len(cells),force_residual_N=residual,
                tip_x_mm=abs(U[np.isclose(xyz[:,2],-L),0].mean()),pad_max_mm=norm.max(),
                metal_VM_max_MPa=vm[mat==0].max(),pad_VM_max_MPa=vm[mat==1].max(),avg_pressure_kPa=1000*F/(b*h),
                beam_root_MPa=6*(37*F+(w/2+p)*T)/(b*w*w),modal_1_Hz='',modal_2_Hz='',modal_3_Hz='')
    if export:
        M=matrix(1)[free,:][:,free]
        val,V=eigsh(A,k=3,M=M,sigma=0,which='LM',tol=1e-7)
        modes=np.zeros((f.size,3));modes[free]=V
        shapes={}
        for idx in range(3):
            result['modal_%d_Hz'%(idx+1)]=val[idx]**.5/(2*np.pi)
            shapes['mode_%i'%(idx+1)]=(modes[:,idx]/abs(modes[:,idx]).max()).reshape(-1,3)
        meshio.write_points_cells(DST/(tag+'.vtu'),xyz,[('hexahedron',cells)],point_data={'u_mm':U,**shapes},
            cell_data={'material':[mat],'VM_MPa':[vm],'stress_MPa':[stress]})
        np.savez_compressed(DST/(tag+'.npz'),xyz=xyz,cells=cells,u=U,vm=vm,mat=mat,stress=stress)
        with (DST/(tag+'.inp')).open('w') as fh:
            def wr(s):print(s,file=fh)
            wr('*Heading\nP2 clamped jaw, mm N tonne second\n*Node')
            for i,x in enumerate(xyz):wr('%d, %.10g, %.10g, %.10g'%(i+1,*x))
            for j,(E,nu,rho) in enumerate(mats):
                wr(f'*Element, type=C3D8, elset=part{j}')
                for i in np.where(mat==j)[0]:wr(', '.join(map(str,[i+1,*list(cells[i]+1)])))
                wr(f'*Material, name=mat{j}\n*Elastic\n{E}, {nu}\n*Density\n{rho}\n*Solid Section, elset=part{j}, material=mat{j}\n,')
            wr('*Nset, nset=fixed')
            for i in range(0,len(fix),12):wr(', '.join(map(str,fix[i:i+12]+1)))
            wr('*Boundary\nfixed,1,3\n*Step\n*Static\n1.,1.,1.e-6,1.\n*Cload')
            for i,j in zip(*np.nonzero(f)):wr(f'{i+1}, {j+1}, {f[i,j]:.12g}')
            wr('*Node File\nU,RF\n*El File\nS\n*End Step')
    return result
if __name__=='__main__':
    rows=[]
    for tag,w,p in [('base',CFG['shank_mm'],CFG['pad_mm']),('light',6,3)]:
        for n in [3,5,7]:
            row=analyze(tag,w,p,n,n==7); print(row,flush=True);rows.append(row)
    with (DST/'convergence.csv').open('w',newline='') as fh:
        writer=csv.DictWriter(fh,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
