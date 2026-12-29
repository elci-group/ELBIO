import bpy,bmesh,math,random,collections,json,struct,sys,os,hashlib
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from pathlib import Path
P=Path(__file__).parent;T=json.load(open(P/'trace.json'));random.seed(8601)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
col=bpy.data.collections.get('Collection');col.name='ELBIO-T086-V01 · Libellula depressa adult male · CC BY-SA4.0 HOLD'
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='MILLIMETERS';S['asset_ID']='ELBIO-T086-V01';S['provenance']='Charles J. Sharp, paired live adult male dorsum and head-on 13 June 2021, Wolvercote Lakes; CC BY-SA 4.0. Derived authored 3D reconstruction, not scan.'
# Colour and fine optical surface texture from actual licensed anatomy photo only on dorsal body, not transparent wings.
im=bpy.data.images.load(str(P/'dorsal-body-source.png'));im.pack()
def mat(name,page,rgb,rough=.6,image=False,trans=0,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1);m['texmat_page']=page;m['role']=name;m['roughness_assumed']=rough
 n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get('Principled BSDF');pr.inputs['Base Color'].default_value=m.diffuse_color;pr.inputs['Roughness'].default_value=rough;pr.inputs['Metallic'].default_value=metal
 if image:
  tex=n.new('ShaderNodeTexImage');tex.image=im;uv=n.new('ShaderNodeUVMap');uv.uv_map='PhotoUV';l.new(uv.outputs[0],tex.inputs['Vector']);l.new(tex.outputs['Color'],pr.inputs['Base Color'])
 if trans:
  pr.inputs['Transmission Weight'].default_value=trans;pr.inputs['IOR'].default_value=1.40;m['native_transmission_unqualified']=True;m['membrane_thickness_mm_assumed']=.022
 return m
mem=mat('Clear membranous wing cuticle',66,(.90,.93,.91),.045,trans=.99)
vein=mat('Dark wing veins',67,(.025,.016,.010),.46);major=mat('Brown longitudinal veins',67,(.076,.037,.018),.43)
patch=mat('Basal dark brown wing pigment',67,(.035,.014,.007),.42);stigma=mat('Dark pterostigma',67,(.012,.009,.005),.52)
cut=mat('Dark thorax cuticle',68,(.045,.025,.012),.46);gold=mat('Ochre thoracic side cuticle',68,(.23,.113,.027),.58)
dorsal=mat('Photographed dorsal chitin and pruinosity',69,(.18,.22,.25),.69,image=True)
blue=mat('Abdominal blue pruinescence modeled sides',69,(.22,.33,.40),.76);black=mat('Abdominal segment junctions',68,(.026,.020,.017),.55);yellow=mat('Lateral pale yellow spots',68,(.39,.28,.05),.62)
eyes=mat('Compound eye dark russet cuticle',70,(.075,.020,.010),.42);eyeDark=mat('Compound eye dorsal deep brown',70,(.033,.011,.006),.46);mouth=mat('Frons and mouthparts',68,(.19,.081,.016),.45);fur=mat('Ochre fine setae',71,(.28,.14,.035),.86);furP=mat('Pale shoulder setae',71,(.57,.51,.37),.84);furD=mat('Dark temple and abdomen setae',71,(.039,.02,.01),.86)
# Fine texture on optical eye using tiny Voronoi bump, not true facet metrology.
for m in (eyes,eyeDark):
 n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get('Principled BSDF');v=n.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=55;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=.000005;l.new(v.outputs['Distance'],b.inputs['Height']);l.new(b.outputs['Normal'],pr.inputs['Normal'])
for m in (blue,gold,dorsal):
 n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get('Principled BSDF');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=95;tex.inputs['Detail'].default_value=3;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=.000012;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],pr.inputs['Normal'])
