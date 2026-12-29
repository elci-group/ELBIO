"""Original live-reference and juvenile-biometric based editable modelling. Photo-derived atlas CC BY-SA4.0, not a scan."""
import bpy,bmesh,math,json,hashlib,struct,numpy as np,sys
from pathlib import Path
from mathutils import Vector
from collections import defaultdict,Counter
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from profile import S,OX,OZ
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
asset=bpy.data.collections.new('FAUNA | Gallinula chloropus | juvenile V02');s.collection.children.link(asset);studio=bpy.data.collections.new('Preview lighting only');s.collection.children.link(studio)
meta=json.loads((P/'juvenile-texmat.json').read_text())['pages'];ps=np.load(P/'profile-samples.npz');xs=ps['x'];xworld=(xs-OX)*S
def lin(c):c=c/255.;return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def uvbody(px,theta):return ((px-xs[0])/(xs[-1]-xs[0]),theta/(2*math.pi))
def profile(px):
 px=float(np.clip(px,xs[0],xs[-1]));return [float(np.interp(px,xs,ps[k])) for k in ('top','bottom','width')]
def surface(px,theta,raise_by=0):
 top,bot,w=profile(px);zc=(OZ-(top+bot)/2)*S;h=(bot-top)*S/2
 side=w*math.sin(theta)*(1-.035*math.cos(theta))
 p=Vector(((px-OX)*S,side,zc+h*math.cos(theta)))
 normal=Vector((0,math.sin(theta)/max(w,.0004),math.cos(theta)/max(h,.0004))).normalized()
 return p+normal*raise_by
M={}
def material(name,page,rgb,rough,texture=None,bump=.00006,eye=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=tuple(lin(c)for c in rgb)+(1,);m['texmat_role']=meta[str(page)]['name'];m['texmat_page']=page;m['texmat_id']=page;m['texmat_page_sha256']=meta[str(page)]['sha256'];m['base_rgb']=list(rgb);m['optical_scope']='illustrative microfacet proxy, not measured'
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.28 if not eye else .51
 if eye:bs.inputs['Coat Weight'].default_value=.24;bs.inputs['Coat Roughness'].default_value=.16
 if texture:
  im=bpy.data.images.load(str(P/texture),check_existing=True);im.pack();im['photo_author']='Francis C. Franklin (CC BY-SA 4.0), source derivative texture';tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.extension='EXTEND';uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='PhotoUV';nt.links.new(uv.outputs['UV'],tx.inputs['Vector']);nt.links.new(tx.outputs['Color'],bs.inputs['Base Color']);m['photoatlas']=texture
  if bump:
   q=nt.nodes.new('ShaderNodeBump');q.inputs['Distance'].default_value=bump;q.inputs['Strength'].default_value=.27;nt.links.new(tx.outputs['Color'],q.inputs['Height']);nt.links.new(q.outputs['Normal'],bs.inputs['Normal'])
  if page in (77,78,79,80):bs.inputs['Sheen Weight'].default_value=.09
 else:
  bs.inputs['IOR'].default_value=1.45
 M[name]=m;return name
body=material('Contour photo-derived juvenile plumage',77,(107,95,83),.78,'juvenile-body-photoatlas.jpg',.00006)
mantle=material('Olive-brown folded covert photoatlas',78,(89,69,52),.72,'juvenile-body-photoatlas.jpg',.000055)
whitebody=material('Pale undertail tract photograph',80,(188,181,166),.78,'juvenile-body-photoatlas.jpg',.00004)
flight=material('Retained juvenile brown flight/tail feather',79,(58,44,36),.70,'flight-vane-source.jpg',.00005)
white=material('Fine white undertail feather',80,(193,190,177),.78,'undertail-source.jpg',.00004)
bill=material('Dull olive-brown juvenile bill',81,(85,72,49),.46)
billtip=material('Dull horn olive bill tip',81,(135,118,72),.40)
billbase=material('Pale-brown juvenile bill root',81,(101,76,56),.45)
gape=material('Mandible seam/nostril',81,(36,31,23),.49)
leg=material('Olive tarsus scute source texture',82,(109,103,54),.62,'tarsus-source.jpg',.00007)
legdark=material('Olive digit/scute shadow',82,(92,88,47),.65,'tarsus-source.jpg',.00005)
claw=material('Dark horn claw',83,(58,51,40),.47)
iris=material('Juvenile grey-brown iris',84,(63,49,39),.25,eye=True)
pupil=material('Dark pupil',84,(12,10,8),.18,eye=True)
rim=material('Brown grey lid margin',84,(78,64,52),.52)
# Same 32 named semantic bones as existing adult, with independently measured juvenile proportions.
a=bpy.data.armatures.new('Juvenile avian skeleton');rig=bpy.data.objects.new('Juvenile | editable standing rig',a);asset.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,p=None):
 b=a.edit_bones.new(n);b.head=h;b.tail=t
 if p:b.parent=a.edit_bones[p]
 return b
