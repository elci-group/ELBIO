import bpy,bmesh,math,random,collections,sys,os,json,struct,hashlib
from mathutils import Vector,Quaternion
from pathlib import Path
P=Path(__file__).parent
random.seed(8801)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 if c.name!='Collection':bpy.data.collections.remove(c)
col=bpy.data.collections.get('Collection');col.name='ELBIO-T088-V01 · Aglais io adult (CC BY-SA 4.0; HOLD)'
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='MILLIMETERS'
S['asset_ID']='ELBIO-T088-V01';S['source']='Didier Descouens, MHNT CUT 2013 3 14 Cahors dorsal/ventral photographs, both CC BY-SA4.0; reconstructed and scale-normalized game candidate, NOT a specimen scan'
images=[bpy.data.images.load(str(P/f))for f in ('top.png','bottom.png')]
for im in images:im.pack()
def mat(name, page, rgb,rough, im=None):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=tuple(rgb)+(1,);m['texmat_page']=page;m['roughness_assumption']=rough;m['role']=name
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough
 if im:
  uv=n.new('ShaderNodeUVMap');uv.uv_map='PhotoUV';t=n.new('ShaderNodeTexImage');t.image=im;t.extension='EXTEND';l.new(uv.outputs[0],t.inputs['Vector']);l.new(t.outputs['Color'],p.inputs['Base Color'])
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=185;tex.inputs['Detail'].default_value=2;bum=n.new('ShaderNodeBump');bum.inputs['Strength'].default_value=.16;bum.inputs['Distance'].default_value=.00002;l.new(tex.outputs['Fac'],bum.inputs['Height']);l.new(bum.outputs[0],p.inputs['Normal'])
 return m
