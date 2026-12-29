import numpy as np,json,hashlib,struct,zlib
from pathlib import Path
D=Path(__file__).resolve().parent;src=Path('/tmp/bmw-e82-1531/old/vehicle-texmat.bin');raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b17afa2c9147be3d3ef56c4937c7df39a036374683afdfcfaa98f758bb484056'
sz,n,crc,nbytes,lo,hi=struct.unpack('<IIIIQQ',raw[8:40]);assert(sz,n)==(64,85) and crc==zlib.crc32(raw[40:]);p=bytearray(raw[40:]);x,y=np.meshgrid(np.arange(64)/64,np.arange(64)/64)
roles={77:('Feather art relief',.72,.042,.99),80:('Lower-scaled-foot art proxy',.58,.023,.99)}
pages={}
for pg,(name,r,a,ao) in roles.items():
 # Directional coat relief art proxy, not measured keratin microstructure; preserve donor atlas in Blender.
 phase=2*np.pi*((13 if pg in (77,78,82,83)else 8)*x+(3 if pg in (77,78,82)else 5)*y+.12*np.sin(2*np.pi*4*y))
 nx=a*np.sin(phase);ny=a*.55*np.cos(2*np.pi*(8*x-3*y)+.15*np.sin(phase))
 t=np.stack([128+127*nx,128+127*ny,np.full_like(x,r*255),np.full_like(x,ao*255)],axis=2).round().clip(0,255).astype('uint8').tobytes();p[pg*16384:(pg+1)*16384]=t;pages[str(pg)]={'name':name,'roughness_proxy':r,'normal_amplitude_proxy':a,'ao_proxy':ao,'sha256':hashlib.sha256(t).hexdigest()}
out=struct.pack('<8sIIIIQQ',b'TXMAT1\0\0',64,85,zlib.crc32(p),len(p),lo,hi)+p;(D/'robin-isolated-texmat.bin').write_bytes(out);bad=bytearray(out);bad[-1]^=1;(D/'robin-bad-crc.bin').write_bytes(bad);(D/'optics.json').write_text(json.dumps({'isolated_bank_sha256':hashlib.sha256(out).hexdigest(),'source_bank_sha256':hashlib.sha256(raw).hexdigest(),'pages':pages,'scope':'Isolated native art approximation of feather/foot optics; not measured fox optical constants, source bank unmodified; packed source PBR texture retained in Blender.'},indent=2));assert src.read_bytes()==raw
