"""Distinct adult Aglais urticae reconstructed from same-accession paired dorsal/ventral photos."""
import bpy,bmesh,math,random,os,json,hashlib,collections,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent;Q=json.load(open(D/'source-contours.json'));T=json.load(open(D/'texture-receipts.json'));OPT=json.load(open(D/'optics.json'));pages=OPT['pages'];SCALE=Q['scale_mm_per_dorsal_preview_px'];VS=Q['scale_mm_per_ventral_preview_px'];CX,CY=Q['source_coordinate_origin_dorsal'];VCX,VCY=Q['source_coordinate_origin_ventral'];rng=np.random.default_rng(8901)
assert hashlib.sha256((D/'dorsal.jpg').read_bytes()).hexdigest()=='cf7e120bf2bff9cd9f1dde74246f1fbb0019c9af8a224d0a5e307e9881149f91' and hashlib.sha256((D/'ventral.jpg').read_bytes()).hexdigest()=='46f55c6e9d6fbfab0a79f2086a23c3201f2b527a22c24b03dd81a30ee7691587'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1;s.unit_settings.length_unit='MILLIMETERS';asset=bpy.data.collections.new('FAUNA | T089-V01 Aglais urticae / MHNT CUT 2013 3 14');s.collection.children.link(asset);studio=bpy.data.collections.new('PREVIEW | macro studio');s.collection.children.link(studio)
s['asset_id']='ELBIO-T089-V01';s['scope']='One same-accession adult photo-derived reconstruction; dorsal contour measured 46.457mm; depth/art optics/pose not measured; no production or SOTA';s['licence']='CC BY-SA4.0, Didier Descouens / Muséum de Toulouse, MHNT CUT 2013 3 14; derivative attribution and changes in text block'
txt=bpy.data.texts.new('SOURCE AND LICENCE');txt.write('Didier Descouens, Aglais urticae MHNT CUT 2013 3 14 Cahors photos (dorsal and ventral), 10 June 2015, Muséum de Toulouse, CC BY-SA4.0 https://creativecommons.org/licenses/by-sa/4.0/. Source URLs: https://commons.wikimedia.org/wiki/File:Aglais_urticae_MHNT_CUT_2013_3_14_Cahors_Dos.jpg and https://commons.wikimedia.org/wiki/File:Aglais_urticae_MHNT_CUT_2013_3_14_Cahors_Ventre.jpg . Modifications: independent four-wing source silhouettes, approximate registration, masked/resampled/fill texture atlas, reconstructed depth, closed shells, organic body sections and appendages, art setae, rig, TexMat role proxies. One adult candidate, not a scan or live individual; inferred hidden overlaps and depth; HOLD optics/gait/production. Derived master and photo texture files CC BY-SA4.0. Historical RUGID materials retain existing terms.\n')
IM={};PIX={};MAT={};objects=[];bone={};qa={'asset_id':'ELBIO-T089-V01','source_dorsal_projection_mm':Q['dorsal_wingspan_mm'],'source_independent_ventral_projection_mm':Q['ventral_independent_wingspan_mm'],'wing_mesh':{},'components':{},'depth':'Nominal wing shell .018–.043mm, artist camber and source-projected vein relief, no actual z measurement; 4 distinct wings','scope':'Editable finite surface reconstruction from two views; distinct measured dorsal contour, approximate other geometry/gait. HOLD visual/fold mechanics/production.'}
def load(path,sha):
 assert hashlib.sha256((D/path).read_bytes()).hexdigest()==sha;im=bpy.data.images.load(str(D/path),check_existing=True);im.pack();a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);PIX[path]=a.reshape(im.size[1],im.size[0],4)[:,:,:3];IM[path]=im;return im
def mat(name,pg,im=None):
 m=bpy.data.materials.new(name);m.use_nodes=True;m['texmat_page']=pg;m['texmat_id']=pg;m['texmat_role']=pages[str(pg)]['name'];m['texmat_page_sha256']=pages[str(pg)]['sha256'];m['source_optics']='photo-derived art pigment; microstructure proxy, not measured';n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=pages[str(pg)]['roughness_proxy'];bs.inputs['Specular IOR Level'].default_value=.25 if pg!=81 else .31
 if im:
  tx=n.new('ShaderNodeTexImage');tx.image=im;tx.extension='EXTEND';uv=n.new('ShaderNodeUVMap');uv.uv_map='PhotoUV';l.new(uv.outputs['UV'],tx.inputs['Vector']);l.new(tx.outputs['Color'],bs.inputs['Base Color']);m['photo_file']=str(im.name)
 else:
  a=n.new('ShaderNodeVertexColor');a.layer_name='Pigment';l.new(a.outputs['Color'],bs.inputs['Base Color'])
 if pg in (77,78,80):
  uv=n.new('ShaderNodeUVMap');uv.uv_map='TexMatUV';no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=12;no.inputs['Detail'].default_value=2;bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.18;bu.inputs['Distance'].default_value=.000003;l.new(uv.outputs['UV'],no.inputs['Vector']);l.new(no.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs['Normal'],bs.inputs['Normal'])
 if pg in (77,78,83):bs.inputs['Sheen Weight'].default_value=.13
 MAT[name]=m;return m
