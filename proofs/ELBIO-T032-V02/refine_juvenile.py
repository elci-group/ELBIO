"""Refine actual saved v0 juvenile master; no adult geometry changes, no count inflation."""
import bpy,bmesh,numpy as np,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector,Quaternion
P=Path(__file__).resolve().parent;s=bpy.context.scene
asset=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));rig=next(o for o in asset.objects if o.type=='ARMATURE')
M={m.name:m for m in bpy.data.materials};code=(P/'build_juvenile.py').read_text();exec(code[code.index('def normw(w):'):code.index('# Body continuous')])
# Existing exact photo atlas replaces initial flawed ventral/dorsal patch arrangement. Keep all model bindings.
for image in list(bpy.data.images):
 if image.name.startswith('juvenile-body-photoatlas'):
  new=bpy.data.images.load(str(P/'juvenile-body-photoatlas.jpg'),check_existing=False);new.name='Juvenile source atlas refined (CC BY-SA4.0)';new.pack()
  for m in bpy.data.materials:
   if m.use_nodes:
    for n in m.node_tree.nodes:
     if n.type=='TEX_IMAGE' and n.image==image:n.image=new
  img=next(i for i in bpy.data.images if i.name.startswith('Juvenile source atlas refined'));assert img.packed_file
  break
# Use observed-scale scutes, but remove captured bright glints and repeat at plausible finer spacing.
for m in bpy.data.materials:
 if m.get('photoatlas')=='tarsus-source.jpg':
  new=bpy.data.images.load(str(P/'tarsus-source-dehighlighted.jpg'),check_existing=True);new.pack();nt=m.node_tree;tx=next(n for n in nt.nodes if n.type=='TEX_IMAGE');tx.image=new;tx.extension='REPEAT'
  uv=next(n for n in nt.nodes if n.type=='UVMAP');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1,2.4,1);nt.links.new(uv.outputs['UV'],scale.inputs[0]);nt.links.new(scale.outputs['Vector'],tx.inputs['Vector']);m['photoatlas']='tarsus-source-dehighlighted.jpg';m['uv_repeat_y']=2.4
# Actual mesh adjustments: far-eye protrusion decreased; individual short white covert vanes seated under rear contour.
changed={}
for ob in asset.objects:
 if ob.type!='MESH':continue
 if ob.name.startswith(('06L','06R','07L','07R','08L','08R')):
  sg=1 if ob.name[2]=='L' else -1;cy=sum(v.co.y for v in ob.data.vertices)/len(ob.data.vertices)
  for v in ob.data.vertices:v.co.y=cy+(v.co.y-cy)*.78-sg*.00085
  changed[ob.name]='lateral eye envelope reduced 0.85mm and thickness 22%'
 if ob.name.startswith('04') and 'white undertail' in ob.name:
  r=max(v.co.x for v in ob.data.vertices)
  for v in ob.data.vertices:v.co.x=r+(v.co.x-r)*.78
  changed[ob.name]='short white undertail coverts seated, x extent reduced 22%'
 if ob.name.startswith('03 | juvenile rectrix'):
  # Retain all ten vanes; longer central juvenile pair anchored at reference length.
  i=int(ob.name.split()[-1])
  if i in (5,6):
   r=max(v.co.x for v in ob.data.vertices)
   for v in ob.data.vertices:v.co.x=r+(v.co.x-r)*(.062/.06105)
   changed[ob.name]='central rectrices extend to nominal 62mm measured reference'
 if ob.name in changed:
  ob.data.update();uv=ob.data.uv_layers['TexMatUV']
  for p in ob.data.polygons:
   q=[ob.data.vertices[i].co for i in p.vertices];n=(q[1]-q[0]).cross(q[2]-q[0]);a=max(range(3),key=lambda j:abs(n[j]));b=[j for j in range(3)if j!=a]
   for l,co in zip(p.loop_indices,q):uv.data[l].uv=(co[b[0]]*32,co[b[1]]*32)
