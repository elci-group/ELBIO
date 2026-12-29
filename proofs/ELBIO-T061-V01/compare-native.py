from pathlib import Path
from PIL import Image
import numpy as np,hashlib,json
D=Path(__file__).resolve().parent
def read(p):return np.array(Image.open(p).convert('RGB'),np.int16)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a={}
for key in ('profile','3q'):
 flat=D/('native-'+key);smooth=D/('smooth-'+key);x=read(flat/'on.ppm');y=read(smooth/'on.ppm');z=read(smooth/'off.ppm')
 bg=x[0,0];mx=(x!=bg).any(axis=-1);my=(y!=bg).any(axis=-1);mz=(z!=bg).any(axis=-1)
 assert np.array_equal(mx,my)and np.array_equal(my,mz)
 # Compare adjacent RGB finite differences only within common visible surface. Not a perceptual score or anatomy validation.
 def grad(a):
  g=[]
  for j in (0,1):
   x=np.diff(a.astype(float),axis=j);m=mx[1:,:]&mx[:-1,:] if j==0 else mx[:,1:]&mx[:,:-1];g.extend(np.linalg.norm(x,axis=-1)[m].tolist())
  return float(np.mean(g)),float(np.percentile(g,95))
 ga,gb=grad(x),grad(y)
 a[key]={'dimensions':[x.shape[1],x.shape[0]],'flat_smooth_same_silhouette_mask_pixels':int(mx.sum()),'flat_to_smooth_changed_pixels':int((x!=y).any(axis=-1).sum()),'smooth_native_luminar_on_off_changed':int((y!=z).any(axis=-1).sum()),'flat_same_mask_mean_adjacent_rgb_delta':ga[0],'smooth_same_mask_mean_adjacent_rgb_delta':gb[0],'flat_same_mask_p95_adjacent_rgb_delta':ga[1],'smooth_same_mask_p95_adjacent_rgb_delta':gb[1],'flat_raw_sha256':{k:sha(flat/(k+'.ppm'))for k in ('on','off')},'smooth_raw_sha256':{k:sha(smooth/(k+'.ppm'))for k in ('on','off')}}
(D/'native-visual-comparison.json').write_text(json.dumps(a,indent=2));print(json.dumps(a,indent=2))
