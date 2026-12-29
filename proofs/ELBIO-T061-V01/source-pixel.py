import struct,json,io
from PIL import Image
p='animated-donor.glb';d=open(p,'rb').read();jbytes=struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:20+jbytes]);b0=20+jbytes+8
v=j['bufferViews'][j['images'][0]['bufferView']];q=d[b0+v.get('byteOffset',0):b0+v.get('byteOffset',0)+v['byteLength']];I=Image.open(io.BytesIO(q));assert I.mode=='RGB' and I.size==(1024,1024)and I.getpixel((377,495))==(184,110,46);print('Independent original PNG top-origin sample 377,495:',I.getpixel((377,495)))
