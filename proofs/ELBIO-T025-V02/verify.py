import bpy,sys,struct,hashlib,json
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]);Q=json.load(open(D/'qa.json'))
def gather(p):
 bpy.ops.wm.open_mainfile(filepath=str(p));out={}
 for c in bpy.context.scene.collection.children:
  if not c.name.startswith('EL-HERB'):continue
  items={}
  for ob in c.objects:
   h=hashlib.sha256();me=ob.data
   for v in me.vertices:h.update(struct.pack('<3f',*v.co))
   for f in me.polygons:
    h.update(struct.pack('<I',len(f.vertices)));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices));h.update(struct.pack('<I?',f.material_index,f.use_smooth))
   for uv in me.uv_layers:
    for d in uv.data:h.update(struct.pack('<2f',*d.uv))
   for a in ('organ_id','texmat_page'):
    for d in me.attributes[a].data:h.update(struct.pack('<i',d.value))
   for mat in me.materials:
    h.update(mat.name.encode());h.update(struct.pack('<4f',*mat.diffuse_color));h.update(struct.pack('<I',mat['texmat_page']))
    for n in mat.node_tree.nodes:
     h.update(n.type.encode());h.update(n.name.encode())
     if n.type=='TEX_IMAGE':h.update(n.image.packed_file.data)
     for sock in n.inputs:
      if hasattr(sock,'default_value'):
       val=sock.default_value
       try:val=list(val)
       except TypeError:pass
       h.update(str(val).encode())
   items[ob.name]=h.hexdigest()
  out[c.name]=items
 return out
base=gather(D/'East-London-Herbaceous-003x3.blend');new=gather(D/'East-London-Herbaceous-003x3-V2.blend');assert base.keys()==new.keys()
exact=[k for k in base if base[k]==new[k]]
assert len(exact)==6 and all('flowering' not in k for k in exact)
changed=[k for k in base if base[k]!=new[k]]
assert len(changed)==3 and all('flowering' in k for k in changed)
o={'exact_collections':exact,'exact_mesh_objects':sum(len(base[k]) for k in exact),'changed_collections':changed,'sha256_baseline':hashlib.sha256((D/'East-London-Herbaceous-003x3.blend').read_bytes()).hexdigest(),'sha256_candidate':hashlib.sha256((D/'East-London-Herbaceous-003x3-V2.blend').read_bytes()).hexdigest(),'checked':'coords, topology, face material indices, smoothing, metric UV, organ roles, IDs, material node socket values, packed optical pixels', 'prior_geometry_exact':True,'all_native':sum(v['native_triangles'] for v in Q.values())}
(D/'preservation.json').write_text(json.dumps(o,indent=2));print(o)
