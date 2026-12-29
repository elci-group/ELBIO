import bpy,sys,json
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;stage=sys.argv[-1];S=bpy.context.scene
S.cycles.use_denoising=False;S.cycles.samples=32;S.render.threads_mode='FIXED';S.render.threads=2;S.render.filepath=str(P/(stage+'-whole.jpg'));bpy.ops.render.render(write_still=True)
if stage=='mature':
 J=json.load(open(P/'mature-canonical.json'));org={int(k):v for k,v in J['organs'].items()}
 # exterior red/rose capsule on observer-facing edge. Exact actual organ, detail camera looking towards its attached stem.
 cid=min((k for k,v in org.items()if v['kind']=='capsule' and v['open']),key=lambda k:org[k]['centre'][1])
 c=Vector(org[cid]['centre']);cam=S.camera;cam.location=c+Vector((.035,-.30,.10));cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.16;S.render.resolution_x=880;S.render.resolution_y=700;S.cycles.samples=40;S.render.filepath=str(P/'mature-detail.jpg');bpy.ops.render.render(write_still=True)