def loadmat(n,k,pg):
 inf=T['parts'][n][k]if n!='Body'else T['body'][k];im=load(inf['image'],inf['sha256']);return mat(n+' '+k+' paired specimen atlas',pg,im)
WM={n:{k:loadmat(n,k,77 if k=='D'else 78)for k in 'DV'}for n in Q['parts']};ED={n:mat(n+' source-derived edge',79,IM[T['parts'][n]['D']['image']])for n in Q['parts']};BD={k:loadmat('Body',k,80)for k in 'DV'};CUT=mat('Appendage cuticle',82);EYE=mat('Compound eye proxy',81);HAIR=mat('Scale and fine body setae',83)
def linear(c):
 c=np.clip(np.asarray(c,dtype=float)/255.,0,1);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def sample(im,uv):
 h,w=im.shape[:2];u=np.clip(uv[...,0]*(w-1),0,w-1);v=np.clip(uv[...,1]*(h-1),0,h-1);i=u.astype(int);j=v.astype(int);u=u-i;v=v-j;a=im[j,i];b=im[j,np.minimum(i+1,w-1)];c=im[np.minimum(j+1,h-1),i];e=im[np.minimum(j+1,h-1),np.minimum(i+1,w-1)];return (a*(1-u[...,None])+b*u[...,None])*(1-v[...,None])+(c*(1-u[...,None])+e*u[...,None])*v[...,None]
def puv(p,info):
 x0,y0,x1,y1=info['crop_xyxy_2200'];p=np.asarray(p,float)*2;return np.stack([(p[...,0]-x0)/(x1-x0),1-(p[...,1]-y0)/(y1-y0)],axis=-1)
def xy(p):p=np.asarray(p,float);return np.stack([(p[...,0]-CX)*SCALE,(CY-p[...,1])*SCALE],axis=-1)
def dp(p):p=np.asarray(p,float);return np.stack([CX+p[...,0]/SCALE,CY-p[...,1]/SCALE],axis=-1)
def vp(p):p=np.asarray(p,float);return np.stack([VCX-p[...,0]/VS,VCY-p[...,1]/VS],axis=-1)
def inpoly(q,poly):
 inside=np.zeros(len(q),bool);x,y=q.T
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  inside^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-30)+a[0])
 return inside
def orient_closed(V,F,uv,pig):
 # Enforce opposite traversal on every shared directed edge; preserve corresponding
 # per-corner photo UV and pigment order in each actual flipped face. Then orient each
 # connected component outward by its signed volume (not just one aggregate).
 F=F.copy();uv=uv.copy();pig=pig.copy();edge=collections.defaultdict(list)
 for i,q in enumerate(F):
  for j in range(3):a,b=int(q[j]),int(q[(j+1)%3]);edge[tuple(sorted((a,b)))].append((i,a<b))
 assert all(len(lst)==2 for lst in edge.values())
 adj=[[]for _ in F]
 for (a,da),(b,db) in edge.values():flag=(da==db);adj[a].append((b,flag));adj[b].append((a,flag))
 flip=np.full(len(F),-1,dtype=np.int8);comps=[]
 for i in range(len(F)):
  if flip[i]>=0:continue
  flip[i]=0;queue=[i];comp=[]
  while queue:
   u=queue.pop();comp.append(u)
   for v,k in adj[u]:
    x=int(flip[u])^int(k)
    if flip[v]<0:flip[v]=x;queue.append(v)
    else:assert flip[v]==x
  comps.append(comp)
 def apply(mask):F[mask]=F[mask][:,::-1];uv[mask]=uv[mask][:,::-1];pig[mask]=pig[mask][:,::-1]
 apply(flip==1);out=0
 for c in comps:
  v=V[F[c]].astype(float);v-=v[0,0];volume=float(np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()/6)
  if volume<0:apply(np.array(c,int));out+=1
  assert abs(volume)>1e-25,(len(c),volume)
 return F,uv,pig,int(np.count_nonzero(flip==1)),out
