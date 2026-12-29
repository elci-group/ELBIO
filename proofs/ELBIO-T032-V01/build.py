"""Original reference-informed Gallinula chloropus; editable metre-scale bird.
No imported donor or photo texels. Shape and optical parameters artist estimates.
"""
import bpy,math,random,json,os,hashlib,collections
from mathutils import Vector
from math import sin,cos,pi,sqrt
from pathlib import Path
OUT=Path(os.environ['OUT']);RAM=Path(os.environ['RAM'])
random.seed(13791)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
asset=bpy.data.collections.new('FAUNA | Gallinula chloropus | adult');scene.collection.children.link(asset)
studio=bpy.data.collections.new('Preview only | not part of fauna asset');scene.collection.children.link(studio)
matmap={}
def linear(c):
 c=c/255;return c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4
def mat(name,page,rgb,rough,kind='plain',amplitude=.00007):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=tuple(linear(x) for x in rgb)+(1,);m['texmat_role']=name;m['texmat_page']=page;m['base_rgb']=list(rgb);m['optical_roughness_proxy']=rough;m['scope']='Artist optical proxy; not measured microphysics';n=m.node_tree.nodes;e=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.28
 uv=n.new('ShaderNodeTexCoord')
 if kind in ('feather','down','scale'):
  sep=n.new('ShaderNodeSeparateXYZ');e.new(uv.outputs['UV'],sep.inputs[0])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[1].default_value=tuple(linear(max(0,x-9)) for x in rgb)+(1,);mix.inputs[2].default_value=tuple(linear(min(255,x+9)) for x in rgb)+(1,);e.new(mix.outputs[0],bs.inputs['Base Color'])
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=62 if kind=='down' else 22;noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.7;e.new(uv.outputs['UV'],noise.inputs['Vector']);e.new(noise.outputs['Fac'],mix.inputs[0])
  def mathop(op,x=None,y=None):
   q=n.new('ShaderNodeMath');q.operation=op
   for i,a in enumerate((x,y)):
    if a is not None:
     if hasattr(a,'node'):e.new(a,q.inputs[i])
     else:q.inputs[i].default_value=a
   return q.outputs[0]
  if kind=='feather':
   dist=mathop('ABSOLUTE',mathop('SUBTRACT',sep.outputs['X'],.5))
   barb=mathop('SINE',mathop('MULTIPLY',mathop('ADD',sep.outputs['Y'],mathop('MULTIPLY',dist,.28)),2*pi*42))
   h=mathop('ADD',mathop('MULTIPLY',barb,.19),mathop('MULTIPLY',noise.outputs['Fac'],.29))
   shaft=mathop('LESS_THAN',dist,.010)
   h=mathop('ADD',h,mathop('MULTIPLY',shaft,.14))
   bs.inputs['Sheen Weight'].default_value=.10;bs.inputs['Sheen Roughness'].default_value=.64
  elif kind=='scale':
   # scutes along tarsus/toe; deliberately fine relief, not exaggerated rings.
   band=mathop('SINE',mathop('MULTIPLY',sep.outputs['Y'],2*pi*25))
   h=mathop('ADD',mathop('MULTIPLY',band,.4),mathop('MULTIPLY',noise.outputs['Fac'],.22))
  else:
   h=noise.outputs['Fac'];bs.inputs['Sheen Weight'].default_value=.13
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32 if kind=='feather' else .22;bump.inputs['Distance'].default_value=amplitude;e.new(h,bump.inputs['Height']);e.new(bump.outputs[0],bs.inputs['Normal'])
 if kind=='eye':
  bs.inputs['Specular IOR Level'].default_value=.5;bs.inputs['Coat Weight'].default_value=.32;bs.inputs['Coat Roughness'].default_value=.13
 matmap[name]=m;return m

