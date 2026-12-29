import json,math,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage as nd
P=Path(__file__).parent
# Coordinates manually registered on the actual source image at 1000px width, independently for each wing.
polys={
'fore.L':[(477,151),(445,140),(408,131),(362,123),(319,115),(281,101),(248,87),(215,80),(201,79),(187,84),(176,93),(165,107),(165,114),(184,125),(209,142),(240,158),(274,173),(311,184),(353,190),(402,187),(437,179),(459,171),(475,162)],
'fore.R':[(520,150),(552,137),(578,133),(627,123),(674,114),(723,94),(772,80),(799,75),(817,77),(831,83),(839,93),(834,106),(819,118),(791,136),(755,156),(719,174),(681,184),(640,188),(597,186),(559,180),(539,173),(525,163)],
'hind.L':[(472,199),(444,199),(407,201),(366,204),(319,204),(273,204),(238,204),(210,204),(187,209),(171,220),(160,232),(153,245),(177,257),(212,270),(254,282),(296,291),(339,298),(378,297),(415,292),(439,283),(456,273),(465,259),(465,226)],
'hind.R':[(521,198),(552,198),(586,200),(623,203),(664,205),(706,205),(750,204),(780,203),(802,207),(819,214),(832,226),(839,239),(830,248),(800,262),(765,275),(724,285),(684,293),(643,298),(605,296),(575,291),(551,282),(535,273),(527,252)]
}
# Source-derived pigmentation polygons: opaque brown basal patch, dark pterostigmata. No background texture.
patches={
'fore.L': [[(477,151),(443,141),(398,140),(401,148),(418,154),(435,166),(454,175),(475,166)],[(184,83),(201,78),(222,80),(225,85),(208,85),(192,88)]],
'fore.R': [[(519,151),(553,140),(594,140),(593,147),(574,157),(555,165),(534,175),(520,162)],[(785,78),(800,75),(815,77),(824,82),(807,81),(790,84)]],
'hind.L': [[(471,201),(441,201),(397,205),(400,211),(415,220),(439,233),(458,251),(465,259),(469,230)],[(180,209),(200,203),(216,204),(216,209),(197,210),(187,214)]],
'hind.R': [[(522,200),(555,200),(592,204),(596,209),(581,219),(558,234),(540,250),(528,253),(525,225)],[(781,203),(800,205),(817,211),(813,215),(798,210),(782,209)]]
}
im=Image.open(P/'dorsal.jpg').convert('RGB');W=3000;H=round(im.height*W/im.width);im=im.resize((W,H),Image.Resampling.LANCZOS);a=np.array(im);gray=(.2126*a[:,:,0]+.7152*a[:,:,1]+.0722*a[:,:,2]).astype(np.float32)
# Contrast-based ridge detection; source visibly clear dark veins. Restrict to hand-traced shape and explicitly omit dark basal spots from automated extraction.
def mask(l):
 m=Image.new('1',(W,H));ImageDraw.Draw(m).polygon([(round(x*3),round(y*3))for x,y in l],fill=1);return np.array(m,dtype=bool)
def thinning(im):
 im=im.copy();im[[0,-1],:]=0;im[:,[0,-1]]=0
 for _ in range(60):
  nremove=0
  for phase in (0,1):
   v=im[1:-1,1:-1];pn=[im[:-2,1:-1],im[:-2,2:],im[1:-1,2:],im[2:,2:],im[2:,1:-1],im[2:,:-2],im[1:-1,:-2],im[:-2,:-2]]
   B=sum(p.astype(np.uint8)for p in pn);A=sum((~pn[i]&pn[(i+1)%8]).astype(np.uint8)for i in range(8))
   if phase==0:m=~(pn[0]&pn[2]&pn[4])&~(pn[2]&pn[4]&pn[6])
   else:m=~(pn[0]&pn[2]&pn[6])&~(pn[0]&pn[4]&pn[6])
   rem=v&(B>=2)&(B<=6)&(A==1)&m;nremove+=rem.sum();v[rem]=0
  if nremove==0:break
 return im