def mesh(name,V,F,mats,mi,uv,pig,part):
 V=np.asarray(V,np.float32)*.001;F=np.asarray(F,np.int32);mi=np.asarray(mi,np.int32);uv=np.asarray(uv,np.float32);pig=np.asarray(pig,np.float32);assert F.shape[1]==3 and uv.shape==(len(F),3,2) and pig.shape==(len(F),3,3),name
 F,uv,pig,flipped,outward=orient_closed(V,F,uv,pig);me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],F.tolist());me.update();ob=bpy.data.objects.new(name,me);asset.objects.link(ob);objects.append((ob,part));ob['bone']=part;ob['adjacency_winding_faces_corrected']=flipped;ob['connected_components_flipped_outward']=outward
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));roles=np.array([mats[i]['texmat_page']for i in mi],np.int32)
 for key in ('texmat_page','TexMatPage'):a=me.attributes.new(key,'INT','FACE');a.data.foreach_set('value',roles)
 u=me.uv_layers.new(name='PhotoUV');u.data.foreach_set('uv',uv.ravel());metric=me.uv_layers.new(name='TexMatUV');vv=V[F].astype(float);nn=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);assert (np.linalg.norm(nn,axis=1)>1e-16).all(),name;axis=np.argmax(np.abs(nn),axis=1);uv2=np.empty_like(uv)
 for k in range(3):d=[j for j in range(3)if j!=k];uv2[axis==k]=vv[axis==k][:,:,d]*2000
 metric.data.foreach_set('uv',uv2.ravel());a=me.color_attributes.new(name='Pigment',domain='CORNER',type='FLOAT_COLOR');rgba=np.ones((len(F),3,4),np.float32);rgba[:,:,:3]=pig;a.data.foreach_set('color',rgba.ravel());me.update();return ob
# Four physically independent closed shells, true source-projected contour, constrained Delaunay interior.
WING={};rootxy={}
for n,p in Q['parts'].items():
 poly=xy(np.asarray(p['refined_D']));# consistent CCW in actual world x/y plane
 if np.sum(poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1))<0:poly=poly[::-1]
 # Remove almost coincident points; actual maximum source trace displacement <0.01mm here.
 keep=np.linalg.norm(poly-np.roll(poly,1,axis=0),axis=1)>.008;poly=poly[keep];N=len(poly);step=float(os.environ.get('WING_STEP_MM','.22'));xx,yy=np.meshgrid(np.arange(poly[:,0].min()+step/2,poly[:,0].max(),step),np.arange(poly[:,1].min()+step/2,poly[:,1].max(),step));g=np.stack([xx,yy],axis=-1).reshape(-1,2);g=g[inpoly(g,poly)];g=g[cKDTree(poly).query(g)[0]>.048];coords=np.vstack([poly,g]);ret=delaunay_2d_cdt([Vector(x)for x in coords],[(i,(i+1)%N)for i in range(N)],[list(range(N))],1,.00001);a=np.asarray(ret[0],float);f=np.asarray(ret[2],int);assert f.shape[1]==3 and len(f)>700,n
 # Orientation and exact area coverage. Wing rise and vein relief are authored depth proxies.
 v=a[f];ar=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);f[ar<0]=f[ar<0][:,::-1];area=float(np.abs(ar).sum()/2);p_area=abs(float(np.sum(poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1))*.5));assert abs(area-p_area)/p_area<.001,(n,area,p_area)
 root=xy(np.asarray(p['manual_D'][0]));rootxy[n]=root;t=np.clip(np.abs(a[:,0]-root[0])/max(abs(poly[:,0]-root[0])),0,1);isfore=n.startswith('Fore');z=(.48 if isfore else .04)+(.30 if isfore else .19)*np.sin(t*np.pi*.85)+.055*np.sin(t*np.pi*2)*(a[:,1]/16)
 # Measured 2D vein routes; tiny depth added without claiming microscopic thickness measurement.
 vein=np.full(len(a),100.);
 for line in p['veinD']:
  q=xy(np.asarray(line))
  for A,B in zip(q[:-1],q[1:]):
   dr=B-A;u=np.clip(((a-A)@dr)/(dr@dr),0,1);vein=np.minimum(vein,np.linalg.norm(a-(A+u[:,None]*dr),axis=1))
 z+=.022*np.exp(-(vein/.10)**2);th=.020+.024*(1-t)**.65;V=np.vstack([np.column_stack([a,z+th/2]),np.column_stack([a,z-th/2])]);nn=len(a)
 # Closed edge shell follows actual triangulated boundary including any CDT subdivisions.
 edgecount=collections.Counter(tuple(sorted((int(q[i]),int(q[(i+1)%3]))))for q in f for i in range(3));edgeor={tuple(sorted((int(q[i]),int(q[(i+1)%3])))):(int(q[i]),int(q[(i+1)%3]))for q in f for i in range(3)};edges=[edgeor[e]for e,vv in edgecount.items()if vv==1];fs0=f;fs1=f[:,::-1]+nn;fs2=[]
 for i,j in edges:fs2 += [(j,i,i+nn),(j,i+nn,j+nn)]
 F=np.vstack([fs0,fs1,np.asarray(fs2,int)]);mi=np.r_[np.zeros(len(fs0),int),np.ones(len(fs1),int),np.full(len(fs2),2,int)]
 photos=dp(a);w=T['parts'][n]['warp'];rb=RBFInterpolator(np.array(w['anchors_D']),np.array(w['anchors_V']),kernel='thin_plate_spline',smoothing=w['smoothing'],degree=1);vphotos=rb(photos);uD=puv(photos,T['parts'][n]['D']);uV=puv(vphotos,T['parts'][n]['V']);u=np.concatenate([uD[fs0],uV[fs1-nn],uD[np.asarray(fs2)%nn]],axis=0)
 imD=PIX[T['parts'][n]['D']['image']];imV=PIX[T['parts'][n]['V']['image']];pig=np.concatenate([sample(imD,uD[fs0]),sample(imV,uV[fs1-nn]),sample(imD,uD[np.asarray(fs2)%nn])*.80],axis=0)
 ob=mesh(n+' independently trace-derived layered wing',V,F,[WM[n]['D'],WM[n]['V'],ED[n]],mi,u,pig,n);ob['source_outline_points']=N;ob['source_hidden_overlap']='nominal proximal seam under adjacent wing, unobserved pigment nearest-source continuation';ob['source_photo_warp']='independent corresponding ventral photo with fold-checked smooth registration';bone[n]=((root[0],root[1],(.46 if isfore else .03)),(float(root[0]+(-1 if n.endswith('L')else 1)*7),float(root[1]),.45 if isfore else .03),'Thorax');WING[n]=(ob,a,z,edges,root,imD,uD)
 qa['wing_mesh'][n]={'actual_projected_contour_vertices':N,'surface_vertices':nn,'surface_triangles_each_side':len(f),'closed_edge_triangles':len(fs2),'source_polygon_area_mm2':p_area,'actual_mesh_projected_area_mm2':area,'relative_area_error':abs(area-p_area)/p_area,'minimum_thickness_mm':float(th.min()),'maximum_thickness_mm':float(th.max()),'boundary_edges':len(edges),'source_ventral_warp':{k:v for k,v in w.items()if k not in ('anchors_D','anchors_V')}};print('WING',n,nn,len(F),flush=True)
