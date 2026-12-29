import bpy, numpy as np, json, os, sys, math, time
from mathutils import Matrix, Vector
D=os.path.dirname(os.path.abspath(__file__))
uid,slot=sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3]
F=f'{D}/raw/{uid}.glb'; OUT=f'{D}/{slot}'; os.makedirs(OUT,exist_ok=True)
info=json.load(open(f'{D}/raw/{uid}-meta.json')); bounds=np.load(f'{D}/raw/{uid}-bounds.npz'); scale=float(bounds['scale']); print('RAW SCALE',scale,flush=True)
# Reset only isolated Blender session; exact donor retained on disk.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=F,merge_vertices=False)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];print('IMPORTED',len(meshes),[(o.name,len(o.data.polygons)) for o in meshes[:4]],flush=True)
cube=[o for o in meshes if len(o.data.polygons)==12 and any('Material.001' in m.name for m in o.data.materials)];assert len(cube)==1,[(o.name,len(o.data.polygons)) for o in meshes if len(o.data.polygons)<20]
fish=[o for o in meshes if o not in cube]; mats={m.name:m for o in fish for m in o.data.materials}; orig_faces=sum(len(o.data.polygons) for o in fish);orig_verts=sum(len(o.data.vertices) for o in fish)
# Uniform metric transform; no shape changes or forced symmetry. Keep raw scan geometry as reference in source GLB.
shift=-Vector((float(bounds['min'][0]+bounds['max'][0])/2,0,float(bounds['min'][2]+bounds['max'][2])/2))*scale
M=Matrix.Translation(shift)@Matrix.Scale(scale,4)
for o in meshes:
 w=o.matrix_world.copy();o.parent=None;o.matrix_world=M@w
for ob in list(bpy.context.scene.objects):
 if ob.type=='EMPTY':bpy.data.objects.remove(ob,do_unlink=True)
# Rendering setup: consistent neutral-background ortho and a soft 3-light wet-skin study.
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_x=1200;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.world=bpy.data.worlds.new('Neutral studio') if not s.world else s.world;s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.22,.25,.26,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
length=float((bounds['max'][0]-bounds['min'][0])*scale);height=float((bounds['max'][2]-bounds['min'][2])*scale)
camdata=bpy.data.cameras.new('EvidenceCamera');cam=bpy.data.objects.new('EvidenceCamera',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=length*1.18;camdata.clip_start=.001;camdata.clip_end=10

def aim(loc,target):cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,energy,size):
 d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler();d.energy=energy;d.shape='DISK';d.size=size
light('Soft key',(-length*.25,-length*.8,length*.7),16*(length/.55)**2,length*.95);light('Soft fill',(length*.1,-length*.7,-length*.3),7*(length/.55)**2,length*.8);light('Rim',(length*.4,length*.35,length*.5),13*(length/.55)**2,length*.7)
def render(name,loc,target=(0,0,0)):
 aim(loc,target);s.render.filepath=f'{OUT}/{name}.png';bpy.ops.render.render(write_still=True)
