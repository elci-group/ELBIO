import json,struct,glob,os,numpy as np
for f in glob.glob('raw/*.glb'):
 with open(f,'rb') as g:
  g.read(12);n,k=struct.unpack('<II',g.read(8));s=json.loads(g.read(n)); bn,bk=struct.unpack('<II',g.read(8)); base=g.tell();mm=np.memmap(f,dtype=np.uint8,offset=base,shape=(bn,),mode='r');
  parents={j:i for i,n in enumerate(s['nodes']) for j in n.get('children',[])}
  def mat(i):
   a=np.array(s['nodes'][i].get('matrix',np.eye(4).T.flatten())).reshape(4,4).T
   return mat(parents[i])@a if i in parents else a
  def arr(ai):
   a=s['accessors'][ai];b=s['bufferViews'][a['bufferView']];dt={5126:np.float32,5123:np.uint16,5125:np.uint32}[a['componentType']];k={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']];return np.ndarray((a['count'],k), dtype=dt, buffer=mm, offset=b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',k*np.dtype(dt).itemsize),np.dtype(dt).itemsize))
  pos=[];cube=None
  for i,node in enumerate(s['nodes']):
   if 'mesh' not in node:continue
   for p in s['meshes'][node['mesh']]['primitives']:
    A=mat(i);v=arr(p['attributes']['POSITION']);v=v@A[:3,:3].T+A[:3,3];v=v[:,[0,2,1]]*np.array([1,-1,1]);
    if node['mesh']==0:cube=v;edge=np.linalg.svd(A[:3,:3],compute_uv=False)*2
    else:pos.append(v)
  pos=np.concatenate(pos);m=pos.mean(axis=0);cov=np.cov(pos.T);vals,vectors=np.linalg.eigh(cov);S=.010/edge.mean();mins=pos.min(axis=0);maxs=pos.max(axis=0); print(f,'fish center',m,'min',mins,'max',maxs,'metric dims',(maxs-mins)*S,'scale',S,'cube edge',edge,'PCA',vectors.T,'eigen',vals)
  np.savez_compressed(f.replace('.glb','-bounds.npz'),center=m,min=mins,max=maxs,cube_edge=edge,scale=S,pca=vectors,eigen=vals)
