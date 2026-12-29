import bpy, math, json, numpy as np, glob, struct
from mathutils import Vector
from pathlib import Path
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
D=Path('.'); j=json.load(open('scaffold.json')); nodes=j['nodes']; edges=j['edges']; paths=j['paths']; P=np.array([x['p'] for x in nodes])
R={int(b):(a,r0,r1) for a,b,r0,r1,length in edges}
joins={p[0] for p in paths}
# First path begins root; add base and root to make a truly continuous trunk.
paths[0]=[len(nodes)-1]+paths[0]
mat=bpy.data.materials.new('TEXMAT_BARK_WeatheredFieldMaple_ArtProxy');mat.diffuse_color=(.21,.16,.105,1);mat.use_nodes=True
nt=mat.node_tree;pr=nt.nodes.get('Principled BSDF');pr.inputs['Roughness'].default_value=.81
tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=20;tex.inputs['Detail'].default_value=4;tex.inputs['Roughness'].default_value=.72
coord=nt.nodes.new('ShaderNodeTexCoord'); mapping=nt.nodes.new('ShaderNodeVectorMath'); mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(2,2,.24);nt.links.new(coord.outputs['Object'],mapping.inputs[0]);nt.links.new(mapping.outputs[0],tex.inputs['Vector'])
ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(.055,.034,.019,1);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(.28,.20,.125,1);nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],pr.inputs['Base Color'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.028;nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],pr.inputs['Normal'])
col=bpy.data.collections.new('WINTER_SCAFFOLD_inferred_geometry');bpy.context.scene.collection.children.link(col)
meshcount=0; triangles=[]; maxshift=0
for pi,path in enumerate(paths):
 if len(path)<2:continue
 Q=P[path].copy()
 for i in range(1,len(path)-1):
  if path[i] in joins:continue
  delta=.25*(P[path[i-1]]+P[path[i+1]]-2*P[path[i]])
  n=np.linalg.norm(delta)
  if n>.04:delta*=.04/n
  Q[i]+=delta;maxshift=max(maxshift,np.linalg.norm(delta))
 sides=10 if pi==0 else 8
 r=[.24 if path[0]==len(nodes)-1 else R[path[1]][1]]
 r.extend(R[k][2] for k in path[1:])
 if pi==0:r[0]=.24
 vs=[];uvs=[];faces=[];dist=0;prev=None
 for i,q in enumerate(Q):
  t=Vector(Q[min(i+1,len(Q)-1)]-Q[max(0,i-1)]).normalized()
  if t.length<.9:t=Vector((0,0,1))
  # Parallel-transport approximation
  if prev is not None:u=prev-t*prev.dot(t)
  else:u=t.cross(Vector((0,1,0)))
  if u.length<.01:u=t.cross(Vector((1,0,0)))
  u.normalize();w=t.cross(u).normalized();prev=u
  if i:dist+=float(np.linalg.norm(Q[i]-Q[i-1]))
  for k in range(sides):
   a=2*math.pi*k/sides; h=r[i]*(1+.035*math.sin(3*a+pi*.113)+.025*math.cos(5*a+i*.18))
   vs.append(tuple(Vector(q)+h*(math.cos(a)*u+math.sin(a)*w)))
   uvs.append((r[i]*a,dist))
  if i:
   a=(i-1)*sides;b=i*sides
   for k in range(sides):
    l=(k+1)%sides
    faces.append((a+k,a+l,b+l,b+k))
 faces.append(tuple(reversed(range(sides))));faces.append(tuple((len(Q)-1)*sides+k for k in range(sides)))
 me=bpy.data.meshes.new(f'Path_{pi:04d}');me.from_pydata(vs,[],faces);me.update()
 ob=bpy.data.objects.new(f'ScanPath_{pi:04d}',me);col.objects.link(ob);ob.data.materials.append(mat)
 ob['source_node_ids']=json.dumps(path);ob['texmat_role']='bark art optical proxy';ob['source_scan']='AceCam_BR01_P6T5_2019-12-04_q3_ULS-off'
 uv=me.uv_layers.new(name='MetricUV')
 # per-face metric basis: no wrap seam degeneracy; absolute local coordinates in metres
 for poly in me.polygons:
  pts=[me.vertices[k].co for k in poly.vertices];O=pts[0];U=(pts[1]-O).normalized();N=poly.normal;V=N.cross(U).normalized()
  for li in poly.loop_indices:
   q=me.vertices[me.loops[li].vertex_index].co-O;uv.data[li].uv=(q.dot(U),q.dot(V))
  poly.use_smooth=len(poly.vertices)==4
 me.calc_loop_triangles()
 for tri in me.loop_triangles:
  role=74; verts=[]
  for li in tri.loops:
   vert=me.vertices[me.loops[li].vertex_index];a,b,c=vert.co; u,v=uv.data[li].uv;nn=vert.normal.normalized()
   verts.extend((a,c,-b,u,v,nn.x,nn.z,-nn.y,88.,66.,43.))
  triangles.append(struct.pack('<I33f',role,*verts))
 meshcount+=1
# retain registered source point clouds as editable vertices, hidden from rendered scaffold
ref=bpy.data.collections.new('REFERENCE_registered_raw_points');bpy.context.scene.collection.children.link(ref);ref.hide_render=True
for f in sorted(glob.glob('*.npy')):
 p=np.load(f);me=bpy.data.meshes.new(Path(f).stem);me.from_pydata(p.tolist(),[],[]);ob=bpy.data.objects.new(Path(f).stem,me);ref.objects.link(ob);ob.hide_render=True;ob.hide_set(True);ob['source_laz']=str(Path(f).with_suffix('.laz').name)
with open('field-maple.tri','wb') as f:
 f.write(b'FXTRI02\0'+struct.pack('<I',len(triangles)));f.write(b''.join(triangles))
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene['source_license']='CC BY-SA 4.0; Weiser et al. 2022 PANGAEA.942856; reconstructed scaffold only no exact branch anatomy'
scene['qa']=json.dumps(j['qa']);scene['max_axis_smoothing_m']=float(maxshift)
bpy.ops.wm.save_as_mainfile(filepath=str(D.resolve()/'ELBIO-T002-field-maple-winter-scaffold-HOLD.blend'))
# studio silhouette review only
world=bpy.data.worlds.new('Studio');scene.world=world;world.color=(.2,.2,.2)
bpy.ops.object.camera_add(location=(27,-34,15));cam=bpy.context.object;cam.rotation_euler=(Vector((-.3,.5,9.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=21;scene.camera=cam
for loc,energy,size in [((12,-14,20),2800,12),((-12,8,18),1600,10)]:
 bpy.ops.object.light_add(type='AREA',location=loc);lamp=bpy.context.object;lamp.data.energy=energy;lamp.data.shape='DISK';lamp.data.size=size;lamp.rotation_euler=(Vector((0,0,8))-lamp.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1000;scene.render.resolution_y=1100;scene.render.resolution_percentage=100;scene.render.filepath=str(D.resolve()/'maple-review.png')
bpy.ops.render.render(write_still=True)
print('paths',meshcount,'tris',len(triangles),'maxshift',maxshift)
