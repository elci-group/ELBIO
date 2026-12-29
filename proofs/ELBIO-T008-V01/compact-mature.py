import bpy,json,math,hashlib,random,collections
import numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
from math import sin,cos,pi
P=Path(__file__).resolve().parent;J=json.load(open(P/'mature-canonical.json'));org={int(k):v for k,v in J['organs'].items()};C=bpy.data.collections['ELBIO-T008-V02 · Euonymus europaeus Red Cascade · mature'];S=bpy.context.scene
old=C.objects['Spindle · actual serrated laminae'];m=old.data;N=137
leafids=[i for i,v in org.items()if v['kind']=='leaf'];assert len(m.vertices)==len(leafids)*N
actual=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',actual);actual=actual.reshape(len(leafids),N,3)
# Source bevel/serration/camber coordinates exactly factored out from measured dimensions; preserve original mesh for separate durable proof.
v=[];f=[];rows=[]
for k in range(29):
 t=k/28
 def pt(q):
  w=(sin(pi*t)**.90)*(1-.27*(t-.35)) if 0<t<1 else 0
  serr=1+.045*(1 if round(t*28)%2 else -1);return (w*q*.5*serr,t,.10*sin(pi*t)-.11*t*t-.045*q*q*sin(pi*t)+.009*q*sin(5*pi*t))
 if k in [0,28]:rows.append([len(v)]*5);v.append(pt(0))
 else:
  row=[]
  for q in [-1,-.5,0,.5,1]:row.append(len(v));v.append(pt(q))
  rows.append(row)
for k in range(28):
 for i in range(4):f.append(tuple(dict.fromkeys([rows[k][i],rows[k+1][i],rows[k+1][i+1],rows[k][i+1]])))
assert len(v)==N;template=np.asarray(v,np.float32);groups=collections.defaultdict(list);base_m=[];check=0.;bad=0
UP=Vector((0,0,1));X=Vector((1,0,0))
def rng(k):return random.Random(int.from_bytes(hashlib.sha256(('T008:'+str(k)).encode()).digest()[:8],'little'))
for ii,i in enumerate(leafids):
 q=org[i];L=q['length_m'];W=q['width_m'];axis=Vector(q['axis']);b=Vector(q['blade_base']);edge=axis.cross(UP)
 if edge.length<.1:edge=axis.cross(X)
 edge.normalize();normal=edge.cross(axis).normalized()
 r=rng(q['key']);r.uniform(-.20,.45);r.uniform(.005,.010);r.uniform(.036,.087);r.uniform(.40,.49);idx=r.choices(range(8),[.04,.05,.07,.12,.26,.24,.15,.07])[0];assert idx==q['pigment'];roll=r.uniform(-.6,.6)
 e=edge*cos(roll)+normal*sin(roll);n=e.cross(axis).normalized();mat=Matrix((e,axis,n)).transposed();rot=mat.to_euler();scale=(W,L,L)
 # Actual evaluated Euler transform, compare all original 2.4m leaf vertices at float precision.
 tr=np.asarray(rot.to_matrix(),np.float32);pred=np.asarray(b,np.float32)+(template*np.asarray(scale,np.float32))@tr.T
 err=np.linalg.norm(pred-actual[ii],axis=1);check=max(check,float(err.max()));bad+=int((err>2e-6).sum());groups[idx].append((i,tuple(b),tuple(rot),scale))