bone('Root',(0,0,0),(0,0,.035));bone('Torso',(-.068,0,.109),(.045,0,.124),'Root');bone('Neck',(.045,0,.124),(.100,0,.140),'Torso');bone('Head',(.100,0,.140),(.132,0,.134),'Neck');bone('Jaw',(.124,0,.127),(.151,0,.1158),'Head')
tailroot=Vector((-.093,0,.127));tailtip=tailroot+Vector((-1,0,.07)).normalized()*.062
bone('Tail',tailroot,tailtip,'Torso');legs={};toes={};wings={};biometric={}
for code,sg in [('L',1),('R',-1)]:
 shoulder=Vector((.052,sg*.036,.125));elbow=Vector((-.003,sg*.040,.119));wrist=Vector((.056,sg*.035,.146));wingtip=wrist+Vector((-1,sg*-.052,-.04)).normalized()*.169
 bone('WingShoulder.'+code,shoulder,elbow,'Torso');bone('WingElbow.'+code,elbow,wrist,'WingShoulder.'+code);bone('WingWrist.'+code,wrist,wingtip,'WingElbow.'+code);wings[code]=(shoulder,elbow,wrist,wingtip);biometric['wing_chord_'+code]=(wingtip-wrist).length
 # Offset stance, knees hidden under feathers, visible true tarsus length.
 x=-.006 if sg==1 else -.033;ankle=Vector((x,sg*.031,.0048));hock=ankle+Vector((-.085,sg*.022,1)).normalized()*.0501;hip=Vector((x+.015,sg*.027,.108))
 bone('Thigh.'+code,hip,hock,'Torso');bone('Tarsus.'+code,hock,ankle,'Thigh.'+code);legs[code]=(hip,hock,ankle);biometric['tarsus_'+code]=(hock-ankle).length
 for j,(ang,L) in enumerate([(-.50,.044),(.035,.064),(.57,.051),(math.pi-.23,.025)],1):
  az=ang*sg if j<4 else math.pi-.23*sg;d=Vector((math.cos(az),math.sin(az),0));start=ankle+Vector((0,0,-.0006));mid=start+d*L*.52;mid.z=.0029;tip=start+d*L;tip.z=.0021
  bone(f'Digit{j}.a.{code}',start,mid,'Tarsus.'+code);bone(f'Digit{j}.b.{code}',mid,tip,f'Digit{j}.a.{code}');toes[code,j]=(start,mid,tip,L,d)
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True;rig['scope']='Same semantic hierarchy; actual juvenile anchors; head/tail motion study only, no flight or walking qualification';assert len(a.bones)==32
def BW(px):
 x=(px-OX)*S
 h=smooth((x-.079)/.034);n=smooth((x-.027)/.053)
 return {'Torso':(1-h)*(1-n),'Neck':(1-h)*n,'Head':h}