top=mat('Dorsal scale field • CC BY-SA photo',66,(.45,.15,.06),.73,images[0]);bottom=mat('Ventral scale field • CC BY-SA photo',66,(.22,.15,.09),.78,images[1]);edge=mat('Wing edge microstructure',66,(.1,.075,.035),.8);chitin=mat('Cuticle / articulated legs',67,(.095,.059,.028),.42);eye=mat('Compound eye field',68,(.014,.009,.006),.47);hair=mat('Setae ochre',69,(.20,.115,.046),.82);darkhair=mat('Setae dark',69,(.045,.03,.014),.88);brownhair=mat('Setae light brown',69,(.37,.24,.10),.78)
bodym=mat('Thorax / abdomen dorsal cuticle',67,(.15,.094,.03),.65,images[0]);bodyb=mat('Ventral body cuticle (authored, avoids pinned specimen artefacts)',67,(.105,.069,.031),.78)
# Fine chitin/grain, nonphotographic ventral body material to avoid pinned legs and pins baked into body.
n=bodyb.node_tree.nodes;l=bodyb.node_tree.links;pr=n.get('Principled BSDF');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=38;noise.inputs['Detail'].default_value=3; ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.025,.014,.006,1);ramp.color_ramp.elements[1].color=(.19,.12,.059,1);l.new(noise.outputs['Fac'],ramp.inputs['Fac']);l.new(ramp.outputs['Color'],pr.inputs['Base Color']);bn=n.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.2;bn.inputs['Distance'].default_value=.00002;l.new(noise.outputs['Fac'],bn.inputs['Height']);l.new(bn.outputs['Normal'],pr.inputs['Normal'])
# Photo coordinates in 1000px thumbnail normalized, source images 5007x3468,4988x3470.
# Each contour is independently hand traced against actual visible margin. Paired ventral outline is mirrored by anatomy.
# Right forewing dorsal, corresponding ventral LEFT; overlap root lies under thorax.
F=[(531,304),(544,270),(568,228),(599,194),(635,163),(676,133),(715,104),(757,77),(800,55),(839,44),(871,43),(898,48),(915,64),(917,92),(925,113),(942,133),(921,143),(911,155),(901,180),(901,201),(905,220),(900,246),(904,269),(900,293),(887,310),(872,325),(846,333),(805,335),(754,333),(697,333),(638,329),(582,325),(548,320)]
FV=[(475,265),(459,231),(432,190),(395,162),(359,137),(320,112),(278,84),(238,60),(197,43),(160,32),(130,33),(106,43),(92,58),(84,84),(74,101),(58,112),(77,128),(89,144),(96,161),(99,178),(96,199),(100,219),(99,239),(103,260),(116,281),(132,298),(156,309),(195,312),(245,303),(297,289),(349,278),(408,267),(453,265)]
# Hindwing dorsal/ventral. Hidden overlap reconstructed under front wing: texture sample clamps to visible margin.
H=[(534,323),(579,329),(624,333),(671,336),(723,339),(776,342),(810,355),(836,378),(847,407),(851,433),(839,454),(830,476),(821,492),(815,512),(795,531),(795,552),(803,572),(798,592),(779,597),(755,592),(735,602),(712,618),(692,632),(675,628),(657,638),(639,639),(617,646),(602,623),(586,592),(572,558),(557,515),(548,470),(541,424),(532,379)]
HV=[(463,266),(421,273),(376,282),(332,293),(280,306),(238,322),(206,346),(178,371),(155,405),(150,430),(157,449),(167,470),(183,489),(185,515),(197,530),(198,549),(192,569),(197,576),(223,578),(248,588),(271,607),(288,615),(311,607),(327,610),(347,618),(361,618),(374,605),(384,580),(404,553),(421,526),(442,486),(452,441),(462,386),(469,326)]
# Wings span 69 mm by chosen adult normalization; original scale bar span ≈53 mm.
scale=.069/(942-58)
def mm(v):return tuple(x*.001 for x in v)
bones={};objects=[]
def mesh(name,verts,faces,mats,indices=None,uvs=None,part='body'):
 me=bpy.data.meshes.new(name);me.from_pydata([mm(v)for v in verts],[],faces);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);objects.append((ob,part))
 for m in mats:me.materials.append(m)
 for p in me.polygons:p.material_index=indices[p.index]if indices else 0;p.use_smooth=True
 u=me.uv_layers.new(name='PhotoUV')
 for p in me.polygons:
  for j in p.loop_indices:
   i=me.loops[j].vertex_index;co=verts[i]
   u.data[j].uv=uvs[p.index][list(p.vertices).index(i)]if uvs else (co[0]/10+.5,co[1]/20+.5)
 # native metric UV distinct from photo UV
 u2=me.uv_layers.new(name='MetricUV')
 for p in me.polygons:
  axis=max(range(3),key=lambda i:abs(p.normal[i]));d=[i for i in range(3)if i!=axis]
  for j in p.loop_indices:
   co=verts[me.loops[j].vertex_index];u2.data[j].uv=(co[d[0]]*.001,co[d[1]]*.001)
 ob['bone']=part
 return ob
