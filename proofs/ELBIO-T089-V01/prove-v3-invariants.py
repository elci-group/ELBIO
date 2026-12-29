import bpy,numpy as np,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;out=[]
def attr(kind,prop,width,dtype):
 a=np.empty(len(kind)*width,dtype=dtype);kind.foreach_get(prop,a);return a.tobytes()
for n in ['ELBIO-T089-V01-Small-Tortoiseshell-V2.blend','ELBIO-T089-V01-Small-Tortoiseshell-V3.blend']:
 bpy.ops.wm.open_mainfile(filepath=str(D/n));a=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));rig=next(o for o in a.objects if o.type=='ARMATURE');result={};pig={}
 for o in a.objects:
  if o.type!='MESH':continue
  m=o.data;data=attr(m.vertices,'co',3,np.float32)+attr(m.loops,'vertex_index',1,np.int32)+attr(m.polygons,'material_index',1,np.int32)+attr(m.uv_layers['PhotoUV'].data,'uv',2,np.float32)+attr(m.uv_layers['TexMatUV'].data,'uv',2,np.float32)+attr(m.attributes['texmat_page'].data,'value',1,np.int32)+attr(m.attributes['TexMatPage'].data,'value',1,np.int32);result[o.name]=hashlib.sha256(data).hexdigest();pig[o.name]=hashlib.sha256(attr(m.color_attributes['Pigment'].data,'color',4,np.float32)).hexdigest()
 rb={b.name:{'parent':None if b.parent is None else b.parent.name,'rest':list(np.array(b.matrix_local).flatten())}for b in rig.data.bones};poses={}
 for fr in (1,20,40):bpy.context.scene.frame_set(fr);poses[str(fr)]={b.name:list(np.array(b.matrix).flatten())for b in rig.pose.bones}
 out.append({'mesh':result,'pigment':pig,'rig':rb,'poses':poses,'master':n})
assert out[0]['mesh']==out[1]['mesh'] and out[0]['rig']==out[1]['rig'] and out[0]['poses']==out[1]['poses'];diff=[k for k in out[0]['pigment']if out[0]['pigment'][k]!=out[1]['pigment'][k]];expected=[k for k,v in json.loads((D/'pigment-correction.json').read_text())['records'].items()if v['srgb_decoded']];assert set(diff)==set(expected);res={'exact_geometry_indices_both_uvs_material_indices_face_texmat_roles':len(out[1]['mesh']),'exact_rig_bones':len(out[1]['rig']),'exact_poses':[1,20,40],'changed_only_photo_and_fringe_pigment':diff,'V2_V3_sha':{x['master']:hashlib.sha256((D/x['master']).read_bytes()).hexdigest()for x in out}};(D/'v3-invariants.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