def normw(w):
 r={k:float(v)for k,v in w.items()if v>1e-6};n=sum(r.values());assert n>0.;return {k:v/n for k,v in r.items()}
# Every authored mesh closed; independent PhotoUV and metric TexMatUV per face.
def make(name,V,F,UV,FM,W):
 matnames=list(dict.fromkeys(FM));mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(q)for q in V],[],F);mesh.update();ob=bpy.data.objects.new(name,mesh);asset.objects.link(ob)
 for k in matnames:mesh.materials.append(M[k])
 photoc=mesh.uv_layers.new(name='PhotoUV');metric=mesh.uv_layers.new(name='TexMatUV')
 for k,p in enumerate(mesh.polygons):
  p.material_index=matnames.index(FM[k]);p.use_smooth=True
  tex=UV[k];assert len(tex)==len(p.loop_indices)
  q=[V[i]for i in p.vertices];normal=(Vector(q[1])-Vector(q[0])).cross(Vector(q[2])-Vector(q[0]));axis=max(range(3),key=lambda j:abs(normal[j]));jj=[i for i in range(3)if i!=axis]
  for l,tu,co in zip(p.loop_indices,tex,q):photoc.data[l].uv=tu;metric.data[l].uv=(co[jj[0]]*32,co[jj[1]]*32)
 mesh.uv_layers.active=photoc
 roles=mesh.attributes.new('texmat_page','INT','FACE');roles.data.foreach_set('value',[int(M[FM[i]]['texmat_page'])for i in range(len(F))])
 semantic=mesh.attributes.new('TexMatPage','INT','FACE');semantic.data.foreach_set('value',[int(M[FM[i]]['texmat_page'])for i in range(len(F))])
 groups={}
 for i,w in enumerate(W):
  for k,v in normw(w).items():
   if k not in groups:groups[k]=ob.vertex_groups.new(name=k)
   groups[k].add([i],v,'REPLACE')
 mod=ob.modifiers.new('Juvenile avian deformation','ARMATURE');mod.object=rig;ob.parent=rig;ob['ELBIO_slot']='ELBIO-T032-V02'
 # Outward normals consistent per topology; recalculation without changing loops/UV.
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));non=sum(not e.is_manifold for e in bm.edges);bm.to_mesh(mesh);bm.free()
 print('MESH',name,len(mesh.vertices),len(mesh.polygons),'non-manifold',non,flush=True);assert non==0,(name,non)
 return ob
# Body continuous, photo-constrained loft; no bead/ball primitives, 201 smooth rings.
V=[];F=[];T=[];FM=[];W=[];N=96
for i,px in enumerate(xs):
 for j in range(N):V.append(surface(px,2*math.pi*j/N));W.append(BW(px))
def addface(ids,uv,mat):F.append(tuple(ids));T.append(tuple(uv));FM.append(mat)
for i in range(len(xs)-1):
 for j in range(N):
  jj=(j+1)%N;th=2*math.pi*(j+.5)/N;px=(xs[i]+xs[i+1])/2
  k=mantle if math.cos(th)>.34 and px<790 else body
  if px<257 and -.55<math.cos(th)<.25:k=whitebody
  addface((i*N+j,(i+1)*N+j,(i+1)*N+jj,i*N+jj),[uvbody(xs[i],2*math.pi*j/N),uvbody(xs[i+1],2*math.pi*j/N),uvbody(xs[i+1],2*math.pi*(j+1)/N),uvbody(xs[i],2*math.pi*(j+1)/N)],k)
for i in (0,len(xs)-1):
 top,bot,wi=profile(xs[i]);p=Vector(((xs[i]-OX)*S,0,(OZ-(top+bot)/2)*S));ix=len(V);V.append(p);W.append(BW(xs[i]))
 for j in range(N):
  jj=(j+1)%N;addface((ix,i*N+jj,i*N+j),[(.5,.5),(.5+.45*math.sin(2*math.pi*jj/N),.5+.45*math.cos(2*math.pi*jj/N)),(.5+.45*math.sin(2*math.pi*j/N),.5+.45*math.cos(2*math.pi*j/N))],body)
