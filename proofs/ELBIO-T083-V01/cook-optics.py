import numpy as np,json,hashlib,struct,zlib
from pathlib import Path
D=Path(__file__).resolve().parent;src=Path('/tmp/bmw-e82-1531/old/vehicle-texmat.bin');raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b17afa2c9147be3d3ef56c4937c7df39a036374683afdfcfaa98f758bb484056'
sz,n,crc,nbytes,lo,hi=struct.unpack('<IIIIQQ',raw[8:40]);assert(sz,n)==(64,85) and crc==zlib.crc32(raw[40:])
p=bytearray(raw[40:]);x,y=np.meshgrid(np.arange(64)/64,np.arange(64)/64)
names={77:('honeybee head/thorax cuticle',.52,.015,.99),78:('honeybee segmental abdomen cuticle',.47,.021,.99),79:('honeybee compound-eye lens visual proxy',.19,.013,1.),80:('honeybee articulated appendage cuticle',.45,.026,.99),81:('honeybee wing membrane proxy/opaque native control only',.21,.007,1.),82:('honeybee rooted setae proxy',.70,.027,.97),83:('honeybee antennal cuticle',.49,.015,.99)}
pages={}
for pg,(label,r,a,ao) in names.items():
 if pg==79: ph=2*np.pi*(8*x+4*y);nx=a*np.sin(ph);ny=a*np.sin(2*np.pi*(8*x-4*y))
 elif pg==82:ph=2*np.pi*(4*x+20*y+.23*np.sin(2*np.pi*x));nx=a*np.cos(ph);ny=a*.6*np.sin(ph)
 elif pg==81:nx=a*np.sin(2*np.pi*4*x);ny=a*np.cos(2*np.pi*4*y)
 else:ph=2*np.pi*(9*x+5*y+.13*np.sin(2*np.pi*3*y));nx=a*np.sin(ph);ny=a*np.cos(2*np.pi*(5*x-9*y))
 t=np.stack([128+127*nx,128+127*ny,np.full_like(x,r*255),np.full_like(x,ao*255)],axis=2).round().clip(0,255).astype('uint8').tobytes()
 p[pg*16384:(pg+1)*16384]=t;pages[str(pg)]={'name':label,'sha256':hashlib.sha256(t).hexdigest(),'roughness_proxy':r,'normal_amplitude_proxy':a,'ao_proxy':ao}
out=struct.pack('<8sIIIIQQ',b'TXMAT1\0\0',64,85,zlib.crc32(p),len(p),lo,hi)+p;(D/'bee-isolated-texmat.bin').write_bytes(out);bad=bytearray(out);bad[-1]^=1;(D/'bee-crc-bad.bin').write_bytes(bad)
(D/'bee-optics.json').write_text(json.dumps({'isolated_bank_sha256':hashlib.sha256(out).hexdigest(),'source_bank_sha256':hashlib.sha256(raw).hexdigest(),'pages':pages,'scope':'Authored visual hypotheses only, no physical optical metrology, transparent wing material in Blender omitted from native opaque proof; isolated bank never replaces existing'},indent=2));assert src.read_bytes()==raw
