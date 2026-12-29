import bpy,bmesh,math,random,sys,hashlib,json,struct,gzip
from mathutils import Vector
from pathlib import Path
P=Path(sys.argv[-2]);R=Path(sys.argv[-1]);bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(P/'common-toad-source.glb'))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH');o.name='EL-AMP-001 | Bufo bufo adult | provisional morphology';m=o.data
# Weld imported coincident UV seam vertices, preserving per-loop UV.
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges);bm.to_mesh(m);bm.free();m.update()
source=[v.co.copy()for v in m.vertices]
# Broad squat toad silhouette, set approximate adult SVL 90mm, preserve connected limbs.
# Front faces negative Y. Nonuniform shape correction reduces implausibly tall upright donor.
scale=.052
def transform(p):
 x,y,z=p;small=1-.06*max(0.,(z+.2)) # narrower swollen dorsal torso
 zz=(z+.808377)*.68
 return Vector((x*.86*small*scale,y*scale,zz*scale))
for v in m.vertices:v.co=transform(v.co)
m.update()
# Eyes from actual donor coordinate windows, protect donor map and geometry.
def smoothstep(a,b,x):
 x=max(0.,min(1.,(x-a)/(b-a)));return x*x*(3-2*x)
def eye_mask(p):
 x,y,z=p
 e=((abs(x)-.47)/.16)**2+((y+.58)/.15)**2+((z-.50)/.16)**2
 return 1-smoothstep(.55,1.2,e)
def dorsal(p):
 x,y,z=p
 return smoothstep(-.57,.14,z)*(.53+.47*smoothstep(-.73,-.31,y))*(1-eye_mask(p))
# Add raised parotoid glands behind eyes (smooth cohesive displacements; inferred not measured).
rng=random.Random(7312);norms=[v.normal.copy()for v in m.vertices]
eligible=[i for i,p in enumerate(source) if dorsal(p)>.60 and p.y>-.38]
seeds=rng.sample(eligible,min(155,len(eligible)));warts=[]
for i in seeds:
 rr=rng.uniform(.0009,.00165);amp=rng.uniform(.00020,.00055);warts.append((m.vertices[i].co.copy(),rr,amp))
for i,v in enumerate(m.vertices):
 x,y,z=source[i];D=dorsal(source[i]);pos=v.co.copy()
 # posterior to eye, elongated slightly toward shoulders; paired glands on upper lateral head.
 gland=math.exp(-(((abs(x)-.46)/.22)**2+((y+.22)/.29)**2+((z-.36)/.31)**2)*2.3)*.0016*(1-eye_mask(source[i]))
 wart=0.
 if D>.10:
  for c,r,h in warts:
   d=(pos-c).length
   if d<r:wart=max(wart,h*(1-(d/r)**2)**2)
 v.co+=norms[i]*(gland+wart*D)
