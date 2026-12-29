import hashlib,json,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
dt=np.dtype([('tag','u1',(4,)),('vertices','<f4',(3,5))])
def parse(f):
 p=(D/f).read_bytes();assert p[:8]==b'PTTRI01\0';n=int.from_bytes(p[8:12],'little');a=np.frombuffer(p[12:],dtype=dt);assert len(a)==n==106728;assert len(p)==12+n*64;assert np.isfinite(a['vertices']).all();q=a['vertices'][:,:,:3].astype('float64');u=a['vertices'][:,:,3:].astype('float64');area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);uv=(u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,1,1]-u[:,0,1])*(u[:,2,0]-u[:,0,0]);assert (area>1e-13).all() and (np.abs(uv)>1e-13).all();assert set(a['tag'][:,0])==set(range(77,85));return a,hashlib.sha256(p).hexdigest(),float(area.min()),float(np.abs(uv).min())
a,ah,aa,au=parse('juvenile-pose-1.tri');b,bh,ba,bu=parse('juvenile-pose-12.tri');assert np.array_equal(a['tag'],b['tag']) and np.array_equal(a['vertices'][:,:,3:],b['vertices'][:,:,3:]);delta=np.linalg.norm(a['vertices'][:,:,:3].astype('float64')-b['vertices'][:,:,:3],axis=2);assert (delta>1e-6).any()
out={'triangles_per_pose':len(a),'ordered_role_RGB_UV_exact':True,'pose_differing_triangle_vertex_incidence_at_1um':int((delta>1e-6).sum()),'maximum_position_change_m':float(delta.max()),'minimum_twice_surface_area_m2':[aa,ba],'minimum_twice_uv_area':[au,bu],'source_sha256':[ah,bh]}
(D/'juvenile-native-stream-independent.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
