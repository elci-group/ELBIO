from pathlib import Path
import math,struct,zlib,hashlib,json,sys
R=Path(sys.argv[1]);D=Path(sys.argv[2]);raw=Path('/tmp/park-swarm-north/park-texmat.bin').read_bytes();magic,dim,n,crc,nb,flags,ext=struct.unpack_from('<8sIIIIQQ',raw);body=bytearray(raw[40:]);assert zlib.crc32(body)==crc and dim==64
def skin(u,v):return .00012*(.4*math.cos(math.tau*u*7)*math.cos(math.tau*v*5)+.25*math.sin(math.tau*(u*13+v*17))+.18*math.cos(math.tau*(u*19-v*11)))
def eye(u,v):return 0.
rows={}
for page,name,fn,rough,repeat in [(73,'Illustrative dry toad epidermis',skin,.80,.009),(76,'Illustrative moist cornea',eye,.15,.009)]:
 b=bytearray();g=.5/64
 for j in range(64):
  for i in range(64):
   x=(i+.5)/64;y=(j+.5)/64;dx=(fn(x+g,y)-fn(x-g,y))/(2*g*repeat);dy=(fn(x,y+g)-fn(x,y-g))/(2*g*repeat);L=math.sqrt(1+dx*dx+dy*dy)
   b.extend((round(127.5-127*dx/L),round(127.5-127*dy/L),round(255*rough),round(255*max(.84,1-.025*(abs(dx)+abs(dy))))))
 off=page*dim*dim*4;body[off:off+len(b)]=b;rows[page]={'name':name,'proxy_roughness':rough,'sha256':hashlib.sha256(b).hexdigest()}
for i in range(n):
 if i not in rows:assert body[i*dim*dim*4:(i+1)*dim*dim*4]==raw[40+i*dim*dim*4:40+(i+1)*dim*dim*4]
s=struct.pack('<8sIIIIQQ',magic,dim,n,zlib.crc32(body),len(body),flags,ext)+body;(R/'native-bank.bin').write_bytes(s)
(D/'native-bank-receipt.json').write_text(json.dumps({'source_sha256':hashlib.sha256(raw).hexdigest(),'isolated_bank_sha256':hashlib.sha256(s).hexdigest(),'pages':rows,'all_other_pages_exact':True,'not_measured_materials':True,'production_unchanged':True},indent=2))