main=make('01 | continuous juvenile body neck and head',V,F,T,FM,W)
# Folded wing volumes hug source surface. Subtle scalloped edge, not separate thick feather plates.
winglower=np.array([(207,316),(250,349),(330,405),(390,443),(450,450),(510,430),(575,402),(642,368),(700,332),(735,308)],float)
def wing_patch(code,sg):
 V=[];F=[];UV=[];FM=[];W=[];nx=65;nt=28;pxs=np.linspace(207,735,nx);num=nx*nt
 for layer in range(2):
  for i,px in enumerate(pxs):
   u=i/(nx-1);top,bot,w=profile(px);ly=float(np.interp(px,winglower[:,0],winglower[:,1]));f=np.clip((ly-top)/(bot-top),.055,.90);hi=math.acos(1-2*f);lo=.20+.31*(abs(2*u-1)**2);hi=max(lo+.045,hi)
   for j in range(nt):
    t=j/(nt-1);ang=lo+(hi-lo)*t+.006*math.sin(2*math.pi*u*14)*t**6;theta=ang if sg==1 else 2*math.pi-ang
    delta=(.00040+.0018*math.sin(math.pi*u)*math.sin(math.pi*t)**.65+.00013*math.sin(2*math.pi*u*17+t*2)) if layer==0 else -.00045
    V.append(surface(px,theta,delta));root=smooth((u-.70)/.30);wr=smooth((.60-u)/.48);W.append({'WingShoulder.'+code:root,'WingWrist.'+code:(1-root)*wr,'WingElbow.'+code:(1-root)*(1-wr)})
 def pu(i,j):
  px=pxs[i];u=i/(nx-1);top,bot,w=profile(px);f=np.clip((float(np.interp(px,winglower[:,0],winglower[:,1]))-top)/(bot-top),.055,.90);hi=math.acos(1-2*f);lo=.20+.31*abs(2*u-1)**2;hi=max(lo+.045,hi);t=j/(nt-1);ang=lo+(hi-lo)*t+.006*math.sin(2*math.pi*u*14)*t**6;return uvbody(px,ang if sg==1 else 2*math.pi-ang)
 def face(ids,coords,m=mantle):F.append(ids);UV.append(coords);FM.append(m)
 for i in range(nx-1):
  for j in range(nt-1):
   a=i*nt+j;b=(i+1)*nt+j;c=b+1;d=a+1;uv=[pu(i,j),pu(i+1,j),pu(i+1,j+1),pu(i,j+1)];face((a,b,c,d),uv);face((a+num,d+num,c+num,b+num),[uv[k]for k in (0,3,2,1)])
 for i in range(nx-1):
  for j in (0,nt-1):
   a=i*nt+j;b=(i+1)*nt+j;face((a,b,b+num,a+num),[(0,0),(1,0),(1,1),(0,1)])
 for j in range(nt-1):
  for i in (0,nx-1):
   a=i*nt+j;b=a+1;face((a,b,b+num,a+num),[(0,0),(1,0),(1,1),(0,1)])
 return make('02'+code+' | continuous folded wing tract',V,F,UV,FM,W)
