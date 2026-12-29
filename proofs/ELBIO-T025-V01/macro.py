import bpy,sys,json,math,gzip,struct,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(sys.argv[sys.argv.index('--')+1]);O=Path(sys.argv[sys.argv.index('--')+2]);M=json.load(open(D/'materials.json'));pages={x['page']:x for x in M['pages']}
F=D/'East-London-Herbaceous-003x3.blend';assert hashlib.sha256(F.read_bytes()).hexdigest()=='b5bc4dabe4abbd29a34953e0f4f1cb1d1a58fc64155a195c7390d96545533d58'
bpy.ops.wm.open_mainfile(filepath=str(F));sc=bpy.context.scene;Q=json.load(open(D/'qa.json'))
def srgb(x):return max(0,min(255,round(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055))))
camd=bpy.data.cameras.new('Macro QA');cam=bpy.data.objects.new('Macro QA',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO';sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH';sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('QC');sc.world.color=(.055,.075,.068);sc.render.resolution_x=750;sc.render.resolution_y=650;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
for id,k in [('EL-HERB-001','sepal'),('EL-HERB-002','sepal'),('EL-HERB-003','floret')]:
 C=next(c for c in sc.collection.children if c.name.startswith(id+'-flowering'));m=Q[C.name]
 for c in sc.collection.children:
  if c.name.startswith('EL-HERB'):c.hide_render=c!=C;c.hide_viewport=c!=C
 ob=next(o for o in C.objects if o.name.endswith('| '+k));pts=[v.co for v in ob.data.vertices];p=max(pts,key=lambda q:q.z);near=[q for q in pts if (q-p).length<(.036 if id!='EL-HERB-003' else .028)];center=sum(near,Vector())/len(near);span=.125 if id=='EL-HERB-001' else .09 if id=='EL-HERB-002' else .075
 cam.location=center+Vector((.65,-1,.60)).normalized()*.35;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=span;sc.render.filepath=str(O/(id+'-macro.jpg'));bpy.ops.render.render(write_still=True)
 # Exact same native exported all flowering geometry, original count assertion.
 n=0;buf=bytearray()
 for ob in C.objects:
  me=ob.data;me.calc_loop_triangles();m1=me.materials[0];page=int(m1['texmat_page']);rgb=tuple(srgb(x) for x in m1.diffuse_color[:3]);rep=pages[page]['repeat_m'];uv=me.uv_layers.active
  for t in me.loop_triangles:
   row=[]
   for j in (0,2,1):
    x,y,z=me.vertices[t.vertices[j]].co;u,v=uv.data[t.loops[j]].uv;row.extend((x,z,-y,u/rep,v/rep))
   buf.extend(struct.pack('<BBBB15f',page,*rgb,*row));n+=1
 assert n==m['native_triangles']
 with gzip.open(O/(id+'.tri.gz'),'wb',compresslevel=5) as f:f.write(struct.pack('<8sI',b'WLTRI01\0',n));f.write(buf)
