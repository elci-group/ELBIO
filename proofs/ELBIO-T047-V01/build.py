import bpy,numpy as np,struct,json,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parent;bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'robin.glb'))
o=bpy.data.objects['Object_4'];plane=bpy.data.objects['Object_6'];plane.hide_render=True;plane.hide_viewport=True
a=np.array([tuple(o.matrix_world@v.co)for v in o.data.vertices]);lo=a.min(0);hi=a.max(0);scale=.14/(hi[1]-lo[1]);print('scale',scale)
# Original local mesh unchanged; canonical +X forward (source -Y), +Y left from source +X, +Z up; centre X/Y bounds, floor Z0.
rot=Matrix(((0,-1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)));mid=Vector(((hi[0]+lo[0])/2,(hi[1]+lo[1])/2,lo[2]));o.matrix_world=Matrix.Scale(scale,4)@rot@Matrix.Translation(-mid)@o.matrix_world
bpy.context.view_layer.update()
m=o.data;m.calc_loop_triangles();verts=np.array([tuple(o.matrix_world@v.co)for v in m.vertices]);faces=np.array([t.vertices[:]for t in m.loop_triangles]);loops=np.array([t.loops[:]for t in m.loop_triangles]);pos=verts[faces];norm=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);ar=np.linalg.norm(norm,axis=1);valid=ar>1e-12
orig=m.uv_layers.active;suv=np.array([l.uv[:]for l in orig.data])[loops]
mat=m.materials[0];base=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');link=base.inputs['Base Color'].links[0];img=link.from_node.image;print(img.name,img.size[:],img.colorspace_settings.name);px=np.empty(img.size[0]*img.size[1]*4,np.float32);img.pixels.foreach_get(px);px=px.reshape(img.size[1],img.size[0],4)
def sample(uv):
 h,w,_=px.shape;xy=uv%1*np.array([w-1,h-1]);ix=np.floor(xy).astype(int);jx=np.minimum(ix+1,[w-1,h-1]);q=xy-ix
 return px[ix[...,1],ix[...,0],:3]*(1-q[...,0,None])*(1-q[...,1,None])+px[ix[...,1],jx[...,0],:3]*q[...,0,None]*(1-q[...,1,None])+px[jx[...,1],ix[...,0],:3]*(1-q[...,0,None])*q[...,1,None]+px[jx[...,1],jx[...,0],:3]*q[...,0,None]*q[...,1,None]
# One source material. Classify only low feet by positional threshold; no eye/bill/feather anatomy segmentation claimed.
roles=np.where(pos.mean(1)[:,2]<.021,80,77);attr=m.attributes.new('texmat_page','INT','FACE');metric=m.uv_layers.new(name='TexMatUV');axis=np.argmax(abs(norm),axis=1)
uv=np.zeros((len(pos),3,2))
for k,axes in enumerate(((1,2),(0,2),(0,1))):uv[axis==k]=pos[axis==k][:,:,axes]/.004
for j,t in enumerate(m.loop_triangles):
 attr.data[t.polygon_index].value=int(roles[j])
 for i,k in enumerate(t.loops):metric.data[k].uv=uv[j,i]
m.uv_layers.active=orig
o['texmat_scope']='Source-feather relief role77 and approximate lower foot role80; material source atlas retained. No physical anatomy layers or skeleton.'
o['source']='SDPM Esare / CC BY 4.0 / 49bf02ce59e04bfa858b56502b8a05a1'
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T047-V01-Robin.blend'))
rot3=np.array(o.matrix_world.to_3x3(),float);rot3=rot3/np.linalg.norm(rot3,axis=0)
nn=np.array([p.vector[:]for p in m.corner_normals],float)@rot3.T;nn=nn[loops]
# Two-way planar subdivision (four subfaces, no geometry alteration). Smooth source corner normals and source texture vertex sampling.
pat=np.array([[[1,0,0],[.5,.5,0],[.5,0,.5]],[[.5,.5,0],[0,1,0],[0,.5,.5]],[[.5,0,.5],[0,.5,.5],[0,0,1]],[[.5,.5,0],[0,.5,.5],[.5,0,.5]]])
def subdiv(x):return np.einsum('tki,sjk->tsji',x[valid],pat).reshape(-1,3,x.shape[-1])
def normed(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-20)
dt=np.dtype([('role','<u4'),('p','<f4',(3,11))]);q=np.zeros(int(valid.sum())*4,dtype=dt);q['role']=np.repeat(roles[valid],4);q['p'][:,:,:3]=subdiv(pos)[:,:,[1,2,0]];q['p'][:,:,3:5]=subdiv(uv);q['p'][:,:,5:8]=normed(subdiv(nn))[:,:,[1,2,0]];q['p'][:,:,8:11]=sample(subdiv(suv))*255
assert np.isfinite(q['p']).all();assert abs(np.linalg.norm(q['p'][:,:,5:8],axis=2)-1).max()<1e-4
raw=struct.pack('<8sI',b'FXTRI02\0',len(q))+q.tobytes();(D/'native.tri').write_bytes(raw)
source_edges={}
for p in m.polygons:
 for e in p.edge_keys:source_edges[e]=source_edges.get(e,0)+1
out=dict(source_sha256=hashlib.sha256((D/'robin.glb').read_bytes()).hexdigest(),model_sha256=hashlib.sha256((D/'ELBIO-T047-V01-Robin.blend').read_bytes()).hexdigest(),local_mesh_vertices=len(m.vertices),triangles=len(faces),nondegenerate_faces=int(valid.sum()),native_triangles=len(q),native_sha256=hashlib.sha256(raw).hexdigest(),bounds_m=[verts.min(0).tolist(),verts.max(0).tolist()],source_uv=orig.name,source_image=img.name,source_image_size=img.size[:],source_open_edges=sum(n==1 for n in source_edges.values()),source_nonmanifold_edges=sum(n>2 for n in source_edges.values()),texmat_roles={str(k):int((roles==k).sum())for k in np.unique(roles)},pose='unrigged standing source',source_atlas_sampling='native UV vertex-sampled RGB; smooth original corner normals; no per-pixel source normal atlas',scale=scale)
(D/'build-qa.json').write_text(json.dumps(out,indent=2));print(out)