for code,sg in [('L',1),('R',-1)]:wing_patch(code,sg)
# Thin cambered feather vanes with smooth taper and distinct true rectrix overlap. No heavy contours.
def feather(name,root,tip,width,mat,wgt,camber=.0010,bend=0):
 V=[];F=[];UV=[];FM=[];W=[];nu=25;nv=9;num=nu*nv;axis=(tip-root).normalized();trans=Vector((0,1,0));nor=axis.cross(trans).normalized()
 if nor.z<0:nor=-nor
 for layer in range(2):
  for i in range(nu):
   t=i/(nu-1);w=width*(.075+.925*math.sin(math.pi*(t**.76))**.52)
   for j in range(nv):
    z=2*j/(nv-1)-1;v=root.lerp(tip,t)+trans*w*z+nor*(camber*math.sin(math.pi*t)*(1-z*z)+bend*t*t+(.00015 if layer==0 else -.00009));V.append(v);W.append(wgt)
 def f(ids,coords):F.append(ids);UV.append(coords);FM.append(mat)
 for i in range(nu-1):
  for j in range(nv-1):
   a=i*nv+j;b=(i+1)*nv+j;c=b+1;d=a+1;u=[(j/(nv-1),i/(nu-1)),(j/(nv-1),(i+1)/(nu-1)),((j+1)/(nv-1),(i+1)/(nu-1)),((j+1)/(nv-1),i/(nu-1))];f((a,b,c,d),u);f((a+num,d+num,c+num,b+num),[u[k]for k in (0,3,2,1)])
 for i in range(nu-1):
  for j in (0,nv-1):
   a=i*nv+j;b=(i+1)*nv+j;f((a,b,b+num,a+num),[(0,0),(1,0),(1,1),(0,1)])
 for i in (0,nu-1):
  for j in range(nv-1):
   a=i*nv+j;b=a+1;f((a,b,b+num,a+num),[(0,0),(1,0),(1,1),(0,1)])
 return make(name,V,F,UV,FM,W)
for i in range(10):
 k=i-4.5;y=k*.00355;root=tailroot+Vector((.004*abs(k),y,.00042*abs(k)));tip=root+Vector((-1,k*.025,.05+.025*abs(k))).normalized()*(.062-.0019*abs(k));feather(f'03 | juvenile rectrix {i+1:02d}',root,tip,.0054,flight,{'Tail':1},.0011)
# White undertail coverts on each real lateral tract, narrow and tucked under dark central rectrices.
for sg,code in [(1,'L'),(-1,'R')]:
 for i in range(4):
  root=Vector((-.096+i*.003,sg*(.009+i*.0043),.119+i*.0021));tip=root+Vector((-.036,sg*(.004+i*.0017),.004+i*.0015));feather('04'+code+f' | white undertail covert {i+1}',root,tip,.0035,white,{'Tail':.7,'Torso':.3},.00060)
# General smooth, tapered elliptical sweep for limbs, beak components and horn claws. Closed at ends; real joint shapes.
def tube(name,points,matfun,weightfun,n=20,texture_repeats=1.0):
 V=[];F=[];UV=[];FM=[];W=[];A=[Vector(q[0])for q in points]
 for i,(p,ry,rz) in enumerate(points):
  p=Vector(p);tan=(A[min(i+1,len(A)-1)]-A[max(i-1,0)]).normalized();axis=Vector((0,1,0));axis=axis-tan*axis.dot(tan)
  if axis.length<.001:axis=Vector((1,0,0));axis=axis-tan*axis.dot(tan)
  axis.normalize();z=tan.cross(axis).normalized()
  for j in range(n):
   th=math.tau*j/n;V.append(p+axis*ry*math.cos(th)+z*rz*math.sin(th));W.append(weightfun(i/(len(points)-1)))
 def f(ids,coords,m):F.append(ids);UV.append(coords);FM.append(m)
 for i in range(len(points)-1):
  for j in range(n):
   jj=(j+1)%n;t=i/(len(points)-1);tt=(i+1)/(len(points)-1);f((i*n+j,(i+1)*n+j,(i+1)*n+jj,i*n+jj),[(j/n,t*texture_repeats),(j/n,tt*texture_repeats),((j+1)/n,tt*texture_repeats),((j+1)/n,t*texture_repeats)],matfun((t+tt)/2))
 for i in (0,len(points)-1):
  k=len(V);V.append(A[i]);W.append(weightfun(i/(len(points)-1)))
  for j in range(n):
   jj=(j+1)%n;f((k,i*n+j,i*n+jj),[(.5,.5),(.5+.45*math.cos(math.tau*j/n),.5+.45*math.sin(math.tau*j/n)),(.5+.45*math.cos(math.tau*jj/n),.5+.45*math.sin(math.tau*jj/n))],matfun(i/(len(points)-1)))
 return make(name,V,F,UV,FM,W)
