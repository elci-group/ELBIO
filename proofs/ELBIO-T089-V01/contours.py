"""Independent four-wing traces from two same-accession photographs. All coordinates preview pixels (1100 width)."""
import numpy as np,json,math,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt,median_filter,gaussian_filter1d
from scipy.interpolate import RBFInterpolator
from matplotlib.path import Path as MPath
D=Path(__file__).resolve().parent
# Each paired sequence starts at the wing attachment, goes along leading margin, apical/outer margin, then trailing margin and back to attachment.
# L/R denote anatomical/local dorsal image left and right; V source is the opposite view, so sides necessarily exchange.
P={
'Fore.L':{
'D':[(528,378),(518,349),(494,316),(460,282),(418,246),(371,209),(326,177),(280,145),(238,117),(198,94),(161,78),(127,67),(108,64),(88,67),(80,80),(78,101),(74,124),(71,148),(60,175),(76,188),(87,205),(93,225),(102,249),(99,272),(108,295),(105,315),(113,339),(127,363),(148,384),(170,398),(196,407),(225,409),(264,406),(305,401),(350,393),(394,389),(442,385),(486,379),(514,380)],
'V':[(564,373),(580,344),(606,310),(641,279),(681,245),(726,205),(772,171),(817,139),(862,109),(904,83),(939,70),(967,63),(988,62),(1005,68),(1014,82),(1017,102),(1021,126),(1028,149),(1040,172),(1025,184),(1016,200),(1012,221),(1000,244),(1003,264),(996,286),(1001,309),(994,337),(981,361),(962,382),(938,398),(913,406),(887,410),(849,407),(808,403),(765,395),(718,387),(666,380),(610,375),(582,377)],
'outer':(3,32),
'veinD':[[(527,370),(450,318),(365,258),(310,205),(220,150),(116,84)],[(527,376),(449,349),(369,310),(310,267),(264,230),(116,167)],[(530,379),(452,371),(375,346),(319,323),(252,296),(155,291)],[(530,382),(449,388),(362,383),(280,367),(205,356),(139,355)]],
'innerD':[(366,258),(310,267),(375,346),(282,367)],'innerV':[(719,245),(783,257),(712,335),(826,362)]},
'Fore.R':{
'D':[(590,377),(602,348),(626,314),(662,278),(701,242),(747,205),(793,171),(836,139),(879,110),(918,84),(955,63),(982,55),(1000,54),(1015,61),(1024,77),(1026,97),(1031,117),(1032,141),(1040,160),(1025,174),(1014,189),(1012,209),(1004,232),(1007,251),(1002,273),(1006,297),(1000,324),(984,350),(965,373),(939,389),(913,397),(884,400),(849,397),(810,393),(766,388),(722,385),(674,383),(628,377),(605,378)],
'V':[(512,373),(501,345),(474,311),(439,279),(399,245),(354,207),(310,174),(266,143),(221,115),(180,91),(143,72),(116,62),(96,60),(80,66),(73,81),(70,103),(66,124),(60,149),(49,168),(62,182),(74,197),(79,217),(85,241),(82,260),(88,281),(85,306),(93,333),(109,359),(127,380),(153,395),(178,405),(207,410),(242,406),(282,401),(327,390),(370,383),(421,375),(474,371),(497,375)],
'outer':(3,32),
'veinD':[[(589,370),(668,309),(746,252),(806,205),(891,149),(995,77)],[(590,378),(677,344),(755,307),(811,264),(860,228),(995,155)],[(589,379),(676,370),(757,344),(813,320),(872,293),(975,287)],[(588,382),(677,384),(754,380),(823,365),(898,352),(977,350)]],
'innerD':[(746,252),(811,264),(757,344),(823,365)],'innerV':[(354,243),(288,257),(342,338),(275,361)]},
'Hind.L':{
'D':[(530,405),(499,409),(465,409),(425,411),(380,414),(338,419),(298,425),(265,426),(238,436),(216,450),(197,465),(182,485),(174,508),(166,533),(162,553),(156,574),(154,588),(167,606),(180,622),(189,638),(185,658),(192,678),(198,696),(196,717),(206,735),(223,731),(241,727),(260,735),(280,744),(292,751),(311,746),(333,755),(352,757),(370,763),(390,757),(406,748),(423,726),(441,701),(461,674),(481,642),(502,610),(519,579),(533,548),(543,515),(540,476),(535,442)],
'V':[(562,405),(594,407),(629,407),(669,412),(713,417),(754,425),(794,432),(825,437),(853,448),(878,464),(900,480),(917,500),(927,521),(936,545),(942,565),(946,582),(945,594),(933,608),(919,623),(913,639),(915,659),(910,679),(903,697),(907,717),(896,732),(880,729),(862,725),(842,734),(823,744),(809,750),(786,746),(768,755),(748,760),(730,765),(710,759),(693,749),(676,729),(659,703),(639,676),(616,644),(594,613),(578,583),(565,551),(556,518),(554,478),(558,442)],
'outer':(8,43),
'veinD':[[(530,410),(451,442),(369,457),(281,462),(207,483)],[(530,413),(460,464),(388,490),(305,514),(179,541)],[(532,415),(474,492),(432,541),(354,599),(210,670)],[(532,417),(493,518),(466,582),(421,644),(365,746)]],
'innerD':[(369,457),(388,490),(432,541),(466,582)],'innerV':[(731,449),(708,490),(661,541),(625,585)]},
'Hind.R':{
'D':[(590,406),(620,408),(657,410),(698,409),(740,411),(782,416),(820,420),(851,429),(877,438),(901,451),(922,466),(939,485),(948,506),(954,530),(961,553),(958,573),(948,589),(936,605),(924,622),(915,638),(919,657),(910,680),(916,697),(919,712),(904,720),(888,714),(869,711),(849,721),(833,734),(818,739),(798,734),(779,743),(759,751),(743,760),(724,755),(706,746),(690,728),(671,701),(650,673),(632,645),(614,612),(597,580),(584,550),(575,516),(579,478),(584,442)],
'V':[(512,405),(482,408),(446,410),(405,412),(365,414),(322,420),(286,425),(253,432),(225,441),(200,454),(178,469),(162,491),(155,514),(150,537),(141,558),(138,579),(147,595),(160,611),(173,629),(185,643),(182,662),(177,682),(181,700),(175,715),(188,724),(205,719),(224,716),(246,727),(263,738),(279,744),(300,741),(319,750),(341,759),(356,768),(373,762),(391,752),(409,733),(428,705),(446,678),(465,649),(484,618),(501,587),(513,553),(523,519),(522,479),(517,443)],
'outer':(8,43),
'veinD':[[(590,410),(669,442),(751,455),(837,460),(915,483)],[(590,413),(658,464),(733,489),(817,514),(946,540)],[(589,415),(645,491),(689,540),(768,598),(910,665)],[(589,417),(628,517),(656,581),(701,646),(752,744)]],
'innerD':[(751,455),(733,489),(689,540),(656,581)],'innerV':[(365,451),(387,491),(432,544),(470,589)]},
}
# Dorsal source bar endpoints (preview frame): 758.2–970.1, 10mm. Ventral: 826.5–1043.0.
BAR={'D':[758.2,970.1],'V':[826.5,1043.0]};scale=10/(BAR['D'][1]-BAR['D'][0]);vscale=10/(BAR['V'][1]-BAR['V'][0]);CX=560.;CY=388.;VCX=536.;VCY=378.
IMS={k:Image.open(D/f'{n}.jpg').convert('RGB').resize((2200,round(Image.open(D/f'{n}.jpg').height*2200/Image.open(D/f'{n}.jpg').width)),Image.Resampling.LANCZOS)for k,n in [('D','dorsal'),('V','ventral')]}
# Subpixel contour refinement using actual local silhouette luminance gradient in ±5px band.
# The interior seam and hidden root attachment are kept manual (never gradient-snapped).
GR={k:gaussian_filter(np.asarray(im,dtype=float).mean(2),1.3)for k,im in IMS.items()};RGB={k:gaussian_filter(np.asarray(im,dtype=float),sigma=(1.0,1.0,0))for k,im in IMS.items()}
def signed(q):return np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))*.5
def sample(im,p):return map_coordinates(im,[p[...,1]*2,p[...,0]*2],order=1,mode='nearest')
def densify(q,lim,k):
 q=np.asarray(q,float);n=len(q);pts=[];ds=[];inds=[];norms=[];ori=np.sign(signed(q));mask=np.load(D/f'{k}-silhouette.npy');dist=(distance_transform_edt(mask)-distance_transform_edt(~mask))*.5
 for i in range(n):
  a=q[i];b=q[(i+1)%n];delta=b-a;l=np.linalg.norm(delta);N=max(1,int(np.ceil(l/2.8)));normal=ori*np.array([delta[1],-delta[0]])/l
  for j in range(N):
   t=j/N;pt=(1-t)*a+t*b;off=0.
   if lim[0]<=i<lim[1]:
    offsets=np.arange(-17.,36.01,.5);at=pt+offsets[:,None]*normal;val=sample(dist,at);rr=np.where((val[:-1]>=0)&(val[1:]<0))[0]
    if len(rr):
     step=rr[np.argmin(abs(offsets[rr]))];off=float(offsets[step]+.5*(val[step]/(val[step]-val[step+1])))
   pts.append(pt);ds.append(off);inds.append(i);norms.append(normal)
 pts=np.asarray(pts);ds=np.asarray(ds);idx=np.asarray(inds);norms=np.asarray(norms);allowed=(idx>=lim[0])&(idx<lim[1]);
 # Stabilise source-edge registration across neighboring points; true scallops remain in manually
 # traced control polygon and measured dense signed-distance crossings. No silhouette smoothing claim below 0.13mm.
 ds=gaussian_filter1d(median_filter(ds,size=5,mode='wrap'),.85,mode='wrap');ds[~allowed]=0;pts+=norms*ds[:,None]
 return pts,ds,idx
