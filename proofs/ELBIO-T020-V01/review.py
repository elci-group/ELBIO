from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).parent
W,H=1260,880;im=Image.new('RGB',(W,H),'#111920');d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F=lambda size:ImageFont.truetype(font,size);B=lambda size:ImageFont.truetype(bold,size)
d.text((24,16),'ELBIO W27  /  WALL BARLEY',font=B(29),fill='#dce6df')
d.text((24,55),'Hordeum murinum  •  T020-V01  •  source-informed candidate, quality HOLD',font=F(16),fill='#a8c5b0')
def panel(name,x,y,w,h,label,detail):
 im0=Image.open(p/name).convert('RGB');im0.thumbnail((w-8,h-46));d.rectangle([x,y,x+w,y+h],fill='#253239');im.paste(im0,(x+(w-im0.width)//2,y+2));d.text((x+6,y+h-43),label,font=B(15),fill='#eee');d.text((x+6,y+h-22),detail,font=F(12),fill='#b8c8bf')
panel('reference-barley.jpg',24,94,304,585,'REFERENCE | source photograph','Alvesgaspar / CC BY-SA 3.0')
panel('blender-whole.jpg',340,94,306,585,'BLENDER | actual master','Four culms; folded leaf blades')
panel('blender-macro.jpg',658,94,576,305,'BLENDER | macro','Triplet spikelets, bristled awns')
panel('native-macro.jpg',658,411,576,268,'RUGID | Luminar & TexMat ON','Historical 720p isolated fixture')
d.text((24,711),'140,528 triangles  •  1,296 closed components  •  7 material roles',font=B(23),fill='#dce6df')
d.text((24,751),'168 spikelets  •  504 awns  •  602 nominal botanical checks  •  Repeat RGB exact',font=F(18),fill='#dce6df')
d.text((24,799),'Local records: Woodberry Wetlands / Newham SINC 2025. No surveyed placement or physical optical calibration.',font=F(13),fill='#9cb2a6')
d.text((24,826),'Reference thumbnail as received; attribution and licence included separately in proof package.',font=F(13),fill='#9cb2a6')
im.save(p/'ELBIO-T020-V01-Review.png')
