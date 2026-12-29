import sys,math,json,struct,zlib,hashlib
from pathlib import Path
from PIL import Image
P=Path(sys.argv[1]);src=Path('/tmp/p36-recovered/native/experimental-texmat.bin').read_bytes();assert hashlib.sha256(src).hexdigest()=='70ddce6e5e81584a78b83236f616128e259f2de7e16299427a263bcec404358a';body=bytearray(src[40:]);N=64
defs=[('nettle_lamina',.46,.00014,.035),('nettle_stem',.56,.00006,.016),('nettle_vein',.66,.00005,.025),('nettle_flower',.69,.00008,.010),('nettle_hair',.43,.000025,.004),('nettle_bud',.56,.00006,.010),('reed_lamina',.47,.00010,.025),('reed_culm',.53,.00004,.028),('reed_sheath',.65,.00008,.025),('reed_glume',.63,.000065,.012),('reed_silk',.66,.000022,.010),('reed_dry',.83,.00007,.025)]
receipts=[]
for k,(name,r,dep,rep) in enumerate(defs):
 def h(u,v):
  if k in (6,7,8,11):return dep*(.45*math.sin(2*math.pi*u*15)+.16*math.sin(2*math.pi*u*29)+.05*math.sin(2*math.pi*v*7))
  if k==0:return dep*(.40*math.sin(math.tau*(u*5+v*6))*.58*math.sin(math.tau*(u*7-v*3))+.19*math.cos(math.tau*(u*21-v*4)))
  return dep*(.23*math.sin(math.tau*(u*14+v*3))+.14*math.sin(math.tau*(u*23-v*5)))
 q=bytearray();nr=bytearray();rr=bytearray();ao=bytearray();g=.5/N
 for y in range(N):
  for x in range(N):
   u,v=(x+.5)/N,(y+.5)/N;dx=(h(u+g,v)-h(u-g,v))/(2*g*rep);dy=(h(u,v+g)-h(u,v-g))/(2*g*rep);l=(1+dx*dx+dy*dy)**.5;ro=min(.99,max(.07,r+.035*math.sin(7*math.tau*u)*math.cos(9*math.tau*v)));o=.97-.07*min(1,abs(dx)+abs(dy));px=(round(127.5-127*dx/l),round(127.5-127*dy/l),round(ro*255),round(o*255));q.extend(px);nr.extend((px[0],px[1],round(127.5+127/l)));rr.append(px[2]);ao.append(px[3])
 page=66+k;off=page*64*64*4;body[off:off+len(q)]=q;(P/f'page{page}.rgba').write_bytes(q)
 Image.frombytes('RGB',(N,N),nr).save(P/f'page{page}-n.png');Image.frombytes('L',(N,N),rr).save(P/f'page{page}-r.png');Image.frombytes('L',(N,N),ao).save(P/f'page{page}-ao.png')
 receipts.append({'page':page,'organ':name,'roughness':r,'micro_depth_m':dep,'repeat_m':rep,'sha256':hashlib.sha256(q).hexdigest()})
head=bytearray(src[:40]);struct.pack_into('<I',head,16,zlib.crc32(body));bank=bytes(head+body);assert bank[40:40+66*N*N*4]==src[40:40+66*N*N*4];(P/'flora-bank.bin').write_bytes(bank)
(P/'materials.json').write_text(json.dumps({'pages':receipts,'source_bank_sha256':hashlib.sha256(src).hexdigest(),'isolated_bank_sha256':hashlib.sha256(bank).hexdigest(),'source_stock_66_pages_exact':True,'scope':'authored botanical optical proxy with blade longitudinal and micro-wrinkle fields; not measured BRDF or source photo textures'},indent=2))