# Source-projected biological body regions (separate asymmetric left/right rings) with inferred depth.
bone['Root']=((0,-.1,-.2),(0,1,-.2),None);bone['Thorax']=((0,-1.8,0),(0,1.5,0),'Root');bone['Head']=((0,1.5,0),(0,3.9,.1),'Thorax');bone['Abdomen']=((0,-4.6,0),(0,-10.5,-.2),'Thorax')
# Rows: observed source y, left x, right x, inferred z-radius, z-centre (millimetres).
rows={
 'Head':[(294,552,569,.23,.12),(305,542,578,.57,.12),(316,532,588,.92,.12),(329,530,589,.94,.08),(341,533,589,.86,.07),(355,540,584,.65,.04),(366,550,573,.32,.02)],
 'Thorax':[(346,545,576,.62,.05),(359,535,588,1.02,.13),(377,522,600,1.45,.15),(393,516,608,1.70,.19),(410,515,609,1.72,.18),(431,518,606,1.63,.16),(452,521,604,1.50,.12),(470,524,600,1.32,.08),(488,530,594,1.05,.02),(506,539,586,.63,-.04),(516,548,578,.33,-.05)],
 'Abdomen':[(490,541,584,.60,-.04),(499,532,594,.88,-.05),(511,528,598,1.13,-.06),(520,527,598,1.17,-.07),(524,529,596,1.10,-.07),(531,528,595,1.12,-.08),(544,528,596,1.12,-.09),(549,530,594,1.03,-.10),(558,527,594,1.08,-.11),(570,529,592,1.01,-.11),(575,530,590,.94,-.12),(584,531,590,.96,-.13),(596,534,589,.88,-.14),(601,536,587,.82,-.15),(611,538,586,.78,-.16),(622,544,581,.65,-.18),(631,549,577,.53,-.20),(640,555,572,.35,-.23),(649,561,566,.13,-.25)]}
