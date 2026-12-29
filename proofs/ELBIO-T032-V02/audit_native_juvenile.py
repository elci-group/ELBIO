import bpy,bmesh,numpy as np,json,math,hashlib,struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
P=Path(__file__).resolve().parent;s=bpy.context.scene;asset=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));rig=next(o for o in asset.objects if o.type=='ARMATURE');obs=sorted([o for o in asset.objects if o.type=='MESH'],key=lambda o:o.name);pr=json.loads((P/'juvenile-texmat.json').read_text());bank=(P/'juvenile-isolated-texmat.bin').read_bytes();assert hashlib.sha256(bank).hexdigest()==pr['isolated_bank_sha256']
adult=json.loads((P/'rig-audit.json').read_text())['armatures'][0]['bones'];parents={b.name:b.parent.name if b.parent else None for b in rig.data.bones};assert parents=={b['name']:b['parent']for b in adult};assert len(parents)==32
s.frame_set(1);bpy.context.view_layer.update();positions={};edges={};tri_counts=Counter();bad_geo={};bad_uv={};bad_w={};nonman={};teximg={};geomrecords=[]
for o in obs:
 m=o.data;m.calc_loop_triangles();positions[o.name]=np.array([list(o.matrix_world@v.co)for v in m.vertices],float);edges[o.name]=np.array([list(e.vertices)for e in m.edges],int)
 rb=m.attributes['texmat_page'];tb=m.attributes['TexMatPage'];metric=m.uv_layers['TexMatUV'];ngeo=nuv=nw=0
 for p in m.polygons:
  ma=m.materials[p.material_index];pi=int(ma['texmat_page']);assert rb.data[p.index].value==tb.data[p.index].value==pi;assert ma['texmat_page_sha256']==pr['pages'][str(pi)]['sha256']==hashlib.sha256(bank[40+16384*pi:40+16384*(pi+1)]).hexdigest()
 for v in m.vertices:
  nw+=abs(sum(g.weight for g in v.groups)-1)>1e-5
  for g in v.groups:assert o.vertex_groups[g.group].name in parents
 for t in m.loop_triangles:
  q=np.array([list(m.vertices[i].co)for i in t.vertices]);uv=np.array([list(metric.data[j].uv)for j in t.loops]);ngeo+=int(not np.isfinite(q).all() or np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))<1e-13);nuv+=int(not np.isfinite(uv).all() or abs(np.linalg.det(uv[1:]-uv[0]))<1e-13);tri_counts[int(m.materials[t.material_index]['texmat_page'])]+=1
  # Check every metric source face actually bound.
 if ngeo:bad_geo[o.name]=ngeo
 if nuv:bad_uv[o.name]=nuv
 if nw:bad_w[o.name]=nw
 bm=bmesh.new();bm.from_mesh(m);n=sum(not e.is_manifold for e in bm.edges);bm.free()
 if n:nonman[o.name]=n
 geomrecords.append({'name':o.name,'verts':len(m.vertices),'triangles':len(m.loop_triangles)})
for mat in bpy.data.materials:
 if mat.get('photoatlas'):
  tx=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');im=tx.image;assert im.packed_file;teximg[mat.name]={'image':im.name,'sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest(),'size':list(im.size)}
qa={'all_adult_semantic_bone_names_and_parents_exact':True,'bone_count':32,'objects':len(obs),'vertices':sum(len(v)for v in positions.values()),'triangles':sum(tri_counts.values()),'TexMat_bound_faces':sum(len(o.data.polygons)for o in obs),'per_triangle_roles':dict(tri_counts),'degenerate_geometry':bad_geo,'degenerate_metric_uv':bad_uv,'non_normalized_weights':bad_w,'nonmanifold_edges_by_closed_part':nonman,'packed_photo_images':teximg,'mesh_records':geomrecords}
(P/'juvenile-initial-audit.json').write_text(json.dumps(qa,indent=2));print('INITIAL AUDIT',json.dumps({k:v for k,v in qa.items()if k not in ('mesh_records','packed_photo_images')}),flush=True)
assert not bad_geo and not bad_uv and not bad_w and not nonman,(bad_geo,bad_uv,bad_w,nonman)
def evaluated(ob,dg):
 x=ob.evaluated_get(dg);m=x.to_mesh();m.calc_loop_triangles();return x,m
def coords(ob,dg):
 x,m=evaluated(ob,dg);q=np.array([list(x.matrix_world@v.co)for v in m.vertices],dtype='float64');x.to_mesh_clear();return q
def surf(items,dg):
 vs=[];fs=[]
 for o in items:
  x,m=evaluated(o,dg);k=len(vs);vs.extend(x.matrix_world@v.co for v in m.vertices);fs.extend(tuple(k+j for j in t.vertices)for t in m.loop_triangles);x.to_mesh_clear()
 return BVHTree.FromPolygons(vs,fs,all_triangles=True)
