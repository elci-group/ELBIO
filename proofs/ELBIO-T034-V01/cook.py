import struct,math,hashlib,zlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;src=Path('/tmp/graham-wave3-root/native-bank.bin');raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='78db014ba58e863dbf8b9caaeb818d7262e341e5c8b268b58edf10ffe38c23c1'
magic,size,count,crc,nbytes,lo,hi=struct.unpack('<8sIIIIQQ',raw[:40]);assert (size,count)==(64,78) and zlib.crc32(raw[40:])==crc
p=bytearray(raw[40:]);roles={74:('bill art relief',.48,.012),75:('feather art relief',.69,.04),76:('foot art relief',.61,.025),77:('eye optical proxy',.19,.001)}
pages={}
for i,(name,r,a)in roles.items():
 t=bytearray()
 for y in range(64):
  for x in range(64):
   x0=x/64;y0=y/64;phase=2*math.pi*(13*x0+3*y0+.12*math.sin(8*math.pi*y0))
   t.extend([round(128+127*a*math.sin(phase)),round(128+127*a*.55*math.cos(2*math.pi*(8*x0-3*y0))),round(r*255),252])
 p[i*16384:(i+1)*16384]=t;pages[i]={'name':name,'roughness_art_proxy':r,'normal_amplitude_proxy':a,'sha256':hashlib.sha256(t).hexdigest()}
assert p[:74*16384]==raw[40:40+74*16384]
out=struct.pack('<8sIIIIQQ',magic,size,count,zlib.crc32(p),len(p),lo,hi)+p
(D/'mallard-isolated-texmat.bin').write_bytes(out);bad=bytearray(out);bad[-1]^=1;(D/'bad.bin').write_bytes(bad)
(D/'optics.json').write_text(json.dumps({'source_sha256':hashlib.sha256(raw).hexdigest(),'isolated_sha256':hashlib.sha256(out).hexdigest(),'roles':pages,'unchanged_pages':74},indent=2))
