import bpy,json,collections,math
from pathlib import Path
from mathutils import Vector,Matrix,Euler
P=Path(__file__).resolve().parent;J=json.load(open(P/'mature-canonical.json'));org={int(k):v for k,v in J['organs'].items()};C=bpy.data.collections['ELBIO-T008-V02 · Euonymus europaeus Red Cascade · mature']
expected={i for i,v in org.items()if v['kind']=='leaf'};got=set();counts=collections.Counter();mx=0.;smax=0.;slots={}
# Build precise expected face/point organ identity directly from reopened saved GN input.
for o in C.objects:
 if not o.name.startswith('Spindle · exact leaf instances pigment '):continue
 m=o.data;idx=int(o.name.rsplit(' ',1)[1]);a=m.attributes['canonical_organ'];r=m.attributes['leaf_rotation'];s=m.attributes['leaf_scale']
 for ii,v in enumerate(m.vertices):
  i=a.data[ii].value;assert i in expected and i not in got;got.add(i);q=org[i];assert q['pigment']==idx
  mx=max(mx,(v.co-Vector(q['blade_base'])).length);sv=s.data[ii].vector;target=Vector((q['width_m'],q['length_m'],q['length_m']));smax=max(smax,(sv-target).length)
  key=(idx,*[round(float(k),6)for k in v.co]);assert key not in slots;slots[key]=(i,Matrix.LocRotScale(v.co,Euler(tuple(r.data[ii].vector)),sv))
assert got==expected and mx<1e-6 and smax<1e-6
# Real depsgraph instance matrices independent of saved point carrier; matching locations and prototype material.
dep=bpy.context.evaluated_depsgraph_get();real=set();e=0
for x in dep.object_instances:
 if not x.is_instance or not x.object.name.startswith('Spindle anatomical lamina donor '):continue
 idx=int(x.object.name.rsplit(' ',1)[1]);key=(idx,*[round(float(k),6)for k in x.matrix_world.translation]);assert key in slots
 i,m=slots[key];assert i not in real;real.add(i);e=max(e,max(abs(x.matrix_world[a][b]-m[a][b])for a in range(4)for b in range(4)))
assert real==expected and e<2e-6
# Preserve all non-lamina mesh counts and faces/material roles independently.
raw=json.load(open(P/'mature-reopen.json'))['mesh'];other={}
for o in C.objects:
 if o.name.startswith('Spindle · exact leaf instances pigment '):continue
 q=o.data;q.calc_loop_triangles();v=dict(vertices=len(q.vertices),faces=len(q.polygons),triangles=len(q.loop_triangles));assert v==raw[o.name];other[o.name]=v
assert len(other)==4
res=dict(actual_reopened_leaf_instances=len(real),exact_canonical_point_ids=len(got),max_position_error_m=mx,max_scale_error_m=smax,max_matrix_entry_error=e,other_mesh_count_match=other)
(P/'mature-compact-reopen.json').write_text(json.dumps(res,indent=2));print(res)