BPROF={}
def profile(name,R,part):
 n=36;V=[];Dpix=[];zlist=[]
 for yy,x0,x1,rz,cz in R:
  center=(x0+x1)/2;rx=(x1-x0)/2
  for j in range(n):
   a=j*math.tau/n;p=[center+rx*math.cos(a),yy];v=xy(p);V.append([v[0],v[1],cz+rz*math.sin(a)]);Dpix.append(p);zlist.append(math.sin(a))
 F=[];mi=[]
 for i in range(len(R)-1):
  for j in range(n):
   k=(j+1)%n;a=i*n+j;b=i*n+k;c=(i+1)*n+k;d=(i+1)*n+j;fs=[(a,b,c),(a,c,d)];F+=fs;mi.extend([0 if math.sin((j+.5)*math.tau/n)>=0 else 1]*2)
 for end,rev in [(0,True),(len(R)-1,False)]:
  idx=end*n;center=len(V);p=np.mean(np.asarray(V)[idx:idx+n],axis=0);V.append(p);Dpix.append(dp(p[:2]));zlist.append(0)
  for j in range(n):f=(center,idx+j,idx+(j+1)%n);F.append(f[::-1]if rev else f);mi.append(0)
 F=np.asarray(F,int);mi=np.asarray(mi,int);V=np.asarray(V,float);pix=np.asarray(Dpix,float);u=np.empty((len(F),3,2),np.float32);pig=np.empty((len(F),3,3),np.float32)
 for k,m in enumerate('DV'):
  ff=mi==k;p=pix if m=='D'else vp(V[:,:2]);uv=puv(p,T['body'][m]);u[ff]=uv[F[ff]];pig[ff]=sample(PIX[T['body'][m]['image']],u[ff])
 ob=mesh(name,V,F,[BD['D'],BD['V']],mi,u,pig,part);BPROF[part]=(R,ob);return ob
for part,R in rows.items():profile(part+' actual projected asymmetric body profile',R,part)
# Organic taper tube with smooth tangent, capped ends, face colors from separate per-ring values.
def tube(name,pts,rads,part,mat0= CUT,colors=None,n=10):
 pts=np.asarray(pts,float);rads=np.asarray(rads,float);V=[];F=[];C=[];colors=np.asarray(colors if colors is not None else [linear([73,61,42])]*len(pts),float);assert len(pts)==len(rads)==len(colors)
 for i,p in enumerate(pts):
  tang=Vector(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();base=Vector((0,0,1))if abs(tang.z)<.92 else Vector((1,0,0));u=tang.cross(base).normalized();v=tang.cross(u).normalized()
  for j in range(n):V.append(tuple(Vector(p)+float(rads[i])*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n))));C.append(colors[i])
 for i in range(len(pts)-1):
  for j in range(n):a=i*n+j;b=i*n+(j+1)%n;c=(i+1)*n+(j+1)%n;d=(i+1)*n+j;F.extend([(a,b,c),(a,c,d)])
 for i,rev in [(0,True),(len(pts)-1,False)]:k=len(V);V.append(pts[i]);C.append(colors[i]);
 # Explicit caps with normals corrected below; preserve mesh topology.
 k0=len(V)-2;k1=len(V)-1
 for j in range(n):F.extend([(k0,(j+1)%n,j),(k1,(len(pts)-1)*n+j,(len(pts)-1)*n+(j+1)%n)])
 F=np.asarray(F,int);q=np.asarray(V);C=np.asarray(C);uv=np.zeros((len(F),3,2),np.float32);return mesh(name,q,F,[mat0],np.zeros(len(F),int),uv,C[F],part)
# Separate small compound-eye capsules, shape attached to head lateral surface.
def eye(name,center,rad,part):
 c=np.asarray(center);r=np.asarray(rad);n=24;R=14;V=[c+np.array([0,0,r[2]])];F=[]
 for i in range(1,R):
  phi=math.pi*i/R
  for j in range(n):a=j*math.tau/n;V.append(c+r*np.array([math.sin(phi)*math.cos(a),math.sin(phi)*math.sin(a),math.cos(phi)]))
 for j in range(n):F.append((0,1+j,1+(j+1)%n))
 for i in range(R-2):
  for j in range(n):a=1+i*n+j;b=1+i*n+(j+1)%n;cc=1+(i+1)*n+(j+1)%n;dd=1+(i+1)*n+j;F.extend([(a,b,cc),(a,cc,dd)])
 k=len(V);V.append(c-np.array([0,0,r[2]]))
 for j in range(n):F.append((k,1+(R-2)*n+(j+1)%n,1+(R-2)*n+j))
 F=np.asarray(F,int);uv=np.zeros((len(F),3,2));return mesh(name,V,F,[EYE],np.zeros(len(F),int),uv,np.tile(linear([49,40,28]),(len(F),3,1)),part)
