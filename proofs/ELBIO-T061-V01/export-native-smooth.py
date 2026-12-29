import bpy,numpy as np,hashlib,json,struct
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(369);bpy.context.view_layer.update()
objects=[bpy.data.objects[n]for n in ('Object_48','Object_49','T061 GROOM | source-rooted guard fibers')]
asset=bpy.data.images['Image_0'];normal_img=bpy.data.images['Image_2'];assert asset.colorspace_settings.name=='sRGB'and normal_img.colorspace_settings.name=='Non-Color'
def img(i):
 w,h=i.size;z=np.empty(w*h*4,np.float32);i.pixels.foreach_get(z);return z.reshape(h,w,4)
raw=img(asset);nrm=img(normal_img)
def sample(p,uv):
 h,w,_=p.shape;xy=(np.asarray(uv)%1)*np.array([w-1,h-1]);i=np.floor(xy).astype(np.int64);j=np.minimum(i+[1,1],[w-1,h-1]);t=xy-i;return p[i[...,1],i[...,0],:3]*(1-t[...,0,None])*(1-t[...,1,None])+p[i[...,1],j[...,0],:3]*t[...,0,None]*(1-t[...,1,None])+p[j[...,1],i[...,0],:3]*(1-t[...,0,None])*t[...,1,None]+p[j[...,1],j[...,0],:3]*t[...,0,None]*t[...,1,None]
def normalize(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-30)
def b(i,j,N):return np.array([N-i-j,i,j],float)/N
def pat(N):
 a=[]
 for i in range(N):
  for j in range(N-i):
   a.append([b(i,j,N),b(i+1,j,N),b(i,j+1,N)])
   if i+j<N-1:a.append([b(i+1,j,N),b(i+1,j+1,N),b(i,j+1,N)])
 return np.array(a)
pattern=pat(3);assert len(pattern)==9
def subdiv(a):return np.einsum('tki,sjk->tsji',a,pattern).reshape(-1,3,a.shape[-1])
def rgb_encode(linear):return np.where(linear<=.0031308,linear*12.92,1.055*np.maximum(linear,0)**(1/2.4)-.055)
dtype=np.dtype([('role','<u4'),('p','<f4',(3,11))]);assert dtype.itemsize==136
rows=[];roles=Counter();qa={}
for o in objects:
 orig=o.data;orig.calc_loop_triangles();F=np.array([p.vertices[:]for p in orig.loop_triangles],np.int32);L=np.array([p.loops[:]for p in orig.loop_triangles],np.int32)
 r=np.array([orig.attributes['texmat_page'].data[p.polygon_index].value for p in orig.loop_triangles],int);muv=np.array([p.uv[:]for p in orig.uv_layers['TexMatUV'].data],float)[L]
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh(preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());m.calc_loop_triangles()
 assert np.array_equal(F,np.array([p.vertices[:]for p in m.loop_triangles],np.int32));assert np.array_equal(L,np.array([p.loops[:]for p in m.loop_triangles],np.int32))
 vv=np.array([e.matrix_world@v.co for v in m.vertices],float)[:,[1,2,0]];pos=vv[F]
 rot=np.array(e.matrix_world.to_3x3(),float);rot=rot/np.linalg.norm(rot,axis=0)
 if o==objects[-1]:
  cols=rgb_encode(np.array([p.color[:]for p in orig.color_attributes['Pigment'].data],float)[L][...,:3])
  n=normalize(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]));n=np.repeat(n[:,None,:],3,axis=1);pp=pos;uu=muv;rr=r
 else:
  m.calc_tangents(uvmap='UVMap')
  nm=np.array([p.vector[:]for p in m.corner_normals],float)@rot.T;tm=np.array([p.tangent[:]for p in m.loops],float)@rot.T;sign=np.array([p.bitangent_sign for p in m.loops],float)
  nn=normalize(subdiv(nm[:,[1,2,0]][L]));tan0=subdiv(tm[:,[1,2,0]][L]);tan=normalize(tan0-nn*np.sum(tan0*nn,axis=-1,keepdims=True));sg=np.sign(subdiv(sign[L][...,None]));bit=normalize(np.cross(nn,tan))*sg
  suv=np.array([p.uv[:]for p in orig.uv_layers['UVMap'].data],float)[L];srcuv=subdiv(suv);cols=sample(raw,srcuv)
  nt=sample(nrm,srcuv)*2-1;nt=normalize(nt);n=normalize(tan*nt[...,0,None]+bit*nt[...,1,None]+nn*nt[...,2,None])
  # Source tangent normal sampling is geometrically meaningful, but at finite mesh density smooth normal dominates (art preview, not micro-optic calibration).
  bad=(np.linalg.norm(tan,axis=-1)<.6)|(np.linalg.norm(bit,axis=-1)<.6);n[bad]=nn[bad];n=normalize(.64*nn+.36*n)
  pp=subdiv(pos);uu=subdiv(muv);rr=np.repeat(r,9)
  qa[o.name]={'source_tangent_samples':int(np.prod(n.shape[:2])),'fallback_tangent_samples':int(np.sum(bad)),'source_normal_map_weight':.36,'smooth_source_corner_normals':True}
 assert len(pp)==len(rr)==len(cols)==len(n)
 a=np.zeros(len(pp),dtype=dtype);a['role']=rr;a['p'][:,:,:3]=pp;a['p'][:,:,3:5]=uu;a['p'][:,:,5:8]=n;a['p'][:,:,8:11]=np.clip(cols*255,0,255)
 assert np.isfinite(a['p']).all();assert np.max(abs(np.linalg.norm(a['p'][:,:,5:8],axis=2)-1))<2e-6
 test=a['p'][:,:,:3].astype(float);assert np.min(np.linalg.norm(np.cross(test[:,1]-test[:,0],test[:,2]-test[:,0]),axis=1))>1e-16
 roles.update(rr.tolist());rows.append(a.tobytes());e.to_mesh_clear()
x=struct.pack('<8sI',b'FXTRI02\0',sum(roles.values()))+b''.join(rows);(D/'native-smooth.tri').write_bytes(x);j={'sha256':hashlib.sha256(x).hexdigest(),'actual_master_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'native_static_triangles':sum(roles.values()),'bytes':len(x),'role_counts':dict(roles),'normal_and_colour_samples':sum(roles.values())*3,'source_faces_planar_subdivision':9,'source_normal_texture_scope':'Actual donor tangent-space normal map sampled per interpolated source UV and blended at .36 with source posed split normal; art preview approximates source normal detail; arbitrary physical calibration not asserted. RGB source atlas sample per native Point.l with perspective-correct interpolation. Native TexMat page sampling occurs independently.','source_parts':qa};(D/'native-smooth-qa.json').write_text(json.dumps(j,indent=2));print(json.dumps(j,indent=2))