m.update();minz=min(v.co.z for v in m.vertices)
for v in m.vertices:v.co.z-=minz
# Stable per-point color/skin/eye metadata.
m.attributes.new('eye_mask','FLOAT','POINT');m.attributes.new('dorsal_mask','FLOAT','POINT');attr=m.attributes['eye_mask'];pig=m.attributes['dorsal_mask']
for i,p in enumerate(source):attr.data[i].value=eye_mask(p);pig.data[i].value=dorsal(p)
for f in m.polygons:f.use_smooth=True
# Keep packed original donor albedo/normal in archival original GLB, reduced self-contained derivative textures.
old=bpy.data.images.get('diffuse');normal=bpy.data.images.get('normal')
old.scale(1024,1024);old.filepath_raw=str(R/'albedo.jpg');old.file_format='JPEG';old.save()
normal.scale(512,512);normal.filepath_raw=str(R/'normal.jpg');normal.file_format='JPEG';normal.save()
im=bpy.data.images.load(str(R/'albedo.jpg'));im.name='Donor diffuse reduced 1024';im.pack()
nm=bpy.data.images.load(str(R/'normal.jpg'));nm.name='Donor detail reduced 512';nm.colorspace_settings.name='Non-Color';nm.pack()
mat=bpy.data.materials.new('EL-AMP-TexMat skin and eye blend');mat.use_nodes=True;mat['native_skin_page']=73;mat['native_eye_page']=76;mat['skin_roughness_proxy']=.80;mat['eye_roughness_proxy']=.18;mat['ior_proxy']=1.39;mat['basis']='original biological reference family; material data illustrative, donor CC0 texture retained reduced';mat.diffuse_color=(.27,.26,.12,1)
m.materials.clear();m.materials.append(mat)
n=mat.node_tree.nodes;l=mat.node_tree.links;pr=n.get('Principled BSDF');pr.inputs['IOR'].default_value=1.39;pr.inputs['Metallic'].default_value=0.;pr.inputs['Subsurface Weight'].default_value=.045;pr.inputs['Subsurface Radius'].default_value=(.7,.32,.14)
uv=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexImage');tex.image=im;l.new(uv.outputs['UV'],tex.inputs['Vector'])
eye=n.new('ShaderNodeAttribute');eye.attribute_name='eye_mask';dor=n.new('ShaderNodeAttribute');dor.attribute_name='dorsal_mask'
# Object-space continuous mottling along body, not a uniform tint.
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.8;noise.inputs['Detail'].default_value=3.4;noise.inputs['Roughness'].default_value=.75;l.new(uv.outputs['Generated'],noise.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.23;ramp.color_ramp.elements[0].color=(.040,.035,.014,1);ramp.color_ramp.elements[1].position=.75;ramp.color_ramp.elements[1].color=(.26,.235,.075,1);el=ramp.color_ramp.elements.new(.49);el.color=(.112,.111,.037,1);l.new(noise.outputs['Fac'],ramp.inputs[0])
# Dorsal coloration uses original diffuse as local detail multiplied with pigment; underside naturally lighter.
mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.92;l.new(tex.outputs['Color'],mul.inputs[1]);l.new(ramp.outputs['Color'],mul.inputs[2])
mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(dor.outputs['Fac'],mix.inputs[0]);l.new(tex.outputs['Color'],mix.inputs[1]);l.new(mul.outputs[0],mix.inputs[2])
# Eye color protected from skin tint, roughness independently blended.
f=n.new('ShaderNodeMixRGB');l.new(eye.outputs['Fac'],f.inputs[0]);l.new(mix.outputs[0],f.inputs[1]);l.new(tex.outputs['Color'],f.inputs[2]);l.new(f.outputs['Color'],pr.inputs['Base Color'])
rough=n.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.80;rough.inputs['To Max'].default_value=.15;l.new(eye.outputs['Fac'],rough.inputs['Value']);l.new(rough.outputs['Result'],pr.inputs['Roughness'])
nt=n.new('ShaderNodeTexImage');nt.image=nm;l.new(uv.outputs['UV'],nt.inputs['Vector']);norm=n.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.55;l.new(nt.outputs['Color'],norm.inputs['Color'])
vor=n.new('ShaderNodeTexVoronoi');vor.inputs['Scale'].default_value=45;l.new(uv.outputs['Generated'],vor.inputs['Vector'])
w=n.new('ShaderNodeValToRGB');w.color_ramp.elements[0].position=.20;w.color_ramp.elements[0].color=(1,1,1,1);w.color_ramp.elements[1].position=.46;w.color_ramp.elements[1].color=(0,0,0,1);l.new(vor.outputs['Distance'],w.inputs[0])
strength=n.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=.65;l.new(dor.outputs['Fac'],strength.inputs[0])
bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00045;l.new(strength.outputs[0],bump.inputs['Strength']);l.new(w.outputs[0],bump.inputs['Height']);l.new(norm.outputs['Normal'],bump.inputs['Normal']);l.new(bump.outputs['Normal'],pr.inputs['Normal'])
# Explicit anatomical rig, not mocap. Hand-authored locators mapped through same shape transform.
arm=bpy.data.armatures.new('Bufo-bufo prototype skeleton');rig=bpy.data.objects.new('EL-AMP-001 rig',arm);bpy.context.scene.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);o.select_set(False);bpy.ops.object.mode_set(mode='EDIT')
bones={}
def B(name,head,tail,parent=None):
 b=arm.edit_bones.new(name);b.head=transform(head);b.tail=transform(tail);b.head.z-=minz;b.tail.z-=minz
 if parent:b.parent=bones[parent]
 bones[name]=b
B('pelvis',(0,.48,-.24),(0,.15,.0));B('spine',(0,.15,0),(0,-.25,.12),'pelvis');B('head',(0,-.25,.12),(0,-.74,.38),'spine')
for sign,suf in [(1,'.L'),(-1,'.R')]:
 def v(x,y,z):return (x*sign,y,z)
 B('fore_upper'+suf,v(.48,-.30,.02),v(.72,-.43,-.40),'spine')
 B('fore_lower'+suf,v(.72,-.43,-.40),v(.72,-.69,-.69),'fore_upper'+suf)
 B('fore_foot'+suf,v(.72,-.69,-.69),v(.82,-.82,-.77),'fore_lower'+suf)
 B('hind_upper'+suf,v(.45,.30,-.07),v(.77,.34,-.30),'pelvis')
 B('hind_lower'+suf,v(.77,.34,-.30),v(.80,.62,-.67),'hind_upper'+suf)
 B('hind_foot'+suf,v(.80,.62,-.67),v(.82,.16,-.76),'hind_lower'+suf)
