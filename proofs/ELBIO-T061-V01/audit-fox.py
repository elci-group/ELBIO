import bpy,numpy as np,math,json,hashlib,struct,os
from pathlib import Path
from collections import Counter
from mathutils import Vector
D=Path(__file__).resolve().parent;master=D/'ELBIO-T061-V01-RedFox-V2.blend';frames=[0,41,82,123,164,205,246,287,328,369,410,451,493]
def h(v):return hashlib.sha256(v).hexdigest()
def permesh(o):
 m=o.data;m.calc_loop_triangles()
 return {'vertex':h(np.array([v.co[:]for v in m.vertices],np.float32).tobytes()),'triangles':h(np.array([p.vertices[:]for p in m.loop_triangles],np.int32).tobytes()),'loops':h(np.array([p.loops[:]for p in m.loop_triangles],np.int32).tobytes()),'UVs':{k:h(np.array([v.uv[:]for v in m.uv_layers[k].data],np.float32).tobytes()) for k in ('UVMap','UVMap.001')},'weights':h(json.dumps([[(o.vertex_groups[g.group].name,float(g.weight)) for g in v.groups] for v in m.vertices]).encode()),'normals':h(np.array([v.normal[:]for v in m.vertices],np.float32).tobytes())}
def bone(o):
 return h(json.dumps([(b.name,b.parent.name if b.parent else None,np.array(b.matrix_local).tolist(),float(b.length),b.use_deform)for b in o.data.bones]).encode())
def action(rig):
 a=rig.animation_data.action;return h(json.dumps([(c.data_path,int(c.array_index),c.extrapolation,[(k.co[:],k.handle_left[:],k.handle_right[:],k.interpolation,k.handle_left_type,k.handle_right_type)for k in c.keyframe_points])for c in a.fcurves]).encode())
def imagehash():
 return {i.name:{'packed_sha':h(bytes(i.packed_file.data)),'size':list(i.size),'color_space':i.colorspace_settings.name}for i in bpy.data.images if i.name.startswith('Image_') and i.packed_file}
