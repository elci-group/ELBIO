from PIL import Image,ImageFont,ImageDraw,ImageOps
from pathlib import Path
D=Path(__file__).resolve().parent
W,H=1800,1240;im=Image.new('RGB',(W,H),'#121820');d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=lambda s,b=False:ImageFont.truetype(bold if b else font,s)
d.text((40,24),'ELBIO / T083-V01',font=f(28,True),fill='#d3dce4');d.text((40,66),'Western honeybee',font=f(44,True),fill='#f4f6f7');d.text((W-375,38),'SOURCE-DERIVED • HOLD',font=f(22,True),fill='#d7ab5f');d.text((40,128),'Apis mellifera  |  one adult scientific CT specimen, adapted surface and art optics',font=f(22),fill='#aab8c8')
def card(path,box,title,sub):
 x,y,w,h=box;photo=ImageOps.contain(Image.open(D/path).convert('RGB'),(w,h-64),method=Image.Resampling.LANCZOS);d.rectangle((x,y,x+w,y+h),fill='#222b34');im.paste(photo,(x+(w-photo.width)//2,y+(h-64-photo.height)//2));d.text((x+12,y+h-59),title,font=f(22,True),fill='#f5f5f6');d.text((x+12,y+h-30),sub,font=f(16),fill='#c3cdd6')
card('bee-hero-final.jpg',(40,164,1065,803),'EDITABLE BLENDER / 3D CT surface + setae','Final V2 • 245,221 retained CT surface tris / 234,036 separately authored setae tris')
card('bee-dorsal-final.jpg',(1125,164,635,430),'DORSAL VIEW / actual V2','Preserved laboratory pose, not flying or standing.')
card('final-qa/native/full/on.jpg',(1125,614,635,353),'RUGID + Luminar / isolated A/B','Native membrane is an opaque stand-in, not transmitted light.')
d.text((40,997),'Geometry from ETAIN insect models, Felipe Oliveira Ribas et al. (Utrecht University), DOI: 10.24416/UU01-VAOS2I • CC BY 4.0',font=f(20,True),fill='#e4eaf0')
d.text((40,1037),'Adapted: QEM reduction, nominal scale/orientation, anatomical pigment masks and source-rooted art setae. Source CT is monochrome.',font=f(19),fill='#c2cbd5')
d.text((40,1074),'Color references: Bernie Kohl (public domain), maxson.erin (CC BY 2.0), Flocci Nivis (CC BY 4.0) • separate specimens.',font=f(19),fill='#c2cbd5')
d.text((40,1118),'QUALITY HOLD: exact physical scale, live gait, compound-eye/wing optics, closed topology and production integration unqualified.',font=f(20,True),fill='#d9ad62')
d.text((40,1161),'One candidate physical registry slot. Alternate render passes and prior revision do not count as additional models.',font=f(19),fill='#c2cbd5')
im.save(D/'ELBIO-T083-V01-Honeybee-Preview.jpg',quality=94,subsampling=0)
