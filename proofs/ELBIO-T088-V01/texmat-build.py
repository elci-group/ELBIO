import struct,zlib,math,json,hashlib
from pathlib import Path
p=Path(__file__).parent
data=Path('/tmp/p38-recovery/park-texmat.bin').read_bytes();head=bytearray(data[:40]);b=bytearray(data[40:]);assert head[:8]==b'TXMAT1\0\0' and len(b)==83*64*64*4
spec=[(66,'wing scales',.73),(67,'cuticle',.48),(68,'compound eye',.31),(69,'setae',.84)]
for page,n,rough in spec:
 for y in range(64):
  for x in range(64):
   u=x/64;v=y/64
   # Smooth analytic micronormal motifs, not measured material data.
   if page==66:dx=.12*math.sin(u*math.tau*4+math.sin(v*math.tau*4));dy=.18*math.cos(v*math.tau*8+math.sin(u*math.tau*4))
   elif page==67:dx=.035*math.sin(u*math.tau*6);dy=.035*math.sin(v*math.tau*6)
   elif page==68:dx=.11*math.sin(u*math.tau*8);dy=.11*math.cos(v*math.tau*8+math.sin(u*math.tau*8))
   else:dx=.10*math.sin(u*math.tau*8);dy=.025*math.cos(v*math.tau*4)
   a=(page*4096+y*64+x)*4;b[a:a+4]=bytes([round(128+127*dx),round(128+127*dy),round(255*rough),255])
struct.pack_into('<I',head,16,zlib.crc32(b));(p/'insect-texmat.bin').write_bytes(head+b)
(p/'texmat.json').write_text(json.dumps({'isolation':'local optical bank copy only; no user bank mutation','pages':[{'page':page,'role':n,'roughness_assumed':r,'sha256':hashlib.sha256(b[page*16384:(page+1)*16384]).hexdigest()} for page,n,r in spec],'bank_sha256':hashlib.sha256(head+b).hexdigest(),'source_bank_sha256':hashlib.sha256(data).hexdigest()},indent=2))