for side,px in [('L',535),('R',587)]:
 p=xy([px,328]);eye('Compound eye '+side,(p[0],p[1],.24),(.42,.68,.63),'Head')
# Antenna geometry follows actual independent photographed curved profiles and club width.
A={'L':[(535,313,.09),(518,290,.072),(495,260,.059),(473,233,.056),(450,205,.050),(429,176,.049),(410,150,.051),(395,127,.062),(386,112,.095),(381,103,.17),(377,96,.24),(376,91,.10)],'R':[(582,312,.09),(600,288,.072),(623,258,.059),(649,227,.056),(673,199,.05),(694,171,.05),(710,147,.052),(719,128,.062),(726,112,.10),(732,102,.17),(737,93,.22),(736,89,.09)]}
for side,R in A.items():
 p=xy(np.asarray(R)[:,:2]);pts=np.column_stack([p,np.linspace(.15,.72,len(p))]);bn='Antenna.'+side;bone[bn]=(tuple(pts[0]),tuple(pts[2]),'Head');co=[linear([69,60,40]if i<8 else[118+10*(i-8),90+9*(i-8),48+6*(i-8)])for i in range(len(p))];tube('Curved source-projected clubbed antenna '+side,pts,[v[2]for v in R],bn,colors=co,n=12)
 # Paired labial palps - visible in dorsal photograph near central head; inferred depth.
 x0=xy([545 if side=='L'else 575,309]);x1=xy([543 if side=='L'else 578,267]);q=[(x0[0],x0[1],-.25),((x0[0]+x1[0])/2,(x0[1]+x1[1])/2,.12),(x1[0],x1[1],.32)];tube('Source-projected labial palp '+side,q,[.21,.18,.035],'Head',colors=[linear([78,75,66])]*3,n=10)
# Ventrally coiled proboscis, photo-derived visible location and nominal depth under head.
pt=[(0,2.75,-.55)];rr=[.105]
for i in range(31):a=i*math.tau/24;rad=.46*(1-.48*i/31);pt.append((0.06*math.sin(a),2.55+rad*math.sin(a),-1.02+rad*math.cos(a)));rr.append(.10-.0021*i)
tube('Coiled proboscis under head',pt,rr,'Head',colors=[linear([92,60,34])]*len(pt),n=10)
# Three pairs of attached legs; reduced brush forelegs and two functional pairs. Source visible
# planar folded appendages, unmeasured z and concealed joints are conservative anatomical inference.
legs={
 'L':{'Reduced':[(552,363),(547,349),(545,330),(543,321)],'Middle':[(554,390),(581,386),(568,434),(545,477),(528,513),(477,548)],'Hind':[(554,433),(586,428),(609,463),(617,476),(630,492),(638,493)]},
 'R':{'Reduced':[(520,363),(524,351),(522,331),(519,321)],'Middle':[(520,391),(489,390),(508,436),(529,477),(550,498),(584,469)],'Hind':[(520,433),(500,425),(478,467),(470,496),(458,514),(451,518)]}}
# Ventral source x reflects; y mapped to dorsal origin with independent scale bar.
for side,records in legs.items():
 for kind,P0 in records.items():
  z=np.array([-.76,-1.36,-1.64,-1.89,-2.09,-2.02]) if kind!='Reduced'else np.array([-.72,-.95,-1.13,-1.13]);v=np.asarray(P0,float);pp=np.column_stack([(VCX-v[:,0])*VS,(VCY-v[:,1])*VS,z]);name='Leg.'+kind+'.'+side
  if kind=='Reduced':
   bone[name]=(tuple(pp[0]),tuple(pp[-1]),'Thorax');tube(name+' reduced brush foreleg',pp,[.16,.13,.12,.06],name,colors=[linear([91,83,65])]*len(pp),n=10);continue
  for K,(i,j) in enumerate([(0,2),(2,4),(4,5)]):
   bn=name+['.Femur','.Tibia','.Tarsus'][K];par='Thorax'if K==0 else name+['.Femur','.Tibia'][K-1];bone[bn]=(tuple(pp[i]),tuple(pp[j]),par);pts=pp[i:j+1].copy();dr=pts[-1]-pts[0];ls=np.linalg.norm(dr);pts[0]-=dr/max(ls,.001)*.04;pts[-1]+=dr/max(ls,.001)*.035;rads=([.22,.19,.145]if K==0 else [.145,.115,.070]if K==1 else [.065,.025]);tube(bn+' source-projected segmented cuticle',pts,rads,bn,colors=[linear([78,66,48])]*len(pts),n=10)