M={
 'base':mat('slate | fine contour down',66,(46,51,57),.68,'down',.00010),
 'head':mat('slate | neck fine plumage',66,(39,43,49),.67,'down',.00007),
 'slate':mat('slate | contour vanes',66,(56,61,68),.63,'feather',.00006),
 'slatedark':mat('slate | shaded contour vanes',66,(48,53,59),.66,'feather',.00006),
 'olive':mat('olive umber | mantle and wing coverts',67,(63,57,49),.66,'feather',.00007),
 'olivehigh':mat('olive umber | pale covert',67,(73,65,54),.65,'feather',.000065),
 'olivedark':mat('olive umber | deeper covert',67,(53,50,46),.68,'feather',.00006),
 'flight':mat('charcoal | folded flight vanes',68,(42,43,44),.59,'feather',.00007),
 'flightedge':mat('charcoal | weathered flight vane',68,(51,47,43),.65,'feather',.00007),
 'white':mat('ivory | flank stripe and undertail',69,(204,202,191),.72,'feather',.00006),
 'red':mat('carotenoid red | frontal shield and bill',70,(194,35,22),.32),
 'reddeep':mat('carotenoid red | lower bill',70,(152,27,16),.38),
 'yellow':mat('yellow keratin | bill tip',71,(222,192,45),.34),
 'leg':mat('yellow olive | tarsus and digit scutes',72,(146,149,65),.57,'scale',.000065),
 'legdark':mat('moss green | tarsal joints',72,(92,109,56),.61,'scale',.00006),
 'leggold':mat('yellow olive | exposed tarsus scutes',72,(175,164,59),.55,'scale',.000065),
 'cuff':mat('ochre red | upper tarsal band',72,(166,76,30),.63,'scale',.000065),
 'claw':mat('grey keratin | tapered claws',73,(65,63,52),.43),
 'iris':mat('deep reddish brown | iris',74,(87,36,34),.22,'eye'),
 'pupil':mat('black brown | pupil, gape and nostril',75,(17,16,15),.20,'eye'),
 'rim':mat('dark slate | eyelid margin',76,(46,43,43),.43),
 'tail':mat('charcoal | rectrix vanes',77,(37,40,43),.61,'feather',.000065),
}
# Continuous cross-sections along anatomical centreline +X forward, Z-up.
# x, lateral semi-width, lower silhouette, upper silhouette (metres).
P=[(-.141,.0011,.149,.152),(-.131,.018,.127,.174),(-.115,.038,.109,.194),
 (-.097,.052,.091,.210),(-.076,.062,.076,.220),(-.052,.068,.069,.227),
 (-.027,.069,.070,.230),(-.005,.064,.074,.231),(.018,.054,.087,.234),
 (.038,.043,.108,.237),(.056,.035,.137,.245),(.071,.028,.167,.259),
 (.085,.024,.193,.273),(.097,.024,.218,.287),(.109,.028,.232,.294),
 (.123,.026,.236,.292),(.135,.020,.240,.281),(.143,.012,.246,.269),
 (.146,.002,.252,.257)]
def cat(vals,x):
 if x<=P[0][0]:return vals[0]
 if x>=P[-1][0]:return vals[-1]
 i=next(j for j in range(len(P)-1) if P[j][0]<=x<P[j+1][0]); xs=[v[0] for v in P]
 d=xs[i+1]-xs[i];t=(x-xs[i])/d;y0,y1=vals[i:i+2]
 m0=(vals[i+1]-vals[max(0,i-1)])/(xs[i+1]-xs[max(0,i-1)])
 m1=(vals[min(len(P)-1,i+2)]-vals[i])/(xs[min(len(P)-1,i+2)]-xs[i])
 if (y1-y0)*m0<=0:m0=0
 if (y1-y0)*m1<=0:m1=0
 lim=3*abs(y1-y0)/d;m0=max(-lim,min(lim,m0));m1=max(-lim,min(lim,m1))
 return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*d*m0+(-2*t**3+3*t*t)*y1+(t**3-t*t)*d*m1
V=[list(v) for v in zip(*P)]
def section(x):return (cat(V[1],x),cat(V[2],x),cat(V[3],x))
def body(x,t):
 y,lo,hi=section(x);mid=(hi+lo)*.5;rr=(hi-lo)*.5
 # broader back/shoulder sides, softly narrowed keel
 lat=y*cos(t)*(1+.065*sin(t));z=mid+rr*sin(t)
 return Vector((x,lat,z))
def normal(x,t):
 a=body(min(P[-1][0],x+.0001),t)-body(max(P[0][0],x-.0001),t)
 b=body(x,t+.001)-body(x,t-.001);v=b.cross(a)
 return v.normalized() if v.length>1e-9 else Vector((0,cos(t),sin(t)))
