"""Genuine ETAIN CT specimen geometry; all colors and hairs art hypotheses. Source never rewritten."""
import bpy,bmesh,sys,numpy as np,math,json,hashlib,random,os
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;source=D/'Apis_mellifera.stl';assert hashlib.sha256(source.read_bytes()).hexdigest()=='9a1ce371dacf42a1edb49915a8ad1b8948232de14be6174897383961b03fa059'
P=json.loads((D/'palette.json').read_text());pages=json.loads((D/'bee-optics.json').read_text())['pages'];B=np.load(D/'sample-points.npz');A=B['rotation'];centre=B['centre'];assert abs(np.linalg.det(A)-1)<1e-6
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
asset=bpy.data.collections.new('FAUNA | Apis mellifera | ETAIN actual CT adult V01');s.collection.children.link(asset)
studio=bpy.data.collections.new('PREVIEW | neutral macro studio');s.collection.children.link(studio)
# Import exact source STL in original unlabeled native coordinate units (nominal mm).
bpy.ops.wm.stl_import(filepath=str(source),global_scale=1,forward_axis='Y',up_axis='Z')
obs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(obs)==1,obs;ob=obs[0];m=ob.data;m.calc_loop_triangles()
original_tris=len(m.loop_triangles);original_verts=len(m.vertices);assert original_tris<=1021834 and original_tris>1000000
def coords(m):
 a=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def loop_ix(m):
 a=np.empty(len(m.loops),dtype=np.int32);m.loops.foreach_get('vertex_index',a);return a
def topoaudit(m):
 bm=bmesh.new();bm.from_mesh(m);e=collections.Counter([len(q.link_faces)for q in bm.edges]);bm.free();return {str(k):v for k,v in e.items()}
import collections
rawp=coords(m);assert np.isfinite(rawp).all();raw_bounds=np.stack([rawp.min(0),rawp.max(0)]);print('IMPORTED',original_verts,original_tris,raw_bounds.tolist(),flush=True)
source_edge_hist=topoaudit(m)
# Actual original source BVH retained against reduced mesh for bidirectional measured deviation.
rawtri=np.asarray([t.vertices[:] for t in m.loop_triangles],np.int32)
rawBVH=BVHTree.FromPolygons([Vector(q)for q in rawp],rawtri.tolist(),all_triangles=True)
# Deterministic source samples across all original triangle order, actual geometric point on face.
rawsample=rawp[rawtri[::117]].mean(1)
ob.name='01 | ETAIN CT actual external source';mod=ob.modifiers.new('CT QEM preservation','DECIMATE');mod.ratio=float(os.environ.get('BEE_DECIMATE_RATIO','.24'));mod.use_collapse_triangulate=True
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg);new=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg);new.calc_loop_triangles()
old=ob.data;ob.modifiers.clear();ob.data=new;m=new;rawr=coords(m);nr=len(m.loop_triangles);print('REDUCED',len(m.vertices),nr,flush=True)
assert nr>=120000 and nr<350000 and np.isfinite(rawr).all()
rep_tri=np.asarray([t.vertices[:]for t in m.loop_triangles],np.int32);repBVH=BVHTree.FromPolygons([Vector(q)for q in rawr],rep_tri.tolist(),all_triangles=True);repsample=rawr[rep_tri[::61]].mean(1)
def dist(tree,p):
 v=[tree.find_nearest(Vector(q))[3]for q in p];assert all(q is not None and math.isfinite(q)for q in v);return {'n':len(v),'nearest_surface_original_stl_units_quantile_0_50_95_99_100':list(map(float,np.quantile(v,[0,.5,.95,.99,1])))}
