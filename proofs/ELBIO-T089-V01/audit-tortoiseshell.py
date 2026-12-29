import bpy,bmesh,numpy as np,json,math,hashlib,collections,struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;Q=json.load(open(D/'optics.json'));bank=(D/'wing-isolated-texmat.bin').read_bytes();assert hashlib.sha256(bank).hexdigest()==Q['isolated_bank_sha256'];pages={pg:hashlib.sha256(bank[40+pg*16384:40+(pg+1)*16384]).hexdigest()for pg in range(77,84)}
a=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));objects=[o for o in a.objects if o.type=='MESH'];rig=next(o for o in a.objects if o.type=='ARMATURE');assert len(objects)>30
S.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();geom=[];roles=collections.Counter();parts={};rows=[];base={};
def srgb(c):c=np.clip(c,0,1);return np.rint(np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055)*255).astype(np.uint8)
def coords(m):v=np.empty(3*len(m.vertices),dtype=np.float32);m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def world_vertices(o,m):
 mat=np.asarray(o.matrix_world,dtype=float);return coords(m).astype(float)@mat[:3,:3].T+mat[:3,3]
def cmp_uv(mesh,F,LOOP,layer):
 a=np.empty(2*len(mesh.loops),dtype=np.float32);mesh.uv_layers[layer].data.foreach_get('uv',a);assert np.isfinite(a).all();q=a.reshape(-1,2)[LOOP].astype(float);x=q[:,1]-q[:,0];y=q[:,2]-q[:,0];ar=np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0]);return q,ar
for o in objects:
 m=o.data;m.calc_loop_triangles();eo=o.evaluated_get(dg);ev=eo.to_mesh();assert len(ev.vertices)==len(m.vertices);V=world_vertices(eo,ev);eo.to_mesh_clear();assert np.isfinite(V).all();bm=bmesh.new();bm.from_mesh(m);hist=collections.Counter(len(e.link_faces)for e in bm.edges);bad_winding=sum(not e.is_contiguous for e in bm.edges);bv=bm.calc_volume(signed=True);bm.free();assert set(hist)=={2} and bv>0 and bad_winding==0,(o.name,hist,bv,bad_winding)
 # Every vertex has one exact existing bone weight and actual modifier references the same skeleton.
 for ve in m.vertices:
  assert len(ve.groups)==1 and abs(ve.groups[0].weight-1)<1e-7 and o.vertex_groups[ve.groups[0].group].name in rig.data.bones
 assert len(o.modifiers)==1 and o.modifiers[0].object==rig
 F=np.asarray([t.vertices[:]for t in m.loop_triangles],int);LI=np.asarray([t.loops[:]for t in m.loop_triangles],int);assert len(F)==len(m.polygons)
 pg0=np.array([t.material_index for t in m.loop_triangles],np.int32);matpg=np.array([int(ma['texmat_page'])for ma in m.materials],np.int32);pg=matpg[pg0];assert all(ma['texmat_page_sha256']==pages[int(ma['texmat_page'])]==Q['pages'][str(int(ma['texmat_page']))]['sha256']for ma in m.materials)
 for j in ['texmat_page','TexMatPage']:
  aa=np.empty(len(m.polygons),dtype=np.int32);m.attributes[j].data.foreach_get('value',aa);assert np.array_equal(aa,pg),(o.name,j)
 geo=V[F];n=np.cross(geo[:,1]-geo[:,0],geo[:,2]-geo[:,0]);assert np.isfinite(n).all() and np.all(np.linalg.norm(n,axis=1)>1e-16),o.name
 uv,ua=cmp_uv(m,F,LI,'TexMatUV');assert np.all(ua>1e-14),(o.name,ua.min());photo,pA=cmp_uv(m,F,LI,'PhotoUV');C=np.empty(4*len(m.loops),dtype=np.float32);m.color_attributes['Pigment'].data.foreach_get('color',C);C=C.reshape(-1,4);assert np.isfinite(C).all();rgb=srgb(C[LI,:3].mean(axis=1));
 # Native camera-only scale 100, original master remains actual millimetre-scale geometry.
 pos=np.stack([geo[:,:,0]*100,geo[:,:,2]*100,-geo[:,:,1]*100],axis=-1);dtype=np.dtype([('role','u1'),('r','u1'),('g','u1'),('b','u1'),('x','<f4',(3,5))]);assert dtype.itemsize==64;out=np.empty(len(F),dtype=dtype);out['role']=pg;out['r']=rgb[:,0];out['g']=rgb[:,1];out['b']=rgb[:,2];out['x']=np.concatenate([pos,uv],axis=-1);rows.append(out.tobytes());roles.update(pg.tolist());
 edges=np.empty(2*len(m.edges),dtype=np.int32);m.edges.foreach_get('vertices',edges);edges=edges.reshape(-1,2);edge_len=np.linalg.norm(V[edges[:,0]]-V[edges[:,1]],axis=1);base[o.name]=(V,edges,edge_len,o['bone']);parts[o.name]={'triangles':len(F),'vertices':len(V),'metric_uv_loops':len(m.loops),'page_roles':dict(collections.Counter(pg.tolist())),'edge_face_counts':dict(hist),'signed_volume_m3':bv,'winding_errors':bad_winding,'photo_uv_outside_unit_square_corner_count':int(np.count_nonzero((photo<0)|(photo>1))),'minimum_metric_uv_double_area':float(ua.min())}
