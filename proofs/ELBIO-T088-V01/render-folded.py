import bpy
from mathutils import Vector
from pathlib import Path
P=Path(__file__).parent;S=bpy.context.scene;S.frame_set(16);c=S.camera;c.location=Vector((.065,-.065,.065));c.rotation_euler=(Vector((0,-.002,.010))-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.088;S.render.filepath=str(P/'folded-render.png');bpy.ops.render.render(write_still=True)
