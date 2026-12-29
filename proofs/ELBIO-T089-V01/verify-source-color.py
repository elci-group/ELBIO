import bpy,json
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent;im=bpy.data.images.get('Fore.L-D-photo.jpg');p=Image.open(D/'Fore.L-D-photo.jpg');x=y=300;w,h=im.size;actual=list(p.getpixel((x,y)));i=4*((h-1-y)*w+x);bl=list(im.pixels[i:i+3]);expected=[v/255 for v in actual];assert max(abs(a-b)for a,b in zip(bl,expected))<1e-6 and im.colorspace_settings.name=='sRGB';q={'source_actual_RGB8':actual,'loaded_sRGB_buffer':bl,'difference_max':max(abs(a-b)for a,b in zip(bl,expected)),'color_space':im.colorspace_settings.name,'scope':'Exact actual byte-image sample proves decode needed once for scene-linear native Pigment.'};(D/'source-color-proof.json').write_text(json.dumps(q,indent=2));print(json.dumps(q))