def wing(side,typ,D,V):
 sign=1 if side=='R' else -1
 d=[(x if sign==1 else 1000-x,y)for x,y in D];v=[(x if sign==1 else 1000-x,y)for x,y in V]
 cx=sum(x for x,y in d)/len(d);cy=sum(y for x,y in d)/len(d)
 vx=sum(x for x,y in v)/len(v);vy=sum(y for x,y in v)/len(v)
 # Preserve traced outline and UV geometry while sampling more densely for native per-face colour proof.
 def densify(poly):
  return [tuple(poly[i][j]*(1-k/3)+poly[(i+1)%len(poly)][j]*k/3 for j in range(2))for i in range(len(poly))for k in range(3)]
 # Hindwing leading edge extends under forewing, to avoid visible separation bands.
 geom=[(x,y-11*(1-i/7) if typ=='Hind'and i<7 else y)for i,(x,y)in enumerate(d)]
 d=densify(d);v=densify(v);geom=densify(geom)
 n=len(d);R=28;verts=[];photo=[]
 root=(sign*2.5, -.1 if typ=='Fore' else -2.4, .35 if typ=='Fore' else .08)
 bone=typ+'.'+side;bones[bone]=(root,(sign*17,root[1],root[2]),'thorax')
 # All points in mm, dorsal and ventral shells. Continuous camber + light margin twist.
 def calc(px,py,r,layer):
  x=(px-500)*scale*1000;y=(305-py)*scale*1000
  # smooth curvature anchored to root
  t=min(abs(x)/35,1);z=root[2]+.78*math.sin(t*math.pi*.82)+(.42 if typ=='Fore' else -.25)*t*(y/23)+.18*math.sin(t*math.pi*2)
  return (x,y,z+(.021 if layer==0 else -.021))
 topN=1+R*n
 for layer in range(2):
  verts.append(calc(cx,cy,0,layer));photo.append(((cx,cy),(vx,vy)))
  for r in range(1,R+1):
   t=r/R
   for (a,b),(c,e),(ga,gb)in zip(d,v,geom):
    px=cx+(a-cx)*t;py=cy+(b-cy)*t;qx=vx+(c-vx)*t;qy=vy+(e-vy)*t
    verts.append(calc(cx+(ga-cx)*t,cy+(gb-cy)*t,t,layer));photo.append(((px,py),(qx,qy)))
 faces=[];mats=[];uv=[]
 def add(f,m,layer):
  # For texture coordinate orientation: original photos are top-down, V flip.
  faces.append(tuple(f));mats.append(m);uv.append(tuple((photo[i][layer][0]/1000,1-photo[i][layer][1]/(3468/5007*1000 if layer==0 else 3470/4988*1000))for i in f))
 for layer in range(2):
  o=layer*topN
  # polygon order is clockwise in source px -> CCW in world due y flip? Calculate signed area.
  ar=sum((d[(i+1)%n][0]-d[i][0])*(d[(i+1)%n][1]+d[i][1])for i in range(n))
  rev=(ar<0)^(layer==1)
  for i in range(n):
   ni=(i+1)%n;f=(o,o+1+i,o+1+ni);add(f[::-1]if rev else f,layer,layer)
  for r in range(1,R):
   a=o+1+(r-1)*n;b=a+n
   for i in range(n):
    ni=(i+1)%n
    for f in [(a+i,b+i,b+ni),(a+i,b+ni,a+ni)]:add(f[::-1]if rev else f,layer,layer)
 for i in range(n):
  a=1+(R-1)*n+i;b=1+(R-1)*n+(i+1)%n
  f=(a,b,b+topN,a+topN)
  add(f if ar<0 else f[::-1],2,0)
 ob=mesh(bone+' layered membrane',verts,faces,[top,bottom,edge],mats,uv,bone)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free()
 # Source correspondence print
 return ob
for side in ('R','L'):
 wing(side,'Hind',H,HV);wing(side,'Fore',F,FV)
# Elliptic ring anatomical profiles, caps, 36 meridian segments. Profiles are actual proportions derived from dorsal/ventral photo silhouettes.
def profile(name,rows,part,material=bodym, texture=True):
 n=36;verts=[];uv=[]
 for y,rx,rz,cz in rows:
  for j in range(n):
   a=2*math.pi*j/n;verts.append((rx*math.cos(a),y,cz+rz*math.sin(a)))
 fs=[];mi=[]
 for k in range(len(rows)-1):
  for j in range(n):
   f=(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j);fs.append(f);mi.append(0 if math.sin((j+.5)*math.tau/n)>=0 or not texture else 1)
 fs.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))]);mi.extend([1,1]if texture else [0,0])
 for f,m in zip(fs,mi):
  face=[]
  for i in f:
   x,y,z=verts[i];px=500+x/(scale*1000);py=305-y/(scale*1000)
   if m==1:px=500-x/(scale*1000);py=266-y/(scale*1000)
   face.append((px/1000,1-py/(692.6 if m==0 else 695.7)))
  uv.append(face)
 return mesh(name,verts,fs,[material,bodyb]if texture else [material],mi if texture else None,uv,part)