# Reproduce source unlit appearance in identical frontal camera, with cube excluded solely for visual comparison.
for c in cube:c.hide_render=True
side=(0,-length*2,0);render('01-raw-source-side',side)
# Remove only verified calibration cube from working geometry; raw source GLB stays immutable.
for c in cube:bpy.data.objects.remove(c,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in fish:o.select_set(True)
bpy.context.view_layer.objects.active=fish[0]
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.join();obj=bpy.context.object;obj.name='ELBIO-'+slot+' | Carp scan LOD master';mesh=obj.data;print('JOINED',len(mesh.vertices),len(mesh.polygons),flush=True)
# Exact seam welding across arbitrary source GLB 16-bit primitive chunks, sub-micron threshold.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-7);bpy.ops.object.mode_set(mode='OBJECT');mesh=obj.data
seam_faces=len(mesh.polygons);seam_verts=len(mesh.vertices);print('WELDED',seam_verts,seam_faces,flush=True)
# Actual editable surface reduction, with raw donor intact. No fill guesses for holes or hidden fins.
target=260000;mod=obj.modifiers.new('Scan detail reduction','DECIMATE');mod.decimate_type='COLLAPSE';mod.ratio=min(1.,target/len(mesh.polygons));mod.use_collapse_triangulate=True
bpy.ops.object.modifier_apply(modifier=mod.name);mesh=obj.data;mesh.update();print('REDUCED',len(mesh.vertices),len(mesh.polygons),flush=True)
# Preserve photographic UVs in render and all surface material slots. Compare unlit source/candidate first.
render('02-reduced-source-material-side',side)
# Geometry-based semantic assignment. Only confidently central thin fin areas are flagged; ambiguous surfaces stay scan-skin.
vs=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3)
poly=np.empty(len(mesh.polygons)*3,np.float32);mesh.polygons.foreach_get('center',poly);poly=poly.reshape(-1,3)
lo=vs.min(0);hi=vs.max(0);dims=hi-lo;uvx=(poly[:,0]-lo[0])/dims[0];uvz=(poly[:,2]-lo[2])/dims[2];midy=(lo[1]+hi[1])/2;thin=np.abs(poly[:,1]-midy)<dims[1]*.19
roles=np.ones(len(mesh.polygons),np.int32)
roles[((uvx>.80)&thin)|((uvx>.32)&(uvx<.82)&(uvz>.72)&thin)|((uvx>.35)&(uvx<.81)&(uvz<.17)&thin)]=2
# Eye region conservative: head-side surface only; actual anatomy audit may hold unmeasured radius.
# Source photograph shows both ocular regions near x=9–12%, z=~57%; bound only compact visible region.
ex,ez={"T080-V01":(.083,.519),"T080-V02":(.086,.60),"T080-V03":(.13,.58)}[slot]
eyef=(((uvx-ex)/.014)**2+((uvz-ez)/.045)**2<1)&(np.abs(poly[:,1]-midy)>dims[1]*.18)
roles[eyef]=3
attr=mesh.attributes.new('TexMatRole','INT','FACE');attr.data.foreach_set('value',roles)
page=mesh.attributes.new('TexMatPage','INT','FACE');page.data.foreach_set('value',roles+74)
mat_idx=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('material_index',mat_idx)
old_mats=list(mesh.materials);new_idx=np.zeros_like(mat_idx);new_mats=[];rolespec={1:('scan skin',.34,1.40,.08),2:('fin membrane (coarse bound)',.43,1.39,.04),3:('ocular surface (coarse bound)',.18,1.38,.08)}
for k,old in enumerate(old_mats):
 tex=next((n.image for n in old.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None);assert tex is not None,old.name
 for role,(label,rough,ior,coat) in rolespec.items():
  mask=(mat_idx==k)&(roles==role)
  if not mask.any():continue
  mat=bpy.data.materials.new(f'TXM {role:02d} | {label} | {old.name}');mat.use_nodes=True;ns=mat.node_tree.nodes;ls=mat.node_tree.links;p=ns.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['IOR'].default_value=ior;p.inputs['Metallic'].default_value=0;p.inputs['Coat Weight'].default_value=coat
  n=ns.new('ShaderNodeTexImage');n.image=tex;n.interpolation='Linear';ls.new(n.outputs['Color'],p.inputs['Base Color']);mat['texmat_semantic']=role;mat['native_isolated_page']=role+74;mat['texmat_profile']=label;mat['ior_assumed']=ior;mat['roughness_assumed']=rough;mat['basis']='Photo-derived baked appearance, not spectrophotometric albedo; optical parameters provisional'
  new_idx[mask]=len(new_mats);new_mats.append(mat)
mesh.materials.clear()
for m in new_mats:mesh.materials.append(m)
mesh.polygons.foreach_set('material_index',new_idx);mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),np.bool_))
# Add metric 8-bone axial body / caudal rig, actual rest pose preserved. No invented fin joints.
bpy.ops.object.select_all(action='DESELECT');armdata=bpy.data.armatures.new('Cyprinus axial skeleton | approx');arm=bpy.data.objects.new('Cyprinus axial swimming rig',armdata);s.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
xs=np.array([0.,.15,.28,.42,.55,.67,.78,.88,1.])*dims[0]+lo[0]; centers=(xs[:-1]+xs[1:])/2
names=[];prior=None
for i,(a,b) in enumerate(zip(xs[:-1],xs[1:])):
 bone=armdata.edit_bones.new(f'axial_{i:02d}');bone.head=(float(a),0,0);bone.tail=(float(b),0,0)
 if prior:bone.parent=prior;bone.use_connect=True
 names.append(bone.name);prior=bone
bpy.ops.object.mode_set(mode='OBJECT');arm.show_in_front=True;armdata.display_type='STICK';arm['basis']='Opt-in illustrative axial animation; original specimen pose preserved; not kinematically measured'
# Smooth, normalized pair weighting with 256 bins per interval for efficient actual Blender vertex groups.
groups=[obj.vertex_groups.new(name=n) for n in names];x=vs[:,0];upper=np.searchsorted(centers,x,side='right');upper=np.clip(upper,1,7);lower=upper-1;frac=np.clip((x-centers[lower])/(centers[upper]-centers[lower]),0,1);frac=frac*frac*(3-2*frac);q=np.rint(frac*256).astype(np.int32)
for i in range(7):
 mask=lower==i; ii=np.where(mask)[0]
 for v in np.unique(q[mask]):
  inds=ii[q[ii]==v].tolist();a=float(v/256);b=float(1-a)
  if b>0:groups[i].add(inds,b,'REPLACE')
  if a>0:groups[i+1].add(inds,a,'REPLACE')
