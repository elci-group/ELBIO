import numpy as np,json,hashlib,struct,zlib
from pathlib import Path
D=Path(__file__).resolve().parent;src=Path('/tmp/bmw-e82-1531/old/vehicle-texmat.bin');raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b17afa2c9147be3d3ef56c4937c7df39a036374683afdfcfaa98f758bb484056'
sz,n,crc,nbytes,lo,hi=struct.unpack('<IIIIQQ',raw[8:40]);assert(sz,n)==(64,85) and crc==zlib.crc32(raw[40:]);p=bytearray(raw[40:]);x,y=np.meshgrid(np.arange(64)/64,np.arange(64)/64)
names={77:('tortoiseshell dorsal overlapping scales',.73,.049,.99),78:('tortoiseshell ventral scales',.79,.058,.99),79:('wing edge and fringe',.83,.032,.99),80:('body chitin and dense scale field',.66,.048,.98),81:('compound eye visual proxy',.29,.016,1.),82:('antennae and segmented cuticle',.50,.027,.99),83:('fine setae',.84,.04,.97)}
pages={}
for pg,(label,r,a,ao) in names.items():
 ph=2*np.pi*((10 if pg in (77,78)else 6)*x+(6 if pg in(77,78)else 11)*y+.11*np.sin(2*np.pi*4*x));nx=a*np.sin(ph);ny=a*.8*np.cos(2*np.pi*(6*x-8*y))
 t=np.stack([128+127*nx,128+127*ny,np.full_like(x,r*255),np.full_like(x,ao*255)],axis=2).round().clip(0,255).astype('uint8').tobytes();p[pg*16384:(pg+1)*16384]=t;pages[str(pg)]={'name':label,'roughness_proxy':r,'normal_amplitude_proxy':a,'ao_proxy':ao,'sha256':hashlib.sha256(t).hexdigest()}
out=struct.pack('<8sIIIIQQ',b'TXMAT1\0\0',64,85,zlib.crc32(p),len(p),lo,hi)+p;(D/'wing-isolated-texmat.bin').write_bytes(out);bad=bytearray(out);bad[-1]^=1;(D/'wing-bad-crc.bin').write_bytes(bad);(D/'optics.json').write_text(json.dumps({'isolated_bank_sha256':hashlib.sha256(out).hexdigest(),'source_bank_sha256':hashlib.sha256(raw).hexdigest(),'pages':pages,'scope':'Isolated art approximation of scales/cuticle/eye/setae, not measured photometric or thin-film optics, prior bank untouched.'},indent=2));assert src.read_bytes()==raw