def mm(v):return tuple(x*.001 for x in v)
scale=44./398.;CX=497.;CY=194.
def sourcexy(x,y):return ((x-CX)*scale,(CY-y)*scale)
bones={};objects=[]
def make(name,verts,faces,mats,indices=None,uvs=None,part='thorax',smooth=True):
 me=bpy.data.meshes.new(name);me.from_pydata([mm(v)for v in verts],[],faces);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);objects.append((o,part))
 for m in mats:me.materials.append(m)
 for p in me.polygons:p.material_index=indices[p.index]if indices else 0;p.use_smooth=smooth
 uv=me.uv_layers.new(name='PhotoUV')
 for f in me.polygons:
  for k,j in enumerate(f.loop_indices):
   i=me.loops[j].vertex_index;v=verts[i];u=(v[0]/scale+CX)/1000;w=1-(CY-v[1]/scale)/(2129/4107*1000)
   uv.data[j].uv=uvs[f.index][k]if uvs else (u,w)
 uv2=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  a=max(range(3),key=lambda i:abs(f.normal[i]));d=[i for i in range(3)if i!=a]
  for j in f.loop_indices:
   v=verts[me.loops[j].vertex_index];uv2.data[j].uv=(v[d[0]]*.001,v[d[1]]*.001)
 # recalc orient, keep UVs. Geometry components each closed.
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o['bone']=part;return o
# Four independent heterogeneous wing outlines/veins from photo, with inferred camber/droop from second view.
roots={'fore.L':(475,156),'fore.R':(521,158),'hind.L':(469,208),'hind.R':(525,208)}
def wingpoint(k,x,y,offset=0):
 X,Y=sourcexy(x,y);xr,yr=sourcexy(*roots[k]);fraction=min(1,abs(X-xr)/35)
 # gentle camber with measured-looking non-flat form; actual z measured only qualitatively in head-on second photo.
 h=(1.15 if k.startswith('fore')else .68)+(.24*math.sin(fraction*math.pi))-(1.9 if k.startswith('fore')else 4.2)*fraction
 # wing cross-sectional corrugation modeled with low amplitude
 h+=.019*math.sin((Y-yr)*math.pi/1.25)*math.sin(fraction*math.pi)
 return (X,Y,h+offset)
def subdiv(polyN,depth):
 polyN=list(polyN)
 # Tessellators can produce T-junctions with redundant collinear contour landmarks; simplify exact collinear triples only.
 changed=True
 while changed:
  changed=False
  for i in range(len(polyN)):
   a,b,c=polyN[(i-1)%len(polyN)],polyN[i],polyN[(i+1)%len(polyN)]
   if (b[0]-a[0])*(c[1]-b[1])==(b[1]-a[1])*(c[0]-b[0]):
    del polyN[i];changed=True;break
 pp=[Vector((x,y,0))for x,y in polyN];tv=tessellate_polygon([pp])
 coords=[];faces=[];lookup={}
 def index(p):
  key=tuple(p)
  if key not in lookup:lookup[key]=len(coords);coords.append(key)
  return lookup[key]
 def avg(a,b):return tuple((x+y)*.5 for x,y in zip(a,b))
 def cut(a,b,c,d):
  if not d:
   p=(index(a),index(b),index(c))
   if len(set(p))==3:faces.append(p)
   return
  ab=avg(a,b);bc=avg(b,c);ca=avg(c,a)
  for z in ((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)):cut(*z,d-1)
 for a,b,c in tv:cut(tuple(polyN[a]),tuple(polyN[b]),tuple(polyN[c]),depth)
 return coords,faces
def shell(k,name,poly,material,depth=3,zoff=0,thick=.022):
 coords,fac=subdiv(poly,depth);n=len(coords);verts=[wingpoint(k,*q,zoff+d)for d in (thick/2,-thick/2)for q in coords];fs=[]
 edges=collections.Counter()
 for f in fac:
  fs.append(f);fs.append(tuple(i+n for i in f[::-1]))
  for a,b in zip(f,(f[1],f[2],f[0])):edges[tuple(sorted((a,b)))]+=1
 for (a,b),c in edges.items():
  if c==1:fs.append((a,b,b+n,a+n))
 return make(name,verts,fs,[material],part=k)
def tube_array(verts,faces,mi,pts,rads,material_index=0,N=6):
 pts=[Vector(p)for p in pts]
 # suppress coincident nodes from image graph or closing duplicate
 filtered=[(pts[0],rads[0])]
 for p,r in zip(pts[1:],rads[1:]):
  if (p-filtered[-1][0]).length>1e-7:filtered.append((p,r))
 if len(filtered)<2:return False
 pts,rads=zip(*filtered);base=len(verts)
 for i,(p,r)in enumerate(zip(pts,rads)):
  if i==0:t=(pts[1]-p).normalized()
  elif i==len(pts)-1:t=(p-pts[i-1]).normalized()
  else:
   t=((p-pts[i-1]).normalized()+(pts[i+1]-p).normalized()).normalized()
   if t.length<.2:t=(p-pts[i-1]).normalized()
  u=t.cross(Vector((0,0,1))if abs(t.z)<.95 else Vector((1,0,0))).normalized();v=t.cross(u)
  for j in range(N):verts.append(tuple(p+r*(math.cos(j*math.tau/N)*u+math.sin(j*math.tau/N)*v)))
 for i in range(len(pts)-1):
  for j in range(N):
   a=base+i*N+j;b=base+i*N+(j+1)%N;faces.append((a,b,b+N,a+N));mi.append(material_index)
 faces.extend([tuple(base+j for j in reversed(range(N))),tuple(base+j for j in range((len(pts)-1)*N,len(pts)*N))]);mi.extend([material_index]*2);return True
