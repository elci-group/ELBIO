"""Illustrative colony only. Same signed master geometry as proof, no other species, geocoding, abundance or additional candidate claims."""
from pathlib import Path
import bpy,math,random
from mathutils import Vector as V
D=Path(__file__).resolve().parent
exec((D/'studio.py').read_text().split('# Centre actual camera-space')[0])
R=random.Random(24)
for j,(x,y) in enumerate([(-.08,-.04),(.071,-.066),(.104,.029),(.016,.080),(-.074,.064),(-.16,.07),(.015,-.13),(.147,-.09)]):
 o=bpy.data.objects.new('Context link %02d'%j,None);review.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=root;o.location=(x,y,0);o.rotation_euler.z=R.uniform(-math.pi,math.pi);s=R.uniform(.86,1.16);o.scale=(s,s,s)
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,.00005));plane=bpy.context.object
m=bpy.data.materials.new('Context only | neutral dark soil');m.diffuse_color=(.021,.028,.017,1);plane.data.materials.append(m)
camera((.14,-.20,.25),(0,0,.022),.30);scene.camera.data.clip_start=.0001
scene.view_settings.view_transform='Standard';scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
scene.render.resolution_x=920;scene.render.resolution_y=620;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90;scene.render.filepath=str(D/'blender-context.jpg');bpy.ops.render.render(write_still=True)
