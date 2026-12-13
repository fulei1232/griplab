"""Optional independent static check with CalculiX CCX in PATH."""
from pathlib import Path
import numpy as np,subprocess,tempfile,shutil,csv,os
root=Path(__file__).resolve().parents[1]/'fea'
def check(tag):
    u=np.load(root/(tag+'.npz'))['u']
    with tempfile.TemporaryDirectory() as work:
        shutil.copy(root/(tag+'.inp'),work)
        r=subprocess.run([os.getenv('CCX','ccx'),tag],cwd=work,capture_output=True,text=True,check=True)
        assert 'Job finished' in r.stdout
        frd=Path(work,tag+'.frd').read_text().split(' -4  DISP')[1].split(' -3\n')[0]
        v=np.array([[float(line[j:j+12]) for j in [13,25,37]] for line in frd.splitlines() if line.startswith(' -1')])
        assert u.shape==v.shape
        rel=np.linalg.norm(u-v)/np.linalg.norm(u)
        assert rel<1.e-4
        return [tag,len(u),np.linalg.norm(u,axis=1).max(),np.linalg.norm(v,axis=1).max(),rel]
if __name__=='__main__':
    rows=[check(t) for t in ['base','light']]
    print(rows)
    with (root/'ccx_check.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['design','nodes','python_max_mm','ccx_max_mm','relative_L2']);w.writerows(rows)
