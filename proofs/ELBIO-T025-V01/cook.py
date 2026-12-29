import sys,math,json,struct,zlib,hashlib
from pathlib import Path
from PIL import Image
P=Path(sys.argv[1]);base=Path('/tmp/astra-frampton-1812/native/experimental-texmat.bin').read_bytes();assert base[:8]==b'TXMAT1\0\0';body=bytearray(base[40:]);N=64
# Broadleaf, stem, venation, yellow sepals, pea keel, pollen, follicle, purple florets, bracts, mature dry pod, dry leaf, fresh bud.
defs=[('leaf',.40,.00018,.035),('stem',.60,.00010,.020),('vein',.57,.00008,.020),('sepal',.31,.000045,.010),('keel',.36,.00005,.010),('pollen',.76,.00008,.006),('follicle',.54,.00012,.015),('floret',.45,.00005,.008),('bract',.76,.00015,.012),('pod',.68,.00012,.015),('dryleaf',.76,.00018,.035),('bud',.50,.00010,.014)]
receipts=[]
for i,(name,r,dep,rep) in enumerate(defs):
 def h(u,v):
  # low-amplitude original anisotropic epidermal channels; macro venation authored geometry.
  return dep*(.26*math.sin(math.tau*(u*13+v*2))+.18*math.sin(math.tau*(u*21-v*4))+.07*math.cos(math.tau*(u*31+v*17)))
 q=bytearray();nr=bytearray();rr=bytearray();ao=bytearray();g=.5/N
 for y in range(N):
  for x in range(N):
   u,v=(x+.5)/N,(y+.5)/N;dx=(h(u+g,v)-h(u-g,v))/(2*g*rep);dy=(h(u,v+g)-h(u,v-g))/(2*g*rep);l=(1+dx*dx+dy*dy)**.5;ro=min(.99,max(.05,r+.03*math.sin(7*math.tau*u)*math.cos(9*math.tau*v)));o=.97-.03*min(1,abs(dx)+abs(dy));px=(round(127.5-127*dx/l),round(127.5-127*dy/l),round(ro*255),round(o*255));q.extend(px);nr.extend((px[0],px[1],round(127.5+127/l)));rr.append(px[2]);ao.append(px[3])
 page=66+i;off=page*64*64*4;body[off:off+len(q)]=q;(P/f'page{page}.rgba').write_bytes(q)
 Image.frombytes('RGB',(N,N),nr).save(P/f'page{page}-n.png');Image.frombytes('L',(N,N),rr).save(P/f'page{page}-r.png');Image.frombytes('L',(N,N),ao).save(P/f'page{page}-ao.png')
 receipts.append({'page':page,'organ':name,'roughness':r,'micro_depth_m':dep,'repeat_m':rep,'sha256':hashlib.sha256(q).hexdigest()})
head=bytearray(base[:40]);struct.pack_into('<I',head,16,zlib.crc32(body));bank=bytes(head+body);assert bank[40:40+66*N*N*4]==base[40:40+66*N*N*4];(P/'flora-bank.bin').write_bytes(bank)
(P/'materials.json').write_text(json.dumps({'pages':receipts,'source_bank_sha256':hashlib.sha256(base).hexdigest(),'isolated_bank_sha256':hashlib.sha256(bank).hexdigest(),'source_stock_66_pages_exact':True,'scope':'authored optical proxy pages; no source photo or measured leaf BRDF; temporary isolated role IDs not production'},indent=2))