delta={'source_to_reduced':dist(repBVH,rawsample),'reduced_to_source':dist(rawBVH,repsample)};del rawBVH,repBVH,rawtri,rep_tri,rawsample,repsample,rawp
bpy.data.meshes.remove(old)
# Apply only an orthonormal rotation and nominal mm→m transform, no shape changes.
# Model-specific STL has unlabeled units. Original numeric scale retained with explicit mm interpretation.
nominal=(rawr-centre)@A;scaled=(nominal*.001).astype(np.float32);m.vertices.foreach_set('co',scaled.ravel());m.update()
for c in list(ob.users_collection):c.objects.unlink(ob)
asset.objects.link(ob);ob['geometry_origin']='ETAIN DOI10.24416/UU01-VAOS2I exact CT STL adult preserved specimen, nominal source unit mm; not verified live and metric scale inferred';ob['source_stl_sha256']='9a1ce371dacf42a1edb49915a8ad1b8948232de14be6174897383961b03fa059'
# Approximate anatomical masks on exact donor surface, designed from three actual source PCA projections.
# All coordinates in original numerical STL units; no body surface reconstructed or fabricated.
def ell(p,c,r):return np.sum(((p-np.array(c))/np.array(r))**2,axis=1)
abd_base=np.array([-.68,0,.25]);abd_tip=np.array([-3.92,0,-2.12]);axis=abd_tip-abd_base;axis/=np.linalg.norm(axis)
reference=abd_tip-abd_base
def classify(p):
 x,y,z=p.T
 t=np.clip((p-abd_base)@reference/(reference@reference),-.10,1.1)
 centreline=abd_base[None,:]+t[:,None]*reference
 d=p-centreline
 # Cross-sectional width and section heights taper at base and apex, based on actual projections.
 ar=np.maximum(.42,1.23*np.sin(np.pi*np.clip(t,.02,.98))**.58+.12);abr=np.sum((d[:,[1,2]]/np.column_stack([ar,ar*.88]))**2,axis=1)
 # Broad tapered actual abdomen region; roots and underside legs exempt.
 abdomen=(x<-.63)&(t>=-.08)&(t<1.05)&(abr<1.65)&(z<.95)&(np.abs(y)<1.48)
 thorax=ell(p,(.27,.02,.44),(1.16,1.05,1.00))<1.12
 head=ell(p,(1.90,.0,.42),(.83,.86,1.0))<1.20
 # Wing mask respects actual two projection contours and removes core thorax/abdomen.
 wing=(x<1.15)&(x>-3.1)&(((z>1.26)&((x<-.14)|(np.abs(y)>.48)))|((z>.62)&(np.abs(y)>1.02)&(x<.7))|((z>.85)&(x<-.7)&(np.abs(y)>.54))) & ~abdomen & ~(thorax&(z<1.25))
 # Eyes are lateral anterior compound-eye lobes; region masks not micro-CT tissue segmentation.
 eye=head&(np.abs(y)>.47)&(x>1.35)&(x<2.53)&(z>-.30)&(z<1.13)&(ell(p,(1.83,0,.45),(.70,1.0,.77))<1.35)
 antenna=(x>2.42)&(z>-.08)&(~head)&(~wing)
 roles=np.full(len(p),80,dtype=np.int32);roles[thorax|head]=77;roles[abdomen]=78;roles[wing]=81;roles[eye]=79;roles[antenna]=83
 return roles,np.clip(t,0,1),thorax,head,abdomen
def srgb_linear(c):
 c=np.clip(c,0,1);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def linear_srgb(c):
 c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
palette=P['palette_RGB8'];profile=np.asarray(P['abdomen_profile_RGB8'],float)/255.
def color(p,roles,t):
 n=len(p);rgb=np.zeros((n,3),float);base={77:(78,55,31),79:palette['compound_eye_dark'],80:(70,40,19),81:(182,171,147),82:(177,131,72),83:(81,51,22)}
 for k,c in base.items():rgb[roles==k]=np.asarray(c,float)/255.
 mask=roles==78
 if mask.any():
  g=t[mask]*(len(profile)-1);i=np.floor(g).astype(int);j=np.minimum(i+1,len(profile)-1);f=g-i
  rgb[mask]=profile[i]*(1-f[:,None])+profile[j]*f[:,None]
 # Gentle physically uncalibrated authored pigmentation variation, not source reflectance.
 pnoise=.034*np.sin(p[:,0]*15+p[:,1]*9)*np.sin(p[:,2]*13.-p[:,0]*5)
 rgb *= (1+pnoise[:,None]);return srgb_linear(rgb)
