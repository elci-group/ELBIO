from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import json
p=Path(__file__).parent;W,H=1600,1150;im=Image.new('RGB',(W,H),'#19221e');d=ImageDraw.Draw(im)
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(x,y,s,n=16,b=False,c='#e2e8dd'):d.text((x,y),s,font=font(n,b),fill=c)
def box(f,x,y,w,h,cap,desc):
 d.rounded_rectangle((x,y,x+w,y+h),8,fill='#2b3833');a=ImageOps.exif_transpose(Image.open(p/f)).convert('RGB');a.thumbnail((w-12,h-64));im.paste(a,(x+(w-a.width)//2,y+4+(h-60-a.height)//2));txt(x+12,y+h-52,cap,18,True);txt(x+12,y+h-27,desc,14,False,'#b4cabc')
txt(24,12,'ELBIO   /   BOTANICAL ASSET STUDIES                                                  WAVE 032',20,True,'#9fc8ae')
txt(24,44,'Common hawthorn',44,True);txt(520,65,'Crataegus monogyna  /  ELBIO-T009-V01',25)
txt(24,112,'Original fruiting branch module • Woodberry Wetlands / Newham NeL12 occurrence • not a surveyed shrub.',18)
box('blender-whole.jpg',24,150,742,402,'01 / EDITABLE BRANCH','Late summer / early autumn. Older grey and younger red-brown wood.')
box('blender-macro.jpg',781,150,794,402,'02 / HAW FRUITING CORYMBS','Individual red pomes, curved stalks, five persistent sepals.')
box('native-whole.jpg',24,566,742,410,'03 / RUGID FRAME WHOLE','Historical native CPU / 720p / actual geometry / optical proxy.')
box('native-macro.jpg',781,566,794,410,'04 / LUMINAR + TEXMAT MACRO','Actual native isolated render, flat-shaded source faces.')
txt(25,995,'101 closed leaves  /  66 haws  /  13 axillary thorns  /  464,146 triangles  /  1,295 closed components',22,True)
txt(25,1038,'HOLD: sparse partial branch, stylised shape and stalk junctions, uncalibrated optical proxies and native faceting.',18,False,'#f3c997')
txt(25,1080,'No roots, flowers, seed interior, LOD, lifecycle, site installation, full-title or PS4 claim.',16,False,'#b4cabc')
im.save(p/'ELBIO-T009-V01-Review.jpg',quality=91,optimize=True)