def matching(prefix):return [o for o in obs if o.name.startswith(prefix)]
def grp_sub(code):return [o for o in obs if any(o.name.startswith(p+code)for p in ('11','12','13'))]
# Selected pairs are unintended contacts only; body, wing, feathers, toe roots and eye lids have explicit visual nested attachment overlaps.
checks=[]
for frame in (1,12,24,36):
 s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c={o.name:coords(o,dg)for o in obs};both=grp_sub('L')+grp_sub('R');allpoints=np.concatenate(list(c.values()));sole=min(float(c[o.name][:,2].min())for o in both)
 left=surf(grp_sub('L'),dg);right=surf(grp_sub('R'),dg);wing=surf(matching('02'),dg);tail=surf(matching(('03','04')),dg);eyes=surf(matching(('06','07','08')),dg);bill=surf(matching('05'),dg)
 # Exclude intentional torso/body and toe-root attachments. Independent cross-limb and appendage checks.
 pairs={'left_vs_right_legs_digits':len(left.overlap(right)),'foot_vs_wings':len(left.overlap(wing))+len(right.overlap(wing)),'foot_vs_tail':len(left.overlap(tail))+len(right.overlap(tail)),'eyes_vs_bill':len(eyes.overlap(bill))}
 # Finite edge deformation ratios, actual neutral foot motion fixed.
 before=positions;rat=[]
 for o in obs:
  E=edges[o.name];V0=np.linalg.norm(before[o.name][E[:,1]]-before[o.name][E[:,0]],axis=1);V1=np.linalg.norm(c[o.name][E[:,1]]-c[o.name][E[:,0]],axis=1);rat.extend((V1[V0>1e-7]/V0[V0>1e-7]).tolist())
 head=np.concatenate([c[o.name] for o in matching(('06','07','08'))]);head0=np.concatenate([before[o.name] for o in matching(('06','07','08'))]);tailpoints=np.concatenate([c[o.name]for o in matching('03')]);tail0=np.concatenate([before[o.name]for o in matching('03')]);feetdisp=max(float(np.max(np.linalg.norm(c[o.name]-before[o.name],axis=1)))for o in both)
 checks.append({'frame':frame,'bounds_min_m':list(allpoints.min(0)),'bounds_max_m':list(allpoints.max(0)),'minimum_sole_m':sole,'head_centre_z_delta_m':float(head[:,2].mean()-head0[:,2].mean()),'head_max_displacement_m':float(np.max(np.linalg.norm(head-head0,axis=1))),'tail_max_displacement_m':float(np.max(np.linalg.norm(tailpoints-tail0,axis=1))),'stationary_foot_max_displacement_m':feetdisp,'edge_ratio_min_p01_p50_p99_max':list(map(float,np.quantile(rat,[0,.01,.5,.99,1]))),'selected_unintended_surface_pairs':pairs,'finite':bool(np.isfinite(allpoints).all())})
 assert np.isfinite(allpoints).all()
qa['actual_pose_checks']=checks;qa['native_export_scope']='isolated complete static visual mesh with actual texture centroid samples; no runtime skin simulation, age transition, PS4, physical optics or SOTA'
qa['reference_authored_lengths_m']={n:float(rig.data.bones[n].length)for n in ('Tarsus.L','Tarsus.R','WingWrist.L','WingWrist.R','Tail')};qa['source_ankle_root_pose_m']=[list(rig.data.bones[q].tail_local)for q in ('Tarsus.L','Tarsus.R')]
assert abs(qa['reference_authored_lengths_m']['Tarsus.L']-.0501)<1e-6 and abs(qa['reference_authored_lengths_m']['WingWrist.L']-.169)<1e-6
assert checks[1]['head_centre_z_delta_m']>0.005 and checks[1]['tail_max_displacement_m']>0.001 and max(checks[3]['head_max_displacement_m'],checks[3]['tail_max_displacement_m'])<2e-7
# Texture-derived native tint, exact role and UV in source order. This is not replacing actual atlas with generic colours.
cache={}
for mat in bpy.data.materials:
 if mat.get('photoatlas'):
  im=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');cache[mat.name]=np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],4)
def rgb(mat,uv):
 if mat.name not in cache:return list(mat['base_rgb'])
 I=cache[mat.name];w=I.shape[1];h=I.shape[0];a=np.mean(uv,axis=0);v=a[1]*float(mat.get('uv_repeat_y',1.));v=v%1 if mat.get('uv_repeat_y') else np.clip(v,0,.999999)
 x=int(np.clip(a[0],0,.999999)*w);y=int(v*h);c=np.clip(I[y,x,:3],0,1);return list(np.rint(np.where(c<.0031308,12.92*c,1.055*c**(1/2.4)-.055)*255).astype('uint8'))
def export(frame):
 s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();buf=bytearray();identity=hashlib.sha256();nr=Counter();total=0
 for o in obs:
  x,m=evaluated(o,dg);metric=m.uv_layers['TexMatUV'];photo=m.uv_layers['PhotoUV'];identity.update(o.name.encode())
  for t in m.loop_triangles:
   mat=m.materials[t.material_index];r=int(mat['texmat_page']);col=rgb(mat,[list(photo.data[i].uv)for i in t.loops]);head=struct.pack('<4B',r,*col);buf+=head;identity.update(head);q=[x.matrix_world@m.vertices[i].co for i in t.vertices];uv=[metric.data[i].uv for i in t.loops]
   assert (q[1]-q[0]).cross(q[2]-q[0]).length>1e-13 and abs((uv[1].x-uv[0].x)*(uv[2].y-uv[0].y)-(uv[1].y-uv[0].y)*(uv[2].x-uv[0].x))>1e-13
   for p,u in zip(q,uv):buf+=struct.pack('<5f',p.y,p.z,p.x,*u);identity.update(struct.pack('<2f',*u))
   nr[r]+=1;total+=1
  x.to_mesh_clear()
 path=P/f'juvenile-pose-{frame}.tri';path.write_bytes(struct.pack('<8sI',b'PTTRI01\0',total)+buf);return {'frame':frame,'count':total,'roles':dict(nr),'identity_sha256':identity.hexdigest(),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
n0=export(1);n1=export(12);assert n0['identity_sha256']==n1['identity_sha256'] and n0['raw_sha256']!=n1['raw_sha256'];qa['native_streams']=[n0,n1]
qa['master_sha256']=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();(P/'juvenile-final-audit.json').write_text(json.dumps(qa,indent=2));print('FINAL',json.dumps({k:qa[k]for k in ('actual_pose_checks','reference_authored_lengths_m','native_streams','master_sha256')}),flush=True)
