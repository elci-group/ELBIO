import bpy, numpy as np, mathutils, struct, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T034-V01-Mallard-HOLD.blend'))
o=bpy.data.objects['Mallard • exterior candidate'];m=o.data;m.calc_loop_triangles()
pos=np.array([tuple(v.co)for v in m.vertices]);a=pos[pos[:,0]>pos[:,0].max()-.012].mean(0);b=pos[pos[:,0]<pos[:,0].min()+.012].mean(0)
scale=.58/np.linalg.norm(a-b);print('Bill-tail landmark',a,b,'dist',np.linalg.norm(a-b),'scale',scale)
for v in m.vertices:v.co*=scale
scene=bpy.context.scene;camera=scene.camera;camera.location*=scale;camera.data.ortho_scale*=scale;camera.rotation_euler=(mathutils.Vector(tuple((pos.min(0)+pos.max(0))*.5*scale))-camera.location).to_track_quat('-Z','Y').to_euler()
o['nominal_scale']='58cm direct inferred bill-tip to tail-tip distance on upright sculpt; source size not measured'
m.update();m.calc_loop_triangles()
verts=np.array([tuple(v.co)for v in m.vertices]);faces=np.array([t.vertices[:]for t in m.loop_triangles]);loops=np.array([t.loops[:]for t in m.loop_triangles]);p=verts[faces];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);valid=np.linalg.norm(n,axis=1)>1e-12
uv0=m.uv_layers['UVMap'];uv=np.array([l.uv[:]for l in uv0.data])[loops];colattr=m.color_attributes['Color'];col=np.array([c.color[:]for c in colattr.data])[loops][:,:,:3]
# Original GLTF material inputs: base texture multiplied by vertex-color linear values.
mats=np.array([m.polygons[t.polygon_index].material_index for t in m.loop_triangles])
def sampler(mat,uvw):
 img=next((n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'),None)
 if img is None:return np.ones((*uvw.shape[:-1],3))
 px=np.empty(img.size[0]*img.size[1]*4,np.float32);img.pixels.foreach_get(px);px=px.reshape(img.size[1],img.size[0],4)
 h,w,_=px.shape;xy=uvw%1*np.array([w-1,h-1]);ix=np.floor(xy).astype(int);jx=np.minimum(ix+1,[w-1,h-1]);q=xy-ix
 return px[ix[...,1],ix[...,0],:3]*(1-q[...,0,None])*(1-q[...,1,None])+px[ix[...,1],jx[...,0],:3]*q[...,0,None]*(1-q[...,1,None])+px[jx[...,1],ix[...,0],:3]*(1-q[...,0,None])*q[...,1,None]+px[jx[...,1],jx[...,0],:3]*q[...,0,None]*q[...,1,None]
# classify bill by actual source sampled yellow/brown pigment and upper-forward region; lower feet and source eye material separate.
base=np.zeros_like(col)
for k,mat in enumerate(m.materials):base[mats==k]=sampler(mat,uv[mats==k])*col[mats==k]
ctr=p.mean(1);colors=base.mean(1);eye=np.array([m.materials[k].name=='Material.002' for k in mats]);foot=ctr[:,2]<.11*scale;bill=(ctr[:,0]>.14*scale)&(ctr[:,2]>.45*scale)&(colors[:,0]>1.25*colors[:,2])&(colors[:,1]>1.20*colors[:,2])&(~eye)
roles=np.where(eye,77,np.where(foot,76,np.where(bill,74,75))).astype(int);assert all(np.sum(roles==r)>0 for r in range(74,78))
metric=m.uv_layers['TexMatUV'];ax=np.argmax(abs(n),axis=1);muv=np.zeros((len(p),3,2))
for k,axes in enumerate(((1,2),(0,2),(0,1))):muv[ax==k]=p[ax==k][:,:,axes]/.008
for j,t in enumerate(m.loop_triangles):
 m.attributes['texmat_page'].data[t.polygon_index].value=int(roles[j])
 for i,k in enumerate(t.loops):metric.data[k].uv=muv[j,i]
m.uv_layers.active=uv0
o['texmat_scope']='74 approximate bill keratin / 75 feather / 76 lower extremity / 77 source eye-material proxy. Isolated art pages, no biological segmentation or measured optical constants.'
# preserve original source file geometry, not touching hidden donor meshes.
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T034-V01-Mallard-HOLD.blend'))
scene.render.filepath=str(D/'candidate-final.png');bpy.ops.render.render(write_still=True)
nn=np.array([x.vector[:]for x in m.corner_normals])[loops]
pat=np.array([[[1,0,0],[.5,.5,0],[.5,0,.5]],[[.5,.5,0],[0,1,0],[0,.5,.5]],[[.5,0,.5],[0,.5,.5],[0,0,1]],[[.5,.5,0],[0,.5,.5],[.5,0,.5]]])
def subdiv(x):return np.einsum('tki,sjk->tsji',x[valid],pat).reshape(-1,3,x.shape[-1])
def normed(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-20)
dt=np.dtype([('role','<u4'),('p','<f4',(3,11))]);q=np.zeros(int(valid.sum())*4,dtype=dt);q['role']=np.repeat(roles[valid],4);q['p'][:,:,:3]=subdiv(p)[:,:,[1,2,0]];q['p'][:,:,3:5]=subdiv(muv);q['p'][:,:,5:8]=normed(subdiv(nn))[:,:,[1,2,0]]
suv=subdiv(uv);scol=subdiv(col);smats=np.repeat(mats[valid],4);rgb=np.zeros_like(scol)
for k,mat in enumerate(m.materials):rgb[smats==k]=sampler(mat,suv[smats==k])*scol[smats==k]
# Source texture samples and attribute product are linear; encode sRGB for native RGB color path.
rgb=np.clip(rgb,0,1);q['p'][:,:,8:11]=np.where(rgb<=.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)*255
assert np.isfinite(q['p']).all();assert abs(np.linalg.norm(q['p'][:,:,5:8],axis=2)-1).max()<1e-4
raw=struct.pack('<8sI',b'FXTRI02\0',len(q))+q.tobytes();(D/'native.tri').write_bytes(raw)
metric_area=np.cross(muv[:,1]-muv[:,0],muv[:,2]-muv[:,0])
qa=dict(final_scale=float(scale),bill_tail_nominal_m=.58,meaning='art landmark proxy, not specimen measurement',bounds_m=[verts.min(0).tolist(),verts.max(0).tolist()],source_triangles=2358,vertices=len(verts),triangles=len(p),valid=int(valid.sum()),native_triangles=len(q),metric_uv_degenerate=int((abs(metric_area)<1e-12).sum()),roles={str(i):int((roles==i).sum())for i in range(74,78)},source_atlas='vertex-sampled UV colour product; micro normal art proxy, not full per-pixel atlas',native_sha256=hashlib.sha256(raw).hexdigest())
(D/'final-qa.json').write_text(json.dumps(qa,indent=2));print(qa)