mod=obj.modifiers.new('Axial swim (illustrative)','ARMATURE');mod.object=arm;obj.parent=arm;obj['source_uid']=uid;obj['source_license']='CC BY 4.0 archived; original current CC0; attribution retained';obj['taxonomy']='Cyprinus carpio';obj['scale_basis']='10mm reference cube assumption per published capture method; not standard length measurement';obj['raw_source_faces']=orig_faces
s.frame_start=1;s.frame_end=49;s.render.fps=24
for k in (1,13,25,37,49):
 ph=(k-1)/48*2*math.pi
 for i,n in enumerate(names):
  pb=arm.pose.bones[n];pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,math.sin(ph-0.64*i)*(.008 if i<2 else .019*(i-1)));pb.keyframe_insert(data_path='rotation_euler',frame=k)
# Explicit neutral rest reference before save. Action disabled until deliberately chosen.
action=arm.animation_data.action if arm.animation_data else None
if action:action.name='Indicative aquatic axial cycle';action.use_fake_user=True;arm.animation_data.action=None
for pb in arm.pose.bones:pb.rotation_euler=(0,0,0)
s.frame_set(1);bpy.context.view_layer.update()
for li in bpy.data.lights:li.energy*=.27
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.35
render('03-texmat-side',side);render('04-texmat-oblique',(-length*.3,-length*1.7,length*.6))
# Actual saved file is metric, all surfaces assigned role; no source images external.
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:
  try:im.pack()
  except RuntimeError:pass
bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj;aim(side,(0,0,0));s.render.filepath=f'{OUT}/preview.png';s.unit_settings.system='METRIC';s.unit_settings.length_unit='METERS'
# QA actual finite vertices, all faces/UVs, weights and degenerate counts. Mesh topology edges audited from native mesh.
area=np.empty(len(mesh.polygons),np.float32);mesh.polygons.foreach_get('area',area);uv=mesh.uv_layers.active.data;uvs=np.empty(len(uv)*2,np.float32);uv.foreach_get('uv',uvs)
weights=np.array([sum(g.weight for g in v.groups) for v in mesh.vertices]);assert np.isfinite(vs).all() and np.isfinite(uvs).all() and np.all(np.abs(weights-1)<1e-5)
assert np.all(np.isin(roles,[1,2,3]))
# Actual topology boundary edges/nonmanifold census, no invented watertight claim.
edgekeys=np.empty(len(mesh.edges)*2,np.int32);mesh.edges.foreach_get('vertices',edgekeys);edgekeys=edgekeys.reshape(-1,2);loops=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('edge_index',loops);counts=np.bincount(loops,minlength=len(mesh.edges));
qa={'slot':slot,'uid':uid,'raw_vertices':orig_verts,'raw_faces':orig_faces,'seam_weld_vertices':seam_verts,'seam_weld_faces':seam_faces,'editable_vertices':len(mesh.vertices),'editable_faces':len(mesh.polygons),'metric_dimensions':list(map(float,dims)),'scale_factor':scale,'cube_edge_original_units':list(map(float,bounds['cube_edge'])),'calibration_cube_removed':1,'all_face_roles':{str(i):int(np.sum(roles==i)) for i in [1,2,3]},'role_policy':'coarse geometric masks incl eye candidate; unverified fine mucosa regions remain skin; no physiology claim','material_slots':len(mesh.materials),'rig_bones':len(armdata.bones),'max_abs_weight_error':float(np.max(abs(weights-1))),'finite_uv_loops':len(uv),'degenerate_polys_le_1e-13m2':int(np.sum(area<=1e-13)),'boundary_edges':int(np.sum(counts==1)),'nonmanifold_gt2_edges':int(np.sum(counts>2)),'loose_edges':int(np.sum(counts==0)),'archive_license':info['asset']['extras']['license'],'attribution':info['asset']['extras']['author'],'source_url':info['asset']['extras']['source'],'raw_sha256':info['sha256'],'not_surveyed_live_pose':True,'held':'Not anatomically certified or production-admitted; scan specimen pose and source artifacts preserved. Approximate optical/rig roles and caudal motion; no live behavior claim.'}
open(f'{OUT}/qa.json','w').write(json.dumps(qa,indent=2));print('QA',json.dumps(qa),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{slot}.blend',compress=True)
