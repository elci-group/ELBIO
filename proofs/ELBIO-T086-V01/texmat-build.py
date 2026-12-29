import struct,zlib,math,json,hashlib
from pathlib import Path
P=Path(__file__).parent
data=Path('/tmp/p38-recovery/park-texmat.bin').read_bytes();head=bytearray(data[:40]);b=bytearray(data[40:]);assert head[:8]==b'TXMAT1\0\0' and len(b)==83*64*64*4
spec=[(66,'clear membranous cuticle (transmission HOLD)',.115),(67,'wing veins and pterostigma',.46),(68,'segmented chitin',.53),(69,'pruinescent abdominal cuticle',.73),(70,'compound eye',.30),(71,'setae',.86)]
for page,n,rough in spec:
 for y in range(64):
  for x in range(64):
   u=x/64;v=y/64
   # Assumed smooth optical micro-normal functions, not measured values.
   if page==66:dx=.012*math.sin(u*math.tau*4);dy=.015*math.cos(v*math.tau*4)
   elif page==67:dx=.035*math.sin(u*math.tau*4);dy=.08*math.cos(v*math.tau*6)
   elif page==68:dx=.04*math.sin(u*math.tau*5);dy=.04*math.cos(v*math.tau*5)
   elif page==69:dx=.12*math.sin(u*math.tau*8+math.sin(v*math.tau*2));dy=.12*math.cos(v*math.tau*9+math.sin(u*math.tau*3))
   elif page==70:dx=.075*math.sin(u*math.tau*8);dy=.075*math.cos(v*math.tau*8+math.sin(u*math.tau*8))
   else:dx=.09*math.sin(u*math.tau*7);dy=.025*math.cos(v*math.tau*3)
   a=(page*4096+y*64+x)*4;b[a:a+4]=bytes([round(128+127*dx),round(128+127*dy),round(255*rough),255])
struct.pack_into('<I',head,16,zlib.crc32(b));(P/'insect-texmat.bin').write_bytes(head+b)
(P/'texmat.json').write_text(json.dumps({'isolation':'local optical bank copy only; no user bank mutation','pages':[{'page':page,'role':n,'roughness_assumed':r,'sha256':hashlib.sha256(b[page*16384:(page+1)*16384]).hexdigest()} for page,n,r in spec],'bank_sha256':hashlib.sha256(head+b).hexdigest(),'source_bank_sha256':hashlib.sha256(data).hexdigest()},indent=2))
