import bpy,numpy as np,json,hashlib,os
from pathlib import Path
from mathutils import Vector,Matrix
from collections import Counter
D=Path(__file__).resolve().parent;s=bpy.context.scene;body=bpy.data.objects['Object_48'];cards=bpy.data.objects['Object_49'];hair=bpy.data.objects['T061 GROOM | source-rooted guard fibers']
npz=np.load(D/'groom-roots.npz');fi=npz['triangles'];b=npz['barycentric'];root=npz['first_vertices'];F=npz['source_body_triangles'];maxd=np.zeros(len(fi))
def posed(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();p=np.array([e.matrix_world@v.co for v in q.vertices],float);e.to_mesh_clear();return p
def drift():
 bpos=posed(body);hpos=posed(hair);target=np.einsum('ni,nij->nj',b,bpos[F[fi]]);actual=hpos[root[:,None]+np.arange(3)].mean(1)
 return np.linalg.norm(target-actual,axis=1)
frames=[0,41,82,123,164,205,246,287,328,369,410,451,493]
for f in frames:s.frame_set(f);bpy.context.view_layer.update();maxd=np.maximum(maxd,drift())
keep=np.flatnonzero(maxd<=.00090);assert len(keep)>3500,len(keep)
old=hair.data;V=np.array([v.co[:]for v in old.vertices]);O=np.array([p.vertices[:]for p in old.polygons]);loops=np.array([p.loop_indices[:]for p in old.polygons]);oldids=(keep[:,None]*7+np.arange(7)).reshape(-1);faces=(keep[:,None]*10+np.arange(10)).reshape(-1)
lookup=np.full(len(V),-1);lookup[oldids]=np.arange(len(oldids));newfaces=lookup[O[faces]];assert np.min(newfaces)>=0
wt=[{g.group:float(g.weight)for g in old.vertices[int(i)].groups}for i in oldids];oldUV=np.array([v.uv[:]for v in old.uv_layers['TexMatUV'].data]);oldC=np.array([v.color[:]for v in old.color_attributes['Pigment'].data]);material=old.materials[0];groupnames=[g.name for g in hair.vertex_groups]
new=bpy.data.meshes.new('T061 qualified sampled root attachment guard fibers');new.from_pydata(V[oldids].tolist(),[],newfaces.tolist());new.update()
hair.data=new;new.materials.append(material)
for g in groupnames:hair.vertex_groups.new(name=g)
for k in ('texmat_page','TexMatPage'):
 a=new.attributes.new(k,'INT','FACE');a.data.foreach_set('value',np.full(len(new.polygons),83,np.int32))
uv=new.uv_layers.new(name='TexMatUV');uv.data.foreach_set('uv',oldUV[loops[faces]].reshape(-1));col=new.color_attributes.new(name='Pigment',domain='CORNER',type='FLOAT_COLOR');col.data.foreach_set('color',oldC[loops[faces]].reshape(-1))
for idx,w in enumerate(wt):
 for g,x in w.items():hair.vertex_groups[g].add([idx],x,'REPLACE')
assert len(new.vertices)==len(keep)*7 and len(new.polygons)==len(keep)*10
bpy.data.meshes.remove(old);fi,b,root=fi[keep],b[keep],np.arange(len(keep))*7
np.savez_compressed(D/'groom-roots-v2.npz',triangles=fi,barycentric=b,first_vertices=root,source_body_triangles=F)
qa=[]
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();d=drift();qa.append({'frame':f,'median_m':float(np.median(d)),'p95_m':float(np.percentile(d,95)),'max_m':float(d.max())})
assert max(q['max_m']for q in qa)<.000901,qa
pages=json.loads((D/'optics.json').read_text())['pages']
for m in bpy.data.materials:
 if 'texmat_page' in m:
  pg=int(m['texmat_page']);m['texmat_page_sha256']=pages[str(pg)]['sha256'];m['texmat_role']=pages[str(pg)]['name']
hair['source_roots']='Source body triangle barycentric; skin weight blend. Optional art fibers reduced under observed <=0.90 mm attachment deviation at 13 original source action samples; continuous motion not certified.'
hair['sampled_root_max_m']=max(q['max_m']for q in qa)
s.frame_set(369);bpy.context.view_layer.update()
a=json.loads((D/'build-qa.json').read_text());a['source_images']['color_size']=list(bpy.data.images['Image_0'].size)
a['pruned_initial_sha256']=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();a['initial_groom_count']=a['groom_hair_count'];a['removed_unqualified_groom_roots']=int(a['groom_hair_count']-len(keep));a['groom_hair_count']=len(keep);a['groom_vertices']=len(new.vertices);a['groom_triangles']=len(new.polygons);a['groom_root_drift']=qa;a['texmat_isolated_bank_sha256']=json.loads((D/'optics.json').read_text())['isolated_bank_sha256'];a['groom_root_filter_rule']='Retain only root centroid relative to source posed barycentric surface <=0.90mm across 13 actual source action samples. Does not prove continuous contact between checks.'
# Source groom is kept separately selectable and visible for visual evaluation.
bpy.data.texts['ELBIO_SOURCE_AND_LICENSE.txt'].write('\nV2 prunes optional art fibers whose sampled attachment deviation exceeds 0.90mm. No changes to source body geometry, rig, action or donor PBR atlas. Native isolation only.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T061-V01-RedFox-V2.blend'),compress=True)
a['master_sha256']=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();(D/'v2-build-qa.json').write_text(json.dumps(a,indent=2));print(json.dumps(a,indent=2))
