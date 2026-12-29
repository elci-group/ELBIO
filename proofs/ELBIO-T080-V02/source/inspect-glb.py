import json,struct,glob,hashlib,os
for f in glob.glob('raw/*.glb'):
 with open(f,'rb') as g:
  magic,v,ln=struct.unpack('<4sII',g.read(12));n,k=struct.unpack('<II',g.read(8));s=json.loads(g.read(n));assert magic==b'glTF' and ln==os.path.getsize(f)
 print(f,'generator',s['asset'],'extensions',s.get('extensionsUsed'),'nodes',len(s['nodes']),'meshes',len(s['meshes']),'images',len(s.get('images',[])))
 for i,a in enumerate(s['nodes']):print('node',i,{k:v for k,v in a.items() if k!='children'})
 z=[]
 for i,m in enumerate(s['meshes']):
  for j,p in enumerate(m['primitives']):
   a=s['accessors'][p['attributes']['POSITION']];b=s['accessors'][p['indices']];z.append({'mesh':i,'primitive':j,'nverts':a['count'],'tri':b['count']//3,'min':a.get('min'),'max':a.get('max'),'material':p.get('material')})
 print('total faces',sum(x['tri'] for x in z));print(*z[:8],sep='\n');open(f.replace('.glb','-meta.json'),'w').write(json.dumps({'asset':s['asset'],'nodes':s['nodes'],'meshes':z,'images':s.get('images'),'materials':s.get('materials'),'sha256':hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()},indent=2))
