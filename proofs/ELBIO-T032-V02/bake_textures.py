import numpy as np,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates
from scipy.interpolate import PchipInterpolator
from profile import P
D=Path(__file__).resolve().parent;source=D/'refs/Franklin-juvenile-2014.jpg';im=Image.open(source).convert('RGB');ow,oh=im.size;I=np.asarray(im,dtype=np.float32)/255
scale=ow/1300.
# Exact measured 2D source silhouette; conservative interior mask removes grass and source photograph eye.
poly=[(147,343),(168,323),(204,302),(252,282),(320,254),(400,233),(486,220),(560,219),(625,226),(686,249),(736,287),(768,323),(780,331),(795,327),(814,314),(834,296),(853,278),(879,263),(896,263),(918,269),(937,281),(955,301),(968,325),(977,342),(974,359),(965,370),(950,375),(925,380),(901,383),(878,390),(855,407),(834,432),(812,456),(788,482),(770,505),(737,518),(687,529),(624,539),(560,547),(485,550),(401,528),(320,499),(258,466),(207,431),(178,405),(154,382)]
mask=Image.new('L',im.size);d=ImageDraw.Draw(mask);d.polygon([(round(x*scale),round(y*scale))for x,y in poly],fill=255)
mask=mask.filter(ImageFilter.MinFilter(19));a=np.asarray(mask)>0
# Remove source grass and foliage that survived a coarse feather-boundary trace.
green=(I[:,:,1]-I[:,:,0]>.035)&(I[:,:,1]-I[:,:,2]>.045)&(I[:,:,1]>I[:,:,0]*1.12)
a&=~green
# Nearest source plumage inpaint of only outside/eye regions. Preserve observed interior pixel colour exactly.
coords=distance_transform_edt(~a,return_distances=False,return_indices=True);clean=I[coords[0],coords[1]]
# Clone a neighbouring feather-only cheek patch for the source eye; actual editable eye geometry replaces it.
cx,cy=929*scale,314*scale; rx,ry=17*scale,14*scale
x0,x1=round(cx-rx*1.3),round(cx+rx*1.3);y0,y1=round(cy-ry*1.3),round(cy+ry*1.3)
yy,xx=np.mgrid[y0:y1,x0:x1];dist=np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2);w=np.clip((1.15-dist)/.28,0,1)
clone=clean[np.clip(yy-round(scale*6),0,oh-1),np.clip(xx-round(scale*38),0,ow-1)];clean[y0:y1,x0:x1]=clean[y0:y1,x0:x1]*(1-w[:,:,None])+clone*w[:,:,None]
pr=np.array(P);inter=[PchipInterpolator(pr[:,0],pr[:,j])for j in (1,2,3)]
W,H=2048,1024;x=np.linspace(pr[0,0],pr[-1,0],W);theta=np.linspace(0,2*np.pi,H);X=np.broadcast_to(x[None,:],(H,W));T=theta[:,None];tt=inter[0](x);bb=inter[1](x);f=(1-np.cos(T))/2;f=.055+.855*f;Y=tt[None,:]+(bb-tt)[None,:]*f
# On both sides the exact observed texture is projected; mirrored far side and upper/lower are not photographic measurements.
# Keep edge sampling strictly within valid source pixels.
sample=np.stack([map_coordinates(clean[:,:,c],[Y*scale,X*scale],order=1,mode='nearest')for c in range(3)],axis=-1)
# Small gentle lateral colour equalization removes excessive capture highlights, not a calibrated delight.
# source hue and detail retained; lower reflectance saturation near specular white on wing is preserved.
sample=np.clip(sample,0,1)
def srcpatch(px,py):
 return np.stack([map_coordinates(clean[:,:,c],[py*scale,px*scale],order=1,mode='nearest')for c in range(3)],axis=-1)
# Upper and lower unseen surfaces use interior same-individual plumage patches, instead of silhouette/background stretch.
U=(X-pr[0,0])/(pr[-1,0]-pr[0,0])
dors=srcpatch(410+190*U,255+30*(.5+.5*np.sin(np.broadcast_to(T,(H,W)))))
vent=srcpatch(480+140*U,475+40*(.5+.5*np.cos(np.broadcast_to(T,(H,W)))))
wd=np.clip((.24-f)/.24,0,1)**1.4;wv=np.clip((f-.76)/.24,0,1)**1.2
wm=np.clip((305-X)/95,0,1)*np.clip((np.broadcast_to(f,(H,W))-.34)/.18,0,1);wv=np.maximum(wv,wm)
sample=sample*(1-wd[:,:,None])+dors*wd[:,:,None];sample=sample*(1-wv[:,:,None])+vent*wv[:,:,None]
bad=(sample[:,:,1]-sample[:,:,0]>.013)&(sample[:,:,1]>sample[:,:,0]*1.045)
sample[bad]=vent[bad]
# Atlas image vertical origin: Blender UV v=theta/2pi, Pillow row top = 1-v. Reverse rows to match.
Image.fromarray(np.uint8(np.rint(sample[::-1]*255))).save(D/'juvenile-body-photoatlas.jpg',quality=96,subsampling=0)
# Dark primaries and pale undertail micro-detail cropped from unoccluded labelled source interior.
def patch(name,box,shape=(512,256)):
 q=tuple(round(v*scale)for v in box);z=im.crop(q).resize(shape,Image.Resampling.LANCZOS);z.save(D/name,quality=95,subsampling=0)
patch('flight-vane-source.jpg',(318,330,414,390),(512,256));patch('undertail-source.jpg',(161,345,217,358),(512,256));patch('tarsus-source.jpg',(477,599,493,651),(256,512))
receipt={'photo_source':str(source.name),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'licence':'CC BY-SA 4.0','author':'Francis C. Franklin','source_url':'https://commons.wikimedia.org/wiki/File:Young_moorhen.jpg','source_pixels':[ow,oh],'mapping':'source observed side projected onto authored body cross-sections; mirrored opposite side; nearest inpaint mask replacement for outside and actual eye, not calibrated albedo or a scan','body_atlas_dimensions':[W,H],'profile_inspection_px':1300,'source_mask_polygon':poly,'source_crops_inspection_px':{'flight':[318,330,414,390],'undertail':[161,345,217,358],'tarsus':[477,599,493,651]}}
(D/'photoatlas-provenance.json').write_text(json.dumps(receipt,indent=2))

xs=np.linspace(pr[0,0],pr[-1,0],201); np.savez_compressed(D/'profile-samples.npz',x=xs,top=inter[0](xs),bottom=inter[1](xs),width=inter[2](xs))
