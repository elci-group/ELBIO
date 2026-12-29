from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
P=Path(__file__).resolve().parent
out=Image.new('RGB',(1500,1130),(22,29,36));d=ImageDraw.Draw(out)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19);b=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28)
d.text((24,16),"ELBIO T008 · Red Cascade spindle | candidate anatomy",font=b,fill=(241,241,235))
d.text((24,52),"Actual Blender mesh and exact native subset · 2 stage candidates, no SOTA admission",font=f,fill=(189,202,213))
panes=[('juvenile-whole.jpg','V01 original juvenile · 852 leaves'),('juvenile-v2-whole.jpg','V01 r2 · actual 948 leaves, leafy apices'),('mature-compact-whole.jpg','V02 · 17,524 leaves, 1,856 capsules')]
for i,(n,l) in enumerate(panes):
 x=24+i*491;y=92
 d.text((x,y),l,font=f,fill=(241,241,235));im=Image.open(P/n);im.thumbnail((469,469));out.paste(im,(x,y+29))
y=612
panes2=[('native-1-on.jpg','Native actual fruit-bearing twig · generic TexMat'),('mature-compact-detail.jpg','Actual compact Blender capsule/leaf detail')]
for i,(n,l) in enumerate(panes2):
 x=24+i*739
 d.text((x,y),l,font=f,fill=(241,241,235))
 if (P/n).exists():
  im=Image.open(P/n);im.thumbnail((710,434));out.paste(im,(x,y+28))
d.text((24,1092),"HOLD · source-informed but not calibrated cultivar / native live qualification; no source photos redistributed.",font=f,fill=(189,202,213))
out.save(P/'T008-review.jpg',quality=92)
