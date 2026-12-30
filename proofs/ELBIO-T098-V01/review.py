from PIL import Image, ImageOps, ImageDraw, ImageFont
from pathlib import Path
D=Path(__file__).resolve().parent
im=Image.new('RGB',(1560,1120),'#10181f');g=ImageDraw.Draw(im)
def font(size,bold=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def text(x,y,txt,size=22,col='#d8e0dc',bold=False):g.text((x,y),txt,font=font(size,bold),fill=col)
g.rectangle((34,28,43,115),fill='#b5cc92');text(64,24,'ELBIO    /    FIELD ASSET STUDIES     ·     034',17,'#b5cc92',True);text(61,48,'Leopard moth',56,'#f4f2e8',True);text(64,118,'Zeuzera pyrina   ·   Adult male in resting pose   ·   Woodberry Wetlands occurrence record',21)
def panel(x,y,w,h,src,title):
 a=Image.open(D/src).convert('RGB');bg=max(a.resize((180,120)).getcolors(21600))[1]
 if 'whole' in src:
  from PIL import ImageChops
  mask=ImageChops.difference(a,Image.new('RGB',a.size,bg)).convert('L').point(lambda x:255 if x>17 else 0);bb=mask.getbbox()
  if bb:a=a.crop((max(0,bb[0]-40),max(0,bb[1]-35),min(a.width,bb[2]+40),min(a.height,bb[3]+35)))
 g.rounded_rectangle((x,y,x+w,y+h+42),radius=6,fill='#202a32');a.thumbnail((w,h),Image.Resampling.LANCZOS);g.rectangle((x,y,x+w,y+h),fill=bg);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2));text(x+15,y+h+8,title,19,'#e8ece7')
panel(35,169,731,340,'native-whole.jpg','01   Historical RUGID Frame  /  full specimen')
panel(791,169,733,340,'native-macro.jpg','02   Native detail  /  thorax and paired antennal combs')
panel(35,571,731,341,'blender-whole.jpg','03   Editable Blender master  /  Cycles studio view')
panel(791,571,733,341,'blender-macro.jpg','04   Studio detail  /  directional pile and dark scale patches')
text(36,980,'22.67 mm forewing chord     /     25 mesh objects     /     123,756 triangles     /     7 optical roles',23,'#b5cc92',True)
text(36,1024,'Source-informed external geometry, not a scanned individual. Native views use uniform 35× inspection magnification.',19)
text(36,1057,'Candidate only. No calibrated transmission, flight dynamics, live habitat placement or production qualification.',19,'#b0bab9')
im.save(D/'ELBIO-T098-V01-Review.jpg',quality=91,optimize=True)
