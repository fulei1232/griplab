"""Frictionless unilateral compression, bonded elastomer pad. Linear material, changing contact set."""
import numpy as np,csv
from scipy.sparse import coo_matrix,bmat,csc_matrix
from scipy.sparse.linalg import spsolve
from elastic import element,SIGNS,CFG,OUT,DST
def solve(tag,p,F,radius):
    # x across pad, y along height, z through thickness. z=0 bonded to rigid support.
    b,h=CFG['depth_mm'],CFG['pad_height_mm']
    n=[18,28,4];a=np.array([b,h,p])/n
    xyzt=np.array(np.meshgrid(np.linspace(-b/2,b/2,n[0]+1),np.linspace(-h/2,h/2,n[1]+1),np.linspace(0,p,n[2]+1),indexing='ij')).reshape(3,-1).T
    ids=np.arange(len(xyzt)).reshape(*(np.array(n)+1))
    cells=np.stack([ids[i:i+n[0],j:j+n[1],k:k+n[2]].ravel() for i,j,k in (SIGNS+1)//2],axis=1)
    nodes=ids[:,:,-1].ravel()
    area=np.ones(len(nodes))*a[0]*a[1]
    area[np.isclose(abs(xyzt[nodes,0]),b/2)]*=.5
    area[np.isclose(abs(xyzt[nodes,1]),h/2)]*=.5
    assert abs(area.sum()-b*h)<1e-9
    gap=np.zeros(len(nodes)) if not radius else radius-np.sqrt(radius**2-xyzt[nodes,0]**2)
    d=(3*cells[:,:,None]+np.arange(3)).reshape(-1,24)
    ke=element(a,5.,.45,1.1e-9)[0]
    K=coo_matrix((np.tile(ke.ravel(),len(d)),(np.repeat(d,24,axis=1).ravel(),np.tile(d,(1,24)).ravel())),shape=(xyzt.size,xyzt.size)).tocsc()
    free=np.where(np.repeat(xyzt[:,2]>0,3))[0]
    K=K[free,:][:,free].tocsc(); iz=np.searchsorted(free,3*nodes+2)
    active=gap<.015
    # Unknown positive indentation and nodal normal forces, complementarity active set.
    for it in range(24):
        ind=np.where(active)[0];l=len(ind)
        S=coo_matrix((np.ones(l),(np.arange(l),iz[ind])),shape=(l,len(free))).tocsc()
        z=csc_matrix(np.ones((l,1)))
        system=bmat([[K,S.T,None],[S,None,z],[None,z.T,None]],format='csc')
        sol=spsolve(system,np.r_[np.zeros(len(free)),gap[ind],F])
        uz=sol[iz];indent=sol[-1];load=np.zeros(len(nodes));load[ind]=sol[-l-1:-1]
        sep=gap-indent-uz
        new=(active&(load>-1e-9)) | (sep<-1e-9)
        if np.all(new==active):break
        active=new
    assert (sep>=-1e-8).all() and min(load)>-1e-8 and abs(sum(load)-F)<1e-7
    pressure=1000*load/area
    name=tag+('_flat' if not radius else '_R%d'%radius)
    np.savetxt(DST/(name+'.csv'),np.column_stack((xyzt[nodes,:2],uz,sep,load,area,pressure)),delimiter=',',header='x_mm,y_mm,uz_mm,gap_mm,force_N,area_mm2,p_kPa',comments='',fmt='%.9g')
    return dict(name=name,Fn_N=F,indent_mm=indent,active_area_mm2=area[active].sum(),average_kPa=1000*F/area[active].sum(),peak_node_kPa=max(pressure))
if __name__=='__main__':
    rows=[]
    for tag,p in [('base',CFG['pad_mm']),('light',3)]:
        a=np.loadtxt(OUT/('twin.csv' if tag=='base' else 'light.csv'),skiprows=1,delimiter=',')
        for r in [0,45]:
            row=solve(tag,p,a[2800:3550,1].mean(),r)
            print(row,flush=True);rows.append(row)
    with (DST/'pad_comparison.csv').open('w',newline='') as f:
        dw=csv.DictWriter(f,rows[0]);dw.writeheader();dw.writerows(rows)
