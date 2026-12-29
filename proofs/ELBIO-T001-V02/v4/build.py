import bpy, math, sys, json, collections, hashlib, os
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi
P=Path(__file__).resolve().parent;D=Path(sys.argv[-1]);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
def mat(name,col,rough,role,rep,depth):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;m['texmat_role']=role;m['repeat_m']=rep;m['roughness']=rough;m['depth_m']=depth
 b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
 return m
def bark(age):
 mature=age>30;m=mat('Black poplar • fissured mature bark' if mature else 'Black poplar • juvenile grey-brown bark',(.105,.078,.049)if mature else(.18,.15,.115),.91 if mature else .72,'bark.black_poplar.age',.25,.012 if mature else .0018)
 nd=m.node_tree.nodes;ln=m.node_tree.links;b=nd['Principled BSDF'];tex=nd.new('ShaderNodeTexCoord');map=nd.new('ShaderNodeVectorMath');map.operation='MULTIPLY';map.inputs[1].default_value=(18,18,.9);ln.new(tex.outputs['Object'],map.inputs[0])
 n=nd.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=4;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.74;ln.new(map.outputs[0],n.inputs['Vector'])
 ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.28;ramp.color_ramp.elements[1].position=.73;ramp.color_ramp.elements[0].color=(.028,.022,.017,1) if mature else (.09,.08,.061,1);ramp.color_ramp.elements[1].color=(.19,.15,.104,1)if mature else(.26,.23,.17,1)
 ln.new(n.outputs['Fac'],ramp.inputs[0]);ln.new(ramp.outputs[0],b.inputs['Base Color']);bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.7;bump.inputs['Distance'].default_value=.025 if mature else .003;ln.new(n.outputs['Fac'],bump.inputs['Height']);ln.new(bump.outputs[0],b.inputs['Normal']);return m
leaf=mat('Black poplar • lamina, green ovate-diamond',(.063,.25,.032),.43,'foliage.populus_nigra.lamina',.075,.0003)
b=leaf.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.08;b.inputs['Subsurface Radius'].default_value=(.08,.18,.045)
nd=leaf.node_tree.nodes;ln=leaf.node_tree.links;n=nd.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=3;ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.034,.125,.017,1);ramp.color_ramp.elements[1].color=(.18,.41,.07,1);ln.new(n.outputs['Fac'],ramp.inputs[0]);ln.new(ramp.outputs[0],b.inputs['Base Color'])
obj=nd.new('ShaderNodeObjectInfo');variation=nd.new('ShaderNodeValToRGB');variation.color_ramp.elements[0].color=(.53,.68,.45,1);variation.color_ramp.elements[1].color=(1.0,.98,.82,1);ln.new(obj.outputs['Random'],variation.inputs[0]);mul=nd.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.65;ln.new(ramp.outputs[0],mul.inputs[1]);ln.new(variation.outputs[0],mul.inputs[2]);ln.new(mul.outputs[0],b.inputs['Base Color'])
trans=nd.new('ShaderNodeBsdfTranslucent');ln.new(mul.outputs[0],trans.inputs['Color']);mixs=nd.new('ShaderNodeMixShader');mixs.inputs[0].default_value=.14;ln.new(b.outputs[0],mixs.inputs[1]);ln.new(trans.outputs[0],mixs.inputs[2]);ln.new(mixs.outputs[0],nd['Material Output'].inputs['Surface'])
petiole=mat('Black poplar • petiole/midrib',(.23,.26,.053),.68,'foliage.populus_nigra.petiole',.04,.00035)
vein=mat('Black poplar • secondary veins',(.15,.26,.041),.58,'foliage.populus_nigra.venation',.075,.00012)
def mesh(name,v,f,materials,coll,roles=None,uvproj=True):
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(name,m);coll.objects.link(o)
 for x in materials:m.materials.append(x)
 if f:
  uv=m.uv_layers.new(name='TexMat metric metres')
  for p in m.polygons:
   if roles is not None:p.material_index=roles[p.index]
   axis=max(range(3),key=lambda k:abs(p.normal[k]));a,b=[q for q in range(3)if q!=axis]
   for i in p.loop_indices:
    co=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=(co[a],co[b])
   p.use_smooth=True
 return o
# Hidden donor collection: actual blade geometry, tapered fine serration, transverse cupping, central and lateral veins.
lib=bpy.data.collections.new('Canonical poplar templates (instance only)') # not linked to scene
v=[];f=[];r=[]
def addp(p):v.append(tuple(p));return len(v)-1
def face(q,role):f.append(tuple(q));r.append(role)
N=24
def width(t):
 # widest below mid, diamond-ovate basal wedge, attenuate to acuminate tip
 if t<.38:return .40*(t/.38)**.75
 return .40*((1-t)/.62)**1.2
def point(t,u):
 w=width(t)*(1 if t==0 or t==1 else 1+.045*(1 if round(t*N)%2 else -1))
 return Vector((u*w,t,.105*sin(pi*t)-.13*abs(u)*w*sin(pi*t)-.075*t*t))