M={}
def makemat(pg,roughness):
 r=pages[str(pg)];ma=bpy.data.materials.new(r['name']);ma.use_nodes=True;ma['texmat_page']=pg;ma['texmat_id']=pg;ma['texmat_role']=r['name'];ma['texmat_page_sha256']=r['sha256'];ma['source_optics']='authored proxy based on CT geometry and separate real bee photos, not source measured'
 nn=ma.node_tree.nodes;ll=ma.node_tree.links;bs=nn.get('Principled BSDF');attr=nn.new('ShaderNodeVertexColor');attr.layer_name='Pigment';ll.new(attr.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=roughness;bs.inputs['Specular IOR Level'].default_value=.35 if pg!=79 else .52
 if pg==81:
  bs.inputs['IOR'].default_value=1.38;bs.inputs['Transmission Weight'].default_value=.95;bs.inputs['Roughness'].default_value=.19;bs.inputs['Coat Weight'].default_value=.12
 if pg==79:bs.inputs['Coat Weight'].default_value=.20;bs.inputs['Coat Roughness'].default_value=.12
 if pg==82:bs.inputs['Sheen Weight'].default_value=.26
 # Subtle visual microstructure. No source metrology claimed.
 if pg in (77,78,80,83):
  uv=nn.new('ShaderNodeUVMap');uv.uv_map='TexMatUV';no=nn.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=18.;no.inputs['Detail'].default_value=2.;ll.new(uv.outputs['UV'],no.inputs['Vector']);bu=nn.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.000002;bu.inputs['Strength'].default_value=.13;ll.new(no.outputs['Fac'],bu.inputs['Height']);ll.new(bu.outputs['Normal'],bs.inputs['Normal'])
 M[pg]=ma;return ma
for pg in range(77,84):makemat(pg,pages[str(pg)]['roughness_proxy'])
def bind(mesh,roles,pigments):
 assert all(len(p.vertices)==3 for p in mesh.polygons) and len(roles)==len(mesh.polygons)
 for pg in range(77,84):mesh.materials.append(M[pg])
 mesh.polygons.foreach_set('material_index',(roles-77).astype('i4'));mesh.polygons.foreach_set('use_smooth',np.ones(len(roles),dtype='bool'))
 for name in ('texmat_page','TexMatPage'):
  attr=mesh.attributes.new(name,'INT','FACE');attr.data.foreach_set('value',roles.astype('i4'))
 uv=mesh.uv_layers.new(name='TexMatUV');v=coords(mesh);ix=loop_ix(mesh).reshape(-1,3);q=v[ix].astype(float);normal=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);assert np.isfinite(normal).all() and (np.linalg.norm(normal,axis=1)>1e-15).all()
 axis=np.argmax(np.abs(normal),axis=1);uvs=np.empty((len(ix),3,2),dtype=np.float32)
 for k in range(3):
  d=[j for j in range(3)if j!=k];uvs[axis==k]=q[axis==k][:,:,d]*2000.
 uv.data.foreach_set('uv',uvs.ravel())
 col=mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER');assert pigments.shape==(len(ix),3,3);alpha=np.ones((len(ix),3,4),dtype=np.float32);alpha[:,:,:3]=pigments;col.data.foreach_set('color',alpha.ravel())
 mesh.update()
