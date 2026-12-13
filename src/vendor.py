"""Fetch only the optional vendor extension from the upstream public commit."""
from pathlib import Path
import json,hashlib,sys,os,urllib.request
root=Path(__file__).resolve().parents[1]/'hand'
folder='linux' if sys.platform.startswith('linux') else ('win' if os.name=='nt' else None)
if folder is None:raise SystemExit('Vendor publishes Linux and Windows libraries only.')
base='https://raw.githubusercontent.com/DexRobot/dexrobot_mujoco/9ab142309aa2392d6923601064d3de8c58ba5ee3/dexrobot_mujoco/ts_sensor_lib/'
for name,checksum in json.loads((root/'vendor_hashes.json').read_text()).items():
    if name.split('/')[0]!=folder:continue
    path=root/'ts_sensor_lib'/name
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==checksum:continue
    data=urllib.request.urlopen(base+name,timeout=60).read()
    if hashlib.sha256(data).hexdigest()!=checksum:raise RuntimeError('SHA256 mismatch: '+name)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(data)
    print('Verified',name)