# Simplify skeleton edges while preserving junction endpoints. 8-neighbour with diagonal suppressed if orthogonal is available (avoids artificial corner loops).
def graph(im):
 nodes=set(zip(*np.where(im)))
 def nei(p):
  y,x=p;out=[]
  for dy in(-1,0,1):
   for dx in(-1,0,1):
    if (not dx and not dy)or (y+dy,x+dx)not in nodes:continue
    if dx and dy and ((y+dy,x)in nodes or (y,x+dx)in nodes):continue
    out.append((y+dy,x+dx))
  return out
 adj={p:nei(p)for p in nodes};used=set();paths=[]
 def edge(a,b):return tuple(sorted((a,b)))
 def walk(p,q):
  arr=[p,q];used.add(edge(p,q));prev=p;now=q
  while len(adj[now])==2:
   z=adj[now][0]if adj[now][1]==prev else adj[now][1]
   if edge(now,z)in used:break
   used.add(edge(now,z));arr.append(z);prev,now=now,z
  return arr
 for p in sorted(nodes,key=lambda q:(len(adj[q])==2,q)):
  for q in adj[p]:
   if edge(p,q)not in used:paths.append(walk(p,q))
 return paths
def simplify(p,eps=.85):
 if len(p)<3:return p
 f=np.array(p[0]);l=np.array(p[-1]);d=l-f
 q=np.array(p);n=np.linalg.norm(d)
 z=np.abs(np.cross(d,q-f))/n if n else np.linalg.norm(q-f,axis=1)
 i=int(np.argmax(z))
 if z[i]<=eps or i==0 or i==len(p)-1:return [p[0],p[-1]]
 return simplify(p[:i+1],eps)[:-1]+simplify(p[i:],eps)
result={'source_sha256':hashlib.sha256((P/'dorsal.jpg').read_bytes()).hexdigest(),'source_working_width':W,'source_shape':list(a.shape),'manual_polygons':polys,'manual_pigment_patches':patches,'extraction':'dark local contrast ridge detection then thinning and graph extraction, not a measured 3D vein network; roots/pigmented regions manually reconstructed; low-confidence tiny isolated ridge components removed','wing_paths':{},'stats':{}}
review=np.full((H,W,3),(224,224,219),np.uint8)
for k,l in polys.items():
 domain=mask(l);base=np.logical_or.reduce([mask(q)for q in patches[k]]);dist=nd.distance_transform_edt(domain)
 # Use broad local background and contrast; require local dark ridges.
 hpass=nd.gaussian_filter(gray,3.2)-gray;ridge=(hpass>7.5)&(gray<149)&domain&(dist>2)&~nd.binary_dilation(base,iterations=2)
 # Close small gaps without inventing long connections. Separate tiny isolated image noise components.
 ridge=nd.binary_closing(ridge,structure=np.ones((2,2)));labels,N=nd.label(ridge,structure=np.ones((3,3)));counts=np.bincount(labels.ravel());counts[0]=0;ridge=counts[labels]>=7
 sk=thinning(ridge)
 paths=graph(sk);out=[];all_length=0
 for p in paths:
  length=sum(math.dist(a,b)for a,b in zip(p,p[1:]))
  if length<3.5:continue
  sm=simplify(p);q=[[x/3,y/3]for y,x in sm]
  if len(q)<2 or math.dist(q[0],q[-1])<.05 and len(q)==2:continue
  all_length+=length/3
  out.append(q)
 review[domain]=(200,205,205);review[base]=(70,40,24);review[sk]=(25,24,22)
 result['wing_paths'][k]=out
 result['stats'][k]={'ridge_pixels':int(ridge.sum()),'skeleton_pixels':int(sk.sum()),'paths_kept':len(out),'trace_length_thumbnail_px':all_length,'path_vertices':sum(len(q)for q in out)}
(P/'trace.json').write_text(json.dumps(result,separators=(',',':')))
Image.fromarray(review).resize((1500,round(H/2)),Image.Resampling.LANCZOS).save(P/'venation-review.jpg',quality=94)
print(result['stats'])
