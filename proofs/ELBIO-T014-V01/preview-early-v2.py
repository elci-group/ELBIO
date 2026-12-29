import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent;F=D/'ELBIO-Wetland-T014-T015-4-Stages-V2.blend';bpy.ops.wm.open_mainfile(filepath=str(F));sc=bpy.context.scene;Q=json.load(open(D/'qa.json'))
camd=bpy.data.cameras.new('QA camera');cam=bpy.data.objects.new('QA camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO'
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='VERTEX';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH';sc.display.shading.show_specular_highlight=True;sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('QA neutral');sc.world.color=(.10,.12,.11)
sc.render.resolution_x=640;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
for C in list(sc.collection.children):
 if not C.name.startswith('ELBIO-T') or not Q[C.name]['id'].endswith('02'):continue
 for c in sc.collection.children:c.hide_render=c!=C;c.hide_viewport=c!=C
 q=Q[C.name];pts=[v.co for o in C.objects for v in o.data.vertices];lo=Vector([min(v[i] for v in pts) for i in range(3)]);hi=Vector([max(v[i] for v in pts) for i in range(3)]);target=(lo+hi)/2;span=max(hi-lo)
 cam.location=target+Vector((.65,-1,.47)).normalized()*span*3.0;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=span*1.24;sc.render.filepath=str(D/(q['id']+'-overview-v2.jpg'));bpy.ops.render.render(write_still=True)
 if not q['id'].endswith('02'):continue
 # Actual macro close-up of one highest leaf/inflorescence, no geometry manipulation.
 kind='n_flower' if q['taxon'].endswith('14') else 'r_glume'
 ob=next(o for o in C.objects if o.get('geometry_kind')==kind);pts=[v.co for v in ob.data.vertices];p=max(pts,key=lambda q:q.z);near=[x for x in pts if (x-p).length<(.025 if kind=='n_flower' else .075)];center=sum(near,Vector())/len(near);dist=.26 if kind=='n_flower' else .50;cam.location=center+Vector((.65,-1,.27)).normalized()*dist;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=.13 if kind=='n_flower' else .34;sc.render.filepath=str(D/(q['id']+'-macro-v2.jpg'));bpy.ops.render.render(write_still=True)