for k,poly in T['manual_polygons'].items():
 xr,yr=sourcexy(*roots[k]);root=wingpoint(k,*roots[k]);sign=1 if k.endswith('R')else -1;bones[k]=(root,(xr+sign*18,yr,root[2]),'thorax')
 shell(k,k+' transparent cambered membrane',poly,mem,depth=3)
 for i,poly2 in enumerate(T['manual_pigment_patches'][k]):shell(k,k+(' basal pigment patch'if i==0 else ' pterostigma'),poly2,patch if i==0 else stigma,depth=2,zoff=.015,thick=.016)
 vs=[];fs=[];mi=[];records=[]
 for q in T['wing_paths'][k]:
  # Trace positions carry real source morphology, thickness inferred from native visual scale.
  r=.022 if len(q)<5 else .032
  path=[wingpoint(k,*p,.006)for p in q]
  if tube_array(vs,fs,mi,path,[r]*len(path),0):records.append(1)
 # Physical primary border vein and authored basal orange longitudinal continuity.
 border=poly+[poly[0]]
 tube_array(vs,fs,mi,[wingpoint(k,*p,.006)for p in border],[.040]*len(border),0)
 dests=([T['manual_pigment_patches'][k][0][2],T['manual_pigment_patches'][k][0][4],T['manual_pigment_patches'][k][0][-2]])
 for ii,(x,y)in enumerate(dests):
  a,b=roots[k];q=[(a,b),(a+(x-a)*.45,b+(y-b)*.45-1.5),(x,y)]
  tube_array(vs,fs,mi,[wingpoint(k,*p,.027)for p in q],[.036,.028,.018],1)
 o=make(k+' photo-derived venation network',vs,fs,[vein,major],mi,part=k);o['extracted_path_count']=len(records);o['trace_origin']='CC BY-SA4.0 Charles J Sharp dorsal photo contrast skeleton; approximate ridge extraction and 3D lift'
# Head, thorax & abdominal profiles: body y from image endpoints and measured body length constraint.
bones['thorax']=((0,0,0),(0,7,0),None);bones['head']=((0,7.2,.1),(0,12,.1),'thorax')
def profile(name,rows,part,mats,mode='photo'):
 # elliptical sections preserving longitudinal physical body shape; rows (photo Y,half-width mm,half-depth,centreZ), y descending because head toward +Y.
 n=40;vs=[];fs=[];mi=[];uv=[]
 for py,rx,rz,cz in rows:
  Y=sourcexy(CX,py)[1]
  for i in range(n):
   a=i*math.tau/n;vs.append((rx*math.cos(a),Y,cz+rz*math.sin(a)))
 for j in range(len(rows)-1):
  for i in range(n):
   k=(i+1)%n;fs.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i));a=(i+.5)*math.tau/n
   if mode=='photo':mi.append(0 if math.sin(a)>.23 else 1)
   elif mode=='abdom':mi.append(0 if math.sin(a)>.38 else (2 if abs(math.cos(a))>.87 and math.sin(a)>-.2 else 1))
   else:mi.append(0)
 fs.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))]);mi.extend([1 if len(mats)>1 else 0]*2)
 return make(name,vs,fs,mats,mi,part=part)