def pose(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();p=np.array([e.matrix_world@v.co for v in q.vertices],float);e.to_mesh_clear();return p
def getposes():
 s=bpy.context.scene;res=[]
 for f in frames:
  s.frame_set(f);bpy.context.view_layer.update();res.append([pose(bpy.data.objects[n])for n in ('Object_48','Object_49')])
 return res
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'animated-donor.glb'))
names=('Object_48','Object_49');original={n:permesh(bpy.data.objects[n])for n in names};rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');bones=bone(rig);act=action(rig);pictures=imagehash();origposes=getposes()
bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False);s=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');source={n:permesh(bpy.data.objects[n])for n in names}
assert source==original,(source,original);assert bones==bone(rig);assert act==action(rig);assert pictures==imagehash();assert len(rig.data.bones)==40
parent=bpy.data.objects['ELBIO T061 V01 | metre coordinate root'];C=np.array(parent.matrix_world);postposes=getposes();pose_errors=[]
for f,a,b in zip(frames,origposes,postposes):e=max(float(np.linalg.norm(q-(p@C[:3,:3].T+C[:3,3]),axis=1).max())for p,q in zip(a,b));assert e<2e-6,(f,e);pose_errors.append({'frame':f,'max_source_pose_delta_m':e})
s.frame_set(369);bpy.context.view_layer.update();hname='T061 GROOM | source-rooted guard fibers';hair=bpy.data.objects[hname];objects=[bpy.data.objects[n]for n in names]+[hair];parts={};roles=Counter();metric_uv_degen=0;source_geo_degen=0;data=[];pinned=json.loads((D/'optics.json').read_text())['pages']
for o in objects:
 m=o.data;m.calc_loop_triangles();F=np.array([p.vertices[:]for p in m.loop_triangles],np.int32);L=np.array([p.loops[:]for p in m.loop_triangles],np.int32)
 v=np.array([v.co[:]for v in m.vertices],float);assert np.isfinite(v).all();norm=np.linalg.norm(np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]),axis=1);n_degen=int((norm<=1e-14).sum());source_geo_degen+=n_degen
 assert n_degen==0,(o.name,n_degen)
 uv=np.array([u.uv[:]for u in m.uv_layers['TexMatUV'].data],float);uvtri=uv[L];nuv=np.abs((uvtri[:,1,0]-uvtri[:,0,0])*(uvtri[:,2,1]-uvtri[:,0,1])-(uvtri[:,1,1]-uvtri[:,0,1])*(uvtri[:,2,0]-uvtri[:,0,0]))
 d=int((nuv<=1e-14).sum());metric_uv_degen+=d;assert np.isfinite(uv).all()and d==0,(o.name,d)
 role=np.array([m.attributes['TexMatPage'].data[p.polygon_index].value for p in m.loop_triangles],int);assert np.array_equal(role,np.array([m.attributes['texmat_page'].data[p.polygon_index].value for p in m.loop_triangles],int))
 for p,r in zip(m.loop_triangles,role):
  ma=m.materials[m.polygons[p.polygon_index].material_index];assert ma['texmat_page']==r and ma['texmat_page_sha256']==pinned[str(r)]['sha256']
 roles.update(role.tolist())
 pig=np.array([x.color[:]for x in m.color_attributes['Pigment'].data],float);assert np.isfinite(pig).all()and np.min(pig)>=0 and np.max(pig)<=1.0001
 ws=np.array([sum(g.weight for g in v.groups)for v in m.vertices]);assert np.isfinite(ws).all()and min(ws)>.999 and max(ws)<1.001,(o.name,min(ws),max(ws))
 assert all(g.group<len(o.vertex_groups) and o.vertex_groups[g.group].name in rig.data.bones for v in m.vertices for g in v.groups)
 edges=Counter(tuple(sorted((int(a),int(b))))for t in F for a,b in zip(t,np.roll(t,-1)));bound=sum(v==1 for v in edges.values());nonman=sum(v>2 for v in edges.values())
 if o==hair:
  assert bound==nonman==0
  directed=Counter((int(a),int(b))for t in F for a,b in zip(t,np.roll(t,-1)));assert all(x==directed[(b,a)]for(a,b),x in directed.items())
  vol=np.sum(np.einsum('ij,ij->i',v[F[:,0]],np.cross(v[F[:,1]],v[F[:,2]])))/6;assert vol>0
 parts[o.name]={'vertices':len(v),'triangles':len(F),'edge_boundary_raw':bound,'edge_nonmanifold_gt2':nonman,'weight_sum_range':[float(min(ws)),float(max(ws))],'metric_uv_loops':len(uv),'roles':dict(Counter(role.tolist())),'finite_geometry':True,'nondegenerate_triangles':True,'all_texmat_bound':True}
 data.append((o,F,L,uv,pig,role))
assert set(roles)==set(range(77,84))
# Independent reopened sample tracking of retained groom.
a=np.load(D/'groom-roots-v2.npz');gqa=[]
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();v=pose(objects[0]);hv=pose(hair);pred=np.einsum('ni,nij->nj',a['barycentric'],v[a['source_body_triangles'][a['triangles']]]);actual=hv[a['first_vertices'][:,None]+np.arange(3)].mean(1);dev=np.linalg.norm(pred-actual,axis=1);assert dev.max()<.000901;gqa.append({'frame':f,'max_m':float(dev.max()),'p95_m':float(np.percentile(dev,95))})
s.frame_set(369);bpy.context.view_layer.update()
# Runtime static triangle stream: only source surfaces tessellated in-plane (no anatomy edits), original implicit UV sampled via exact packed donor atlas,
# source guard fibers actual triangles. Native TexMat physical page sampled through metric UV, not original normal/roughness atlas renderer.
image=bpy.data.images['Image_0'];w,hgt=image.size;rgba=np.empty(w*hgt*4,np.float32);image.pixels.foreach_get(rgba);rgba=rgba.reshape(hgt,w,4)
def sample(uv):
 xy=(np.asarray(uv)%1)*np.array([w-1,hgt-1]);i=np.floor(xy).astype(np.int64);j=np.minimum(i+[1,1],[w-1,hgt-1]);t=xy-i
 return rgba[i[...,1],i[...,0],:3]*(1-t[...,0,None])*(1-t[...,1,None])+rgba[i[...,1],j[...,0],:3]*t[...,0,None]*(1-t[...,1,None])+rgba[j[...,1],i[...,0],:3]*(1-t[...,0,None])*t[...,1,None]+rgba[j[...,1],j[...,0],:3]*t[...,0,None]*t[...,1,None]
