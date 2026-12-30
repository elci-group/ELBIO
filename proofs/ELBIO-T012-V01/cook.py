"""Isolated TexMat microrelief for each ELBIO organ. Two finite-difference slopes, roughness and ambient occlusion. No inferred tissue chemistry."""
import struct,zlib,math,json,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent;k=2*math.pi
roles={71:('cane and longitudinal bark striae',.62,.08),72:('adaxial leaf fine vein-cell relief',.36,.075),73:('abaxial dense pubescence proxy',.66,.090),74:('petiolule calyx fibrous relief',.55,.06),75:('green drupelet cuticle',.27,.04),76:('red drupelet cuticle',.22,.03),77:('ripe glossy drupelet cuticle',.18,.02)}
def relief(id,u,v):
 s=math.sin;c=math.cos
 if id==71:return .72*c(k*(7*u+.13*s(k*v)))+.28*c(k*(17*u-v))
 if id==72:return .45*c(k*(5*u+3*v))+.33*c(k*(5*u-3*v))+.22*c(k*(13*u+11*v))
 if id==73:return .50*c(k*(11*u+9*v))+.50*c(k*(15*u-7*v))
 if id==74:return .65*c(k*(6*u+.08*s(k*v)))+.35*c(k*(12*u+2*v))
 if id==75:return .58*c(k*(4*u+3*v))+.42*c(k*(5*u-4*v))
 if id==76:return .65*c(k*(3*u+2*v))+.35*c(k*(5*u-4*v))
 return .65*c(k*(2*u+3*v))+.35*c(k*(4*u-3*v))
def bank():
 raw=(Path(os.environ.get('SOL_ROOT','/tmp/sol-merge-1515'))/'source-assets/native-bank.bin').read_bytes();magic,sz,count,crc,nb,lo,hi=struct.unpack('<8sIIIIQQ',raw[:40]);assert (sz,count)==(64,78) and zlib.crc32(raw[40:])==crc;data=bytearray(raw[40:]);qa={}
 for id,(pattern,rough,slope) in roles.items():
  tile=bytearray();h=.5/sz
  for y in range(sz):
   for x in range(sz):
    u=x/sz;v=y/sz;z=relief(id,u,v);dx=(relief(id,u+h,v)-relief(id,u-h,v))/(2*h*60);dy=(relief(id,u,v+h)-relief(id,u,v-h))/(2*h*60)
    tile.extend([round(128-127*slope*dx),round(128-127*slope*dy),round(255*(rough+.025*z)),round(251-6*max(0,-z))])
  data[id*16384:(id+1)*16384]=tile;qa[str(id)]={'sha256':hashlib.sha256(tile).hexdigest(),'surface':pattern,'rgba_ranges':[[min(tile[c::4]),max(tile[c::4])] for c in range(4)]}
 assert data[:71*16384]==raw[40:40+71*16384];out=struct.pack('<8sIIIIQQ',magic,sz,count,zlib.crc32(data),len(data),lo,hi)+data
 json.dump({'isolated_roles':qa,'unchanged_prior_pages':71,'source_sha256':hashlib.sha256(raw).hexdigest(),'output_sha256':hashlib.sha256(out).hexdigest(),'material_scope':'Role-specific periodic external relief, roughness and AO proxies. Bramble leaf sides have separate relief and roughness. No measured BRDF, transmission or histology.'},open(D/'bank-qa.json','w'),indent=2)
 return out
if __name__=='__main__':(D/'bramble-isolated-texmat.bin').write_bytes(bank())
