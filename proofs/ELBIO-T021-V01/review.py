from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).parent
W,H=1440,1016;im=Image.new('RGB',(W,H),'#111d1c');d=ImageDraw.Draw(im)
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(x,y,s,n=16,b=False,c='#d7e5d5'):d.text((x,y),s,font=font(n,b),fill=c)
def box(f,x,y,w,h,cap,desc):
 bg='#22312f';d.rounded_rectangle((x,y,x+w,y+h),radius=9,fill=bg);a=Image.open(p/f).convert('RGB');a.thumbnail((w-6,h-59));im.paste(a,(x+(w-a.width)//2,y+3+(h-59-a.height)//2));txt(x+11,y+h-52,cap,17,True);txt(x+11,y+h-28,desc,14,False,'#b8c9bd')
txt(27,13,'ELBIO   /   BOTANICAL ASSET STUDIES                                 029',16,True,'#9dc7aa')
txt(24,38,'Perennial ryegrass',40,True);txt(480,52,'Lolium perenne  L.    /    T021–V01',23)
txt(28,98,'Source-informed, unmown tuft. Barrington Fields, Newham provides the species record, not the shape of this individual.',17)
box('blender-whole.jpg',24,142,405,665,'01  /  EDITABLE MASTER','Three flowering stems; six vegetative tillers.')
box('ref-head.jpg',441,142,311,397,'02  /  FIELD REFERENCE','Harry Rose, 1 Nov 2006 · CC BY 2.0')
box('ref-collar.jpg',441,552,311,255,'03  /  COLLAR REFERENCE','Harry Rose, 18 Aug 2006 · CC BY 2.0')
box('blender-macro.jpg',765,142,649,325,'04  /  BLENDER MACRO','Alternating spikelets; separate glumes, lemmas and paleas.')
box('native-macro.jpg',765,480,649,327,'05  /  RUGID NATIVE MACRO','Reopened geometry, 720p CPU fixture, Luminar + TexMat on.')
txt(26,835,'59 spikelets     /     468 florets     /     183,248 triangles     /     1,204 closed components',24,True)
txt(27,884,'What changed: awnless solitary spikelets and a second glume only at each terminal spikelet. Ribbed upper and glossy lower blade faces.',16)
txt(27,920,'HOLD: macro leaves the floret interiors too dark and uniform against the photo. No surveyed placement, real tissue optics, LOD or PS4 timing.',16,False,'#edc897')
txt(27,961,'Photos: Harry Rose, via Wikimedia Commons (pre-cropped by Salicyna); displayed at reduced size. Full source and attribution in the proof archive.',14)
im.save(p/'ELBIO-T021-V01-Review.png',optimize=True)
