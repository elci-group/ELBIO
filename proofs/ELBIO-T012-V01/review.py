from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
p=Path(__file__).parent;W,H=1600,1175;im=Image.new('RGB',(W,H),'#19221e');d=ImageDraw.Draw(im)
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(x,y,s,n=16,b=False,c='#e2e8dd'):d.text((x,y),s,font=font(n,b),fill=c)
def box(f,x,y,w,h,cap,desc):
 d.rounded_rectangle((x,y,x+w,y+h),8,fill='#2b3833');a=ImageOps.exif_transpose(Image.open(p/f)).convert('RGB');a.thumbnail((w-12,h-64));im.paste(a,(x+(w-a.width)//2,y+4+(h-60-a.height)//2));txt(x+12,y+h-52,cap,18,True);txt(x+12,y+h-27,desc,14,False,'#b4cabc')
txt(24,12,'ELBIO   /   BOTANICAL ASSET STUDIES                                               WAVE 031',20,True,'#9fc8ae')
txt(24,47,'Bramble',49,True);txt(278,70,'Rubus fruticosus agg.  /  ELBIO-T012-V01',25)
txt(24,120,'Partial three-cane fruiting module • Woodberry Wetlands, Newham aggregate occurrences • no microspecies assigned.',18)
box('blender-whole.jpg',24,158,742,402,'01 / EDITABLE CANES','Original partial external module, not complete rooted shrub.')
box('blender-macro.jpg',781,158,794,402,'02 / FRUIT MATURITY MACRO','Separate drupelets and five persistent sepals; Blender studio.')
box('blender-leaf.jpg',24,574,742,410,'03 / SERRATE LEAFLET','Finite-thickness ovate blade, raised midrib and lateral veins.')
box('native-macro.jpg',781,574,794,410,'04 / NATIVE LUMINAR + TEXMAT','Actual historical CPU fixture, same mesh 720p, optical proxy.')
txt(25,1002,'138 leaflets  /  30 fruit aggregates  /  1,200 drupelets  /  398,700 triangles  /  3,378 closed components',23,True)
txt(25,1049,'HOLD: sparse canopy, simplified angular stalks, regular/gapped drupelets, size deviations and uncalibrated optics.',18,False,'#f3c997')
txt(25,1090,'No root, flowers, histology, optics qualification, native title integration, or PS4 claim. Photos inspected but not reproduced.',16,False,'#b4cabc')
im.save(p/'ELBIO-T012-V01-Review.jpg',quality=91,optimize=True)