# Source-informed body setae, actual geometric hair roots. Hair density/length are art hypotheses.
def hairmesh(name,points,norm,colors,lengths,nompart,radii=None):
 V=[];F=[];C=[];k=0
 if radii is None:radii=np.full(len(points),.012)
 for p,n,c,L,R in zip(points,norm,colors,lengths,radii):
  p=Vector(p);n=Vector(n).normalized();L=float(L);R=float(R);t=Vector((0,-1,.18));t-=n*t.dot(n)
  if t.length<.1:t=Vector((1,0,0));t-=n*t.dot(n)
  t.normalize();a=n.cross(t).normalized();base=p-n*.012;mid=p+n*L*.52+t*L*.12;tip=p+n*L*.86+t*L*.33;i=len(V)
  for co,r in [(base,R),(mid,R*.55)]:
   for j in range(3):V.append(tuple(co+r*(a*math.cos(j*math.tau/3)+t*math.sin(j*math.tau/3))));C.append(c)
  V.append(tuple(tip));C.append(c);F.append((i,i+2,i+1))
  for j in range(3):q=(j+1)%3;F.extend([(i+j,i+q,i+3+q),(i+j,i+3+q,i+3+j),(i+3+j,i+3+q,i+6)])
 F=np.asarray(F,int);uv=np.zeros((len(F),3,2));return mesh(name,V,F,[HAIR],np.zeros(len(F),int),uv,np.asarray(C)[F],nompart)
for part,(R,ob) in BPROF.items():
 N={'Head':660,'Thorax':2900,'Abdomen':1400}[part];pts=[];norm=[];cols=[];lens=[];rad=[]
 for _ in range(N):
  i=int(rng.integers(0,len(R)-1));f=rng.random();yy,x0,x1,rz,cz=np.array(R[i])*(1-f)+np.array(R[i+1])*f;a=rng.uniform(0,math.tau);px=(x0+x1)/2+(x1-x0)/2*math.cos(a);p=xy([px,yy]);pts.append((p[0],p[1],cz+rz*math.sin(a)));norm.append((math.cos(a),0,math.sin(a)));rgb=np.array([97,92,72])*rng.uniform(.62,1.38)+np.array([15,12,5])*rng.random();cols.append(linear(rgb));lens.append(rng.uniform(.15,.62)if part!='Thorax'else rng.uniform(.24,.80));rad.append(rng.uniform(.008,.014))
 hairmesh(part+' physically rooted brown-gray scales/setae',pts,norm,cols,lens,part,rad)
# Wing margin fringe roots on actual boundary, colored by actual dorsal atlas, plus basal source-projected setae only.
for n,(ob,a,z,edges,root,imD,uD)in WING.items():
 pts=[];norm=[];col=[];lens=[];rad=[]
 for i,j in edges:
  delta=a[j]-a[i];ll=np.linalg.norm(delta);out=np.array([delta[1],-delta[0]])/max(ll,1e-8);center=(a[i]+a[j])/2
  # Skip proximal/hidden attachment seam, no floating fringe inside the body.
  if abs(center[0])<3.0 or (abs(center[0])<7.0 and n.startswith('Hind') and center[1]>-1.2):continue
  K=max(1,int(ll/.075));
  for k in range(K):
   t=(k+.35)/K;pt=(1-t)*a[i]+t*a[j];zz=(1-t)*z[i]+t*z[j];uv=(1-t)*uD[i]+t*uD[j];pts.append((pt[0],pt[1],zz));norm.append((out[0],out[1],rng.uniform(.07,.36)));col.append(np.clip(sample(imD,uv)*rng.uniform(.75,1.00),0,1));lens.append(rng.uniform(.045,.13));rad.append(rng.uniform(.006,.011))
 if pts:hairmesh(n+' actual-contour fine scale fringe',pts,norm,col,lens,n,rad)
# Rigid joint hierarchy allows bounded non-locomotion pose checks. No gait/flight certification.
arm=bpy.data.armatures.new('T089 specimen-derived articulation');rig=bpy.data.objects.new('T089-V01 3D anatomical articulation',arm);asset.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,parent) in bone.items():e=arm.edit_bones.new(n);e.head=tuple(np.asarray(a)*.001);e.tail=tuple(np.asarray(b)*.001);assert (e.tail-e.head).length>1e-5,n
for n,(a,b,parent)in bone.items():
 if parent:arm.edit_bones[n].parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
for ob,part in objects:
 vg=ob.vertex_groups.new(name=part);vg.add(list(range(len(ob.data.vertices))),1,'REPLACE');mod=ob.modifiers.new('Rigid attached biological segment','ARMATURE');mod.object=rig
