"""Opt-in external organ-specific leopard-moth material proxy pages 71..77; preserves prior 71 pages."""
import struct,zlib,math,json,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent;k=2*math.pi
roles={71:('forewing overlapping scale ridges',.54,.11),72:('dark pigmented scale longitudinal ridges',.36,.14),73:('sparse hindwing scales and compliant cuticular film',.59,.050),74:('pale piliform scale aligned striation',.77,.11),75:('vein and appendage-joint longitudinal cuticle',.48,.065),76:('sclerite exterior and leg annulations',.39,.095),77:('compound eye staggered corneal facet proxy',.22,.07)}
def relief(id,u,v):
 s=math.sin;c=math.cos
 if id==71:return .49*c(k*(9*u+.23*s(k*(2*v))))+.31*c(k*(3*v+.17*s(k*(2*u))))+.20*c(k*(17*u+v))
 if id==72:return .62*c(k*(12*u+.30*s(k*2*v)))+.23*c(k*(3*v-u))+.15*c(k*(19*u-3*v))
 if id==73:return .38*c(k*(5*u+2*v))+.42*c(k*(6*u-3*v))+.20*c(k*(3*v+u))
 if id==74:return .64*c(k*(11*u+.26*s(k*v)))+.21*c(k*(19*u+2*v))+.15*c(k*(4*u-3*v))
 if id==75:return .68*c(k*(5*u+.12*s(k*2*v)))+.32*c(k*(12*u+v))
 if id==76:return .49*c(k*(4*u+2*v))+.31*c(k*(8*v+.16*s(k*u)))+.20*c(k*(9*u-3*v))
 return (c(k*(6*u))+c(k*(3*u+5*v))+c(k*(3*u-5*v)))/3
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
 json.dump({'isolated_roles':qa,'unchanged_prior_pages':71,'source_sha256':hashlib.sha256(raw).hexdigest(),'output_sha256':hashlib.sha256(out).hexdigest(),'material_scope':'Role-specific periodic external relief, roughness and AO proxies. Original external lepidopteran proxy profiles. No measured BRDF, transmission or histology.'},open(D/'bank-qa.json','w'),indent=2)
 (D/'leopard-moth-roles71-77.rgba8').write_bytes(data[71*16384:])
 return out
if __name__=='__main__':bank()
