import os,subprocess,hashlib,gzip,io,json,resource
from pathlib import Path
from PIL import Image
from cook import bank
P=Path(__file__).resolve().parent;resource.setrlimit(resource.RLIMIT_CORE,(0,0))
fd=os.memfd_create('leopard-moth-native-stream');r=subprocess.run(['blender','-b','-t','2','-P',str(P/'audit.py')],cwd=P,env=dict(os.environ,ELBIO_STREAM_FD=str(fd)),pass_fds=(fd,),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(P/'audit.log').write_bytes(r.stdout);assert (P/'audit.json').is_file()and os.fstat(fd).st_size>0
os.lseek(fd,0,0)
print('AUDIT_READY',flush=True)
# Hold fresh .blend-derived bytes in RAM while the exact uploaded duplicate master is offloaded.
import time
if os.getenv('ELBIO_UNUSED_WAIT')=='1':
 for _ in range(180):
  if (P/'native-ready').exists():break
  time.sleep(1)
 else:raise RuntimeError('Native proof timed out waiting for exact Library upload')
sol=Path(os.environ.get('SOL_ROOT','/tmp/sol-merge-1515'));subprocess.run(['sha256sum','--quiet','-c',str(P/'host-pins.sha256')],cwd=sol,check=True)
subprocess.run(['g++','-pipe','-std=c++17','-O2','-I'+str(sol/'merged'),'-I'+str(sol/'base'),'probe.cpp','-lz','-o','probe'],cwd=P,check=True)

def mem(name,b):f=os.memfd_create(name);os.write(f,b);os.lseek(f,0,0);return f
b=bank();bf=mem('leopard-moth-bank',b);env=dict(os.environ,TEEF_TEXMAT='1',TEEF_TEXMAT_BANK=f'/proc/self/fd/{bf}')
results={};onbytes={}
for mode in [0,1]:
 for rep in [0,1]:
  r=subprocess.run([str(P/'probe'),f'/proc/self/fd/{fd}',str(mode)],cwd=P,env=env,pass_fds=(fd,bf),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  (P/f'native-{mode}-{rep}.log').write_bytes(r.stdout);print(r.stdout.decode());assert r.returncode==0
  hs=[]
  for phase in ['on','off']:
   f=P/(phase+'.ppm.gz');raw=gzip.decompress(f.read_bytes());f.unlink();hs.append(hashlib.sha256(raw).hexdigest())
   if rep==0 and phase=='on':onbytes[mode]=raw
   if rep==0:Image.open(io.BytesIO(raw)).convert('RGB').save(P/f'native-{"whole" if mode==0 else "macro"}{"-off" if phase=="off" else ""}.jpg',quality=92)
  if rep==0:results[str(mode)]=hs
  else:assert results[str(mode)]==hs
# Same geometry, camera, Luminar ON. Substitute pristine historical bank only.
prior=(sol/'source-assets/native-bank.bin').read_bytes();pf=mem('prior-bank',prior);comparison={}
for mode in [0,1]:
 rr=subprocess.run([str(P/'probe'),f'/proc/self/fd/{fd}',str(mode)],cwd=P,env=dict(env,TEEF_TEXMAT_BANK=f'/proc/self/fd/{pf}'),pass_fds=(fd,pf),stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(P/f'prior-{mode}.log').write_bytes(rr.stdout);assert rr.returncode==0
 on=gzip.decompress((P/'on.ppm.gz').read_bytes());off=gzip.decompress((P/'off.ppm.gz').read_bytes());(P/'on.ppm.gz').unlink();(P/'off.ppm.gz').unlink()
 onh=hashlib.sha256(on).hexdigest();offh=hashlib.sha256(off).hexdigest();assert offh==results[str(mode)][1] and onh!=results[str(mode)][0]
 pix=lambda raw:raw.split(b'\n',3)[3];a=pix(on);bb=pix(onbytes[mode]);assert len(a)==len(bb);changed=sum(a[i:i+3]!=bb[i:i+3] for i in range(0,len(a),3));assert changed>100
 comparison[str(mode)]={'changed_rgb_pixels':changed,'previous_bank_on':onh,'previous_bank_off':offh,'revised_bank_on':results[str(mode)][0],'revised_bank_off':results[str(mode)][1]}
(P/'prior-bank-comparison.json').write_text(json.dumps(comparison,indent=2))
bad=bytearray(b);bad[-1]^=1;badfd=mem('bad-bank',bad)
rr=subprocess.run([str(P/'probe'),f'/proc/self/fd/{fd}','0'],cwd=P,env=dict(env,TEEF_TEXMAT_BANK=f'/proc/self/fd/{badfd}'),pass_fds=(fd,badfd),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(P/'bad.log').write_bytes(rr.stdout);assert rr.returncode!=0
(P/'native-raw-hashes.json').write_text(json.dumps(results,indent=2));print('EXACT REPEATS AND CORRUPT REJECTION')
