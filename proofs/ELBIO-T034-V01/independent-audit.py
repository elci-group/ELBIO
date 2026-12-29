import bpy,numpy as np,hashlib,json,struct,collections
from pathlib import Path
D=Path(__file__).resolve().parent
def fingerprint(o):
 m=o.data;m.calc_loop_triangles()
 return hashlib.sha256(np.array([v.co[:] for v in m.vertices],'<f4').tobytes()+np.array([t.vertices[:] for t in m.loop_triangles],'<u4').tobytes()+b''.join(np.array([l.uv[:]for l in u.data],'<f4').tobytes()for u in m.uv_layers)+b''.join(np.array([c.color[:]for c in a.data],'<f4').tobytes()for a in m.color_attributes)).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'mallard.glb'))
src=sorted(fingerprint(o) for o in bpy.context.scene.objects if o.type=='MESH')
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T034-V01-Mallard-HOLD.blend'))
hidden=bpy.data.collections['SOURCE • EvieMarie • CC BY 4.0'];assert src==sorted(fingerprint(o)for o in hidden.objects)
assert all(o.hide_render and o.hide_viewport for o in hidden.objects)
o=bpy.data.objects['Mallard • exterior candidate'];m=o.data;m.calc_loop_triangles()
edges=collections.Counter(tuple(e)for p in m.polygons for e in p.edge_keys)
verts=np.array([v.co[:]for v in m.vertices]);tri=np.array([t.vertices[:]for t in m.loop_triangles]);p=verts[tri];assert np.isfinite(verts).all()
assert np.all(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-12)
loops=np.array([t.loops[:]for t in m.loop_triangles]);uv=np.array([l.uv[:]for l in m.uv_layers['TexMatUV'].data])[loops]
det=(uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,2,0]-uv[:,0,0])*(uv[:,1,1]-uv[:,0,1]);assert np.isfinite(uv).all() and (abs(det)>1e-12).all()
roles=[a.value for a in m.attributes['texmat_page'].data];assert len(roles)==len(tri) and set(roles)=={74,75,76,77}
raw=(D/'native.tri').read_bytes();magic,n=struct.unpack('<8sI',raw[:12]);assert magic==b'FXTRI02\0' and n==4*len(tri) and len(raw)==12+136*n
dt=np.dtype([('role','<u4'),('p','<f4',(3,11))]);t=np.frombuffer(raw[12:],dt)
assert np.array_equal(t['role'],np.repeat(roles,4));assert np.isfinite(t['p']).all()
assert np.all(np.linalg.norm(np.cross(t['p'][:,1,:3]-t['p'][:,0,:3],t['p'][:,2,:3]-t['p'][:,0,:3]),axis=1)>1e-13)
assert np.max(abs(np.linalg.norm(t['p'][:,:,5:8],axis=2)-1))<.0001
qa=dict(source_geometry_uv_colour_fingerprints=src,source_exact=True,vertices=len(verts),triangles=len(tri),boundary_edges=sum(n==1 for n in edges.values()),nonmanifold=sum(n>2 for n in edges.values()),unique_triangle_indices=len(set(tuple(sorted(t))for t in tri)),metric_uv_loops=len(m.loops),native_triangles=len(t),roles=dict(collections.Counter(roles)),source_images=[(x.name,x.size[:],bool(x.packed_file))for x in bpy.data.images if x.source=='FILE'],candidate_sha256=hashlib.sha256((D/'ELBIO-T034-V01-Mallard-HOLD.blend').read_bytes()).hexdigest())
(D/'independent-audit.json').write_text(json.dumps(qa,indent=2));print(qa)
