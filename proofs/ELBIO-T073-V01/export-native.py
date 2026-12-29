import bpy,sys,struct,gzip,math,json
from pathlib import Path
P=Path(sys.argv[-1]);o=bpy.data.objects.get('EL-AMP-001 | Bufo bufo adult | provisional morphology');assert o and o.type=='MESH'
m=o.data;m.calc_loop_triangles();uv=m.uv_layers.active;eye=m.attributes['eye_mask'];pig=m.attributes['dorsal_mask'];im=bpy.data.images['Donor diffuse reduced 1024'];W,H=im.size;px=list(im.pixels)
def sample(u,v):
 x=min(W-1,max(0,int(u*W)));y=min(H-1,max(0,int(v*H)));i=4*(x+W*y);return px[i:i+3]
rows=[];counts={73:0,76:0};bad=0
for t in m.loop_triangles:
 uvs=[uv.data[j].uv for j in t.loops];u0=sum(x.x for x in uvs)/3;v0=sum(x.y for x in uvs)/3;E=sum(eye.data[i].value for i in t.vertices)/3;D=sum(pig.data[i].value for i in t.vertices)/3
 a=sample(u0,v0);rgb=[max(0,min(255,round(255*max(0,x)**(1/2.2)*(1-.46*D if E<.6 else 1))))for x in a]
 page=76 if E>.6 else 73
 arr=[]
 for k in [0,2,1]:
  x,y,z=m.vertices[t.vertices[k]].co;u,v=uvs[k];arr.extend([x*20,z*20,-y*20,u,v])
 if abs((arr[8]-arr[3])*(arr[14]-arr[4])-(arr[13]-arr[3])*(arr[9]-arr[4]))<1e-10:bad+=1
 assert t.area>1e-12 and all(math.isfinite(x)for x in arr)
 rows.append(struct.pack('<BBBB15f',page,*rgb,*arr));counts[page]+=1
with gzip.open(P/'native.tri.gz','wb',compresslevel=3)as f:f.write(struct.pack('<8sI',b'WLTRI01\0',len(rows)));f.write(b''.join(rows))
(P/'native-qa.json').write_text(json.dumps({'actual_mesh_triangles':len(rows),'pages':counts,'degenerate_uv_triangles':bad,'physical_scale_preserved_in_blend':True,'view_scale':20,'texture_note':'Per-triangle sampled donor diffuse with approximate dorsal darkening; does not reproduce complete Blender procedural UV shader or sub-surface'},indent=2))