def clean_ring(points):
 p=np.asarray(points,float);removed=0
 for _ in range(20):
  a=p;b=np.roll(p,-1,axis=0);r=b-a;n=len(p);cr=lambda u,v:u[...,0]*v[...,1]-u[...,1]*v[...,0];ca=a[:,None,:]-a[None,:,:];o1=cr(r[:,None,:],-ca);o2=cr(r[:,None,:],b[None,:,:]-a[:,None,:]);o3=cr(r[None,:,:],ca);o4=cr(r[None,:,:],b[:,None,:]-a[None,:,:]);z=(o1*o2<-1e-8)&(o3*o4<-1e-8)&np.triu(np.ones((n,n),dtype=bool),2);pairs=np.argwhere(z)
  if not len(pairs):break
  i,j=map(int,pairs[0]);gap=j-i;assert min(gap,n-gap)<14,(i,j,n)
  inter=a[i]+r[i]*float(cr(a[j]-a[i],r[j])/cr(r[i],r[j]))
  if gap<n-gap:p=np.vstack([p[:i+1],inter,p[j+1:]])
  else:p=np.vstack([inter,p[i+1:j+1]])
  removed+=1
 else:raise ValueError('too many crossing loops')
 return p,removed
qa={'scale_mm_per_dorsal_preview_px':scale,'scale_mm_per_ventral_preview_px':vscale,'bar_preview_endpoints':BAR,'source_coordinate_origin_dorsal':[CX,CY],'source_coordinate_origin_ventral':[VCX,VCY],'wing_geometry_scope':'Actual projected dorsal contours, distinct each wing. Hidden root and overlapping seams hand interpolated. Nominal depth/vein relief inferred, not measured. Independent ventral contours and approximate homologous landmark warp.' ,'parts':{}}
# Two independent contour traces and homologous keypoint warp. Mesh geometry remains dorsal projection.
for n,d in P.items():
 a=np.asarray(d['D'],float);b=np.asarray(d['V'],float);assert a.shape==b.shape,(n,a.shape,b.shape)
 # Hindwing leading root overlaps the forewing in the real photograph; extend the hidden seam only.
 visible_a=a.copy();visible_b=b.copy()
 if n.startswith('Hind'):
  f=P['Fore.'+n[-1]]
  # Use the actual forewing trailing source curve as a hidden-overlap constraint.
  # At each corresponding outlined hind proximal point, cover its inferred extension
  # 10–15 source px (0.47–0.71mm) behind the photographed foreground forewing.
  for m,k in [(a,'D'),(b,'V')]:
   q=np.asarray(f[k],float)[29:];q=np.vstack([q,np.asarray(f[k][0],float)]);order=np.argsort(q[:,0]);xp=q[order,0];yp=q[order,1]
   below=np.interp(m[:9,0],xp,yp)-np.array([12,14,14,13,12,11,9,6,2]);m[:9,1]=np.minimum(m[:9,1],below)
 ad,offs,di=densify(a,d['outer'],'D');bd,offv,vi=densify(b,d['outer'],'V');ad,nad=clean_ring(ad);bd,nbd=clean_ring(bd);qa['parts'][n]={'manual_D':a.tolist(),'manual_V':b.tolist(),'visible_manual_D':visible_a.tolist(),'visible_manual_V':visible_b.tolist(),'outer_segments':d['outer'],'tiny_self_crossing_loops_removed_D':nad,'tiny_self_crossing_loops_removed_V':nbd,'refined_D':ad.tolist(),'refined_V':bd.tolist(),'D_refined_points':len(ad),'V_refined_points':len(bd),'D_snapped':int(np.count_nonzero(offs)),'V_snapped':int(np.count_nonzero(offv)),'D_max_snap_px':float(abs(offs).max()),'V_max_snap_px':float(abs(offv).max()),'veinD':d['veinD'],'internal_landmarks_D':d['innerD'],'internal_landmarks_V':d['innerV']}
