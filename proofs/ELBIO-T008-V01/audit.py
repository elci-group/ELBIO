import bpy,json,math,sys,struct,hashlib,collections
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;stage=sys.argv[-1];J=json.load(open(P/(stage+'-canonical.json')));org={int(k):v for k,v in J['organs'].items()};C=bpy.data.collections.get(next(q.name for q in bpy.data.collections if q.name.startswith(J['id'])))
assert bpy.context.scene['asset_id']==J['id'];count=collections.Counter();geometry={};tri=0;deg=0;invaliduv=0
# All actual face ids persist on independent reopen; each organ's own faces. Native subset later derived from actual mesh loops.
for o in C.objects:
 if o.type!='MESH':continue
 m=o.data;m.calc_loop_triangles();a=m.attributes['canonical_organ'];assert a.domain=='FACE' and len(a.data)==len(m.polygons)
 for p in m.polygons:
  i=a.data[p.index].value;assert i in org;count[i]+=1;assert m.materials[p.material_index].get('texmat_role')
 for t in m.loop_triangles:
  tri+=1;deg+=t.area<1e-13
 invaliduv+=sum(any(not math.isfinite(v)for v in d.uv)for d in m.uv_layers.active.data)
 geometry[o.name]={'vertices':len(m.vertices),'faces':len(m.polygons),'triangles':len(m.loop_triangles)}
assert count.keys()==org.keys();assert invaliduv==0
# independently verify branch child roots interpolate exact parent centerline, nodes opposed around same axis, correct petiole and leaf lengths.
err=0.;pairerr=0.;pairrad=0.;peterr=0.;nb=nl=0
def distsegment(p,a,b):
 d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));return (p-(a+d*t)).length
for i,v in org.items():
 if v['kind']=='branch' and v['parent'] is not None:
  p=Vector(v['centreline'][0]);parent=org[v['parent']];q=list(map(Vector,parent['centreline']));err=max(err,min(distsegment(p,a,b)for a,b in zip(q,q[1:])));nb+=1
 if v['kind']=='leaf':
  p=Vector(v['anchor']);b=Vector(v['blade_base']);peterr=max(peterr,abs((p-b).length-v['petiole_m']))
  assert .03<=v['length_m']<=.10 and .02<=v['width_m']<=.035 and .005<=v['petiole_m']<=.010;nl+=1
for a,b,p,t in J['pairs']:
 u,v=org[a],org[b];assert u['branch_t']==v['branch_t']==t and u['parent']==v['parent']==p
 q=list(map(Vector,org[p]['centreline']));z=t*(len(q)-1);i=min(len(q)-2,int(z));m=q[i].lerp(q[i+1],z-i)
 ea=Vector(u['anchor'])-m;eb=Vector(v['anchor'])-m;pairerr=max(pairerr,(ea+eb).length);pairrad=max(pairrad,abs(ea.normalized().dot(eb.normalized())+1))
assert err<1e-5 and pairerr<1e-5 and peterr<1e-6
out=dict(stage=stage,asset_id=J['id'],actual_triangles=tri,degenerate=deg,invalid_uv=invaliduv,all_organs=len(org),actual_face_id_coverage=len(count),child_attachments=nb,max_child_centerline_error_m=err,actual_leaf_count=nl,max_petiole_length_error_m=peterr,opposed_pairs=len(J['pairs']),max_pair_center_error_m=pairerr,max_pair_dot_error=pairrad,mesh=geometry)
if stage=='mature':
 # Actual terminal with open fruit, select exact organ ids of one physically attached branch plus all descendant leaves/capsules.
 fruit=min((i for i,v in org.items()if v['kind']=='capsule' and v['open']),key=lambda i:org[i]['centre'][1]);branch=org[org[fruit]['parent']]['parent'];selected={branch}
 while True:
  x=selected|{i for i,v in org.items()if v['parent'] in selected}
  if x==selected:break
  selected=x
 centre=Vector(org[fruit]['centre']);records=[];pages=collections.Counter();subtri=collections.Counter()
 for o in C.objects:
  m=o.data;a=m.attributes['canonical_organ'];uv=m.uv_layers.active
  for t in m.loop_triangles:
   i=a.data[t.polygon_index].value
   if i not in selected or t.area<1e-13:continue
   mat=m.materials[t.material_index];role=mat['texmat_role'];page=76 if role.startswith('bark') else 78 if role.startswith('wood') or role.endswith('petiole') else 79
   def srgb(x):return min(255,max(0,round(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055))))
   rgb=tuple(srgb(x)for x in mat.diffuse_color[:3]);pts=[]
   for k in (0,2,1):
    v=o.matrix_world@m.vertices[t.vertices[k]].co-centre;u,w=uv.data[t.loops[k]].uv;pts.extend((v.x,v.z,-v.y,u/mat['repeat_m'],w/mat['repeat_m']))
   records.append(struct.pack('<BBBB15f',page,*rgb,*pts));pages[page]+=1;subtri[org[i]['kind']]+=1
 with open(P/'native-detail.tri','wb')as f:f.write(struct.pack('<8sI',b'WLTRI01\0',len(records)));f.writelines(records)
 out['native_subset']={'selected_ids':len(selected),'actual_triangles':len(records),'pages':pages,'organ_kind_triangles':subtri,'branch_id':branch,'fruit_id':fruit,'centre':tuple(centre),'optics':'generic existing pages, not calibrated species'}
(P/(stage+'-reopen.json')).write_text(json.dumps(out,indent=2));print(out)