bpy.ops.object.mode_set(mode='OBJECT')
# Weighted region gating protects torso from limbs. Soft inverse-distance within anatomically selected candidate bones.
groups={b.name:o.vertex_groups.new(name=b.name)for b in arm.bones}
def dist(p,a,b):
 d=b-a;t=max(0.,min(1.,(p-a).dot(d)/d.length_squared));return (p-a-d*t).length
names=[b.name for b in arm.bones];WTS=[]
for i,v in enumerate(m.vertices):
 x,y,z=source[i];side='.L' if x>0 else '.R'
 limb=smoothstep(.38,.70,abs(x))*(1-smoothstep(-.28,.25,z))
 front=1-smoothstep(-.16,.18,y);headm=(1-smoothstep(-.50,-.15,y))*(.55+.45*smoothstep(-.30,.30,z))
 scores=[]
 for b in arm.bones:
  d=dist(v.co,b.head_local,b.tail_local);f0=math.exp(-d*d/(.012*.012))
  if b.name.startswith('fore_'):f0*=limb*front if b.name.endswith(side)else 0
  elif b.name.startswith('hind_'):f0*=limb*(1-front)if b.name.endswith(side)else 0
  elif b.name=='head':f0*=max(.01,headm)*(1-limb)
  elif b.name=='spine':f0*=max(.04,(1-headm)*(1-limb))
  else:f0*=max(.02,(1-headm)*(1-limb)*(1-front+.25))
  scores.append((f0,b.name))
 score={b:a for a,b in scores};su=sum(score.values());WTS.append([score[b]/su for b in names])
adj=[set()for v in m.vertices]
for e in m.edges:
 a,b=e.vertices;adj[a].add(b);adj[b].add(a)
for repeat in range(10):
 WTS=[[.45*w[k]+.55*sum(WTS[j][k]for j in adj[i])/len(adj[i])for k in range(len(names))]for i,w in enumerate(WTS)]
for i,ww in enumerate(WTS):
 su=sum(w for w in ww if w>1e-7)
 for k,w in enumerate(ww):
  if w>1e-7:groups[names[k]].add([i],w/su,'REPLACE')
