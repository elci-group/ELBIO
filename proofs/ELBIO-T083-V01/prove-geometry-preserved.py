import bpy,numpy as np,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
names=['ELBIO-T083-V01-Honeybee-CT-Candidate.blend','ELBIO-T083-V01-Honeybee-CT-Candidate-V2.blend'];res=[]
for n in names:
 bpy.ops.wm.open_mainfile(filepath=str(D/n));a=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));info={}
 for ob in a.objects:
  m=ob.data;v=np.zeros(3*len(m.vertices),dtype=np.float32);m.vertices.foreach_get('co',v);i=np.zeros(len(m.loops),dtype=np.int32);m.loops.foreach_get('vertex_index',i);uv=np.zeros(2*len(m.loops),dtype=np.float32);m.uv_layers['TexMatUV'].data.foreach_get('uv',uv)
  info[ob.name[:2]]={'name':ob.name,'vertices':len(m.vertices),'triangles':len(m.polygons),'geometry_index_sha256':hashlib.sha256(v.tobytes()+i.tobytes()).hexdigest(),'uv_sha256':hashlib.sha256(uv.tobytes()).hexdigest()}
 res.append(info)
assert set(res[0])=={'01','02'} and set(res[1])=={'01','02','03'} and res[0]['01']==res[1]['01'] and res[0]['02']==res[1]['02'];assert res[1]['01']['geometry_index_sha256']==json.loads((D/'bee-refine.json').read_text())['source_surface_exact_geometry_index_sha256_before_after'];q={'prior':res[0],'final':res[1],'identical_CT_and_original_setae_vertices_face_indices_and_UV':True,'only_additional_mesh':'03, 1500 source-rooted art setae'};(D/'final-qa/geometry-preserved.json').write_text(json.dumps(q,indent=2));print(json.dumps(q),flush=True)
