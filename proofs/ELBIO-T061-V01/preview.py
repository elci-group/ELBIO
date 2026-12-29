from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
D=Path(__file__).resolve().parent;im=Image.new('RGB',(1550,960),(26,31,37));dr=ImageDraw.Draw(im);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';F=lambda n,w=False:ImageFont.truetype(bold if w else font,n)
dr.text((35,28),'ELBIO / T061-V01 / RED FOX',font=F(40,True),fill=(244,244,239));dr.text((37,82),'Adult-form artwork • metric rig • staged / not SOTA-admitted',font=F(22),fill=(182,194,203))
def panel(path,box,label,sub):
 x,y,w,h=box;src=Image.open(D/path).convert('RGB');src=ImageOps.contain(src,(w,h),Image.Resampling.LANCZOS);im.paste(src,(x+(w-src.width)//2,y+(h-src.height)//2));dr.text((x+12,y+h+5),label,font=F(22,True),fill=(235,239,239));dr.text((x+12,y+h+33),sub,font=F(16),fill=(182,194,203))
panel('v2-groom-on-three-quarter.jpg',(26,127,952,622),'Editable Blender / original packed PBR texture','3,507 pruned optional guard strands • 40 original bones')
panel('smooth-3q-on.jpg',(993,130,535,310),'RUGID / Luminar ON','Actual static native TexMat probe')
panel('v2-groom-on-profile.jpg',(993,510,535,260),'Original source action / profile','Source rest art: nose-to-tail base 647.94 mm')
dr.text((35,854),'Adapted from Fox by Alexei Ostapenko • CC BY 4.0 • source ID 4e37c303f8a241aaa2511bd9f3019273',font=F(18,True),fill=(219,222,226));dr.text((35,890),'Native pose only; no game admission, living-animal scan, certified collision or locomotion claim.',font=F(17),fill=(182,194,203));im.save(D/'ELBIO-T061-V01-RedFox-Preview.jpg',quality=94,subsampling=0)