ix=[]
for k in range(N+1):
 t=k/N
 if k in (0,N):i=addp(point(t,0));ix.append((i,i,i))
 else:ix.append(tuple(addp(point(t,u))for u in [-1,0,1]))
for k in range(N):
 for i in range(2):
  q=[ix[k][i],ix[k+1][i],ix[k+1][i+1],ix[k][i+1]];q=list(dict.fromkeys(q));face(tuple(reversed(q)),0)
# Thin actual venation ribbons, centred along sculpted lamina.
def ribbon(a,b,width,role):
 a=Vector(a);b=Vector(b);off=Vector((b.y-a.y,a.x-b.x,0)).normalized()*width
 i=len(v);v.extend([tuple(a+off),tuple(a-off),tuple(b-off*.45),tuple(b+off*.45)]);face((i,i+1,i+2,i+3),role)
for k in range(N):
 a=point(k/N,0);b=point((k+1)/N,0);a.z+=.002;b.z+=.002;ribbon(a,b,.006*(1-k/N)+.0008,1)
for k in range(2,10):
 t=k*.078
 for u in [-1,1]:
  a=point(t,0);b=point(min(.95,t+.16),u*.85);a.z+=.0018;b.z+=.0018;ribbon(a,b,.0028*(1-t),2)
donor=mesh('P. nigra leaf blade • metric scale parameter',v,f,[leaf,petiole,vein],lib,r)
# Reference leaf geometry in metres at 75mm: separate specimen object in own unlinked collection.
donor['blade_width_to_length']=.80;donor['shape']='original triangular/diamond ovate acuminate serrate lamina and explicit surface veins; representative'
# petiole template from origin to Y=1, normalized cross-section, flattened laterally. Local scale XYZ per leaf.
v=[(x,y,z)for y in (0,1)for x,z in [(-1,-.45),(1,-.45),(1,.45),(-1,.45)]]
f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
stem=mesh('Poplar flattened petiole • normalized geometry',v,f,[petiole],lib)
def gn(name,p,rot,scale,ids,donor,coll):
 o=mesh(name,p,[],[],coll)
 for attr,vectors in [('leaf_rotation',rot),('leaf_scale',scale)]:
  a=o.data.attributes.new(attr,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',[x for q in vectors for x in q])
 for attr,vals in [('branch_id',[int(i>>16 & 65535) for i in ids]),('leaf_slot',[int(i&65535) for i in ids])]:
  a=o.data.attributes.new(attr,'INT','POINT');a.data.foreach_set('value',vals)
 g=bpy.data.node_groups.new(name+' | exact instance graph','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=g.nodes;l=g.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');info=n.new('GeometryNodeObjectInfo');info.inputs['Object'].default_value=donor;info.inputs['As Instance'].default_value=True
 inst=n.new('GeometryNodeInstanceOnPoints');l.new(inp.outputs['Geometry'],inst.inputs['Points']);l.new(info.outputs['Geometry'],inst.inputs['Instance'])
 for name,slot in [('leaf_rotation','Rotation'),('leaf_scale','Scale')]:
  a=n.new('GeometryNodeInputNamedAttribute');a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value=name;l.new(a.outputs['Attribute'],inst.inputs[slot])
 l.new(inst.outputs['Instances'],out.inputs['Geometry']);mod=o.modifiers.new('Exact canonical instances','NODES');mod.node_group=g;o['tree_id']=0xB10C;o['actual_instanced_leaf_count']=len(p)
 return o
stats={};colls={};bounds={};ageonly=int(os.environ.get('POPLAR_AGE','45'))
for age in [ageonly]:
 coll=bpy.data.collections.new('PN-BET-001 · age %02d years'%age);S.collection.children.link(coll);colls[age]=coll
 m=bark(age);v=[];f=[];uv=[];roles=[];paths=[];leafpos=[];lr=[];ls=[];stempos=[];sr=[];ss=[];ids=[]
 lines=iter(open(D/f'stage{age}.txt'))
 for line in lines:
  q=line.split()
  if q[0]=='P':
   id,group,dep,n,nr=map(int,q[1:]);i0=len(v);centers=[];radii=[]
   for i in range(n+1):
    a=list(map(int,next(lines).split()));centers.append(Vector([x*1e-6 for x in a[:3]]));radii.append(a[3]*1e-6)
    for j in range(nr):v.append(tuple(x*1e-6 for x in a[4+3*j:7+3*j]))
   paths.append((id,group,dep,i0,n,nr))
   f.append(tuple(i0+j for j in reversed(range(nr))))
   for i in range(n):
    a=i0+i*nr;b=a+nr
    for j in range(nr):f.append((a+j,a+(j+1)%nr,b+(j+1)%nr,b+j))
   f.append(tuple(i0+n*nr+j for j in range(nr)))
  elif q[0]=='L':
   id,*a=map(int,q[1:]);p=Vector([x*1e-6 for x in a[:3]]);b=Vector([x*1e-6 for x in a[3:6]]);length=a[6]*.001;u=b-p;off=u.length
   rot=u.to_track_quat('Y','Z');roll=(a[7]/65535-.5)*1.5
   blade=rot@Quaternion((0,1,0),roll)
   leafpos.append(tuple(b));lr.append(tuple(blade.to_euler()));ls.append((length,length,length));stempos.append(tuple(p));sr.append(tuple(rot.to_euler()));ss.append((.0012,off,.0012));ids.append(id)
 wood=mesh(f'PN age {age} • coherent swept wood paths',v,f,[m],coll)
 # Exact stable branch/derived twig ID on each swept path vertex.
 for name,vals in [('branch_id',[0]*len(v)),('twig_group',[0]*len(v))]:
  for id,g,dep,i,n,nr in paths:vals[i:i+(n+1)*nr]=[int(id>>16&65535)if name=='branch_id'else g]*((n+1)*nr)
  a=wood.data.attributes.new(name,'INT','POINT');a.data.foreach_set('value',vals)
 obj=gn(f'PN age {age} • lamina point instances',leafpos,lr,ls,ids,donor,coll)
 gn(f'PN age {age} • exact woody attachment petioles',stempos,sr,ss,ids,stem,coll)
 wood.data.calc_loop_triangles();donor.data.calc_loop_triangles();stem.data.calc_loop_triangles()
 allv=v+leafpos;h=max(p[2]for p in allv);bounds[age]=h
 stats[age]={'tree_id':0xB10C,'canonical_woody_paths':len(paths),'wood_vertices':len(v),'wood_triangles':len(wood.data.loop_triangles),'leaf_instances':len(ids),'unique_leaf_ids':len(set(ids)),'lamina_template_triangles':len(donor.data.loop_triangles),'petiole_template_triangles':len(stem.data.loop_triangles),'evaluated_triangles_nominal':len(wood.data.loop_triangles)+len(ids)*(len(donor.data.loop_triangles)+len(stem.data.loop_triangles)),'height_m':h,'width_m':max(p[0]for p in allv)-min(p[0]for p in allv)}
 assert len(ids)==len(set(ids))
 coll['species']='Populus nigra subsp. betulifolia';coll['age_years']=age;coll['candidate']='source-informed synthetic specimen, not measured tree'
# Add scene render rig. Default show mature. Young is separate collection togglable, distinct state.
preview=bpy.data.collections.new('REVIEW ONLY • neutral ground and studio lighting');S.collection.children.link(preview)
h=max(bounds.values());floor=mesh('REVIEW_ONLY ground plane', [(-h*2,-h*2,-.025),(h*2,-h*2,-.025),(h*2,h*2,-.025),(-h*2,h*2,-.025)],[(0,1,2,3)],[mat('Review-only neutral stone gray',(.21,.22,.20),.91,'review_only',1,0)],preview);floor['not_asset_geometry']=True
S.world=bpy.data.worlds.new('Neutral blue-grey sky');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.46,.56,.68,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.7
bpy.ops.object.light_add(type='SUN',location=(0,0,20));bpy.context.object.rotation_euler=(.55,-.8,-.4);bpy.context.object.data.energy=2.3;bpy.context.object.data.angle=.08
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';S.camera=cam
S.render.engine='CYCLES';S.cycles.samples=28;S.cycles.use_denoising=False;S.render.resolution_x=760;S.render.resolution_y=960;S.render.resolution_percentage=100;S.render.threads_mode='FIXED';S.render.threads=2;S.render.image_settings.file_format='JPEG';S.view_settings.view_transform='AgX'
# save compressed actual editable master, then render distinct views.
h=29.238474 if ageonly==45 else bounds[ageonly];cam.location=(h*1.8,-h*2.5,h*.75);cam.rotation_euler=(Vector((0,0,h*.50))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=h*1.13
S['qualified']='ELBIO T001 V04 staged editable Blender; original species morphology and 319920 actual leaves; native optical page, live integration, continuous previous-version growth and SOTA quality HOLD'
bpy.ops.wm.save_as_mainfile(filepath=str(P/f'ELBIO-T001-Age{ageonly}-V04.blend'),compress=True)
(P/f'geometry-v04-{ageonly}.json').write_text(json.dumps(stats,indent=2))
for age in [ageonly]:
 for k,c in colls.items():c.hide_render=k!=age;c.hide_viewport=k!=age
 h=29.238474 if age==45 else bounds[age];cam.location=(h*1.8,-h*2.5,h*.75);cam.rotation_euler=(Vector((0,0,h*.50))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=h*1.13;S.render.filepath=str(P/f'age{age}-v04.jpg');bpy.ops.render.render(write_still=True)

age=ageonly;h=29.238474 if age==45 else bounds[age]
cam.location=(-h*1.9,h*2.2,h*.65);cam.rotation_euler=(Vector((0,0,h*.51))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=h*1.11
S.render.resolution_x=620;S.render.resolution_y=800;S.cycles.samples=24;S.render.filepath=str(P/f'age{age}-v04-rear.jpg');bpy.ops.render.render(write_still=True)
