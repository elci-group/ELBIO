"""Detached synthetic barb/scute/keratin optical proxies, not measured material physics."""
import hashlib,math,struct,zlib,json,os
from pathlib import Path
import numpy as np
R=Path(os.environ['RAM']);O=Path(os.environ['OUT']);stock=Path('/tmp/astra-lime-1300/fixture/stock-texmat.bin').read_bytes()
assert hashlib.sha256(stock).hexdigest()=="bcbbcb60f45abe4800a6e46a9739dd336a174afd760b37b87f69112c8142a510"
assert stock[:8]==b"TXMAT1\x00\x00" and zlib.crc32(stock[40:])==struct.unpack_from('<I',stock,16)[0]
rows=[('slate feather',.64,.075,'feather'),('olive mantle',.66,.080,'feather'),('flight vanes',.59,.058,'feather'),('white flank feathers',.72,.070,'feather'),('red frontal shield keratin',.32,.011,'horn'),('yellow bill tip keratin',.34,.009,'horn'),('olive leg scutes',.57,.104,'scale'),('horn claw',.43,.018,'horn'),('iris',.22,.005,'horn'),('pupil and gape',.23,.004,'horn'),('eyelid margin',.43,.026,'scale'),('tail rectrix vane',.61,.060,'feather')]
y,x=np.mgrid[:64,:64]/64;raw=[];manifest=[]
for i,(name,rough,amp,kind) in enumerate(rows):
 if kind=='feather':
  phase=2*np.pi*(16*y+3*np.abs(x-.5));h=amp*(np.sin(phase)+.24*np.sin(2*phase+.37*i))*.5
 elif kind=='scale':
  h=amp*(.50*np.cos(2*np.pi*11*y)+.22*np.cos(2*np.pi*6*x)*np.sin(2*np.pi*11*y))
 else:
  h=amp*(.4*np.sin(2*np.pi*6*x+.4*i)+.6*np.sin(2*np.pi*6*y))
 dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5
 a=np.stack((128-127*dx,128-127*dy,np.clip(rough+.08*h,0,1)*255,253-np.clip(-h*45,0,24)),axis=-1)
 page=np.uint8(np.clip(np.rint(a),0,255)).tobytes();raw.append(page);manifest.append({'id':66+i,'semantic':name,'roughness_visual_proxy':rough,'page_sha256':hashlib.sha256(page).hexdigest()})
payload=stock[40:]+b''.join(raw);bank=struct.pack('<8sIIIIQQ',b'TXMAT1\x00\x00',64,78,zlib.crc32(payload),len(payload),0xffffffffffff8fff,(1<<14)-1)+payload
(R/'bird-texmat.bin').write_bytes(bank);(R/'bad.bin').write_bytes(bank[:-1]+bytes([bank[-1]^1]))
(O/'native-pages.json').write_text(json.dumps({'stock_sha256':hashlib.sha256(stock).hexdigest(),'bank_sha256':hashlib.sha256(bank).hexdigest(),'stock_bytes_preserved':payload[:len(stock)-40]==stock[40:],'isolated_only':True,'pages':manifest},indent=2)+'\n')