thorrows=[(125,.9,.70,.1),(132,2.8,2.15,.15),(144,3.4,2.6,.1),(158,3.6,2.65,.06),(171,3.4,2.5,-.08),(187,3.6,2.6,-.25),(204,3.4,2.4,-.3),(221,3.2,2.27,-.25),(240,2.9,1.88,-.15),(250,2.15,1.4,-.1)]
profile('Thoracic shell • oblique wing/leg attachment',thorrows,'thorax',[dorsal,gold])
headrows=[(78,.3,.4,.1),(84,2.3,1.2,.45),(93,3.2,1.95,.65),(106,3.5,2.0,.7),(116,2.75,1.75,.5),(125,1.4,1.05,.1),(132,.6,.6,.0)]
profile('Head capsule / frons',headrows,'head',[dorsal,mouth])
# Two organic elliptical compound-eye lobes merging at medial seam; shape from actual paired head-on reference.
def eye_lobe(side):
 sign=1 if side=='R'else -1
 vs=[];fs=[];mi=[];lat=24;lon=36
 centre=Vector((sign*1.6,sourcexy(CX,97)[1],.85))
 # rings from top pole to bottom pole; not independent round cartoon balls.
 vs.append(tuple(centre+Vector((0,0,1.58))))
 for i in range(1,lat):
  t=math.pi*i/lat
  for j in range(lon):
   a=j*math.tau/lon;xx=1.95*math.sin(t)*math.cos(a);yy=2.05*math.sin(t)*math.sin(a);zz=1.58*math.cos(t)
   x=centre.x+xx
   # Eyes abut at medial seam, no intersecting centre beyond ±.05mm.
   x=sign*max(.035,sign*x)
   vs.append((x,centre.y+yy,centre.z+zz))
 end=len(vs);vs.append(tuple(centre+Vector((0,0,-1.58))))
 for j in range(lon):fs.append((0,1+j,1+(j+1)%lon));mi.append(1)
 for k in range(lat-2):
  for j in range(lon):
   a=1+k*lon+j;b=1+k*lon+(j+1)%lon;fs.append((a,b,b+lon,a+lon));mi.append(1 if k<lat//3 else 0)
 for j in range(lon):a=1+(lat-2)*lon+j;b=1+(lat-2)*lon+(j+1)%lon;fs.append((a,end,b));mi.append(0)
 return make('Compound eye '+side,vs,fs,[eyes,eyeDark],mi,part='head')
for side in ('L','R'):eye_lobe(side)
# Ten abdominal annuli (articulated). Skin profile widths based on observed dorsal source body contour; shallow broad/flattened.
segments=[(246,257,2.3,2.8),(257,282,2.8,3.25),(282,312,3.25,3.78),(312,344,3.78,3.87),(344,376,3.87,3.65),(376,407,3.65,3.15),(407,431,3.15,2.48),(431,449,2.48,1.62),(449,462,1.62,.95),(462,471,.95,.48)]
for i,(p0,p1,w0,w1)in enumerate(segments,1):
 y0=sourcexy(CX,p0)[1];y1=sourcexy(CX,p1)[1];bn='abdomen.S%02d'%i;bones[bn]=((0,y0,-.1),(0,y1,-.1),'thorax'if i==1 else 'abdomen.S%02d'%(i-1))
 depth=lambda w:max(.40,w*.44)
 mid=(p0+p1)*.5;w=(w0+w1)*.5
 rows=[(p0-.12,w0*.90,depth(w0)*.9,-.1),(p0+.5,w0,depth(w0),-.1),(mid,w*1.025,depth(w)*1.04,-.12),(p1-.38,w1,depth(w1),-.15),(p1+.12,w1*.90,depth(w1)*.9,-.15)]
 profile('Abdominal tergite S%02d'%i,rows,bn,[dorsal,blue,yellow],mode='abdom')
 # Narrow black membrane joint under adjacent annuli; actual source segmentation prominent.
 if i<10:
  profile('Intersegmental dark membrane S%02d'%i,[(p1-.55,w1*.94,depth(w1)*.94,-.15),(p1+.52,w1*.94,depth(w1)*.94,-.15)],bn,[black],mode='solid')
# real sex-specific male terminal appendages and short antennae. Six raptorial spiny legs, repeated articular skeleton but variable segment dimensions.
def tube(name,pts,rads,part,m,N=8):
 vs=[];fs=[];mi=[];assert tube_array(vs,fs,mi,pts,rads,0,N);return make(name,vs,fs,[m],mi,part=part)
for sign,side in ((1,'R'),(-1,'L')):
 Y=sourcexy(CX,469)[1];tube('Terminal appendage '+side,[(sign*.30,Y,-.1),(sign*.37,Y-.65,-.08),(sign*.22,Y-1.1,-.07)],[.22,.16,.045],'abdomen.S10',black,8)
 a=(sign*1.1,sourcexy(CX,84)[1],1.4);tube('Short antenna '+side,[a,(sign*1.20,a[1]+.78,1.7),(sign*1.31,a[1]+1.5,1.85)],[.13,.075,.025],'head',cut,8)
 for i in range(3):
  y=[4.3,1.7,-1.25][i];root=(sign*1.7,y,-1.45);coxa=(sign*2.4,y+.65,-2.15);knee=(sign*(4.4+i*.65),y+2.6,-3.35-.3*i);ank=(sign*(3.8+i*.72),y+4.5,-6.0-.35*i);foot=(sign*(2.7+i*.8),y+5.65,-6.6-.4*i)
  bn='leg%d.%s'%(i+1,side);bt=bn+'.tibia';be=bn+'.tarsus';bones[bn]=(root,knee,'thorax');bones[bt]=(knee,ank,bn);bones[be]=(ank,foot,bt)
  tube('Coxa/femur '+bn,[root,coxa,knee],[.42,.30,.20],bn,cut,10);tube('Tibia '+bn,[knee,tuple((a+b)*.5 for a,b in zip(knee,ank)),ank],[.21,.16,.12],bt,cut,10)
  tube('Tarsi and paired grip claw '+bn,[ank,tuple((a+b)*.5 for a,b in zip(ank,foot)),foot],[.115,.083,.045],be,cut,8)
  # actual predatory odonate leg spines in forward-facing rows, attached to femur/tibia.
  for label,A,B,bone in [('femur',coxa,knee,bn),('tibia',knee,ank,bt)]:
   vs=[];fs=[];mi=[];a=Vector(A);b=Vector(B)
   for j in range(1,7):
    t=j/7;pt=a.lerp(b,t);d=(b-a).normalized();u=Vector((sign*.14,.23,-.08));p0=pt+u;p1=p0+Vector((-sign*.17,.25,-.30))*(1-.4*t)
    tube_array(vs,fs,mi,[p0,p1],[.045,.008],0,5)
   make('Leg spine row '+label+' '+bn,vs,fs,[cut],mi,part=bone)
# Fine rooted setae at variable positions, avoiding exaggerated plush fur.
def hairs(name,rows,N,part,mats):
 vs=[];fs=[];mi=[]
 for k in range(N):
  i=random.randrange(len(rows)-1);t=random.random();py,rx,rz,cz=[rows[i][j]*(1-t)+rows[i+1][j]*t for j in range(4)];a=random.uniform(0,math.tau);Y=sourcexy(CX,py)[1];p=Vector((rx*math.cos(a),Y,cz+rz*math.sin(a)));n=Vector((math.cos(a),0,math.sin(a)));v=Vector((0,1,0));u=n.cross(v).normalized();L=random.uniform(.14,.61);end=p+n*L+Vector((0,-.12,0));rad=random.uniform(.008,.022);b=len(vs)
  for j in range(3):vs.append(tuple(p-n*.018+rad*(u*math.cos(j*math.tau/3)+v*math.sin(j*math.tau/3))))
  vs.append(tuple(end));fs.extend([(b,b+2,b+1)]+[(b+j,b+(j+1)%3,b+3)for j in range(3)]);mi.extend([random.randrange(len(mats))]*4)
 return make(name,vs,fs,mats,mi,part=part)
hairs('Thoracic shoulder and lateral setae',thorrows,1300,'thorax',[fur,furP,furD])
# Articulate all anatomy, wings independently in actual wing span direction. No claim calibrated live flight.
arm=bpy.data.armatures.new('Odonata articulated skeleton');rig=bpy.data.objects.new('ELBIO-T086-V01 articulated rig',arm);col.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,par)in bones.items():e=arm.edit_bones.new(n);e.head=mm(a);e.tail=mm(b)
for n,(a,b,par)in bones.items():
 if par:arm.edit_bones[n].parent=arm.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT')
