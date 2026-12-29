from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np,json
from scipy.ndimage import binary_dilation,binary_closing,binary_fill_holes,gaussian_filter,label,median_filter,distance_transform_edt
D=Path(__file__).resolve().parent;Q=json.load(open(D/'source-contours.json'));R={}
for k,n in [('D','dorsal'),('V','ventral')]:
 im=Image.open(D/(n+'.jpg')).convert('RGB');im=im.resize((2200,round(im.height*2200/im.width)),Image.Resampling.LANCZOS);a=np.asarray(im,dtype=float);h,w=a.shape[:2]
 # Known silhouette mask only excludes potential subject during smooth-background fitting.
 rough=Image.new('1',(w,h));dr=ImageDraw.Draw(rough)
 for q in Q['parts'].values():dr.polygon([tuple(np.array(x)*2)for x in q['manual_'+k]],fill=1)
 dr.rectangle((2*(485 if k=='D' else 465),2*240,2*(635 if k=='D' else 615),2*680),fill=1);dr.rectangle((2*340,2*75,2*755,2*360),fill=1)
 dr.rectangle((2*730,2*750,w,h),fill=1)
 from scipy.ndimage import maximum_filter
 exc=maximum_filter(np.asarray(rough,dtype=np.uint8),size=121)>0
 yy,xx=np.mgrid[0:h:12,0:w:12];x=(xx-w/2)/(w/2);y=(yy-h/2)/(h/2);cols=[x**i*y**j for i in range(5)for j in range(5-i)];B=np.stack(cols,axis=-1);keep=~exc[yy,xx];co=np.linalg.lstsq(B[keep],a[yy[keep],xx[keep]],rcond=None)[0]
 # Full low-degree background fit, then color difference.
 y=(np.arange(h)-h/2)/(h/2);x=(np.arange(w)-w/2)/(w/2);bg=np.zeros_like(a)
 for co0,(i,j)in zip(co,[(i,j)for i in range(5)for j in range(5-i)]):bg+= x[None,:,None]**i*y[:,None,None]**j*co0
 diff=np.linalg.norm(gaussian_filter(a,(1.0,1.0,0))-bg,axis=-1);mask=(diff>20)&exc
 # Exclude calibration bar, connect subject and fill actual dark patterns, not missing perimeter.
 mask[2*771:,2*730:]=0;mask=binary_closing(mask,iterations=3);labs,nc=label(mask);counts=np.bincount(labs.ravel());counts[0]=0;largest=np.argmax(counts);mask=binary_fill_holes(labs==largest);np.save(D/f'{k}-silhouette.npy',mask)
 out=Image.fromarray(np.uint8(mask)*255).resize((1100,h//2));out.save(D/f'{k}-silhouette.png');R[k]={'fit_sample_count':int(keep.sum()),'foreground_area_pixels_2200wide':int(mask.sum()),'threshold_RGB_distance':20,'background_model':'degree-four robust region-excluded smooth polynomial'}
(D/'silhouette-qa.json').write_text(json.dumps(R,indent=2))
