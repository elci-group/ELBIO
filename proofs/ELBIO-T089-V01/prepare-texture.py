import numpy as np,json,hashlib,os
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_erosion,map_coordinates
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path as MPath
D=Path(__file__).resolve().parent;Q=json.load(open(D/'source-contours.json'));result={};images={};subject={};sc=2
for k,n in [('D','dorsal'),('V','ventral')]:
 im=Image.open(D/(n+'.jpg')).convert('RGB');im=im.resize((2200,round(im.height*2200/im.width)),Image.Resampling.LANCZOS);images[k]=np.asarray(im);subject[k]=np.load(D/f'{k}-silhouette.npy');assert subject[k].shape==images[k].shape[:2]
def poly_mask(points,shape):
 h,w=shape;im=Image.new('1',(w,h));ImageDraw.Draw(im).polygon([tuple(np.asarray(q)*sc)for q in points],fill=1);return np.asarray(im).copy()
def nearest_poly(p,q):return q[cKDTree(q).query(p)[1]]
# Small projected leg occlusions on the ventral inner wing field. Do not bake legs onto a moving wing.
legs=Image.new('1',(images['V'].shape[1],images['V'].shape[0]));d=ImageDraw.Draw(legs)
for line,width in [([(480,353),(487,388),(510,430),(530,476),(545,496),(589,468),(612,475),(631,493)],12), ([(600,343),(590,383),(567,427),(548,470),(524,499),(477,548)],13), ([(514,337),(526,349),(536,363)],12)]:d.line([tuple(np.array(p)*2)for p in line],fill=1,width=2*width)
legmask=np.asarray(legs).copy()
for n,p in Q['parts'].items():
 row={};d=np.asarray(p['manual_D']);v=np.asarray(p['manual_V']);ad=np.asarray(p['refined_D']);av=np.asarray(p['refined_V']);
 # Independent exact contour registration at homologous hand points. For hidden seam and root use the manual controls.
 anchor_d=nearest_poly(d,ad);anchor_v=nearest_poly(v,av)
 # Use local affine+smooth thin plate registration. Internal vein landmarks only where correspondence visible.
 x=np.vstack([anchor_d,np.asarray(p['internal_landmarks_D'])]);y=np.vstack([anchor_v,np.asarray(p['internal_landmarks_V'])]);
 sel=[]
 for i,a in enumerate(x):
  if not sel or np.min(np.linalg.norm(x[sel]-a,axis=1))>1.2:sel.append(i)
 x=x[sel];y=y[sel]
 # Regularisation in preview-pixel units; increase until no orientation folds in 5px interior census.
 xx,yy=np.meshgrid(np.arange(ad[:,0].min()+2,ad[:,0].max(),5),np.arange(ad[:,1].min()+2,ad[:,1].max(),5));grid=np.stack([xx,yy],axis=-1).reshape(-1,2);grid=grid[MPath(ad).contains_points(grid)]
 for smooth in [12,36,100,320,1200,4000,15000]:
  r=RBFInterpolator(x,y,smoothing=smooth,kernel='thin_plate_spline',degree=1);w=r(grid);du=(r(grid+np.array([.25,0]))-r(grid-np.array([.25,0])))/.5;dv=(r(grid+np.array([0,.25]))-r(grid-np.array([0,.25])))/.5;det=du[:,0]*dv[:,1]-du[:,1]*dv[:,0];fold=int(np.count_nonzero(det>=-1e-5));
  if fold==0:break
 assert fold==0,(n,fold);valid=MPath(av).contains_points(w);err=np.linalg.norm(r(x)-y,axis=1);row['warp']={'anchors_D':x.tolist(),'anchors_V':y.tolist(),'smoothing':smooth,'sample_count':len(grid),'orientation_fold_samples':fold,'determinant_quantiles':np.quantile(det,[0,.01,.5,.99,1]).tolist(),'mapped_inside_target_pct':float(100*valid.mean()),'anchor_residual_RMS_px':float(np.sqrt(np.mean(err*err))),'anchor_residual_max_px':float(err.max())}
 for k,pts in [('D',ad),('V',av)]:
  im=images[k];shape=im.shape[:2];outer=poly_mask(pts,shape);valid=outer&subject[k];
  # No raw photo texture from hidden hindwing leading seam, from body overlaps, or ventral crossing legs.
  if n.startswith('Hind'):
   m=np.asarray(p['visible_manual_'+k])[:9];order=np.argsort(m[:,0]);xp=m[order,0];yp=m[order,1];xloc=np.arange(shape[1])/2;line=np.interp(xloc,xp,yp);scope=(xloc>=xp[0])&(xloc<=xp[-1]);yg=np.arange(shape[0])[:,None]/2;occ=scope[None,:]&(yg<line[None,:]);valid&=~occ
  if k=='V':valid &= ~legmask
  # Keep root photos outside the central thorax crop; inferred root is filled from nearest real wing pixels.
  center=Q['source_coordinate_origin_dorsal'][0] if k=='D'else Q['source_coordinate_origin_ventral'][0];valid[:,int((center-22)*2):int((center+22)*2)]=False
  # Exclude 1.5px around source silhouette only, not interior color features, to avoid photos of background.
  valid&=binary_erosion(subject[k],iterations=2)
  x0=max(0,int(np.floor(pts[:,0].min()*2))-9);x1=min(shape[1],int(np.ceil(pts[:,0].max()*2))+10);y0=max(0,int(np.floor(pts[:,1].min()*2))-9);y1=min(shape[0],int(np.ceil(pts[:,1].max()*2))+10)
  vv=valid[y0:y1,x0:x1];oo=outer[y0:y1,x0:x1];assert vv.any();crop=im[y0:y1,x0:x1].copy();indices=distance_transform_edt(~vv,return_distances=False,return_indices=True);filled=crop[indices[0],indices[1]]
  # In inferred hidden hind leading seam, avoid a constant-pixel streak. Reflect
  # the adjacent actually photographed wing texture only where it is verified valid.
  if n.startswith('Hind'):
   gy,gx=np.mgrid[y0:y1,x0:x1];mirror=np.rint(4*line[gx]-gy).astype(int);mirror=np.clip(mirror,0,shape[0]-1);good=oo&~vv&occ[y0:y1,x0:x1]&valid[mirror,gx];filled[good]=im[mirror[good],gx[good]]
  path=f'{n}-{k}-photo.jpg';Image.fromarray(filled).save(D/path,quality=96,subsampling=0)
  row[k]={'image':path,'crop_xyxy_2200': [x0,y0,x1,y1],'valid_source_geometry_pixels':int((vv&oo).sum()),'wing_mask_pixels':int(oo.sum()),'occluded_or_invalid_filled_pixels':int((oo&~vv).sum()),'authored_fill_method':'nearest valid source-wing pixel; hidden leading seam reflected adjacent source texture where valid, provisional only; no out-of-wing background pixels','sha256':hashlib.sha256((D/path).read_bytes()).hexdigest()}
 result[n]=row