# Upper/lower bill profiles meet at tapered gape, both closed; measured naris anterior bounds anchor.
billpts=[(.127,.1338,.0060,.0082),(.130,.1324,.0047,.0069),(.134,.1300,.0037,.0053),(.139,.1252,.0026,.0044),(.143,.1217,.0021,.00345),(.147,.1184,.00145,.00225),(.150,.1161,.00065,.00075),(.151,.1158,.00018,.00016)]
def billpart(lower):
 pts=[]
 for x,z,y,h in billpts:
  # seam follows directed sculpt curve; upper keratin slightly deeper than lower.
  hh=h*(.37 if lower else .60);zc=z+(-.42*h if lower else .38*h);pts.append(((x,0,zc),y,hh))
 return tube('05 | '+('lower mobile mandible'if lower else'upper tapered bill keratin'),pts,lambda t:billbase if t<.17 else billtip if t>.72 else bill,(lambda t:{'Jaw':1})if lower else(lambda t:{'Head':1}),n=32)
billpart(False);billpart(True)
# Minute eyelid and nostril structures: actual photographic eye location, no source painted duplicate.
def sphere(name,centre,rx,ry,rz,mat,wgt,segments=48,rings=24,orient=None):
 C=Vector(centre);V=[];W=[];F=[];UV=[];FM=[]
 for i in range(1,rings):
  ph=math.pi*i/rings
  for j in range(segments):
   th=math.tau*j/segments;v=Vector((rx*math.sin(ph)*math.cos(th),ry*math.sin(ph)*math.sin(th),rz*math.cos(ph)));v=orient@v if orient else v;V.append(C+v);W.append(wgt)
 for i in range(rings-2):
  for j in range(segments):
   jj=(j+1)%segments;a=i*segments+j;b=(i+1)*segments+j;c=(i+1)*segments+jj;d=i*segments+jj;F.append((a,b,c,d));UV.append(((j/segments,(i+1)/rings),(j/segments,(i+2)/rings),((j+1)/segments,(i+2)/rings),((j+1)/segments,(i+1)/rings)));FM.append(mat)
 for end,ii in ((1,0),(-1,rings-2)):
  kk=len(V);q=Vector((0,0,end*rz));V.append(C+(orient@q if orient else q));W.append(wgt)
  for j in range(segments):jj=(j+1)%segments;F.append((kk,ii*segments+j,ii*segments+jj));UV.append(((.5,.5),(j/segments,.1),((j+1)/segments,.1)));FM.append(mat)
 return make(name,V,F,UV,FM,W)
for sg,code in [(1,'L'),(-1,'R')]:
 px=929.;py=314.;top,bot,w=profile(px);ang=math.acos(np.clip(1-2*(py-top)/(bot-top),-1,1));th=ang if sg==1 else math.tau-ang;pos=surface(px,th,.0001);pos.y-=sg*.0011
 sphere('06'+code+' | close-fitting dull eye socket',pos,.0046,.0029,.0043,rim,{'Head':1},40,20)
 sphere('07'+code+' | grey-brown eye',pos+Vector((0,sg*.0016,.00028)),.00365,.0027,.00365,iris,{'Head':1},48,24)
 sphere('08'+code+' | pupil cornea',pos+Vector((.00035,sg*.0036,.00012)),.00235,.00093,.00232,pupil,{'Head':1},40,20)
 sphere('09'+code+' | small anterior naris',(.1375,sg*.0031,.1293),.00115,.00035,.00055,gape,{'Head':1},24,12)
