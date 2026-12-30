"""Isolated TexMat microrelief for each ELBIO organ. Two finite-difference slopes, roughness and ambient occlusion. No inferred tissue chemistry."""
import struct,zlib,math,json,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent;k=2*math.pi
roles={71:('culm rachis and rachilla longitudinal striae',.50,.078),72:('adaxial folded blade ribs',.53,.098),73:('smooth waxy abaxial blade',.29,.035),74:('overlapping sheath laminate',.53,.069),75:('lemma and palea keeled fibre relief',.48,.065),76:('glume longitudinal veins and margin',.52,.085),77:('thin wavy ligule and auricle cuticle',.46,.044)}
def relief(id,u,v):
 s=math.sin;c=math.cos
 if id==71:return .7*c(k*(5*u+.11*s(k*v)))+.3*c(k*(9*u+v))
 if id==72:return .68*c(k*(7*v+.08*s(k*u)))+.23*c(k*14*v)+.09*c(k*(13*u+2*v))
 if id==73:return .6*c(k*(3*v+.04*s(k*u)))+.4*c(k*(8*v+u))
 if id==74:return .6*c(k*(4*v+.15*s(k*u)))+.4*c(k*(9*v-u))
 if id==75:return .5*c(k*(5*v+.22*s(k*u)))+.3*c(k*(7*v+.19*s(k*u)))+.2*c(k*(12*v-u))
 if id==76:return .65*c(k*(5*v+.11*s(k*u)))+.35*c(k*(10*v+.20*s(k*u)))
 return .6*s(k*(2*u+2*v))+.4*c(k*(4*v+.2*s(k*2*u)))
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
 json.dump({'isolated_roles':qa,'unchanged_prior_pages':71,'source_sha256':hashlib.sha256(raw).hexdigest(),'output_sha256':hashlib.sha256(out).hexdigest(),'material_scope':'Role-specific periodic external relief, roughness and AO proxies. Blade sides have separate roughness and relief. No measured BRDF, transmission or histology.'},open(D/'bank-qa.json','w'),indent=2)
 return out
if __name__=='__main__':(D/'ryegrass-isolated-texmat.bin').write_bytes(bank())
