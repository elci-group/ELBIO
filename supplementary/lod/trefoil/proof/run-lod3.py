import os,subprocess,hashlib,gzip,io,json,resource,re,sys
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'lod0'))
from cook import bank
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
sol=Path('/tmp/sol-merge-1515')
subprocess.run(['sha256sum','--quiet','-c',str(P/'lod0/host-pins.sha256')],cwd=sol,check=True)
bnk=bank()
def mem(name,b):
 f=os.memfd_create(name);os.write(f,b);os.lseek(f,0,0);return f
bf=mem('trefoil-bank',bnk);env=dict(os.environ,TEEF_TEXMAT='1',TEEF_TEXMAT_BANK=f'/proc/self/fd/{bf}')
data=json.loads((P/'native-results.json').read_text())
for lod in [3]:
 D=P/f'lod{lod}'
 fd=os.memfd_create(f'trefoil-lod{lod}')
 p=subprocess.run(['blender','-b','-t','2','-P',str(D/'audit.py')],cwd=D,env=dict(os.environ,ELBIO_STREAM_FD=str(fd)),pass_fds=(fd,),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (D/'audit.log').write_bytes(p.stdout);assert p.returncode==0 and (D/'audit.json').exists() and os.fstat(fd).st_size>0,p.stdout.decode()
 os.lseek(fd,0,0);print('AUDIT',lod,os.fstat(fd).st_size,flush=True);data[str(lod)]={}
 for mode in range(3):
  res=[]
  for rep in range(3):
   p=subprocess.run([str(P/'lod-probe'),f'/proc/self/fd/{fd}',str(mode)],cwd=D,env=env,pass_fds=(fd,bf),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
   log=p.stdout.decode();assert p.returncode==0,log
   (D/f'native-{mode}-{rep}.log').write_text(log)
   hs={}
   for phase in ('on','off'):
    q=D/f'{phase}.ppm.gz';raw=gzip.decompress(q.read_bytes());q.unlink();hs[phase]=hashlib.sha256(raw).hexdigest()
    if rep==0:Image.open(io.BytesIO(raw)).convert('RGB').save(D/f'{mode}-{phase}.png')
   assert rep==0 or hs==res[0]['hashes'],(lod,mode,rep)
   nums=re.findall(r'Luminar=(\d) triangles=(\d+) submitted=(\d+) visible=(\d+) changed=(\d+) samples=(\d+) ms=([\d.]+)',log)
   vals=[dict(zip(('enabled','triangles','submitted','visible','changed','samples'),map(int,x[:6])),ms=float(x[6])) for x in nums]
   assert len(vals)==2
   res.append(dict(hashes=hs,metrics=vals))
  data[str(lod)][str(mode)]=res
  print('LOD',lod,'MODE',mode,res[0]['metrics'],flush=True)
 # corroborate corrupt bank fail closed on each level; no logs omitted from proof
 bad=bytearray(bnk);bad[-1]^=1;badfd=mem('bad-bank',bad)
 rr=subprocess.run([str(P/'lod-probe'),f'/proc/self/fd/{fd}','0'],cwd=D,env=dict(env,TEEF_TEXMAT_BANK=f'/proc/self/fd/{badfd}'),pass_fds=(fd,badfd),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (D/'bad.log').write_bytes(rr.stdout);assert rr.returncode!=0
 os.close(fd);os.close(badfd)
(P/'native-results.json').write_text(json.dumps(data,indent=2))
