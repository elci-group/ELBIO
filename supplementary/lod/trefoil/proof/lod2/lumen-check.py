import bpy,bmesh,json
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T023-V01.blend'))
o=bpy.data.objects['Hollow stems and radiating peduncles'];bm=bmesh.new();bm.from_mesh(o.data)
left=set(bm.verts);loops=[]
while left:
 found={left.pop()};q=list(found)
 while q:
  for e in q.pop().link_edges:
   for v in e.verts:
    if v in left:left.remove(v);found.add(v);q.append(v)
 es={e for v in found for e in v.link_edges};fs={f for v in found for f in v.link_faces}
 chi=len(found)-len(es)+len(fs)
 if chi==0:loops.append({'vertices':len(found),'edges':len(es),'faces':len(fs),'euler':chi})
 else:assert chi==2,chi
assert len(loops)==3,loops
(D/'lumen-check.json').write_text(json.dumps({'three_genus_one_components':loops,'note':'Closed boundary includes geometrically modelled inner wall and annular ends; topology, not biological permeability.'},indent=2))
print(loops)