# Both legs and unwebbed toes are actual closed graded meshes; no red adult leg band.
for code,sg in [('L',1),('R',-1)]:
 hip,hock,ankle=legs[code]
 q=[]
 for i in range(17):
  t=i/16;p=hip.lerp(hock,t);r=.0065*(1-t)+.0032*t; q.append((p,r,r*.84))
 tube('10'+code+' | sub-plumage tibial transition',q,lambda t:body if t<.38 else legdark,lambda t:{'Thigh.'+code:1},n=24)
 q=[]
 for i in range(31):
  t=i/30;p=hock.lerp(ankle,t);r=.00245+.00075*math.exp(-((t-.04)/.15)**2)+.00060*math.exp(-((t-.97)/.12)**2);q.append((p,r,r*.82))
 tube('11'+code+' | continuous 50.1mm scaled tarsus',q,lambda t:leg,lambda t:{'Tarsus.'+code:1},n=24,texture_repeats=1)
 for j in range(1,5):
  root,mid,tip,L,d=toes[code,j];q=[]
  for i in range(33):
   t=i/32;p=root+d*L*t;p.z=(1-t)*root.z+t*tip.z+.00075*math.sin(math.pi*t);r=(.00215*(1-t)+.00078*t)+.00030*math.exp(-((t-.47)/.1)**2);q.append((p,r,r*.77))
  def weights(t,j=j,code=code):
   a=smooth((t-.06)/.21);b=smooth((t-.40)/.23);return {'Tarsus.'+code:(1-a),'Digit'+str(j)+'.a.'+code:a*(1-b),'Digit'+str(j)+'.b.'+code:a*b}
  tube(f'12{code} | long anisodactyl digit {j}',q,lambda t:legdark if t>.70 else leg,weights,n=20)
  q=[]
  for i in range(13):
   t=i/12;p=tip+d*(.0052*t);p.z=tip.z+.0002+.0010*math.sin(math.pi*t)-.0016*t*t;r=.00088*(1-t)+.00009*t;q.append((p,r,r*.80))
  tube(f'13{code} | curved horn claw {j}',q,lambda t:claw,lambda t:{f'Digit{j}.b.{code}':1},n=16)
# Actual authored head/tail pose test only. No wing extension or motion behavior claims.
for frame,h,t in [(1,0,0),(12,-.15,.12),(24,.06,-.09),(36,0,0)]:
 s.frame_set(frame);H=rig.pose.bones['Neck'];H.rotation_mode='XYZ';H.rotation_euler=(0,h,0);H.keyframe_insert('rotation_euler',frame=frame)
 H=rig.pose.bones['Head'];H.rotation_mode='XYZ';H.rotation_euler=(0,h*.24,.03*math.sin(frame*.31) if frame not in (1,36) else 0);H.keyframe_insert('rotation_euler',frame=frame)
 T0=rig.pose.bones['Tail'];T0.rotation_mode='XYZ';T0.rotation_euler=(0,t,0);T0.keyframe_insert('rotation_euler',frame=frame)