def smoothstep(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def bodyweights(q):
 # Connected loft with soft neck/head transitions. No artificial joints.
 neck=smoothstep(.024,.086,q.x)*smoothstep(.125,.20,q.z)
 head=smoothstep(.087,.122,q.x)*smoothstep(.218,.255,q.z)
 head=min(1,head);ww={'Torso':(1-head)*(1-neck),'Neck':(1-head)*neck,'Head':head}
 return {k:v for k,v in ww.items() if v>1e-6}
class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.mi=[];self.uv=[];self.weights=[];self.mats=[]
 def vertex(self,p,uv=(0,0),weights=None):
  i=len(self.v);self.v.append(tuple(p));self.uv.append(tuple(uv));self.weights.append(bodyweights(Vector(p)) if weights is None else weights);return i
 def face(self,ix,key):
  if key not in self.mats:self.mats.append(key)
  self.f.append(tuple(ix));self.mi.append(self.mats.index(key))
 def finish(self,rig=None,curveuv=False):
  me=bpy.data.meshes.new(self.name);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(self.name,me);asset.objects.link(ob)
  for key in self.mats:me.materials.append(M[key])
  attr=me.attributes.new('texmat_page','INT','FACE');uv=me.uv_layers.new(name='Surface grain UV')
  for i,p in enumerate(me.polygons):
   p.material_index=self.mi[i];p.use_smooth=True;attr.data[i].value=M[self.mats[self.mi[i]]]['texmat_page']
   us=[self.uv[me.loops[j].vertex_index] for j in p.loop_indices]
   if curveuv and max(x[0] for x in us)-min(x[0] for x in us)>.7:us=[(x[0]+(1 if x[0]<.5 else 0),x[1]) for x in us]
   det=abs((us[1][0]-us[0][0])*(us[2][1]-us[0][1])-(us[2][0]-us[0][0])*(us[1][1]-us[0][1]))
   if det<1e-10:
    q=[Vector(self.v[me.loops[j].vertex_index]) for j in p.loop_indices];ng=(q[1]-q[0]).cross(q[2]-q[0]);ax=max(range(3),key=lambda i:abs(ng[i]));a,b=[(1,2),(0,2),(0,1)][ax];us=[(x[a]*52,x[b]*52) for x in q]
   for j,x in zip(p.loop_indices,us):uv.data[j].uv=x
  ob['mesh_semantic']='Anatomical organic asset; no production admission';ob['texmat_face_binding']='Every face uses texture-material ID'
  if rig:
   groups={}
   for i,ws in enumerate(self.weights):
    for k,w in ws.items():
     if w<=0:continue
     if k not in groups:groups[k]=ob.vertex_groups.new(name=k)
     groups[k].add([i],float(w),'REPLACE')
   mod=ob.modifiers.new('Anatomical skeleton deform','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True;ob.parent=rig
  return ob
# skeleton in metres; posed neutral standing, folded wings.
arm=bpy.data.armatures.new('Moorhen avian skeleton');rig=bpy.data.objects.new('Moorhen | editable pose rig',arm);asset.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,p=None):
 b=arm.edit_bones.new(n);b.head=h;b.tail=t
 if p:b.parent=arm.edit_bones[p]
 return b
bone('Root',(0,0,0),(0,0,.045));bone('Torso',(-.065,0,.142),(.025,0,.186),'Root')
bone('Neck',(.025,0,.186),(.093,0,.255),'Torso');bone('Head',(.093,0,.255),(.146,0,.256),'Neck');bone('Jaw',(.137,0,.251),(.171,0,.244),'Head');bone('Tail',(-.083,0,.156),(-.16,0,.184),'Torso')
legs={}
for side,code in [(1,'L'),(-1,'R')]:
 bone('WingShoulder.'+code,(.024,side*.037,.207),(-.045,side*.054,.188),'Torso')
 bone('WingElbow.'+code,(-.045,side*.054,.188),(-.096,side*.042,.17),'WingShoulder.'+code)
 bone('WingWrist.'+code,(-.096,side*.042,.17),(-.151,side*.017,.167),'WingElbow.'+code)
 hip=Vector((-.028 if side==1 else -.056,side*.034,.109));hock=Vector((hip.x-.014,side*.036,.073));ankle=Vector((hip.x+.003 if side==1 else hip.x-.010,side*.039,.008))
 bone('Thigh.'+code,hip,hock,'Torso');bone('Tarsus.'+code,hock,ankle,'Thigh.'+code);legs[code]=(hip,hock,ankle)
 for toe,ang,length in [(1,-.55,.061),(2,0,.079),(3,.56,.067),(4,pi+.28,.041)]:
  ysign=side;angle=ang*ysign if toe!=4 else pi+.28*ysign;tip=ankle+Vector((length*cos(angle),length*sin(angle),-.004))
  mid=ankle.lerp(tip,.52);bone(f'Digit{toe}.a.{code}',ankle,mid,'Tarsus.'+code);bone(f'Digit{toe}.b.{code}',mid,tip,f'Digit{toe}.a.{code}')
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True;rig.display_type='WIRE';rig['scope']='Editable standing-pose skeletal study; full wing extension and locomotion not validated'
# smooth connected loft
skin=Mesh('01 | continuous head neck thorax rump plumage loft')
nx=112;nt=56
for i in range(nx):
 x=P[0][0]+(P[-1][0]-P[0][0])*i/(nx-1)
 for j in range(nt):
  a=2*pi*j/nt;skin.vertex(body(x,a),(j/nt,i/(nx-1)))
for i in range(nx-1):
 x=P[0][0]+(P[-1][0]-P[0][0])*(i+.5)/(nx-1)
 for j in range(nt):
  k=(j+1)%nt;theta=2*pi*(j+.5)/nt
  skin.face((i*nt+j,i*nt+k,(i+1)*nt+k,(i+1)*nt+j),'head' if x>.047 else 'base')
for i in (0,nx-1):
 q=body(P[0][0] if i==0 else P[-1][0],0);q.y=0;lo,hi=section(q.x)[1:];q.z=(lo+hi)/2;c=skin.vertex(q,(.5,i/(nx-1)))
 for j in range(nt):
  k=(j+1)%nt;skin.face((c,i*nt+k,i*nt+j) if i==0 else (c,i*nt+j,i*nt+k),'base' if i==0 else 'head')
skin.finish(rig,True)
# Thin closed lofted feathers; UV width and shaft length. Each feather has physical thickness.
def feather(mesh,fn,width,height,key,ws=None,nl=8,nw=5,edge=None):
 ids=[];normal_fn=[]
 for side in (1,-1):
  layer=[]
  for i in range(nl):
   t=i/(nl-1);shape=.20+.80*max(0,sin(pi*(.14+.84*t)))**.68
   for j in range(nw):
    u=2*j/(nw-1)-1
    p,n=fn(t,u*width*.5*shape)
    # Submillimetre vane camber and closed thickness; restrained scale.
    p=p+n*(height*(.35+.65*sin(pi*t))*(1-u*u)+side*.00009)
    layer.append(mesh.vertex(p,((u+1)/2,t),ws if ws is not None else None))
  ids.append(layer)
 for i in range(nl-1):
  for j in range(nw-1):
   a=i*nw+j;ix=(a,a+1,a+nw+1,a+nw)
   material=edge if edge and i>=nl-2 else key
   mesh.face(tuple(ids[0][k] for k in ix),material)
   mesh.face(tuple(ids[1][k] for k in reversed(ix)),material)
 for i in range(nl-1):
  for j in (0,nw-1):
   a=i*nw+j;b=(i+1)*nw+j;mesh.face((ids[0][a],ids[1][a],ids[1][b],ids[0][b]) if j==0 else (ids[0][b],ids[1][b],ids[1][a],ids[0][a]),key)
 for i in (0,nl-1):
  for j in range(nw-1):
   a=i*nw+j;b=a+1;mesh.face((ids[0][a],ids[0][b],ids[1][b],ids[1][a]) if i==0 else (ids[0][b],ids[0][a],ids[1][a],ids[1][b]),key)

def on_body(x,a,offset):
 q=body(x,a);n=normal(x,a);return q+n*offset,n
def feather_body(mesh,x,a,L,width,key,extra=.0002,tilt=0,edge=None,nl=7,nw=4):
 def fn(t,delta):
  xx=max(P[0][0]+.002,x-L*t);ry,lo,hi=section(xx)
  arc=max(.012,sqrt((ry*sin(a))**2+(((hi-lo)/2)*cos(a))**2))
  theta=a+tilt*t+delta/arc
  return on_body(xx,theta,extra+.00016*t)
 feather(mesh,fn,width,.00023,key,nl=nl,nw=nw,edge=edge)
contour=Mesh('02 | ordered conforming breast, flank and rump feather vanes')
# Nine overlapping longitudinal rows, distributed over flank/belly; dorsal wing
# feathers form separate tracts. Shoulder and head carry finer shader microfeathers.
for row,x in enumerate([-.086,-.068,-.050,-.031,-.012,.007,.025,.043,.058]):
 for j in range(22):
  a=2*pi*(j+(row%2)*.5)/22
  if .20 < a < 2.94 and x<.04:continue
  # Skip visible neck sides where feathers become much finer.
  if x>.043 and sin(a)>.45:continue
  key='slatedark' if random.random()<.22 else 'slate'
  L=(.024 if x<.04 else .016)*random.uniform(.87,1.12);w=(.012 if x<.04 else .008)*random.uniform(.85,1.15)
  feather_body(contour,x+random.uniform(-.002,.002),a+random.uniform(-.035,.035),L,w,key,tilt=.06*random.uniform(-1,1))
contour.finish(rig)
# Actual folded flight-feather tracts with curved lateral geometry and anatomical
# shoulder/elbow/wrist weighting. Wing outline is separately shaped and raised.
def wingpoint(x,a,side):
 th=a if side==1 else pi-a
 if x>=-.124:
  q=body(x,th);n=normal(x,th)
  raise_= .0024 + .0031*sin(pi*max(0,min(1,(x+.132)/.174))) * sin(pi*max(0,min(1,(a-.13)/1.13)))**.65
  return q+n*raise_,n
 q,n=wingpoint(-.124,a,side)
 f=max(0,min(1,(-.124-x)/.034))
 end=Vector((x,side*(.018+.013*cos(a)),.165+.018*sin(a)))
 q=q.lerp(end,f);q.x=x
 return q,n.lerp(Vector((-.15,side*.45,.88)).normalized(),f).normalized()
wing_count=0
for side,code in [(1,'L'),(-1,'R')]:
 wing=Mesh('03'+code+' | folded primary secondary and covert feather tracts')
 def wf(x,a,L,w,key,angle=0,offset=0,group='WingElbow',nl=9):
  def fn(t,delta):
   xx=x-L*t;aa=a+angle*t+delta/.064
   q,n=wingpoint(xx,aa,side)
   return q+n*(offset+.00012*t),n
  feather(wing,fn,w,.00038,key,{group+'.'+code:1},nl,5)
 # Visible distal primaries laid first, then secondaries, then scaled smaller coverts.
 for i in range(10):
  a=.15+.051*i;start=-.013-.003*i;L=.133-.0045*i
  wf(start,a,L,.018 if i<7 else .015,'flight' if i%3 else 'flightedge',angle=-.027*i/9,offset=.00015+.00020*i,group='WingWrist')
  wing_count+=1
 for i in range(8):
  a=.44+.072*i;x=.019-.004*i
  wf(x,a,.099-.007*i,.022,'olive' if i%3 else 'olivedark',angle=-.055,offset=.0025+.00012*i,group='WingElbow')
  wing_count+=1
 for row,x in enumerate([-.061,-.030,.001,.030]):
  for i in range(8):
   a=.25+i*.113+(row%2)*.035
   if a>1.2:continue
   key=random.choice(['olive','olive','olivehigh','olivedark'])
   wf(x+random.uniform(-.004,.004),a,.043+random.uniform(-.005,.005),.019+random.uniform(-.002,.002),key,angle=-.055,offset=.0037+row*.00040,group='WingShoulder' if row>=2 else 'WingElbow',nl=8)
   wing_count+=1
 wing.finish(rig)
# Broken white flank stripe - tapered feather tips, not a painted straight line.
mark=Mesh('04 | discrete white lateral stripe and undertail feather vanes')
for side in (1,-1):
 for i,x in enumerate([.017,-.000,-.020,-.038,-.059,-.079,-.096]):
  ang=.085-.033*i
  a=ang if side==1 else pi-ang
  feather_body(mark,x,a,.025 if i<4 else .019,.0054+(.0013 if i==2 else 0),'white',extra=.0012,tilt=-.12 if side==1 else .12,nl=8,nw=4)
 for i in range(5):
  ang=-.11-.135*i;a=ang if side==1 else pi-ang
  feather_body(mark,-.101+.001*i,a,.030,.008,'white',extra=.0010,tilt=.03 if side==1 else -.03,nl=7,nw=4)
mark.finish(rig)
# Swept physical vane in free space, used for anatomically fanned, lifted tail.
tail=Mesh('05 | individually layered rectrices')
for i in range(9):
 root=Vector((-.099,(i-4)*.0041,.157+.001*abs(i-4)));tip=Vector((-.165+.0021*abs(i-4), (i-4)*.0049,.181-.0015*abs(i-4)))
 axis=(tip-root).normalized();lateral=Vector((0,1,0));n=axis.cross(lateral).normalized()
 if n.z<0:n=-n
 def fn(t,delta,root=root,tip=tip,n=n,lateral=lateral):
  p=root.lerp(tip,t)+lateral*delta+Vector((0,0,.003*sin(pi*t)));return p,n
 feather(tail,fn,.013,.0004,'tail',{'Tail':1},9,5)
tail.finish(rig)
# Closed mandible lofts with pointed yellow terminal keratin and narrow gape.
def bill(name,sections,lower=False):
 m=Mesh(name);nr=24;ns=32;xs=[r[0] for r in sections]
 def lerp(x,k):
  i=min(len(xs)-2,next((j for j in range(len(xs)-1) if xs[j]<=x<=xs[j+1]),len(xs)-2));f=(x-xs[i])/(xs[i+1]-xs[i]);return sections[i][k]*(1-f)+sections[i+1][k]*f
 for i in range(ns):
  x=xs[0]+(xs[-1]-xs[0])*i/(ns-1);y,lo,hi=(lerp(x,k) for k in (1,2,3))
  for j in range(nr):
   a=2*pi*j/nr
   m.vertex((x,y*cos(a),(hi+lo)/2+(hi-lo)/2*sin(a)),(j/nr,i/(ns-1)),{'Jaw' if lower else 'Head':1})
 for i in range(ns-1):
  x=xs[0]+(xs[-1]-xs[0])*(i+.5)/(ns-1);key='yellow' if x>.1605 else ('reddeep' if lower else 'red')
  for j in range(nr):
   k=(j+1)%nr;m.face((i*nr+j,i*nr+k,(i+1)*nr+k,(i+1)*nr+j),key)
 for i in (0,ns-1):
  sec=sections[0 if i==0 else -1];c=m.vertex((sec[0],0,(sec[2]+sec[3])/2),(.5,i/(ns-1)),{'Jaw' if lower else 'Head':1})
  for j in range(nr):
   k=(j+1)%nr;m.face((c,i*nr+k,i*nr+j) if i==0 else (c,i*nr+j,i*nr+k),'yellow' if i else ('reddeep' if lower else 'red'))
 return m.finish(rig,True)
bill('06a | red yellow tapered upper mandible',[(.133,.009,.251,.265),(.143,.0095,.250,.263),(.151,.0072,.248,.258),(.160,.0045,.246,.252),(.169,.0018,.2445,.247),(.172,.00020,.244,.2444)])
bill('06b | lower mandible and articulating gape',[(.134,.008,.246,.2503),(.144,.0087,.2455,.2494),(.154,.006,.244,.2473),(.164,.0031,.243,.2454),(.1717,.00030,.2434,.2439)],True)
# Forehead shield is a tapered organic red plate along the head front, not a separate sphere.
shield=Mesh('06c | frontal red shield')
sec=[(.137,.278,.0038),(.140,.275,.0055),(.142,.271,.0075),(.145,.266,.0092),(.146,.261,.0085),(.1465,.256,.007)]
for layer in (0,1):
 for x,z,w in sec:
  for j in range(9):
   t=(j-4)/4;shield.vertex((x-.003*(t*t)+(.0013 if layer==0 else -.0008),t*w,z+.0017*(1-t*t)),((t+1)/2,(z-.256)/.024),{'Head':1})
for l in (0,1):
 off=l*len(sec)*9
 for i in range(len(sec)-1):
  for j in range(8):
   a=off+i*9+j;idx=(a,a+1,a+10,a+9);shield.face(idx if l==0 else idx[::-1],'red')
for i in range(len(sec)-1):
 for j in (0,8):
  a=i*9+j;b=(i+1)*9+j;shield.face((a,b,b+len(sec)*9,a+len(sec)*9),'red')
for i in (0,len(sec)-1):
 for j in range(8):
  a=i*9+j;shield.face((a,a+1,a+1+len(sec)*9,a+len(sec)*9),'red')
shield.finish(rig)
# Organic closed tapered sweep for scaled legs, articulated toes and keratin claws.
def tube(mesh,ctrl,keys,weights,radial=12,steps=4):
 # ctrl: coordinate, lateral radius, vertical radius (flatten contact toes)
 pts=[]
 for k in range(len(ctrl)-1):
  p0,r0,s0=ctrl[k];p1,r1,s1=ctrl[k+1]
  for j in range(steps):
   t=j/steps;f=(k+t)/(len(ctrl)-1)
   # smooth interpolation using polyline, exact joints with gradual taper
   pts.append((Vector(p0).lerp(Vector(p1),t),r0*(1-t)+r1*t,s0*(1-t)+s1*t,f,k))
 p,r,s=ctrl[-1];pts.append((Vector(p),r,s,1,len(ctrl)-2))
 start=len(mesh.v)
 for i,(p,r,s,f,k) in enumerate(pts):
  v=pts[min(len(pts)-1,i+1)][0]-pts[max(0,i-1)][0];v.normalize()
  ref=Vector((0,0,1)) if abs(v.z)<.9 else Vector((1,0,0));a=v.cross(ref).normalized();b=v.cross(a).normalized()
  for j in range(radial):
   t=2*pi*j/radial;co=p+a*(r*cos(t))+b*(s*sin(t));mesh.vertex(co,(j/radial,f),weights(f,k))
 for i in range(len(pts)-1):
  key=keys(pts[i][3],pts[i][4]) if callable(keys) else keys
  for j in range(radial):
   k=(j+1)%radial;a=start+i*radial;mesh.face((a+j,a+k,a+radial+k,a+radial+j),key)
 for i in (0,len(pts)-1):
  p,r,s,f,k=pts[i];c=mesh.vertex(p,(.5,f),weights(f,k));a=start+i*radial;key=keys(f,k) if callable(keys) else keys
  for j in range(radial):
   k=(j+1)%radial;mesh.face((c,a+k,a+j) if i==0 else (c,a+j,a+k),key)
# Toe anatomy: three forward long, spreading anisodactyl digits plus shorter rear hallux.
for side,code in [(1,'L'),(-1,'R')]:
 hip,hock,ankle=legs[code]
 leg=Mesh('07'+code+' | scaled thigh-hock-tarsus and articulated spread digits')
 tarsus=[(hip,.009,.010),(hip.lerp(hock,.48),.0067,.0075),(hock,.0050,.0054),
         (hock.lerp(ankle,.25),.0038,.0041),(hock.lerp(ankle,.55),.0034,.0037),
         (hock.lerp(ankle,.82),.0032,.0035),(ankle+Vector((0,0,.002)),.0048,.0044),
         (ankle,.0045,.0038)]
 def lgkey(f,k):
  if k==0:return 'legdark'
  if k==1:return 'cuff'
  if k in (2,3,4):return 'leggold'
  return 'leg'
 def legws(f,k):
  w=smoothstep(.20,.39,f);return {'Thigh.'+code:1-w,'Tarsus.'+code:w}
 tube(leg,tarsus,lgkey,legws,16,6)
 for digit,ang,length in [(1,-.55,.061),(2,0,.079),(3,.56,.067),(4,pi+.28,.041)]:
  angle=ang*side if digit!=4 else pi+.28*side;d=Vector((cos(angle),sin(angle),0));root=ankle+Vector((0,0,-.0006))
  ctrl=[]
  for t,r,z in [(0,.0030,.0072),(.13,.00285,.006),(.31,.0023,.0040),(.48,.0021,.0036),(.67,.0017,.0031),(.84,.0014,.0029),(.94,.00115,.0031)]:
   p=root+d*length*t; p.z=z
   ctrl.append((p,r,r*.68))
  def tws(f,k,digit=digit):
   w=smoothstep(.38,.58,f);return {f'Digit{digit}.a.{code}':1-w,f'Digit{digit}.b.{code}':w}
  tube(leg,ctrl,lambda f,k:'leg' if f<.87 else 'legdark',tws,12,4)
  p=Vector(ctrl[-1][0]);tip=root+d*length;tip.z=.0016
  tube(leg,[(p,.00122,.00093),(p.lerp(tip,.48)+Vector((0,0,.0011)),.00102,.0008),(tip,.00025,.00021)],'claw',lambda f,k,digit=digit:{f'Digit{digit}.b.{code}':1},10,5)
 leg.finish(rig,True)
# Small eyes and subtle eyelid rims; eyes partially set into the actual head loft.
def spherepart(mesh,c,axis,r,depth,key,weights,nr=32,ns=14,start=0,end=pi):
 axis=Vector(axis).normalized();e1=axis.cross(Vector((1,0,0))).normalized()
 if e1.length<.5:e1=axis.cross(Vector((0,0,1))).normalized()
 e2=axis.cross(e1).normalized()
 startix=len(mesh.v)
 for i in range(ns):
  p=start+(end-start)*i/(ns-1);p=max(.002,min(pi-.002,p))
  for j in range(nr):
   a=2*pi*j/nr;pos=Vector(c)+axis*(depth*cos(p))+(e1*cos(a)+e2*sin(a))*(r*sin(p))
   mesh.vertex(pos,(j/nr,i/(ns-1)),weights)
 for i in range(ns-1):
  for j in range(nr):
   k=(j+1)%nr;a=startix+i*nr;mesh.face((a+j,a+nr+j,a+nr+k,a+k),key)
 for i,p in [(0,start),(ns-1,end)]:
  cen=mesh.vertex(Vector(c)+axis*(depth*cos(p)),(.5,i/(ns-1)),weights)
  a=startix+i*nr
  for j in range(nr):
   k=(j+1)%nr;mesh.face((cen,a+k,a+j) if i==0 else (cen,a+j,a+k),key)
for side,code in [(1,'L'),(-1,'R')]:
 eyes=Mesh('08'+code+' | eyelid iris corneal pupil and nostril')
 a=.47 if side==1 else pi-.47;p,n=on_body(.117,a,0)
 # eye diameter approx 8 mm, less than frontal shield width.
 spherepart(eyes,p-n*.0012,n,.0044,.0026,'rim',{'Head':1},32,12)
 spherepart(eyes,p+n*.0002,n,.00355,.00235,'iris',{'Head':1},32,15)
 spherepart(eyes,p+n*.0015,n,.00210,.00135,'pupil',{'Head':1},32,12)
 # nostril on each red bill side, subtle and small.
 nn=Vector((.20,side*.97,.1)).normalized()
 spherepart(eyes,Vector((.148,side*.008,.2556)),nn,.00105,.00024,'pupil',{'Head':1},18,10)
 eyes.finish(rig,True)
# Recalculate closed surface winding consistently (separate components allowed).
import bmesh
for ob in asset.objects:
 if ob.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
# Scene and rig verification.
bpy.context.view_layer.update()
for ob in asset.objects:
 if ob.type=='MESH':
  ob['species']='Gallinula chloropus';ob['life_stage']='adult';ob['scale']='metres, reference-informed proportions'
# Simple authored head turn + tail flick demonstration, no flight/locomotion claim.
scene.frame_start=1;scene.frame_end=60
for name,index,angle in [('Head',2,.16),('Tail',0,.13),('Neck',1,.055)]:
 p=rig.pose.bones[name];p.rotation_mode='XYZ'
 for frame,val in [(1,0),(24,angle),(46,-angle*.28),(60,0)]:
  p.rotation_euler[index]=val;p.keyframe_insert('rotation_euler',frame=frame,index=index,group=name)
if rig.animation_data and rig.animation_data.action:rig.animation_data.action.name='POSE STUDY | small head turn / tail flick (not locomotion)'
scene.frame_set(1)
# Preview stage, separate from asset.
def link_studio(ob):
 for col in list(ob.users_collection):col.objects.unlink(ob)
 studio.objects.link(ob)
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.0018));floor=bpy.context.object;link_studio(floor);floor.name='Preview backdrop | excluded';fm=bpy.data.materials.new('Studio matte');fm.use_nodes=True;fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.15,.19,.20,1);fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.91;floor.data.materials.append(fm)
scene.world=bpy.data.worlds.new('Soft neutral photographic studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.30,.35,.38,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.32
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for name,pos,power,size in [('Soft key',(.25,-.50,.68),36,.48),('Soft fill',(.1,.43,.35),14,.38),('Rim',(-.32,.27,.49),28,.33)]:
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;link_studio(o);o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,.14))
bpy.ops.object.camera_add(location=(.45,-.74,.34));cam=bpy.context.object;link_studio(cam);cam.name='Photographic preview';cam.data.type='ORTHO';cam.data.ortho_scale=.39;aim(cam,(0,0,.151));scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=72;scene.cycles.use_denoising=False;scene.render.resolution_x=1040;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.40
# Export audition source before rendering, with all object/role/weight/UV proof.
stats={'species':'Gallinula chloropus','stage':'adult','sources':'Primary conservation and reviewed original field photos, shape observation only.','geometry':[]}
allpts=[];total=collections.Counter();missing=bad=0
for ob in asset.objects:
 if ob.type!='MESH':continue
 me=ob.data;me.calc_loop_triangles();at=me.attributes['texmat_page'];nfaces=collections.Counter(at.data[p.index].value for p in me.polygons);total.update(nfaces)
 assert all(at.data[p.index].value==me.materials[p.material_index]['texmat_page'] for p in me.polygons)
 assert all(math.isfinite(x) for v in me.vertices for x in v.co)
 allpts.extend(ob.matrix_world@v.co for v in me.vertices)
 for v in me.vertices:
  if not v.groups:missing+=1
  if abs(sum(g.weight for g in v.groups)-1)>1e-4:bad+=1
 stats['geometry'].append({'name':ob.name,'vertices':len(me.vertices),'faces':len(me.polygons),'triangles':len(me.loop_triangles),'pages':dict(nfaces),'weights':len(ob.vertex_groups)})