assert bad==0,(check,bad)
print('All original leaf vertices factored exact within 2um',check,'count',len(actual)*N,flush=True)
lib=bpy.data.collections.new('Spindle leaf normalized physical templates · instance only')
for idx,group in groups.items():
 mat=bpy.data.materials['Spindle · lamina pigment '+str(idx)]
 # Original aggregate had identity object matrix, material Object coords equal world coordinates. Use actual world position on instances, not normalized template coordinates.
 nd=mat.node_tree.nodes;ln=mat.node_tree.links;geo=nd.new('ShaderNodeNewGeometry')
 for tex in nd:
  if tex.type=='TEX_NOISE':
   for l in list(tex.inputs['Vector'].links):ln.remove(l)
   ln.new(geo.outputs['Position'],tex.inputs['Vector'])
 mesh=bpy.data.meshes.new('Spindle actual anatomical normalized leaf '+str(idx));mesh.from_pydata(v,[],f);mesh.update();mesh.materials.append(mat);donor=bpy.data.objects.new('Spindle anatomical lamina donor '+str(idx),mesh);lib.objects.link(donor)
 uv=mesh.uv_layers.new(name='Normalized lamina UV; physical per-instance dimensional transform')
 for p in mesh.polygons:
  p.use_smooth=True
  for u in p.loop_indices:
   co=mesh.vertices[mesh.loops[u].vertex_index].co;uv.data[u].uv=(co.x+.5,co.y)
 donor['native_metric_projection']='derive from evaluated world coordinates, dimensional scale point attr; not preprojected old UV'
 mesh2=bpy.data.meshes.new('Spindle leaf points '+str(idx));mesh2.from_pydata([q[1]for q in group],[],[]);mesh2.update();o=bpy.data.objects.new('Spindle · exact leaf instances pigment '+str(idx),mesh2);C.objects.link(o)
 for name,k in [('leaf_rotation',2),('leaf_scale',3)]:
  at=mesh2.attributes.new(name,'FLOAT_VECTOR','POINT');at.data.foreach_set('vector',[x for q in group for x in q[k]])
 at=mesh2.attributes.new('canonical_organ','INT','POINT');at.data.foreach_set('value',[q[0]for q in group])
 g=bpy.data.node_groups.new('Exact Spindle lamina instances '+str(idx),'GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=g.nodes;l=g.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');info=n.new('GeometryNodeObjectInfo');info.inputs['Object'].default_value=donor;info.inputs['As Instance'].default_value=True;inst=n.new('GeometryNodeInstanceOnPoints');l.new(inp.outputs['Geometry'],inst.inputs['Points']);l.new(info.outputs['Geometry'],inst.inputs['Instance'])
 for name,slot in [('leaf_rotation','Rotation'),('leaf_scale','Scale')]:
  a=n.new('GeometryNodeInputNamedAttribute');a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value=name;l.new(a.outputs['Attribute'],inst.inputs[slot])
 l.new(inst.outputs['Instances'],out.inputs['Geometry']);mod=o.modifiers.new('Exact canonical leaf instances','NODES');mod.node_group=g
 o['asset_id']='ELBIO-T008-V02';o['native_projection']='metric physical dimensional transform; exact donor shape verified vs original expanded'
 o['actual_instanced_leaves']=len(group)
# Discard expanded original from candidate scene only; immutable prior master retained.
del actual;objname=old.name;meshname=m.name;bpy.data.objects.remove(old,do_unlink=True);assert bpy.data.meshes[meshname].users==0;bpy.data.meshes.remove(bpy.data.meshes[meshname])
S['geometry_status']='candidate dense mature instanced laminae; not admitted';S.cycles.use_denoising=False;S.cycles.samples=16;S.render.resolution_x=660;S.render.resolution_y=660;S.render.filepath=str(P/'mature-compact-whole.jpg')
bpy.context.preferences.filepaths.save_version=0
# depsgraph independent actual live instance count; canonical point IDs retained. No realization.
dep=bpy.context.evaluated_depsgraph_get();count=0
for ins in dep.object_instances:
 if ins.is_instance and ins.object.name.startswith('Spindle anatomical lamina donor '):count+=1
print('Actual instanced leaves',count,flush=True);assert count==len(leafids)
stats=dict(actual_leaf_instances=count,leaf_template_vertices=N,expanded_vertices_checked=count*N,max_original_vertex_error_m=check,above_2um=bad,unchanged_other_mesh_groups=4,material_note='World position shader for original world-aligned surface, normalized donor UV uses per-instance physical scale. Exact native per-face metric UV not preserved on donor; derive from evaluated positions.',quality='candidate HOLD')
(P/'mature-compact-qa.json').write_text(json.dumps(stats,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'ELBIO-T008-V02-compact.blend'),compress=True)
bpy.ops.render.render(write_still=True)
# Actual fruit-rich detail.
cid=min((k for k,v in org.items()if v['kind']=='capsule' and v['open']),key=lambda k:org[k]['centre'][1]);c=Vector(org[cid]['centre']);cam=S.camera;cam.location=c+Vector((.035,-.30,.10));cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.16;S.render.resolution_x=720;S.render.resolution_y=600;S.cycles.samples=24;S.render.filepath=str(P/'mature-compact-detail.jpg');bpy.ops.render.render(write_still=True)