mod=o.modifiers.new('Canonical illustrative skin rig','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True;o.parent=rig
# Preflight different modest pose; compare edges to rest (not full walking dynamics).
def coords():
 deps=bpy.context.evaluated_depsgraph_get();q=o.evaluated_get(deps);mesh=q.to_mesh();v=[x.co.copy()for x in mesh.vertices];q.to_mesh_clear();return v
rest=coords();rig.pose.bones['fore_lower.L'].rotation_mode='XYZ';rig.pose.bones['fore_lower.L'].rotation_euler.x=math.radians(12);rig.pose.bones['hind_lower.R'].rotation_mode='XYZ';rig.pose.bones['hind_lower.R'].rotation_euler.x=math.radians(-8);bpy.context.view_layer.update();posed=coords()
rat=[];edgeDelta=[];bigRat=[]
for e in m.edges:
 a,b=e.vertices;L=(rest[a]-rest[b]).length
 if L>1e-9:
  M=(posed[a]-posed[b]).length;rat.append(M/L);edgeDelta.append(abs(M-L))
  if L>.00010:bigRat.append(M/L)
rat.sort();moved=max((a-b).length for a,b in zip(rest,posed));rig.pose.bones['fore_lower.L'].rotation_euler.x=0;rig.pose.bones['hind_lower.R'].rotation_euler.x=0;bpy.context.view_layer.update()
# Ensure all weighted vertices and UV/mat finite.
weights=[sum(g.weight for g in v.groups)for v in m.vertices];assert max(abs(w-1)for w in weights)<.0001
bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>0;bm.free()
m.calc_loop_triangles();assert all(t.area>1e-12 for t in m.loop_triangles);assert m.uv_layers.active
# Asset render scene. Separate neutral background only, actual model local scaled.
s=bpy.context.scene;s.unit_settings.system='METRIC';s['species']='Bufo bufo';s['stage']='adult, sex unspecified';s['status']='HOLD: anatomically inspired donor, no field scan or production rig/animation admission'
s['local_evidence']='London Wildlife Trust Woodberry Wetlands healthy populations';s['source_license']='Mint common-toad model CC0';o['asset_id']='EL-AMP-001';o['svl_note']='approximation via source body envelope ~98mm; not measured'
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=87;s.world=bpy.data.worlds.new('Neutral');s.world.color=(.21,.21,.21)
target=Vector((0,0,.028))
def light(name,pos,power,size):
 d=bpy.data.lights.new(name,'AREA');q=bpy.data.objects.new(name,d);s.collection.objects.link(q);q.location=pos;d.energy=power;d.shape='DISK';d.size=size;q.rotation_euler=(target-q.location).to_track_quat('-Z','Y').to_euler()
light('Soft photographic key',(-.13,-.16,.17),.65,.14);light('Fill',(.13,-.06,.10),.34,.12);light('Rim',(0,.16,.13),.42,.12)
c=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',c);s.collection.objects.link(cam);s.camera=cam;c.type='ORTHO';c.ortho_scale=.133
for j,pos in enumerate([(.14,-.20,.094),(.20,0,.078),(0,-.03,.23)]):
 cam.location=pos;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(R/f'candidate-{j}.jpg');bpy.ops.render.render(write_still=True)
# save actual rest asset, remove unused original images/materials to avoid duplicate packed data.
for im0 in list(bpy.data.images):
 if im0 not in (im,nm) and im0.users==0:bpy.data.images.remove(im0)
for ma in list(bpy.data.materials):
 if ma!=mat and ma.users==0:bpy.data.materials.remove(ma)
for im0 in list(bpy.data.images):
 if im0 not in (im,nm) and im0.users==0:bpy.data.images.remove(im0)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'EL-AMP-001-Bufo-bufo-adult.blend'),compress=True)
# actual native export approximate texture sampled from UV; all faces retain skin/eye TexMat page binding.
px=list(im.pixels);W,H=im.size
def sample(u,v):
 x=min(W-1,max(0,int(u*W)));y=min(H-1,max(0,int(v*H)));i=4*(x+W*y);return px[i:i+3]
rows=[];pgs={73:0,76:0};uv=m.uv_layers.active
for t in m.loop_triangles:
 uvs=[uv.data[j].uv for j in t.loops];uco=sum(x.x for x in uvs)/3;vco=sum(x.y for x in uvs)/3
 eye0=sum(m.attributes['eye_mask'].data[i].value for i in t.vertices)/3;dor0=sum(m.attributes['dorsal_mask'].data[i].value for i in t.vertices)/3
 base=sample(uco,vco);rgb=[max(0,min(255,round(255*max(0,x)**(1/2.2)*((1-.58*dor0) if eye0<.6 else 1))))for x in base]
 page=76 if eye0>.6 else 73;pgs[page]+=1;arr=[]
 for k in [0,2,1]:
  v=m.vertices[t.vertices[k]].co;x,y,z=v;u,v0=uvs[k];arr.extend([x*20,z*20,-y*20,u,v0]) # view-only scale factor20 for standard native framing; physical master untouched
 rows.append(struct.pack('<BBBB15f',page,*rgb,*arr))
with gzip.open(R/'native.tri.gz','wb',compresslevel=3)as f:f.write(struct.pack('<8sI',b'WLTRI01\0',len(rows)));f.write(b''.join(rows))
qa={'asset_id':'EL-AMP-001','stage':'adult, sex unspecified','species_candidate':'Bufo bufo','vertices':len(m.vertices),'triangles':len(m.loop_triangles),'all_edges_manifold':True,'positive_volume_m3':vol,'bounds_m':list(o.dimensions),'rig_bones':len(arm.bones),'all_vertex_weights_normalized':True,'max_weight_sum_error':max(abs(w-1)for w in weights),'modest_joint_test_edge_ratio_p01':rat[len(rat)//100],'modest_joint_test_edge_ratio_p99':rat[len(rat)*99//100],'modest_joint_test_edge_ratio_max':max(rat),'max_absolute_edge_change_m':max(edgeDelta),'edge_ratio_max_for_original_edges_gt_0p1mm':max(bigRat),'moved_max_m':moved,'wart_seed_count':len(warts),'native_texmat_page_triangles':pgs,'native_view_only_scale':20,'no_animation_claim':True}
(R/'qa.json').write_text(json.dumps(qa,indent=2));print(qa)
