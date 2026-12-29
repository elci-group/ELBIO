from PIL import Image
from pathlib import Path
import numpy as np,json,hashlib
D=Path(__file__).resolve().parent
def img(name,w):
 im=Image.open(D/name).convert('RGB');return np.asarray(im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS),float)/255
M=img('maxson-dorsal.jpg',850);K=img('Kohl-worker-reference.jpg',1000)
def med(a,box):
 x0,y0,x1,y1=box;return np.rint(np.median(a[y0:y1,x0:x1,:].reshape((-1,3)),axis=0)*255).astype(int).tolist()
# Photo dorsal pigment profile from central abdomen, excludes stem/support and surrounding pixels.
# Body coordinate is dimensionless axial arc; not matched to exact CT individual.
y0,y1=466,630;raw=np.median(M[y0:y1,400:464,:],axis=1)
# Median profile dark/golden bands, smooth photography-noise not actual metrology.
profile=[]
for i in np.linspace(0,len(raw)-1,128):
 j=int(round(i));profile.append(np.median(raw[max(0,j-2):min(len(raw),j+3)],axis=0))
p=np.array(profile)
# Keep realistic lower albedo than lit specimen photo. Preserve relative pigment hue/profile.
p=np.clip(p*.88,0,1)
hair={'thorax_hair_lit':med(K,(560,212,591,235)),'thorax_hair_shadow':med(K,(549,263,573,285)),'head_dark':med(K,(641,250,657,271)),'compound_eye_dark':med(K,(624,319,635,343)),'leg_dark':med(K,(472,334,482,354)),'thorax_dark':med(M,(414,355,449,383)),'abdomen_gold':med(M,(408,487,459,510)),'abdomen_dark':med(M,(390,531,462,540)),'wing_vein':med(M,(290,336,307,343))}
out={'abdomen_source':'maxson.erin specimen0039 (female), CC BY2.0','palette_source':'Bernie Kohl 2009 A. mellifera carnica adult worker public domain; maxson dorsal specimen CC BY2.0','dorsal_crop_preview_pixels':[400,466,464,630],'abdomen_profile_RGB8':[np.rint(r*255).astype(int).tolist() for r in p],'palette_RGB8':hair,'scope':'Estimated art pigmentation from different specimens; not actual CT source coloration, reflectance, sex or subspecies proof. No photographed backgrounds/pins copied.'}
(D/'palette.json').write_text(json.dumps(out,indent=2));print(json.dumps(hair))