assert set(roles)==set(range(77,84));stream=struct.pack('<8sI',b'WLTRI01\0',sum(roles.values()))+b''.join(rows);(D/'native.tri').write_bytes(stream)
# Independent same-object evaluated edge invariance and finite raised pose. No collision/flight claim.
S.frame_set(20);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();pose={};max_err=0;total_edges=0
for o in objects:
 eo=o.evaluated_get(dg);m=eo.to_mesh();V=world_vertices(eo,m);eo.to_mesh_clear();old,e,l,bn=base[o.name];assert np.isfinite(V).all() and V.shape==old.shape;ll=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1);err=np.abs(ll-l);assert err.max()<2e-7,(o.name,err.max());max_err=max(max_err,float(err.max()));total_edges+=len(e);pose[o.name]={'maximum_edge_length_change_m':float(err.max()),'max_vertex_displacement_m':float(np.linalg.norm(V-old,axis=1).max())}
for name in ['Fore.L','Fore.R','Hind.L','Hind.R']:
 k=next(o.name for o in objects if o.name.startswith(name+' independently'));assert pose[k]['max_vertex_displacement_m']>.002,(k,pose[k]);
S.frame_set(1);body=next(o for o in objects if o.name.startswith('Thorax actual'));m=body.data;m.calc_loop_triangles();vv=base[body.name][0];ff=[t.vertices[:]for t in m.loop_triangles];tree=BVHTree.FromPolygons([Vector(q)for q in vv],ff,all_triangles=True)
attach={}
for name in ['Fore.L','Fore.R','Hind.L','Hind.R']:
 o=next(o for o in objects if o.name.startswith(name+' independently'));v=base[o.name][0];r=np.asarray(rig.data.bones[name].head_local);root_dist=np.linalg.norm(v-r,axis=1);ix=np.argsort(root_dist)[:16];d=[tree.find_nearest(Vector(v[i]))[3]for i in ix];attach[name]={'min_near_root_surface_distance_m':float(min(d)),'bone_head_min_vertex_distance_m':float(root_dist.min()),'scope':'distance observation only, intended biological overlap/attachment; no motion clearance certification'}
# Measure independent actual final geometry wing extents; setae excluded from measured source contour.
wingverts=np.vstack([base[o.name][0]for o in objects if 'independently trace-derived layered wing' in o.name]);span=float(np.ptp(wingverts[:,0])*1000)
res={'master_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'actual_objects':len(objects),'actual_bones':len(rig.data.bones),'triangles':sum(roles.values()),'metric_uv_loops':sum(x['metric_uv_loops']for x in parts.values()),'all_texmat_faces':dict(roles),'native_raw_sha256':hashlib.sha256(stream).hexdigest(),'actual_wing_projection_span_mm':span,'objects':parts,'raised_pose_exact_edge_check':{'edges':total_edges,'maximum_edge_length_delta_m':max_err,'objects':pose,'scope':'Bounded manually authored static pose, not observed flight or complete clearance.'},'wing_root_distance_check':attach,'nonfinite':0,'degenerate_geometry':0,'degenerate_metric_uv':0,'nonmanifold_edges':0,'skin_weights':'all one exact normalized weight to existing bone; no implied live motion'};(D/'audit.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items()if k not in('objects','raised_pose_exact_edge_check')},indent=2),flush=True)