for o,bn in objects:
 vg=o.vertex_groups.new(name=bn);vg.add(list(range(len(o.data.vertices))),1,'REPLACE');mo=o.modifiers.new('Rigid segment attachment','ARMATURE');mo.object=rig
for bn in roots:
 pb=rig.pose.bones[bn];pb.rotation_mode='XYZ'
 for frame,ang in [(1,0),(8,40 if bn.startswith('fore')else 31),(16,-28 if bn.startswith('fore')else -37),(24,0)]:
  pb.rotation_euler=(math.radians(ang),0,0);pb.keyframe_insert(data_path='rotation_euler',frame=frame)
S.frame_set(1)
# All mesh/UV proof, native opaque subpass excludes clear membrane (current CPU probe not qualified for membrane transmission).
qa={'asset_id':'ELBIO-T086-V01','meshes':len(objects),'bones':len(bones),'wing_trace_stats':T['stats'],'nominal_body_length_mm':44,'source':'paired licensed actual live photos, no 3d scan','membrane_thickness_assumption_mm':.022,'components':{},'all_face_texmat':True,'native_scope':'opaque geometry including photo-derived veins, body, basal paint; clear membrane withheld from old opaque renderer'}
tris=[];native_materials=collections.Counter();alltris=0;skipped=0;teximg=list(im.pixels);W,H=im.size
def rgb(mat,uv):
 if mat==dorsal:
  x=max(0,min(W-1,int(uv[0]*W)));y=max(0,min(H-1,int(uv[1]*H)));k=4*(y*W+x);return [max(0,min(255,round(255*v)))for v in teximg[k:k+3]]
 return [max(0,min(255,round(255*(12.92*v if v<.0031308 else 1.055*v**(1/2.4)-.055))))for v in mat.diffuse_color[:3]]
