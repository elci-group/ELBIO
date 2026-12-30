from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
p=Path(__file__).parent;DPI=1
im=Image.new('RGB',(1500,1110),'#101b19');d=ImageDraw.Draw(im);sans='/usr/share/fonts/truetype/dejavu/DejaVuSans';F=lambda n,b=False:ImageFont.truetype(sans+('-Bold' if b else '')+'.ttf',n)
fg='#f1f3df';mut='#b5c7ba';lime='#cfdd84';card='#20302a'
def tx(x,y,t,n,b=False,c=fg):d.text((x,y),t,font=F(n,b),fill=c)
def panel(x,y,w,h,f,title,cap,crop=None,scale=False):
 a=Image.open(p/f).convert('RGB')
 if crop:a=a.crop(crop)
 d.rounded_rectangle([x,y,x+w,y+h],8,fill=card)
 a.thumbnail((w-12,h-66));xx=x+(w-a.width)//2;yy=y+(h-62-a.height)//2
 im.paste(a,(xx,yy))
 if scale:
  b=round(a.width*5/23);bx=xx+17;by=yy+a.height-18;d.line((bx,by,bx+b,by),fill='#f0eddf',width=3);tx(bx,by-19,'5 mm',13,True)
 tx(x+12,y+h-56,title,18,True);tx(x+12,y+h-30,cap,14,False,mut)
tx(33,19,'ELBIO  /  FIELD ASSET NOTES                                         WAVE 28     ·     T024–V01',17,True,lime)
tx(31,49,'Lesser trefoil',46,True);tx(413,68,'Trifolium dubium Sibth.  /  flowering annual',23,False,mut)
tx(32,117,'One metric editable specimen     •     Local occurrence: Woodberry Wetlands wildflower meadow, London     •     Candidate / HOLD',18)
panel(32,159,510,393,'blender-whole.jpg','01   WHOLE PLANT  /  Blender Cycles','One crown, four non-rooting shoots. Illustrative root depth.')
panel(554,159,510,393,'blender-macro.jpg','02   AXILLARY HEAD  /  Blender Cycles','Yellow standard, wings and keel. Scale applies to this panel.',scale=True)
panel(1076,159,392,393,'rose-head.jpg','03   REFERENCE  /  Harry Rose','Non-London photo; detail crop. CC BY 2.0.',(310,215,660,600))
panel(32,568,510,353,'native-macro.jpg','04   ACTUAL NATIVE FRAME  /  720p','Macro in isolated historical Luminar + TexMat fixture.')
panel(554,568,510,353,'blender-context.jpg','05   GROUND COVER  /  illustrative','Same master linked nine times. Not a site survey.')
panel(1076,568,392,353,'rose-habit.jpg','06   HABIT REFERENCE  /  Harry Rose','Natural colony in a mixed sward. CC BY 2.0.')
tx(34,945,'66 serrate blades  •  9 axillary heads  •  98 florets  •  7 native optical pages',24,True)
tx(34,987,'Actual mesh: blades 5.17–8.93 mm; lateral leaflet stalks 0.38–0.70 mm, terminal stalks 1.53–2.30 mm.',18)
tx(34,1024,'187,238 triangles  /  2,033 closed outward components. Repeat RGB exact; same depth ON/OFF. No live title, LOD or physical optics claim.',16,False,mut)
tx(34,1058,'Photo sources, licence, comparison frames, raw hashes and reproduction scripts are in the proof archive. No reference pixels were used as textures.',15,False,mut)
im.save(p/'ELBIO-T024-V01-Review.png',optimize=True)