qa['dorsal_wingspan_mm']=(max(np.asarray(d['refined_D'])[:,0].max()for d in qa['parts'].values())-min(np.asarray(d['refined_D'])[:,0].min()for d in qa['parts'].values()))*scale
qa['ventral_independent_wingspan_mm']=(max(np.asarray(d['refined_V'])[:,0].max()for d in qa['parts'].values())-min(np.asarray(d['refined_V'])[:,0].min()for d in qa['parts'].values()))*vscale
(D/'source-contours.json').write_text(json.dumps(qa,indent=2))
# Source projection check overlay. Only for evidence, not texture atlas.
for k in 'DV':
 im=IMS[k].resize((1100,IMS[k].height//2));dr=ImageDraw.Draw(im);colors=['#4aff76','#ee8aff','#48d8ff','#ffcb6f']
 for (n,d),co in zip(qa['parts'].items(),colors):
  p=[tuple(q)for q in d['refined_'+k]];dr.line(p+[p[0]],fill=co,width=2);dr.text(p[0],n,fill=co)
 im.save(D/f'{k}-contour-review.jpg',quality=94)
print({k:v for k,v in qa.items()if k!='parts'});print({n:(d['D_refined_points'],d['D_snapped'],d['V_refined_points'],d['V_snapped'])for n,d in qa['parts'].items()})