m.calc_loop_triangles();assert len(m.polygons)==len(m.loop_triangles)
ix=loop_ix(m).reshape(-1,3);geom=nominal[ix];c=geom.mean(1);roles,ts,thorax,head,abd=classify(c)
# Every triangle assigned by actual centroid; vertex pigment smooth within abdomen, same face actual optical role.
pointroles=np.repeat(roles,3);allp=geom.reshape(-1,3);pointt=np.clip((allp-abd_base)@reference/(reference@reference),0,1);colors=color(allp,pointroles,pointt).reshape(-1,3,3)
bind(m,roles,colors)
print('MATERIAL HIST',collections.Counter(map(int,roles)),flush=True)
# Sparse tapered, curved setae rooted in the actual donor surface. Source CT does not provide true live fuzz.
# Weighted actual face-area sampling, external outward normals and anatomically plausible body restriction.
norm=np.cross(geom[:,1]-geom[:,0],geom[:,2]-geom[:,0]);area=np.linalg.norm(norm,axis=1);nv=norm/area[:,None]
rr=(c-np.where(head[:,None],np.array((1.90,0,.42)),np.where(abd[:,None],abd_base+ts[:,None]*reference,np.array((.27,.02,.44)))))
outward=np.sum(nv*rr,axis=1)>0.015
available=np.where(((roles==77)|(roles==78)|(roles==80)) & outward & (c[:,2]>np.where(roles==78,-2.25,-1.25)))[0]
weight=area[available]*np.where(roles[available]==77,6.0,np.where(roles[available]==78,1.15,.18));weight/=weight.sum()
rng=np.random.default_rng(8301);selected=rng.choice(available,size=int(os.environ.get('BEE_HAIR_COUNT','7200')),replace=True,p=weight)
VV=[];FF=[];CC=[];hairrgb=np.asarray(palette['thorax_hair_lit'])/255.;darkhair=np.asarray(palette['thorax_hair_shadow'])/255.
def tapered(start,normal,tilt,L,R,shade,branches):
 n=Vector(normal).normalized();t=Vector(tilt).normalized();o=Vector(start);points=[o-n*.0015,o+n*L*.27+t*L*.07,o+n*L*.63+t*L*.25,o+n*L*.86+t*L*.42]
 sides=4;first=len(VV);axis0=(points[-1]-points[0]).normalized();frame=axis0.cross(Vector((1.,0.,0.)))
 if frame.length<.12:frame=axis0.cross(Vector((0.,1.,0.)))
 frame.normalize();other=axis0.cross(frame).normalized()
 for k,p in enumerate(points[:3]):
  radius=R*[1.,.64,.25][k]
  for j in range(sides):
   q=p+(frame*math.cos(j*math.tau/sides)+other*math.sin(j*math.tau/sides))*radius;VV.append(tuple(q*.001))
 tip=len(VV);VV.append(tuple(points[3]*.001));local=[]
 for k in range(2):
  for j in range(sides):
   jp=(j+1)%sides;a=first+k*sides+j;b=first+k*sides+jp;c=first+(k+1)*sides+jp;d=first+(k+1)*sides+j;local += [(a,b,c),(a,c,d)]
 for j in range(sides):local.append((first+2*sides+j,first+2*sides+(j+1)%sides,tip))
 local.extend([(first,first+2,first+1),(first,first+3,first+2)])
 FF.extend(local);CC.extend([shade]*len(local))
 if branches:
  for j in range(2):
   b=points[1]+n*L*(j*.1);branch=(n*.55+(frame if j==0 else -frame)*.83).normalized()
   tapered(b,branch,t,L*.39,R*.31,shade,False)
for j,k in enumerate(selected):
 q=geom[k];u,v=rng.random(2)
 if u+v>1:u,v=1-u,1-v
 base=q[0]*(1-u-v)+q[1]*u+q[2]*v;n=nv[k];tangent=rng.normal(size=3);tangent-=n*np.dot(tangent,n);tangent/=max(1e-9,np.linalg.norm(tangent))
 if roles[k]==77:
  L=rng.uniform(.12,.31);R=rng.uniform(.004,.009);br=(rng.random()<.15)
 elif roles[k]==78:
  L=rng.uniform(.055,.15);R=rng.uniform(.0035,.007);br=False
 else:L=rng.uniform(.045,.10);R=rng.uniform(.003,.006);br=False
 shade=srgb_linear(np.clip((hairrgb*rng.uniform(.60,1.)+darkhair*rng.uniform(.03,.30)),0,1));tapered(base,n,tangent,L,R,shade,br)
