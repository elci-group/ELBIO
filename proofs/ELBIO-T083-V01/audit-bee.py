import bpy,bmesh,math,numpy as np,hashlib,json,collections,struct,os
from pathlib import Path
D=Path(__file__).resolve().parent;OUT=Path(os.environ.get('BEE_QA_OUT',str(D)));OUT.mkdir(parents=True,exist_ok=True);asset=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));objs=[o for o in asset.objects if o.type=='MESH'];pr=json.loads((D/'bee-optics.json').read_text());bank=(D/'bee-isolated-texmat.bin').read_bytes();assert hashlib.sha256(bank).hexdigest()==pr['isolated_bank_sha256']
pages={pg:hashlib.sha256(bank[40+pg*16384:40+(pg+1)*16384]).hexdigest()for pg in range(77,84)};rows=bytearray();roles=collections.Counter();geometry=[];totalbad=0;uv_bad=0;nonfinite=0;weights=0
def srgb(c):
 c=np.clip(c,0,1);return np.rint(np.where(c<.0031308,12.92*c,1.055*c**(1/2.4)-.055)*255).astype('uint8').tolist()
for ob in objs:
 m=ob.data;m.calc_loop_triangles();uv=m.uv_layers['TexMatUV'];col=m.color_attributes['Pigment'];assert col.domain=='CORNER';A=m.attributes['texmat_page'];B=m.attributes['TexMatPage'];assert len(m.polygons)==len(m.loop_triangles)
 v=np.empty(3*len(m.vertices),dtype=np.float32);m.vertices.foreach_get('co',v);assert np.isfinite(v).all();loop=np.empty(2*len(m.loops),dtype=np.float32);uv.data.foreach_get('uv',loop);assert np.isfinite(loop).all();pig=np.empty(4*len(m.loops),dtype=np.float32);col.data.foreach_get('color',pig);assert np.isfinite(pig).all()
 bm=bmesh.new();bm.from_mesh(m);edge_counts=collections.Counter([len(e.link_faces)for e in bm.edges]);bm.free()
 rcount=collections.Counter();g=b=0
 for t in m.loop_triangles:
  mat=m.materials[t.material_index];pg=int(mat['texmat_page']);assert A.data[t.polygon_index].value==B.data[t.polygon_index].value==pg and mat['texmat_page_sha256']==pr['pages'][str(pg)]['sha256']==pages[pg]
  xyz=[ob.matrix_world@m.vertices[i].co for i in t.vertices];uu=[tuple(uv.data[i].uv)for i in t.loops];rgb=srgb(np.mean([list(col.data[i].color)[:3]for i in t.loops],axis=0));n=(xyz[1]-xyz[0]).cross(xyz[2]-xyz[0]).length
  a=abs((uu[1][0]-uu[0][0])*(uu[2][1]-uu[0][1])-(uu[2][0]-uu[0][0])*(uu[1][1]-uu[0][1]));g+=int(n<=1e-15);b+=int(a<=1e-13);assert n>1e-15 and a>1e-13 and all(math.isfinite(q)for p in xyz for q in p)
  p=[(30*p.y,30*p.z,30*p.x,*uu[j])for j,p in enumerate(xyz)];rows+=struct.pack('<BBBB15f',pg,*rgb,*(k for v in p for k in v));roles[pg]+=1;rcount[pg]+=1
 geometry.append({'object':ob.name,'vertices':len(m.vertices),'triangles':len(m.loop_triangles),'finite_uv_loops':len(m.loops),'nonmanifold_edge_face_incidence_histogram':dict(edge_counts),'degenerate_geom':g,'degenerate_metric_uv':b,'face_texmat_counts':dict(rcount)})
 totalbad+=g;uv_bad+=b
assert set(roles)==set(range(77,84)) and totalbad==uv_bad==0
native=struct.pack('<8sI',b'PTTRI01\0',sum(roles.values()))+rows;(OUT/'bee-native.tri').write_bytes(native)
res={'master_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'geometry':geometry,'native_triangles':sum(roles.values()),'all_bound_roles':dict(roles),'native_raw_sha256':hashlib.sha256(native).hexdigest(),'native_scale_for_camera_only':30.,'opaque_body_only_triangles':sum(n for k,n in roles.items()if k!=81),'native_full_optical_scope':'Visual opaque stand-in includes membrane geometry but not true wing transmission; body-only alternate intentionally excludes all membrane-tagged faces. No measured reflectance, live rig or actual game claim.'}
(OUT/'bee-audit.json').write_text(json.dumps(res,indent=2));print(json.dumps(res),flush=True)
