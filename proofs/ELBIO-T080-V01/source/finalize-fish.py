import bpy,numpy as np,json,os,sys,math
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__));slot=sys.argv[sys.argv.index('--')+1];OUT=f'{D}/{slot}'
s=bpy.context.scene;obj=next(o for o in s.objects if o.type=='MESH' and o.name.startswith('ELBIO-'));mesh=obj.data;arm=next(o for o in s.objects if o.type=='ARMATURE')
qa=json.load(open(f'{OUT}/qa.json'));orig_mats=list(mesh.materials);faces=len(mesh.polygons)
verts=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',verts);verts=verts.reshape(-1,3);lo=verts.min(0);hi=verts.max(0);dims=hi-lo
poly=np.empty(faces*3,np.float32);mesh.polygons.foreach_get('center',poly);poly=poly.reshape(-1,3);uvx=(poly[:,0]-lo[0])/dims[0];uvz=(poly[:,2]-lo[2])/dims[2];midy=(hi[1]+lo[1])/2
roles=np.empty(faces,np.int32);mesh.attributes['TexMatRole'].data.foreach_get('value',roles);roles[roles==3]=1
# The eye coordinates are selected from the actual raw orthographic scan view; unmeasured hidden anatomy remains broad skin/fin roles.
coords={'T080-V01':(.083,.519),'T080-V02':(.086,.60),'T080-V03':(.13,.58)};ex,ez=coords[slot]
mask=(((uvx-ex)/.0125)**2+((uvz-ez)/.039)**2<1)&(np.abs(poly[:,1]-midy)>dims[1]*.18);roles[mask]=3
mesh.attributes['TexMatRole'].data.foreach_set('value',roles)
page=mesh.attributes.get('TexMatPage') or mesh.attributes.new('TexMatPage','INT','FACE');page.data.foreach_set('value',roles+74)
indices=np.empty(faces,np.int32);mesh.polygons.foreach_get('material_index',indices);new=np.empty(faces,np.int32)
by={(m.name.split(' | ')[-1],int(m['texmat_semantic'])):i for i,m in enumerate(orig_mats)}
for idx,old in enumerate(orig_mats):
 atlas=old.name.split(' | ')[-1]
 for role in (1,2,3):
  select=(indices==idx)&(roles==role)
  if not select.any():continue
  k=(atlas,role)
  if k not in by:
   source=orig_mats[by[atlas,1]];newmat=source.copy();newmat.name=f'TXM {role:02d} | ocular surface (coarse bound) | {atlas}';newmat['texmat_semantic']=role;newmat['texmat_profile']='ocular surface (coarse bound)';newmat['ior_assumed']=1.38;newmat['roughness_assumed']=.18;p=newmat.node_tree.nodes.get('Principled BSDF');p.inputs['IOR'].default_value=1.38;p.inputs['Roughness'].default_value=.18
   by[k]=len(mesh.materials);mesh.materials.append(newmat)
  new[select]=by[k]
mesh.polygons.foreach_set('material_index',new)
for m in mesh.materials:m['native_isolated_page']=int(m['texmat_semantic'])+74
obj['source_reference']=qa['source_url'];obj['source_donor_sha256']=qa['raw_sha256'];obj['native_binding']='TexMatPage 75 skin / 76 fins / 77 ocular; isolated bank only; roles approximate';obj['author_credit']=qa['attribution'];obj['raw_archive_licence']='CC BY 4.0';obj['current_source_licence']='CC0 (current primary catalog)'
credit=bpy.data.texts.new('SOURCE-AND-TEXMAT.txt');credit.write('Cyprinus carpio specimen scan. Attribution: '+qa['attribution']+'\n'+qa['source_url']+'\nArchived Objaverse GLB CC BY 4.0, current original CC0; credit retained. Nominal 10mm calibration cube per Kano 2022 DOI 10.3897/rio.8.e86985; no local London specimen validation. Source triangulation/scan posture, optical coefficients and swim rig not biologically certified; no production admission.\nNative isolated TexMat candidate pages 75/76/77; face semantics coarse, original photo-baked textures not calibrated albedo.\n')
# Soft lighting reduced from over-bright initial study. Original source unlit comparison remains unchanged.
if slot=='T080-V01':
 for li in bpy.data.lights:li.energy*=.27
 s.world.node_tree.nodes.get('Background').inputs[1].default_value=.35
s.cycles.use_denoising=False;s.cycles.samples=32;s.render.resolution_x=1200;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.filepath=f'{OUT}/preview.png';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
cam=s.camera;L=float(dims[0]);cam.data.ortho_scale=L*1.18

def render(name,loc):
 cam.location=loc;cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=f'{OUT}/{name}.png';bpy.ops.render.render(write_still=True)
def coords_evaluated():
 o=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=o.to_mesh();v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);o.to_mesh_clear();return v.reshape(-1,3)
if arm.animation_data:arm.animation_data.action=None
for p in arm.pose.bones:p.rotation_euler=(0,0,0)
s.frame_set(1);bpy.context.view_layer.update();rest=coords_evaluated();assert np.isfinite(rest).all()
render('05-final-texmat-side',(0,-L*2,0));render('06-final-texmat-oblique',(-L*.3,-L*1.7,L*.6))
act=bpy.data.actions.get('Indicative aquatic axial cycle');assert act;arm.animation_data_create();arm.animation_data.action=act;s.frame_set(13);bpy.context.view_layer.update();pose=coords_evaluated();assert np.isfinite(pose).all() and len(pose)==len(rest)
edge=np.empty(len(mesh.edges)*2,np.int32);mesh.edges.foreach_get('vertices',edge);edge=edge.reshape(-1,2);r=np.linalg.norm(rest[edge[:,0]]-rest[edge[:,1]],axis=1);d=np.linalg.norm(pose[edge[:,0]]-pose[edge[:,1]],axis=1);ratio=d[r>1e-5]/r[r>1e-5];disp=np.linalg.norm(pose-rest,axis=1)
render('07-illustrative-axial-motion',(-L*.20,-L*1.65,L*.25))
arm.animation_data.action=None
for p in arm.pose.bones:p.rotation_euler=(0,0,0)
s.frame_set(1);bpy.context.view_layer.update();again=coords_evaluated();assert np.array_equal(again,rest)
qa['all_face_roles']={str(i):int(np.sum(roles==i)) for i in [1,2,3]};qa['native_page_binding']={str(i):int(np.sum(roles==i-74)) for i in [75,76,77]};qa['role_policy']='Compact visible ocular region approximated from source orthographic view; coarse fin/skin classification; hidden anatomy unverified';qa['eye_mask_observed_side_uv']=[ex,ez];qa['rig_pose_proof']={'actual_pose_frame':13,'finite_deformed_vertices':len(pose),'max_rest_deviation_m':float(np.max(np.abs(rest-verts))),'max_motion_m':float(disp.max()),'edge_ratio_p01_p50_p99':list(map(float,np.quantile(ratio,[.01,.5,.99]))),'exact_restored_rest_geometry':True,'animation_is_illustrative_not_measured':True};qa['initial_bright_pbr_render_superseded']=slot=='T080-V01';qa['native_isolated_page_proof']='actual Bank native sample proof separate, no full native fish render';qa['source_current_licence']='CC0';qa['material_slots']=len(mesh.materials)
open(f'{OUT}/final-qa.json','w').write(json.dumps(qa,indent=2));print('FINAL QA',json.dumps(qa),flush=True)
cam.location=(0,-L*2,0);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=f'{OUT}/preview.png';bpy.context.view_layer.objects.active=obj
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{slot}-final.blend',compress=True)
