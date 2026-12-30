"""Isolated TexMat microrelief for each ELBIO organ. Two finite-difference slopes, roughness and ambient occlusion. No inferred tissue chemistry."""
import struct,zlib,math,json,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent;k=2*math.pi
roles={71:('slender culm and branching longitudinal striae',.48,.075),72:('fine folded blade adaxial parallel corrugation',.52,.08),73:('glaucous rounded outer blade',.39,.035),74:('dry red basal sheath fibrous texture',.65,.12),75:('lemma rounded purple-suffused fibre relief',.49,.062),76:('unequal glume and pale valve membrane',.52,.066),77:('tiny awn axial fibres',.48,.05)}
def relief(id,u,v):
 s=math.sin;c=math.cos
 if id==71:return .78*c(k*(6*u+.07*s(k*v)))+.22*c(k*(12*u+v))
 if id==72:return .7*c(k*(12*u+.04*s(k*v)))+.20*c(k*19*u)+.10*c(k*(13*u+2*v))
 if id==73:return .65*c(k*(3*u+.04*s(k*v)))+.35*c(k*(7*u+v))
 if id==74:return .58*c(k*(9*u+.12*s(k*v)))+.42*c(k*(17*u-v))
 if id==75:return .65*c(k*(5*v+.24*s(k*u)))+.35*c(k*(9*v+.04*s(k*u)))
 if id==76:return .7*c(k*(3*v+.08*s(k*u)))+.30*c(k*(10*v+.12*s(k*u)))
 return .74*c(k*(5*u+.05*s(k*v)))+.26*c(k*(13*u+.11*s(k*v)))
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
 json.dump({'isolated_roles':qa,'unchanged_prior_pages':71,'source_sha256':hashlib.sha256(raw).hexdigest(),'output_sha256':hashlib.sha256(out).hexdigest(),'material_scope':'Role-specific periodic external relief, roughness and AO proxies. Folded leaf sides have separate relief and roughness. No measured BRDF, transmission or histology.'},open(D/'bank-qa.json','w'),indent=2)
 return out
if __name__=='__main__':(D/'fescue-isolated-texmat.bin').write_bytes(bank())