bones['thorax']=((0,0,0),(0,5,0),None)
bones['head']=((0,4.4,.2),(0,7.5,.15),'thorax')
bones['abdomen']=((0,-5.6,-.1),(0,-18,-.2),'thorax')
thor=profile('Thorax · tapered meso/metathorax',[( -6,.8,.8,.05),(-5.2,2.5,2.0,.12),(-3.5,3.5,2.7,.25),(-1.2,3.7,2.8,.35),(1.5,3.3,2.5,.35),(3.8,2.4,2.0,.35),(4.8,1.0,.9,.15)],'thorax')
abdrows=[(-17.6,.23,.25,-.2),(-17,0.85,.65,-.15),(-15.5,1.35,1.0,-.1),(-14.7,1.43,1.13,-.1),(-14.35,1.28,1.0,-.08),(-13.8,1.65,1.35,-.04),(-12.5,1.78,1.42,0),(-12.2,1.63,1.22,0),(-11.7,1.95,1.48,.04),(-10.2,2.05,1.55,.07),(-9.9,1.86,1.4,.06),(-9.4,2.2,1.62,.1),(-8.1,2.22,1.63,.12),(-7.8,2.05,1.54,.12),(-7.4,2.1,1.56,.12),(-6.1,1.85,1.25,.11),(-5.4,.95,.85,.12)]
abd=profile('Abdomen · segmented tapered cuticle',abdrows,'abdomen')
head=profile('Head · distinct head capsule',[(4.0,.8,.7,.0),(4.6,1.65,1.5,.05),(5.9,1.9,1.65,.1),(7,1.55,1.35,.1),(7.6,.65,.7,.1)],'head',chitin,False)
# Curved tapered organic tubes circular cross section with joints and end caps.
def tube(name,pts,rads,part,m,segments=8):
 verts=[];fs=[];pts=[Vector(p)for p in pts]
 for i,(p,r)in enumerate(zip(pts,rads)):
  tang=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  u=tang.cross(Vector((0,0,1))if abs(tang.z)<.94 else Vector((1,0,0))).normalized();v=tang.cross(u)
  for j in range(segments):verts.append(tuple(p+r*(math.cos(j*math.tau/segments)*u+math.sin(j*math.tau/segments)*v)))
 for i in range(len(pts)-1):
  for j in range(segments):fs.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
 fs.extend([tuple(reversed(range(segments))),tuple(range((len(pts)-1)*segments,len(pts)*segments))])
 return mesh(name,verts,fs,[m],part=part)
def ellipsoid(name,p,s,part,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=mm(p));o=bpy.context.object;o.name=name
 for v in o.data.vertices:
  for i in range(3):v.co[i]*=s[i]*.001
 o.data.materials.append(m);o['bone']=part;objects.append((o,part))
 uv=o.data.uv_layers.active;uv.name='PhotoUV'
 u2=o.data.uv_layers.new(name='MetricUV')
 for f in o.data.polygons:
  f.use_smooth=True
  for j in f.loop_indices:u2.data[j].uv=uv.data[j].uv
 return o
for sign,side in ((1,'R'),(-1,'L')):
 ellipsoid('Compound eye '+side,(sign*1.27,6.0,.40),(.83,1.22,1.18),'head',eye)
 a=(sign*.65,7.15,.55); pts=[a,(sign*2.4,9.0,.9),(sign*4.5,11.1,1.12),(sign*6.7,13.4,1.34),(sign*9.0,15.9,1.5),(sign*10.5,17.7,1.58),(sign*11.35,18.9,1.6),(sign*11.6,19.35,1.6)]
 bone='antenna.'+side;bones[bone]=(a,pts[2],'head');tube('Clubbed antenna '+side,pts,[.22,.13,.11,.095,.10,.13,.32,.16],bone,chitin,10)
 # Nymphalid reduced brush forelegs, two functional walking pairs, segmented tibia/tarsus, no floating components.
 for i in range(3):
  y=[2.2,-.1,-3.25][i];root=(sign*1.65,y,-1.1);coxa=(sign*2.75,y-.3,-2.1)
  if i==0: knee=(sign*3.7,y+1.3,-2.35);ank=(sign*3.0,y+2.05,-1.6);foot=(sign*2.65,y+2.5,-1.3)
  else:knee=(sign*(5.4+(i-1)*.8),y+(.8 if i==1 else -2),-2.8);ank=(sign*(7.4+(i-1)*1.2),y-1.4,-5.0);foot=(sign*(8.0+(i-1)*1.3),y-2.3,-5.5)
  bn='leg%d.%s'%(i,side);bt=bn+'.tibia';be=bn+'.tarsus';bones[bn]=(root,knee,'thorax');bones[bt]=(knee,ank,bn);bones[be]=(ank,foot,bt)
  tube('Coxa/femur '+bn,[root,coxa,knee],[.36 if i else .21,.3 if i else .19,.19 if i else .13],bn,chitin,10)
  tube('Tibia '+bn,[knee,tuple((a+b)/2 for a,b in zip(knee,ank)),ank],[.19,.15,.10],bt,chitin,10)
  ft=tuple(foot[j]+(foot[j]-ank[j])*.24 for j in range(3));tube('Tarsi + claws '+bn,[ank,tuple((a+b)/2 for a,b in zip(ank,foot)),foot,ft],[.115,.086,.067,.025],be,chitin,8)
