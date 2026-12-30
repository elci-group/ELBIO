"""Isolated TexMat microrelief for each ELBIO organ. Two finite-difference slopes, roughness and ambient occlusion. No inferred tissue chemistry."""
import struct,zlib,math,json,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent;k=2*math.pi
roles={71:('axial cuticle ridges',.56,.055),72:('leaf adaxial wax and fine oblique veinlets',.54,.044),73:('raised vein and stipule fibres',.62,.060),74:('calyx longitudinal grooves',.58,.047),75:('gently fanned banner cuticle',.46,.038),76:('wing and keel longitudinal silk',.49,.028),77:('dry optical matrix: more matte corrugated surface',.75,.065)}
def relief(id,u,v):
 s=math.sin;c=math.cos
 if id==71:return .55*c(k*(5*u+.10*s(k*v)))+.25*c(k*(11*u+v))+.20*s(k*(7*u+3*v))
 if id==72:return .39*c(k*(4*v+.20*s(k*2*u)))+.29*c(k*(5*u+8*v))+.19*c(k*(5*u-8*v))+.13*s(k*(13*u+5*v))
 if id==73:return .66*c(k*(6*v+.14*s(k*u)))+.22*c(k*(13*v-2*u))+.12*c(k*(u+5*v))
 if id==74:return .65*c(k*(5*v+.12*s(k*2*u)))+.25*c(k*(9*v-1*u))+.10*c(k*(5*u+5*v))
 if id==75:return .71*c(k*(7*v+.25*s(k*(2*u-v))))+.18*c(k*(11*v-u))+.11*s(k*(4*u+6*v))
 if id==76:return .67*s(k*(9*v+.16*c(k*u)))+.18*c(k*(14*v+2*u))+.15*s(k*(2*u+v))
 return .42*c(k*(5*v+.35*s(k*3*u)))+.25*c(k*(7*v-3*u))+.19*c(k*(8*u+3*v))+.14*s(k*(11*u-4*v))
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
 json.dump({'isolated_roles':qa,'unchanged_prior_pages':71,'source_sha256':hashlib.sha256(raw).hexdigest(),'output_sha256':hashlib.sha256(out).hexdigest(),'material_scope':'Role-specific periodic external relief, roughness and AO proxies. Root and spent corolla use same dry-role relief but distinct painted base values. No measured BRDF, transmission or histology.'},open(D/'bank-qa.json','w'),indent=2)
 return out
if __name__=='__main__':(D/'lesser-isolated-texmat.bin').write_bytes(bank())