def rgb_encode(linear):return np.where(linear<=.0031308,linear*12.92,1.055*np.maximum(linear,0)**(1/2.4)-.055)
# Parametric integer barycentric tris for N=3, preserves source piecewise linear positions and UVs exactly.
def subtri(N):
 out=[]
 def b(i,j):return np.array([N-i-j,i,j],float)/N
 for i in range(N):
  for j in range(N-i):
   out.append([b(i,j),b(i+1,j),b(i,j+1)])
   if i+j<N-1:out.append([b(i+1,j),b(i+1,j+1),b(i,j+1)])
 return np.array(out)
# Correct second triangle on a regular barycentric grid: b(i+1,j+1) valid only if sum <=N, yes.
pattern=subtri(3);assert len(pattern)==9 and np.min(pattern)>=0
rows=[];native_roles=Counter();native_degen=0
dtype=np.dtype([('role','u1'),('r','u1'),('g','u1'),('b','u1'),('p','<f4',(3,5))]);assert dtype.itemsize==64
for o,F,L,uv,pig,role in data:
 if o==hair and os.getenv('FOX_NATIVE_GROOM','1')=='0':continue
 world=pose(o);xx=world[:,[1,2,0]];source_pos=xx[F];uv3=uv[L]
 if o==hair:
  pts=source_pos;uu=uv3;c=rgb_encode(pig[L,:3].mean(1));r=role
 else:
  pts=np.einsum('tki,sjk->tsji',source_pos,pattern).reshape(-1,3,3);uu=np.einsum('tki,sjk->tsji',uv3,pattern).reshape(-1,3,2)
  baseuv=np.array([p.uv[:]for p in o.data.uv_layers['UVMap'].data],float)[L]
  native_source_uv=np.einsum('tki,sjk->tsji',baseuv,pattern).reshape(-1,3,2)
  c=sample(native_source_uv.mean(1));r=np.repeat(role,9)
 rr=np.clip(np.round(c*255),0,255).astype(np.uint8);arr=np.zeros(len(pts),dtype=dtype);arr['role']=r;arr['r']=rr[:,0];arr['g']=rr[:,1];arr['b']=rr[:,2];arr['p'][:,:,:3]=pts;arr['p'][:,:,3:]=uu
 pn=arr['p'][:,:,:3].astype(float);area=np.linalg.norm(np.cross(pn[:,1]-pn[:,0],pn[:,2]-pn[:,0]),axis=1);degen=int((area<=1e-16).sum());assert degen==0,(o.name,degen);native_roles.update(r.tolist());rows.append(arr.tobytes())
stream=struct.pack('<8sI',b'FXTRI01\0',sum(native_roles.values()))+b''.join(rows);(D/'native.tri').write_bytes(stream)
qa={'source_glb_sha256':h((D/'animated-donor.glb').read_bytes()),'master_sha256':h(master.read_bytes()),'mapped_source_exact_fingerprints':original,'source_bones_exact_sha':bones,'source_action_exact_sha':act,'packed_texture_exact_sha':pictures,'max_source_pose_delta_m':max(q['max_source_pose_delta_m']for q in pose_errors),'all_pose_samples':pose_errors,'source_triangle_count':sum(parts[n]['triangles']for n in names),'new_groom_triangle_count':parts[hname]['triangles'],'total_editable_triangles':sum(x['triangles']for x in parts.values()),'all_face_texmat_roles':dict(roles),'metric_uv_loops':sum(x['metric_uv_loops']for x in parts.values()),'degenerate_source_triangles':source_geo_degen,'degenerate_metric_uv':metric_uv_degen,'parts':parts,'groom_sampled_root_deviation':gqa,'native_triangle_stream_sha256':h(stream),'native_static_triangle_count':sum(native_roles.values()),'native_roles':dict(native_roles),'native_subdivision':'Each original source surface triangle barycentrically split into 9 planar triangles for actual source UV atlas color sampling only; no new anatomy or asset count. Groom actual undivided posed geometry.'}
(D/'independent-audit.json').write_text(json.dumps(qa,indent=2));print(json.dumps(qa,indent=2))
