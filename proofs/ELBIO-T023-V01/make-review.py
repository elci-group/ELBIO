from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=Path(__file__).resolve().parent
w,h=1600,1090
im=Image.new('RGB',(w,h),'#14202A'); d=ImageDraw.Draw(im)
def font(s,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def t(x,y,txt,s=20,c='#F1F4EE',b=False):d.text((x,y),txt,fill=c,font=font(s,b))
def p(path,box,mode='fit'):
 img=Image.open(D/path).convert('RGB')
 x,y,w,h=box
 if mode=='fit':img=ImageOps.contain(img,(w,h));im.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2))
 else:im.paste(ImageOps.fit(img,(w,h)),(x,y))
t(40,27,'ELBIO  /  WAVE 25  •  FLORA',19,'#9FE3AE',True)
t(40,61,'Greater bird’s-foot trefoil',47,b=True)
t(42,121,'Lotus pedunculatus  |  T023-V01  |  Woodberry Wetlands: species occurrence confirmed',23,'#BAC9C7')
def panel(x,y,W,H,title):
 d.rounded_rectangle((x,y,x+W,y+H),radius=13,fill='#22313D')
 t(x+15,y+13,title,19,'#D1DED7',True)
panel(40,174,410,816,'EDITABLE BLENDER MASTER')
p('blender-whole.jpg',(50,217,390,610));t(56,849,'0.54 m above-ground height',19,b=True);t(56,885,'3 hollow stems • 123 leaflets',18);t(56,914,'6 umbels • 43 flowers',18);t(56,943,'Stolon and roots inferred',16,'#B5C6BA')
panel(466,174,560,490,'REFERENCE  /  FLOWER AND LEAF')
p('ref/flower.jpg',(478,218,536,390));t(481,615,'André Karwath • CC BY-SA 2.5',17);t(481,638,'Photo from Wikimedia Commons (resized)',14,'#B5C6BA')
panel(1042,174,518,490,'BLENDER  /  ORGAN DETAIL')
p('blender-macro.jpg',(1054,218,494,390));t(1056,615,'Actual mesh: five-part leaf, yellow corollas',16)
panel(466,681,1094,309,'NATIVE RUGID  /  TEXMAT & LUMINAR ON')
p('native-macro.jpg',(478,724,502,245))
t(1005,735,'455,672 native triangles',26,b=True)
t(1005,778,'3,028 closed manifold components',19)
t(1005,810,'28,502 close-view pixels changed (A/B)',19)
t(1005,842,'All seven material roles sampled',19)
t(1005,886,'Identical depth and repeat hashes',17,'#9FE3AE',True)
t(1005,916,'Petal overlap and native aliasing remain',17,'#F8CE8D')
t(43,1022,'40 / 1,000 planned slots now have candidate geometry. 0 production qualified. Appearance, LOD, placement and lifecycle HOLD.',20,'#F8CE8D',True)
im.save(D/'ELBIO-T023-V01-Review.png',optimize=True)