if rig.animation_data and rig.animation_data.action:rig.animation_data.action.name='POSE ONLY | juvenile modest head raise and tail flick'
s.frame_set(1);bpy.context.view_layer.update()
# Geometry bounds, independent length anchors and source texture audit.
meshobs=[o for o in asset.objects if o.type=='MESH'];verts=[o.matrix_world@v.co for o in meshobs for v in o.data.vertices];xyz=np.asarray(verts);l=xyz.min(0);u=xyz.max(0)
# Centre vertical origin preserved at actual planned planted sole; tiny claw clearance checked, no invisible platform.
biometric.update(tail_central_bone_m=(tailtip-tailroot).length,source_naris_to_tip_chord_m=math.hypot(.151-.139,.1158-.1252),bill_naris_height_design_m=.0088,bill_naris_width_design_m=.0052)
qa={'slot':'ELBIO-T032-V02','authoring':'independent photo-silhouette loft and juvenile-specific physical biometrics, not derived by rescaling adult','source_photo':'Francis C. Franklin CC BY-SA4.0','biometrics':biometric,'bounds_min_m':list(l),'bounds_max_m':list(u),'dimensions_m':list(u-l),'mesh_objects':len(meshobs),'vertices':sum(len(o.data.vertices)for o in meshobs),'triangles':sum(len(o.data.loop_triangles)for o in meshobs),'bone_count':len(a.bones),'weights':'semantic names adult compatible; verified separately','pose_scope':'head/tail only; foot contact/locomotion/wing extension unqualified','uncertainty':'widths visually inferred; composite juvenile art not actual local individual or calibrated scan'}
# Preview neutral ground for scale and feet-only contact judgment.
groundmat=bpy.data.materials.new('preview matte ground');groundmat.diffuse_color=(.105,.12,.10,1);bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,0));ground=bpy.context.object;ground.name='PREVIEW ground only';[c.objects.unlink(ground)for c in list(ground.users_collection)];studio.objects.link(ground);ground.data.materials.append(groundmat)
s.world=bpy.data.worlds.new('Neutral photographic studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.20,.23,.26,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.46
target=Vector((-.004,0,.089));camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);studio.objects.link(cam);s.camera=cam;camd.type='ORTHO';camd.ortho_scale=.377
for i,(loc,energy,size) in enumerate([((.25,-.36,.48),6.0,.35),((-.28,.18,.43),4.0,.40),((.12,.30,.22),1.9,.30)]):
 ld=bpy.data.lights.new('Softbox '+str(i),'AREA');ld.energy=energy;ld.shape='DISK';ld.size=size;ob=bpy.data.objects.new(ld.name,ld);studio.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=30;s.cycles.max_bounces=4;s.cycles.use_denoising=False;s.render.resolution_x=1320;s.render.resolution_y=900;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX';s.render.resolution_percentage=100
def render(name,delta,scale):
 camd.ortho_scale=scale;cam.location=target+Vector(delta);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(P/name);bpy.ops.render.render(write_still=True)
render('juvenile-profile.jpg',(.005,-.68,.045),.370)
render('juvenile-hero.jpg',(.31,-.60,.20),.382)
# pose modestly raises head, actual geometry still anchored; not claimed locomotion.
s.frame_set(12);bpy.context.view_layer.update();render('juvenile-pose12.jpg',(.28,-.60,.18),.382)
s.frame_set(1);bpy.context.view_layer.update();camd.ortho_scale=.382;cam.location=target+Vector((.31,-.60,.20));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
# Embedded provenance explicit, no licence laundering.
cred=bpy.data.texts.new('SOURCE AND LICENCE');cred.write('ELBIO-T032-V02. Original authoring anchored to juvenile live photographs and Withrow & Schwitters specimen UAM27369 biological measurements, not scan or local individual. Body/feather/scute derivative texture uses Francis C. Franklin photograph Young moorhen.jpg, CC BY-SA4.0 https://commons.wikimedia.org/wiki/File:Young_moorhen.jpg ; atlas mirrored/inpainted/remapped. The derivative asset and textures distributed CC BY-SA4.0. Source readings Charles J Sharp, Lapa, Aranzadi age guide used as references only. No concealed anatomy claim, no rig movement qualification. Isolated TexMat pages; no production installation. https://creativecommons.org/licenses/by-sa/4.0/\n')
s['ELBIO_slot']='ELBIO-T032-V02';s['status']='HOLD until independently qualified';bpy.context.preferences.filepaths.save_version=0
for o in meshobs:o.data.calc_loop_triangles()
qa['triangles']=sum(len(o.data.loop_triangles)for o in meshobs)
(P/'juvenile-build.json').write_text(json.dumps(qa,indent=2));print('QA',json.dumps(qa),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'ELBIO-T032-V02-Juvenile-Moorhen.blend'),compress=True)
