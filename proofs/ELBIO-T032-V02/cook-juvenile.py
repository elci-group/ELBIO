from pathlib import Path
import struct,zlib,hashlib,json,math,os,numpy as np
P=Path(__file__).resolve().parent; src=Path(os.environ.get('TEEF_ELBIO_SOURCE_BANK','/tmp/bmw-e82-1531/old/vehicle-texmat.bin'));b=src.read_bytes();assert hashlib.sha256(b).hexdigest()=='b17afa2c9147be3d3ef56c4937c7df39a036374683afdfcfaa98f758bb484056'
sz,n,crc,bytesN,lo,hi=struct.unpack('<IIIIQQ',b[8:40]);assert sz==64 and n==85 and zlib.crc32(b[40:])==crc
A=bytearray(b[40:]);Y,X=np.mgrid[0:64,0:64];rng=np.random.default_rng(3202)
roles={77:('juvenile grey-brown contour plumage',.76,.065,.095,.98),78:('juvenile olive-brown mantle/coverts',.71,.075,.115,.97),79:('juvenile retained primary/rectrix vanes',.67,.055,.095,.98),80:('ivory juvenile undertail coverts',.77,.055,.085,.98),81:('dull green-brown bill keratin',.45,.025,.035,.99),82:('olive juvenile tarsal scutes',.63,.065,.09,.97),83:('dark horn claw',.44,.022,.032,.99),84:('grey-brown eye and lid',.20,.004,.004,1.)}
receipt={}
for p,(name,r,ax,ay,ao) in roles.items():
 # Authored periodic micro-geometry proxy, not measured optical coefficients. Tile is periodic.
 if p in (77,78,79,80):
  groove=2*np.pi*(6*Y/64+2*X/64+.45*np.sin(2*np.pi*X/64));nx=ax*np.cos(groove)*np.sin(2*np.pi*X/64);ny=ay*np.sin(groove)
 elif p==82:
  nx=ax*np.sin(2*np.pi*X/16)*np.cos(2*np.pi*Y/16);ny=ay*np.sin(2*np.pi*Y/16)
 else:
  nx=ax*np.sin(2*np.pi*X/32);ny=ay*np.sin(2*np.pi*Y/32)
 arr=np.stack([128+127*nx,128+127*ny,np.full_like(X,255*r,dtype=float),np.full_like(X,255*ao,dtype=float)],axis=-1).round().clip(0,255).astype('uint8')
 tile=arr.tobytes();A[p*16384:(p+1)*16384]=tile
 receipt[str(p)]={'name':name,'roughness_estimated':r,'normal_proxy_amplitude':[ax,ay],'AO_assumed':ao,'sha256':hashlib.sha256(tile).hexdigest()}
out=struct.pack('<8sIIIIQQ',b'TXMAT1\0\0',64,n,zlib.crc32(A),len(A),lo,hi)+A
(P/'juvenile-isolated-texmat.bin').write_bytes(out);q=bytearray(out);q[-1]^=1;(P/'juvenile-reject-crc.bin').write_bytes(q)
(P/'juvenile-texmat.json').write_text(json.dumps({'source_bank_sha256':hashlib.sha256(b).hexdigest(),'isolated_bank_sha256':hashlib.sha256(out).hexdigest(),'pages':receipt,'scope':'Illustrative optical micro-patterns for isolated art proof; not measured barbule/keratin optics or production-bank replacements'},indent=2))
assert src.read_bytes()==b