# Recalculate each closed part's winding; preserve custom face/UV attributes (BMesh round trip risks loop color loss, thus bind after if needed).
# Original face winding analytically chosen; validate signed closed-volume and flip mesh only if necessary.
for ob,part in objects:
 m=ob.data;m.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(m);edge=collections.Counter(len(e.link_faces)for e in bm.edges);vol=bm.calc_volume(signed=True);bm.free();assert set(edge)=={2},(ob.name,edge)
 if vol<0:
  # Mesh.flip_normals preserves face material/loop attributes, unlike procedural rebuild.
  m.flip_normals();m.update();bm=bmesh.new();bm.from_mesh(m);vol=bm.calc_volume(signed=True);bm.free()
 assert vol>0,(ob.name,vol);m.calc_loop_triangles();qa['components'][ob.name]={'vertices':len(m.vertices),'triangles':len(m.loop_triangles),'edge_face_incidence':dict(edge),'signed_volume_m3':vol,'bone':part};
for name in Q['parts']:
 b=rig.pose.bones[name];b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion();b.keyframe_insert(data_path='rotation_quaternion',frame=1);axis=rig.data.bones[name].matrix_local.to_3x3().inverted()@Vector((0,1,0));sign=1 if name.endswith('L')else -1;b.rotation_quaternion=Quaternion(axis,sign*math.radians(34 if name.startswith('Fore')else 30));b.keyframe_insert(data_path='rotation_quaternion',frame=20);b.rotation_quaternion=Quaternion();b.keyframe_insert(data_path='rotation_quaternion',frame=40)
s.frame_set(1);qa['objects']=len(objects);qa['bones']=len(bone);qa['total_triangles']=sum(len(o.data.loop_triangles)for o,p in objects);qa['geometry_license']='CC BY-SA4.0';qa['source_images_sha256']={'D':'cf7e120bf2bff9cd9f1dde74246f1fbb0019c9af8a224d0a5e307e9881149f91','V':'46f55c6e9d6fbfab0a79f2086a23c3201f2b527a22c24b03dd81a30ee7691587'};(D/'build-qa.json').write_text(json.dumps(qa,indent=2));print('BASE QA',qa['objects'],qa['bones'],qa['total_triangles'],flush=True)
# Neutral non-flight macro showcase. Actual separate dorsal/ventral texture materials.
world=bpy.data.worlds.new('Macro neutral dark studio');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.12,.14,.18,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.43
def mm(v):return tuple(np.asarray(v)*.001)
def light(n,p,pow,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=pow;d.shape='DISK';d.size=size*.001;d.color=color;o=bpy.data.objects.new(n,d);studio.objects.link(o);o.location=mm(p);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
light('Upper broad daylight',(-46,36,72),.18,55,(1,.94,.83));light('Lower neutral soft',(-40,-30,-64),.15,55,(.91,.96,1));light('Faint oblique rim',(55,-32,53),.09,60,(.83,.9,1));camd=bpy.data.cameras.new('Specimen macro inspection');cam=bpy.data.objects.new('Specimen macro inspection',camd);studio.objects.link(cam);s.camera=cam;camd.type='ORTHO';camd.ortho_scale=.060;camd.clip_start=.0003;camd.clip_end=2
s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('WING_SPP','24'));s.cycles.use_denoising=False;s.render.resolution_x=1400;s.render.resolution_y=1060;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.27
def camera(pos,target=(0,-.4,0),span=60):
 if abs(pos[0])<1e-8 and abs(pos[1])<1e-8:
  # True orthographic dorsal/ventral axes, without the singular near-vertical look-at roll.
  cam.location=mm((target[0],target[1],pos[2]));cam.rotation_euler=(0,0,0)if pos[2]>0 else (0,math.pi,0)
 else:cam.location=mm(pos);cam.rotation_euler=(Vector(mm(target))-cam.location).to_track_quat('-Z','Y').to_euler()
 camd.ortho_scale=span*.001
def render(name,pos,target,span,fr=1):s.frame_set(fr);camera(pos,target,span);s.render.filepath=str(D/name);bpy.ops.render.render(write_still=True)
camera((0,0,120),(-.3,-.5,0),54);s.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T089-V01-Small-Tortoiseshell-V2.blend'),compress=True)
if os.environ.get('WING_RENDER','1')=='1':
 render('v2-dorsal-render.jpg',(0,0,120),(-.3,-.5,0),54);render('v2-ventral-render.jpg',(0,0,-120),(-.3,-.5,0),54);render('v2-oblique-render.jpg',(36,-66,75),(0,-.4,0),58);render('v2-raised-pose-render.jpg',(40,-60,72),(0,-.2,4),53,20)
