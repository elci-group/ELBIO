from PIL import Image,ImageDraw,ImageFont
import numpy as np,json
from pathlib import Path
D=Path(__file__).resolve().parent;a=json.load(open(D/'comparison.json'))
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F=lambda n,b=False:ImageFont.truetype(bold if b else font,n)
im=Image.new('RGB',(1500,1260),'#f6f8fa');d=ImageDraw.Draw(im)
d.text((35,20),'ELBIO · Greater bird’s-foot trefoil',font=F(37,True),fill='#17352c')
d.text((35,70),'Exact native RUGID frames; shared cameras, seven TexMat roles, LOD0 preserved',font=F(23),fill='#344750')
rows=[(0,'Whole view · c. 1.1 m'),(1,'Macro comparison · far LOD not intended'),(2,'Distant view · c. 3.2 m (cropped/enlarged)')]
for i,l in enumerate(a['lods']):
 x=33+i*369
 title=f"LOD {i}  ·  {l['triangles']:,} tris"
 d.text((x,118),title,font=F(20,True),fill='#17352c')
 sub='Original master' if i==0 else f"{l['triangle_reduction_pct']:.1f}% fewer triangles"
 if i==3:sub+='  | far only'
 d.text((x,146),sub,font=F(16),fill='#41515a')
for j,(mode,label) in enumerate(rows):
 y=187+j*323
 d.text((35,y),label,font=F(19,True),fill='#17352c')
 src=[Image.open(D/f'lod{i}/{mode}-on.png').convert('RGB') for i in range(4)]
 mask=np.any(np.array(src[0])!=np.array(src[0])[0,0],axis=2);yy,xx=np.where(mask);pad=8 if mode!=2 else 4
 box=(max(0,int(xx.min()-pad)),max(0,int(yy.min()-pad)),min(1280,int(xx.max()+pad+1)),min(720,int(yy.max()+pad+1)))
 for i,p in enumerate(src):
  x=33+i*369;f=p.crop(box);f.thumbnail((350,248),Image.Resampling.NEAREST if mode==2 else Image.Resampling.LANCZOS)
  if mode==2:
   f=p.crop(box);scale=min(350/f.width,248/f.height);f=f.resize((int(f.width*scale),int(f.height*scale)),Image.Resampling.NEAREST)
  bg=Image.new('RGB',(350,255),tuple(np.array(p)[0,0]));bg.paste(f,((350-f.width)//2,(255-f.height)//2));im.paste(bg,(x,y+29))
  v=a['lods'][i]['views'][str(mode)]
  d.text((x,y+289),f"Mask {v['mask_iou']*100:5.1f}%   CPU {v['on_ms_median']:5.1f} ms",font=F(17),fill='#344750')
d.text((35,1180),'Far LOD drops 984 lateral-vein tubes and 1,230 margin hairs; all three hollow stem lumens retained.',font=F(19),fill='#344750')
d.text((35,1210),'Isolated 720p CPU host medians, not game FPS. Visual/lifecycle/placement/PS4 production admission remains HOLD.',font=F(18),fill='#7a3b30')
im.save(D/'ELBIO-T023-V01-LOD-Review.png',optimize=True)
