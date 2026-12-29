import struct,zlib,math,json,hashlib
from pathlib import Path
D=Path('/tmp/elbio-wave17');src=Path('/tmp/elbio-wave13/field-maple-isolated-texmat.bin');raw=src.read_bytes();magic,sz,count,crc,nb,lo,hi=struct.unpack('<8sIIIIQQ',raw[:40]);assert (sz,count)==(64,78) and zlib.crc32(raw[40:])==crc
# Only these test-local textures. Native prior pages unchanged outside isolated overrides.
roles={71:(.42,.036),72:(.36,.022),73:(.39,.025),74:(.49,.05),75:(.53,.08),76:(.50,.05),77:(.65,.15)};data=bytearray(raw[40:]);qa={}
for id,(rough,bump) in roles.items():
 t=bytearray()
 for y in range(sz):
  for x in range(sz):
   u=x/sz;v=y/sz
   # restrained periodic detail in normal xy, roughness and AO; no image projection.
   dx=math.sin(2*math.pi*(5*u+3*v))*0.55+math.sin(2*math.pi*(13*u-7*v))*.45;dy=math.cos(2*math.pi*(3*u-8*v))*.55+math.cos(2*math.pi*(9*u+11*v))*.45
   if id in (73,74):dy=.4*dy+.6*math.sin(2*math.pi*(v+u*.5));dx*=.65
   t.extend([round(128+127*bump*dx),round(128+127*bump*dy),round(255*rough),round(253-5*abs(dx*dy))])
 data[id*16384:(id+1)*16384]=t;qa[str(id)]=hashlib.sha256(t).hexdigest()
assert data[:71*16384]==raw[40:40+71*16384];out=struct.pack('<8sIIIIQQ',magic,sz,count,zlib.crc32(data),len(data),lo,hi)+data;(D/'pondweed-texmat.bin').write_bytes(out)
json.dump({'isolated_roles':qa,'unchanged_original_pages':71,'source_sha256':hashlib.sha256(raw).hexdigest(),'output_sha256':hashlib.sha256(out).hexdigest(),'material_scope':'optical proxy; not BRDF measured from living sample'},open(D/'bank-qa.json','w'),indent=2)
# one intentionally broken bank to prove failure
bad=bytearray(out);bad[-1]^=1;(D/'bad.bin').write_bytes(bad)
