import bpy,sys,json,math,gzip,struct,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(sys.argv[sys.argv.index('--')+1]);O=Path(sys.argv[sys.argv.index('--')+2]);M=json.load(open(D/'materials.json'));pages={x['page']:x for x in M['pages']}
F=D/'East-London-Herbaceous-003x3-V2.blend';assert hashlib.sha256(F.read_bytes()).hexdigest()=='4e155d16b2180cc04da5d3135563ebdeb91c8ff63defd7f49c90803ea9511846'
bpy.ops.wm.open_mainfile(filepath=str(F));sc=bpy.context.scene;Q=json.load(open(D/'qa.json'))
def srgb(x):return max(0,min(255,round(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055))))
camd=bpy.data.cameras.new('Macro QA');cam=bpy.data.objects.new('Macro QA',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO';sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH';sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('QC');sc.world.color=(.055,.075,.068);sc.render.resolution_x=800;sc.render.resolution_y=740;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
for id,k in [('EL-HERB-001','sepal'),('EL-HERB-002','sepal'),('EL-HERB-003','floret')]:
 C=next(c for c in sc.collection.children if c.name.startswith(id+'-flowering'));m=Q[C.name]
 for c in sc.collection.children:
  if c.name.startswith('EL-HERB'):c.hide_render=c!=C;c.hide_viewport=c!=C
 ob=next(o for o in C.objects if o.get('geometry_kind')==k);pts=[v.co for v in ob.data.vertices];p=max(pts,key=lambda q:q.z);near=[q for q in pts if (q-p).length<(.036 if id!='EL-HERB-003' else .028)];center=sum(near,Vector())/len(near);span=.125 if id=='EL-HERB-001' else .09 if id=='EL-HERB-002' else .075
 cam.location=center+Vector((.65,-1,.60)).normalized()*.35;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=span*.70;sc.render.filepath=str(O/(id+'-macro.jpg'));bpy.ops.render.render(write_still=True)