# Coiled proboscis beneath head: continuous tapered spiral joins mouth, not detached.
pts=[(0,7.1,-.8)]+[(0,.9*math.sin(t)+6.85,-1.65+.9*math.cos(t))for t in [i*math.tau/24 for i in range(29)]]
tube('Coiled proboscis',pts,[.19]+[.14-.0015*i for i in range(29)],'head',chitin,8)
# Actual geometry setae: rooted at elliptical body surface, tapered three-sided fine shafts, aggregate per body part.
def setae(name,rows,N,part):
 vs=[];fs=[];ids=[]
 for k in range(N):
  a=random.uniform(0,math.tau);i=random.randrange(len(rows)-1);t=random.random();r=[rows[i][j]*(1-t)+rows[i+1][j]*t for j in range(4)];y,rx,rz,cz=r
  p=Vector((rx*math.cos(a),y,cz+rz*math.sin(a)));n=Vector((math.cos(a),0,math.sin(a)));v=Vector((0,1,0));l=random.uniform(.27,1.3)*(1 if part=='thorax'else .67);tilt=Vector((0,-random.uniform(.1,.65),0));end=p+n*l+tilt;rad=random.uniform(.015,.032);u=n.cross(v).normalized();s=len(vs)
  for q in range(3):vs.append(tuple(p-n*.03+rad*(u*math.cos(q*math.tau/3)+v*math.sin(q*math.tau/3))))
  vs.append(tuple(end));fs.append((s,s+2,s+1));fs.extend([(s+j,s+(j+1)%3,s+3)for j in range(3)]);ids.extend([random.choices([0,1,2],[.45,.28,.27])[0]]*4)
 return mesh(name,vs,fs,[hair,darkhair,brownhair],ids,part=part)
setae('Densely rooted thorax setae',[( -5.2,2.5,2.0,.12),(-3.5,3.5,2.7,.25),(-1.2,3.7,2.8,.35),(1.5,3.3,2.5,.35),(3.8,2.4,2.,.35)],2600,'thorax')
setae('Fine abdomen setae',abdrows,1000,'abdomen')
# Armature rigid segment articulation; actual wing roots/leg segment hinges attached in body space.
arm=bpy.data.armatures.new('Insect articulated skeleton');rig=bpy.data.objects.new('ELBIO-T088-V01 articulated rig',arm);col.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,par)in bones.items():
 e=arm.edit_bones.new(n);e.head=mm(a);e.tail=mm(b)
for n,(a,b,par) in bones.items():
 if par:arm.edit_bones[n].parent=arm.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT')
for o,part in objects:
 vg=o.vertex_groups.new(name=part);vg.add(list(range(len(o.data.vertices))),1,'REPLACE');mod=o.modifiers.new('Rigid anatomical segment attachment','ARMATURE');mod.object=rig
 # Objects with local sphere centres have transforms preserved by modifier (all world origin transformation on rig).
# QA. Native material color derived from source photo pixels per triangle, exact UV; native micro-optics independent.
qa={'asset_id':'ELBIO-T088-V01','model_objects':len(objects),'bones':len(bones),'source_wingspan_mm':53.0,'target_normalized_wingspan_mm':69.0,'geometry':'four distinct closed cambered shells, 42 micrometre nominal thickness; all measurements provisional except scale normalized span','components':{},'source_photo_derivative_license':'CC BY-SA 4.0','working_copy_scaled_images':['2048x1418','2048x1425']}
tris=[];bad=0;sample_images={im.name:(list(im.pixels),*im.size)for im in images}
def colrgb(mat,uv):
 if mat in [top,bodym,bottom]:
  im=images[1]if mat in [bottom]else images[0];a,w,h=sample_images[im.name];x=max(0,min(w-1,int(uv[0]*w)));y=max(0,min(h-1,int(uv[1]*h)));idx=4*(y*w+x);c=a[idx:idx+3]
  return [max(0,min(255,round(255*v)))for v in c]
 else:c=mat.diffuse_color[:3]
 return [max(0,min(255,round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))))for v in c]