# Independent union silhouette check outside central abdomen/antenna (and antenna region x340–755 y<340 is restricted to actual wing masks neighborhood).
check={}
for k in 'DV':
 a=subject[k];union=np.zeros_like(a);forbidden=np.zeros_like(a)
 for p in Q['parts'].values():union|=poly_mask(p['refined_'+k],a.shape)
 # Only lateral wing regions beyond ±100px of body centre; restrict source actual outer shell components, not antenna.
 cx=Q['source_coordinate_origin_dorsal' if k=='D'else 'source_coordinate_origin_ventral'][0];xx=np.arange(a.shape[1])/2;side=np.abs(xx-cx)>100;scope=np.broadcast_to(side[None,:],a.shape).copy()
 yy=np.arange(a.shape[0])/2;# Antennae within central region; exclude high-inner strip known to contain them.
 scope &= ~((np.abs(xx-cx)[None,:]<212)&(yy[:,None]<260))
 u=union&scope;b=a&scope;both=int((u&b).sum());any_=int((u|b).sum());check[k]={'intersection':both,'union':any_,'IoU':both/any_,'source_coverage':both/int(b.sum()),'outside_true_silhouette_pixels':int((u&~b).sum())}
# Body source textures: central visible specimen photographed from both sides. Cropped only, no background inside body region.
body={}
for k,bbox in [('D',(515,291,608,652)),('V',(494,290,580,663))]:
 x0,y0,x1,y1=[int(v*2)for v in bbox];im=images[k][y0:y1,x0:x1].copy();vv=subject[k][y0:y1,x0:x1].copy();# keep narrow body only, wing roots only at lateral edge
 # actual central body shape edges inferred from traced profile, so atlas crop contains only valid subject and no scale bar.
 ids=distance_transform_edt(~vv,return_distances=False,return_indices=True);im=im[ids[0],ids[1]];path=f'Body-{k}-photo.jpg';Image.fromarray(im).save(D/path,quality=95,subsampling=0);body[k]={'image':path,'crop_xyxy_2200':[x0,y0,x1,y1],'sha256':hashlib.sha256((D/path).read_bytes()).hexdigest()}
(D/'texture-receipts.json').write_text(json.dumps({'parts':result,'independent_silhouette_checks':check,'body':body,'source_working_resolution':{k:list(v.shape[:2][::-1])for k,v in images.items()},'scope':'All dorsal/ventral wing pixel sources are from exact same-accession photographs, independently sourced contours, smooth homologous warp; not photogrammetry, inferred depth and occluded color.'},indent=2))
print('CHECK',check);print('WARP',[(k,v['warp']['sample_count'],v['warp']['orientation_fold_samples'],v['warp']['mapped_inside_target_pct'])for k,v in result.items()]);print('FILL',[(k,[(m,round(v[m]['occluded_or_invalid_filled_pixels']/v[m]['wing_mask_pixels']*100,2))for m in 'DV'])for k,v in result.items()])
