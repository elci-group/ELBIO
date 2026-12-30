"""Prove deterministic rejection of incomplete / invalid-role geometry, not only the external bank CRC."""
import gzip,os,json,struct,subprocess,resource,hashlib
from pathlib import Path
from cook import bank
D=Path(__file__).resolve().parent;resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def mem(n,b=b''):
 fd=os.memfd_create(n);os.write(fd,b);os.lseek(fd,0,0);return fd
fd=mem('fresh-mesh');env=dict(os.environ,ELBIO_STREAM_FD=str(fd));p=subprocess.run(['blender','-b','-t','2','-P',str(D/'audit.py')],cwd=D,env=env,pass_fds=(fd,),stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert p.returncode==0;os.lseek(fd,0,0);raw=gzip.decompress(os.read(fd,os.fstat(fd).st_size));assert hashlib.sha256(raw).hexdigest()==json.loads((D/'audit.json').read_text())['native_stream_sha256']
bf=mem('legitimate-bank',bank());rows={}
for name,b in [('short-vertex-stream',raw[:-80]),('out-of-contract-role',raw[:12]+struct.pack('<I',9999)+raw[16:])]:
 infd=mem(name,gzip.compress(b,mtime=0));env=dict(os.environ,TEEF_TEXMAT='1',TEEF_TEXMAT_BANK='/proc/self/fd/'+str(bf));p=subprocess.run([str(D/'probe'),'/proc/self/fd/'+str(infd),'0'],cwd=D,env=env,pass_fds=(infd,bf),stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert p.returncode!=0;rows[name]={'rejected':True,'exit':p.returncode,'guard_message':p.stdout.decode(errors='replace')};os.close(infd)
prior=Path(os.environ.get('SOL_ROOT','/tmp/sol-merge-1515'))/'source-assets/native-bank.bin';h=hashlib.sha256(prior.read_bytes()).hexdigest();assert h==json.loads((D/'bank-qa.json').read_text())['source_sha256'];rows['historical-source-bank-sha256-after']=h
(D/'extra-guards.json').write_text(json.dumps(rows,indent=2))
