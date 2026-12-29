"""Isolated candidate TexMat pages, never write the actual source bank. Neutral micro normal; geometry carries observed detail."""
import pathlib,struct,zlib,hashlib,json
src=pathlib.Path('/tmp/p36-recovered/native/experimental-texmat.bin');b=src.read_bytes(); assert b[:8]==b'TXMAT1\0\0'
size,count,crc,n,low,high=struct.unpack('<IIIIQQ',b[8:40]);assert size==64 and count==78 and zlib.crc32(b[40:])==crc and len(b[40:])==n
payload=bytearray(b[40:]);roles={1:(75, .34,1.40),2:(76,.43,1.39),3:(77,.18,1.38)}
for role,(page,rough,ior) in roles.items():payload[page*64*64*4:(page+1)*64*64*4]=bytes((128,128,round(255*rough),255))*(64*64)
body=struct.pack('<8sIIIIQQ',b'TXMAT1\0\0',64,count,zlib.crc32(payload),len(payload),low,high)+payload
out=pathlib.Path('fish-optical-isolated.bank');out.write_bytes(body);bad=bytearray(body);bad[-1]^=1;pathlib.Path('fish-optical-bad-crc.bank').write_bytes(bad)
j={'source_bank_sha':hashlib.sha256(b).hexdigest(),'candidate_isolated_sha':hashlib.sha256(body).hexdigest(),'page_roles':{str(k):{'isolated_page':a,'roughness':r,'ior_for_blender_not_native_bank':i,'normal_xy':[128,128],'occlusion':255,'f0_illustrative':((i-1)/(i+1))**2} for k,(a,r,i) in roles.items()},'basis':'Native page format cooked from unchanged stock library with 3 local-only replacement IDs; optical coefficients assumed, neutral micro normal because source scan provides measured macro geometry; no native fish rendering, live material behavior or production-bank change'}
pathlib.Path('fish-optical-profiles.json').write_text(json.dumps(j,indent=2));assert src.read_bytes()==b
