"""V3: correct scene-linear representation of photo-derived pigment; geometry/UV/rig unchanged."""
import bpy,numpy as np,hashlib,json,os
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;P=Path(bpy.data.filepath);assert hashlib.sha256(P.read_bytes()).hexdigest()=='fd51274257b850da38e643ca47f6449377975445542493e861b3116e2e7c1af9';a=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));s=bpy.context.scene
records={}
for o in a.objects:
 if o.type!='MESH':continue
 m=o.data;A=m.color_attributes['Pigment'];v=np.empty(4*len(m.loops),np.float32);A.data.foreach_get('color',v);v=v.reshape(-1,4);old=v.copy();photo=all('photo_file'in ma for ma in m.materials);fringe='actual-contour fine scale fringe'in o.name
 if photo or fringe:
  # Blender byte-image pixels are nonlinear sRGB, confirmed by independent original JPEG RGB sample.
  u=np.clip(v[:,:3],0,1);v[:,:3]=np.where(u<=.04045,u/12.92,((u+.055)/1.055)**2.4);A.data.foreach_set('color',v.ravel())
 records[o.name]={'srgb_decoded':bool(photo or fringe),'corner_count':len(v),'changed_corner_count':int(np.count_nonzero(np.any(v[:,:3]!=old[:,:3],axis=1))),'before_sha':hashlib.sha256(old.tobytes()).hexdigest(),'after_sha':hashlib.sha256(v.tobytes()).hexdigest()}
assert sum(r['changed_corner_count']for r in records.values())>200000;s['optical_revision']='V3 exact sRGB decoding of photo-derived Pigment for native color and art fringe; V2 geometry, PhotoUV and TexMatUV unchanged';s.frame_set(1);s.cycles.samples=20;s.render.resolution_x=1400;s.render.resolution_y=1060;s.render.filepath=str(D/'final-dorsal.jpg');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T089-V01-Small-Tortoiseshell-V3.blend'),compress=True);(D/'pigment-correction.json').write_text(json.dumps({'prior':P.name,'prior_sha':hashlib.sha256(P.read_bytes()).hexdigest(),'scope':'Only photo/fringe Pigment changed; all geometry/UV/material roles/rig retained. sRGB byte source verified (203,128,45) corresponds loaded nonlinear normalized values. Decode exactly once.','records':records},indent=2));print('V3 saved',flush=True)
if os.environ.get('RENDER_V3','1')=='1':
 cam=s.camera
 def render(n,pos,target,span):
  if abs(pos[0])<1e-7 and abs(pos[1])<1e-7:cam.location=(target[0]*.001,target[1]*.001,pos[2]*.001);cam.rotation_euler=(0,0,0)if pos[2]>0 else(0,np.pi,0)
  else:cam.location=tuple(np.asarray(pos)*.001);cam.rotation_euler=(Vector(np.asarray(target)*.001)-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.ortho_scale=span*.001;s.render.filepath=str(D/n);bpy.ops.render.render(write_still=True)
 render('final-dorsal.jpg',(0,0,120),(-.3,-.5,0),54);render('final-ventral.jpg',(0,0,-120),(-.3,-.5,0),54);render('final-oblique.jpg',(36,-66,75),(0,-.4,0),58)
