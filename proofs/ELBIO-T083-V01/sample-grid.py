import json,numpy as np,struct
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
s=json.load(open('sampled-source.json'));p=Path('Apis_mellifera.stl');n=s['triangles'];dt=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')]);a=np.memmap(p,dtype=dt,mode='r',offset=84,shape=(n,))
q=a[::40]['v'].reshape((-1,3)).copy();v=np.array(s['pca_axes_columns']);c=np.array(s['sample_centre']);r=(q-c)@v
# model analysis units original STL assumed mm, +X head, +Y lateral, +Z dorsal. Right handed verify.
A=np.array([-v[:,0],v[:,2],v[:,1]]).T
if np.linalg.det(A)<0:A[:,1]*=-1
pts=(q-c)@A
np.savez_compressed('sample-points.npz',q=pts.astype('f4'),rotation=A,centre=c)
out=Image.new('RGB',(1440,520),(17,25,34));d=ImageDraw.Draw(out);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
for k,(i,j,label) in enumerate([(0,2,'X forward / Z dorsal'),(0,1,'X forward / Y lateral'),(1,2,'Y lateral / Z dorsal')]):
 z=pts[:,[i,j]];s=50;cx=240+k*480;cy=265
 for t in range(-5,6):
  if 0<cx+s*t-k*480<480:
   d.line((cx+s*t,50,cx+s*t,500),fill=(38,49,60));d.text((cx+s*t+2,484),str(t),font=f,fill=(100,120,130))
  d.line((k*480+4,cy-s*t,k*480+475,cy-s*t),fill=(38,49,60));d.text((k*480+5,cy-s*t+2),str(t),font=f,fill=(115,130,140))
 for xx,yy in z[::2]:
  x=round(cx+xx*s);y=round(cy-yy*s)
  if k*480<=x<(k+1)*480 and 50<y<500:d.point((x,y),fill=(189,206,210))
 d.text((k*480+14,10),label,font=f2,fill=(235,240,239))
out.save('anatomy-grid-source.jpg',quality=94)
print('A',A,'det',np.linalg.det(A))