mn=[min(p[i] for p in allpts) for i in range(3)];mx=[max(p[i] for p in allpts) for i in range(3)]
stats.update(bounds_min_m=mn,bounds_max_m=mx,dimensions_m=[mx[i]-mn[i] for i in range(3)],material_faces=dict(total),rig_bones=len(arm.bones),unweighted_vertices=missing,bad_weight_sums=bad,folded_wing_feather_count=wing_count,material_count=len(M),asset_objects=len(asset.objects))
assert missing==bad==0 and .31<mx[0]-mn[0]<.35
(OUT/'asset-build.json').write_text(json.dumps(stats,indent=2)+'\n')
scene['source_notes']='Original procedural artist sculpt. London Wildlife Trust Moorhen, RSPB, Alexis Lours standing, Caroline Legg swimming, Mehmet Karatay feet: observational reference only. Estimations not field scan.'
# Choose model and rig for editing, hide preview collection in viewport only if required.
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(RAM/'Adult-Moorhen.blend'),compress=True)
def render(name,pos,target,scale,resx=1040,resy=850,samples=64):
 cam.location=pos;aim(cam,target);cam.data.ortho_scale=scale
 scene.render.resolution_x=resx;scene.render.resolution_y=resy;scene.cycles.samples=samples
 scene.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True)
render('moorhen-hero.jpg',(.32,-.76,.32),(0,0,.147),.390,960,800,64)
render('moorhen-profile.jpg',(.035,-.90,.185),(0,0,.145),.365,960,800,48)
render('moorhen-detail.jpg',(.27,-.52,.34),(.117,0,.259),.104,800,640,64)
