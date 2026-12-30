from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
p=Path(__file__).parent
W,H=1600,1150;im=Image.new('RGB',(W,H),'#18211f');d=ImageDraw.Draw(im)
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(x,y,s,n=16,b=False,c='#e1e8dc'):d.text((x,y),s,font=font(n,b),fill=c)
def box(f,x,y,w,h,cap,desc):
 d.rounded_rectangle((x,y,x+w,y+h),8,fill='#26332e');a=ImageOps.exif_transpose(Image.open(p/f)).convert('RGB');a.thumbnail((w-8,h-58));im.paste(a,(x+(w-a.width)//2,y+3+(h-60-a.height)//2));txt(x+12,y+h-52,cap,17,True);txt(x+12,y+h-27,desc,14,False,'#b4cabc')
txt(25,12,'ELBIO  /  BOTANICAL ASSET STUDIES                                                WAVE 030',20,True,'#9fc8ae')
txt(25,48,'Red fescue',48,True);txt(353,69,'Festuca rubra L.   /   ELBIO-T018–V01',25)
txt(26,116,'Woodberry Wetlands & Newham Epping Forest South: local taxon evidence only. Original species-informed flowering tuft.',18)
box('blender-whole.jpg',25,153,500,760,'01 / EDITABLE MASTER','Fine folded blades, seven branching panicles.')
box('ref-habit.jpg',538,153,334,400,'02 / MATURE FIELD HABIT','oliveoligarchy, 2012 · CC BY 2.0')
box('ref-base.jpg',538,565,334,348,'03 / BASAL SHEATHS','Dmitriy Bochkov, 2022 · CC BY 4.0')
box('blender-macro.jpg',886,153,687,371,'04 / BLENDER MACRO','Unequal glumes and short terminal lemma awns.')
box('native-macro.jpg',886,536,687,377,'05 / NATIVE RUGID + LUMINAR','Historical CPU fixture, actual reopened mesh; 720p.')
txt(26,936,'101 blades  /  121 spikelets  /  550 florets  /  329,440 triangles  /  2,544 closed components',26,True)
txt(26,986,'Distinct from ryegrass: branching panicles, paired unequal glumes, terminal awns, and filiform angular folded leaves.',18)
txt(26,1023,'HOLD: field stand denser than master; branches and fine blades alias; optical layers illustrative; no root/lifecycle/LOD/production verification.',17,False,'#f3c997')
txt(26,1084,'Field references shown reduced and orientation corrected; licensing and original URLs in proof archive.',16,False,'#b4cabc')
im.save(p/'ELBIO-T018-V01-Review.png',optimize=True)