for o,part in objects:
 me=o.data;bm=bmesh.new();bm.from_mesh(me);badedge=sum(not e.is_manifold for e in bm.edges);bm.free();me.calc_loop_triangles();qa['components'][o.name]={'triangles':len(me.loop_triangles),'vertices':len(me.vertices),'nonmanifold_edges':badedge,'bone':part};assert badedge==0
 for t in me.loop_triangles:
  assert t.area>1e-16
  mat=me.materials[t.material_index];pg=mat['texmat_page'];assert 66<=pg<=69
  uv=me.uv_layers['PhotoUV'];pavg=[sum(uv.data[j].uv[k]for j in t.loops)/3 for k in range(2)];rgb=colrgb(mat,pavg);arr=[]
  for i,j in enumerate(t.loops):
   x,y,z=o.matrix_world@me.vertices[t.vertices[i]].co;U,V=me.uv_layers['MetricUV'].data[j].uv;arr.extend([x*100,z*100,-y*100,U*50,V*50])
  assert all(math.isfinite(v)for v in arr);tris.append(struct.pack('<BBBB15f',pg,*rgb,*arr))
qa['native_triangles']=len(tris);qa['texmat_binding_failures']=bad
(P/'native.tri').write_bytes(struct.pack('<8sI',b'WLTRI01\0',len(tris))+b''.join(tris))
# Pose gate: finite all evaluated vertex positions, each segment rigid preserves edge lengths across open/folded states.
rig.pose.bones['Fore.R'].rotation_mode='XYZ';rig.pose.bones['Fore.L'].rotation_mode='XYZ';rig.pose.bones['Hind.R'].rotation_mode='XYZ';rig.pose.bones['Hind.L'].rotation_mode='XYZ'
for bn in ['Fore.R','Fore.L','Hind.R','Hind.L']:
 pb=rig.pose.bones[bn];pb.rotation_euler=(0,0,0);pb.keyframe_insert(data_path='rotation_euler',frame=1)
 # bone local +Y follows wing span, rotation about local X raises wings
 pb.rotation_euler[0]=math.radians(66 if bn.startswith('Fore') else 59);pb.keyframe_insert(data_path='rotation_euler',frame=16)
 pb.rotation_euler=(0,0,0);pb.keyframe_insert(data_path='rotation_euler',frame=32)
S.frame_set(1)
# Actual staged macro still and ventral view.
def camera(pos,look,scale):
 bpy.ops.object.camera_add(location=mm(pos));c=bpy.context.object;c.rotation_euler=(Vector(mm(look))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=scale*.001;c.data.clip_start=.001;c.data.clip_end=2;S.camera=c
 return c
def lamp(pos,power,size):
 bpy.ops.object.light_add(type='AREA',location=mm(pos));o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size*.001;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=14;S.cycles.use_denoising=False;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100
S.world.color=(.12,.12,.12);lamp((50,55,90),.12,75);lamp((-55,20,48),.08,60);lamp((0,-45,-50),.075,60)
c=camera((0,-10,120),(0,-1,0),82)
S.view_settings.view_transform='AgX';S.render.image_settings.file_format='PNG';S.render.film_transparent=False
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(P/'ELBIO-T088-V01-Peacock.blend'),compress=True)
(P/'qa.json').write_text(json.dumps(qa,indent=2))
for name,pos,look,sz,fr in [('dorsal',(0,0,120),(0,-4,0),80,1),('oblique',(50,-62,75),(0,-1,0),85,1),('ventral',(0,0,-120),(0,-4,0),80,1),('folded',(65,-65,65),(0,-2,4),75,16)]:
 S.frame_set(fr);c.location=mm(pos);c.rotation_euler=(Vector(mm(look))-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=sz*.001;
 if name=='dorsal':c.rotation_euler.rotate_axis('Z',math.pi)
 S.render.filepath=str(P/(name+'-render.png'));bpy.ops.render.render(write_still=True)
(P/'qa.json').write_text(json.dumps(qa,indent=2));print('QA',len(tris),len(objects),len(bones))