for o,bn in objects:
 me=o.data;bm=bmesh.new();bm.from_mesh(me);bad=sum(not e.is_manifold for e in bm.edges);bm.free();assert bad==0,(o.name,bad)
 me.calc_loop_triangles();alltris+=len(me.loop_triangles);qa['components'][o.name]={'triangles':len(me.loop_triangles),'vertices':len(me.vertices),'parent_bone':bn,'nonmanifold_edges':bad}
 for t in me.loop_triangles:
  mat=me.materials[t.material_index];pg=mat['texmat_page'];assert t.area>1e-17 and 66<=pg<=71,(o.name,t.area)
  uv=me.uv_layers['PhotoUV'];uv2=me.uv_layers['MetricUV'];pp=[sum(uv.data[j].uv[k]for j in t.loops)/3 for k in range(2)];colr=rgb(mat,pp);arr=[]
  for i,j in enumerate(t.loops):
   x,y,z=o.matrix_world@me.vertices[t.vertices[i]].co;U,V=uv2.data[j].uv;arr.extend([x*100,z*100,-y*100,U*50,V*50])
  assert all(math.isfinite(v)for v in arr)
  if mat==mem:skipped+=1;continue
  tris.append(struct.pack('<BBBB15f',pg,*colr,*arr));native_materials[pg]+=1
qa.update(all_triangles=alltris,native_triangles=len(tris),native_membrane_held_triangles=skipped,native_material_counts=dict(native_materials),texmat_binding_failures=0)
(P/'native.tri').write_bytes(struct.pack('<8sI',b'WLTRI01\0',len(tris))+b''.join(tris));(P/'qa.json').write_text(json.dumps(qa,indent=2))
# True rendered view with clear membrane, no photo background. Cameras and lights metre-scale.
def lamp(pos,power,size):
 bpy.ops.object.light_add(type='AREA',location=mm(pos));o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size*.001;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=28;S.cycles.use_denoising=False;S.cycles.max_bounces=8;S.cycles.transmission_bounces=6;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=1500;S.render.resolution_y=1000;S.render.resolution_percentage=100;S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.44,.50,.45,1);bg.inputs['Strength'].default_value=.55;S.render.image_settings.file_format='PNG';S.view_settings.view_transform='AgX'
lamp((40,30,78),.075,95);lamp((-55,30,32),.045,100);lamp((0,-40,-50),.025,100)
bpy.ops.object.camera_add(location=mm((0,0,120)));c=bpy.context.object;S.camera=c;c.data.type='ORTHO';c.data.ortho_scale=.091;c.data.clip_start=.0001;c.data.clip_end=2;c.rotation_euler=(Vector(mm((0,-4,0)))-c.location).to_track_quat('-Z','Y').to_euler()
# Save editable model plus all PBR textures packed.
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(P/'ELBIO-T086-V01-Chaser.blend'),compress=True)
for name,pos,look,scale0,frame in [('dorsal',(0,0,120),(0,-4,0),94,1),('oblique',(60,-68,82),(0,-4,0),94,1),('head-on',(12,95,21),(0,4,-.9),90,1),('wing-up',(65,-60,82),(0,-2,3),93,8)]:
 S.frame_set(frame);c.location=mm(pos);c.rotation_euler=(Vector(mm(look))-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale0*.001
 if name=='dorsal':c.rotation_euler.rotate_axis('Z',math.pi)
 S.render.filepath=str(P/(name+'-render.png'));bpy.ops.render.render(write_still=True)
print('QA',qa['all_triangles'],len(objects),len(bones),len(tris))
