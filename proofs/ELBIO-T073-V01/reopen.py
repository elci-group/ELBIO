import bpy,bmesh,math,json,sys
from pathlib import Path
D=Path(sys.argv[-1]);o=bpy.data.objects['EL-AMP-001 | Bufo bufo adult | provisional morphology'];m=o.data;m.calc_loop_triangles()
bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);bm.free()
w=[sum(g.weight for g in v.groups)for v in m.vertices];assert max(abs(x-1)for x in w)<.0001
a=m.attributes['eye_mask'];b=m.attributes['dorsal_mask'];assert min(x.value for x in a.data)==0 and max(x.value for x in a.data)>0.8
uv=m.uv_layers.active;bad=0
for t in m.loop_triangles:
 x,y,z=[uv.data[j].uv for j in t.loops];area=abs((y.x-x.x)*(z.y-x.y)-(y.y-x.y)*(z.x-x.x));bad+=int(area<1e-10)
 assert t.area>1e-12 and all(math.isfinite(k)for p in (x,y,z)for k in p)
assert len(m.vertices)==10000 and len(m.loop_triangles)==19996 and vol>0
imgs=[(i.name,list(i.size),bool(i.packed_file))for i in bpy.data.images if i.name.startswith('Donor')]
assert len(imgs)==2 and all(i[2]for i in imgs)
q={'vertices':len(m.vertices),'triangles':len(m.loop_triangles),'manifold':True,'volume_m3':vol,'all_weight_sums_normalized':True,'uv_degenerate':bad,'eye_mask_points_over_0p6':sum(x.value>.6 for x in a.data),'dorsal_mask_points_over_0p6':sum(x.value>.6 for x in b.data),'packed_textures':imgs,'asset_has_armature_modifier':bool([x for x in o.modifiers if x.type=='ARMATURE'])}
(D/'reopen-check.json').write_text(json.dumps(q,indent=2));print(q)