# Feather bundle physically closes visible base and blends separate layered vanes near actual observed tail outline.
# This is inferred folded coat shape, not measured underlying hidden skeleton. Thinner distal coat leaves short actual vane tips.
pr=np.array([[-.103,.127,.015,.008],[-.112,.1276,.020,.008],[-.124,.129,.021,.0065],[-.136,.1305,.0185,.0051],[-.145,.1315,.014,.0035],[-.150,.132,.008,.00165],[-.152,.132,.0022,.00055]],float)
V=[];F=[];U=[];W=[];FM=[];N=56;n=57
for i,x in enumerate(np.linspace(pr[0,0],pr[-1,0],n)):
 zc,wy,h=[float(np.interp(x,pr[::-1,0],pr[::-1,j]))for j in (1,2,3)]
 for j in range(N):
  th=j/N*math.tau;V.append(Vector((x,wy*math.sin(th),zc+h*math.cos(th))));W.append({'Tail':1})
for i in range(n-1):
 for j in range(N):
  jj=(j+1)%N;F.append((i*N+j,(i+1)*N+j,(i+1)*N+jj,i*N+jj));U.append(((j/N,i/(n-1)),(j/N,(i+1)/(n-1)),((j+1)/N,(i+1)/(n-1)),((j+1)/N,i/(n-1))));FM.append('Retained juvenile brown flight/tail feather')
for i in (0,n-1):
 k=len(V);r=pr[0]if i==0 else pr[-1];V.append(Vector((r[0],0,r[1])));W.append({'Tail':1})
 for j in range(N):
  jj=(j+1)%N;F.append((k,i*N+j,i*N+jj));U.append(((.5,.5),(.5+.4*math.sin(j/N*math.tau),.5+.4*math.cos(j/N*math.tau)),(.5+.4*math.sin(jj/N*math.tau),.5+.4*math.cos(jj/N*math.tau))));FM.append('Retained juvenile brown flight/tail feather')
make('03A | coherent folded rectrix feather bundle',V,F,U,FM,W)
# Explicit anatomically relevant pitch about world lateral axis, not local bone axial twist.
rig.animation_data_clear()
for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0)
for frame,na,ha,ta in [(1,0,0,0),(12,-.17,-.045,.10),(24,.06,.025,-.08),(36,0,0,0)]:
 s.frame_set(frame)
 for n,ang in [('Neck',na),('Head',ha),('Tail',ta)]:
  pb=rig.pose.bones[n];axis=rig.data.bones[n].matrix_local.to_quaternion().inverted()@Vector((0,1,0));pb.rotation_quaternion=Quaternion(axis,ang);pb.keyframe_insert('rotation_quaternion',frame=frame)
if rig.animation_data and rig.animation_data.action:rig.animation_data.action.name='POSE ONLY | world-lateral juvenile head raise and tail flick'
s.frame_set(1);bpy.context.view_layer.update()
# Final reference-preserving lighting, neutral exposure. Source photo lighting still baked and not calibrated.
for l in bpy.data.lights:l.energy*=.63
s.world.node_tree.nodes['Background'].inputs[1].default_value=.32
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
s.cycles.samples=24;s.render.resolution_x=1200;s.render.resolution_y=850
cam=s.camera;target=Vector((-.004,0,.089))
def render(name,delta,scale=.382):
 cam.data.ortho_scale=scale;cam.location=target+Vector(delta);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(P/name);bpy.ops.render.render(write_still=True)
render('juvenile-final-profile.jpg',(.005,-.68,.09),.365);render('juvenile-final-hero.jpg',(.26,-.61,.16),.378)
s.frame_set(12);bpy.context.view_layer.update();render('juvenile-final-pose12.jpg',(.26,-.61,.16),.378)
s.frame_set(1);bpy.context.view_layer.update();cam.data.ortho_scale=.378;cam.location=target+Vector((.26,-.61,.16));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(P/'juvenile-final-hero.jpg')
# Ground plane rendered only from preview collection; physical body height and actual toe contact audited separately.
r={'changed_original_meshes':changed,'new_mesh':'03A | coherent folded rectrix feather bundle','reason':'real reference shows continuous tapered folded tail, not separated protruding spikes; closed base envelope and inner vanes, not hidden anatomy claim','source_atlas_sha256':hashlib.sha256((P/'juvenile-body-photoatlas.jpg').read_bytes()).hexdigest(),'texture_leg_sha256':hashlib.sha256((P/'tarsus-source-dehighlighted.jpg').read_bytes()).hexdigest(),'pose':'explicit world-lateral axis head raise/tail flick; no walking or flight qualification'}
(P/'juvenile-refine.json').write_text(json.dumps(r,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(P/'ELBIO-T032-V02-Juvenile-Moorhen-final.blend'),compress=True)