hm=bpy.data.meshes.new('Rooted separately authored fine tapered hair');hm.from_pydata(VV,[],FF);hm.update();ho=bpy.data.objects.new('02 | source-rooted fine hair and sparse plumose branches',hm);asset.objects.link(ho)
bind(hm,np.full(len(FF),82,dtype=np.int32),np.repeat(np.asarray(CC)[:,None,:],3,axis=1));ho['scope']='Art candidate setae rooted onto actual source surface, length/density and branch shapes inferred from separate living bee photo, not measured CT hairs'
# No animated rig or posture correction; this is explicitly a preserved specimen candidate.
s['asset_id']='ELBIO-T083-V01';s['source_master']='ETAIN actual CC BY4.0 externally accessible scientific CT model';s['admission']='HOLD visual quality, metric scale and living gait, no production'
txt=bpy.data.texts.new('SOURCE AND LICENCE');txt.write('ETAIN (Felipe Oliveira Ribas and contributing authors), ETAIN insect models, Utrecht University, DOI 10.24416/UU01-VAOS2I, CC BY 4.0. Exact honeybee donor SHA9a1ce371..., adult ethanol preserved Ghent October 2022, classified Ellen Danneels. Modifications: QEM reduction, orientation and nominal mm->m transform, authored anatomical face masks/colors and micro setae, optical proxy roles. Source specimen sex/caste/subspecies not documented in model-specific text. Pigment estimates from separate Bernie Kohl public-domain worker photo and maxson.erin dorsal specimen0039 CC BY2.0. CC BY4.0 adapted asset, references individually attributed. Not SOTA, no locomotion/age/production claim.\n')
# Native and preview camera should not imply standing on plane (preserved legs bent).
world=bpy.data.worlds.new('Neutral macro studio environment');s.world=world;world.use_nodes=True;background=world.node_tree.nodes['Background'];background.inputs['Color'].default_value=(.12,.15,.18,1);background.inputs['Strength'].default_value=.42
def light(n,loc,power,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(n,d);studio.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
light('Key broad macro',(.011,-.014,.021),.20,.016,(1,.90,.74));light('Cool fill',(-.014,.010,.013),.115,.018,(.72,.84,1));light('Wing rim',(-.005,.017,.018),.16,.014,(1,.92,.79))
camd=bpy.data.cameras.new('Macro evidence cam');cam=bpy.data.objects.new('Macro evidence cam',camd);studio.objects.link(cam);s.camera=cam;camd.type='ORTHO';camd.ortho_scale=.0107;camd.clip_start=.0001;camd.clip_end=.25
s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('BEE_SPP','24'));s.cycles.use_denoising=False;s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def camera(loc,ortho=.0107):
 cam.location=loc;target=Vector((-.00015,0,.0000));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=ortho
def render(label,loc,ortho=.0107):
 camera(loc,ortho);s.render.filepath=str(D/label);bpy.ops.render.render(write_still=True)
qa={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'original_imported_vertices':original_verts,'original_imported_triangles':original_tris,'raw_original_bounds':raw_bounds.tolist(),'original_source_edge_histogram':source_edge_hist,'reduced_vertices':len(m.vertices),'reduced_triangles':len(m.polygons),'reduced_edge_histogram':topoaudit(m),'nominal_bounds_m':np.stack([scaled.min(0),scaled.max(0)]).tolist(),'nominal_scale_mm_per_raw_unit':1.,'source_units_exactly_documented':False,'source_rotation_columns':A.tolist(),'source_centre':centre.tolist(),'geometry_surface_deviation':delta,'material_counts':{str(k):int(v)for k,v in collections.Counter(roles).items()},'source_rooted_hairs':len(selected),'hair_vertices':len(hm.vertices),'hair_triangles':len(hm.polygons),'scope':'Actual CT externally processed homogeneous specimen. Geometry original source reduction, synthetic pigment/hair materials, not optical measurement or live animal, role masks provisional.'}
(D/'bee-build.json').write_text(json.dumps(qa,indent=2));camera((.005,-.016,.012));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T083-V01-Honeybee-CT-Candidate.blend'),compress=True)
print('SAVED',json.dumps(qa),flush=True)
if os.environ.get('BEE_RENDER','1')=='1':
 render('bee-hero.jpg',(.005,-.016,.012));render('bee-dorsal.jpg',(.0005,-.0005,.024));render('bee-side.jpg',(0,-.022,.001));render('bee-rear.jpg',(-.011,.014,.009))
