"""Original Lolium perenne; shared mesh primitives, no reused donor geometry."""
import bpy,math,random,json,bmesh
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
D=Path(__file__).resolve().parent
R=random.Random(210029);Z=V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new('ELBIO-T021-V01 | awnless perennial ryegrass')
S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T021-V01';C['scientific_name']='Lolium perenne L.'
C['growth_stage']='Unmown green perennial with three flowering tillers and vegetative shoots, source-informed not a scanned individual';C['quality']='HOLD';C['source']='Barrington Fields: Newham SINC review 2022 NeB29; Flora NZ, PlantNET, Flora of Australia, Harry Rose 2006 (CC BY 2.0)'
# Blender linear RGB: botanical dielectric colours, variation from independent UV microstructure.
Mspec={71:('Culm rachis and rachilla',(.11,.21,.036),.47,.00018),72:('Ribbed adaxial blade',(.072,.162,.026),.49,.00010),73:('Glossy abaxial blade',(.058,.148,.021),.29,.00010),74:('Split sheath and reddish basal collar',(.16,.13,.064),.50,.00015),75:('Green keeled lemma and pale palea',(.19,.32,.060),.48,.00007),76:('Single lanceolate glume',(.117,.209,.039),.52,.00008),77:('Ligule and pale auricles',(.40,.47,.232),.46,.000048)}
M={}
for role,(name,c,r,d) in Mspec.items():
 m=bpy.data.materials.new(f'TexMat {role} | {name}');m.diffuse_color=(*c,1);m.use_nodes=True;m['TexMat_role']=role;m['texmat.thickness_m']=d;m['texmat.scope']='external organ visual proxy';m['texmat.layers']='surface cuticle | pigmented cell proxy | inner support proxy';m['texmat.layer_basis']='illustrative materials not measured histology'
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.26
 p.inputs['Subsurface Weight'].default_value=.035 if role in (75,76) else .014
 p.inputs['Coat Roughness'].default_value=.16 if role==73 else .35
 p.inputs['Coat Weight'].default_value=.20 if role==73 else .008
 uv=n.new('ShaderNodeTexCoord');vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(680,260,1);l.new(uv.outputs['UV'],vec.inputs[0])
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=3.;l.new(vec.outputs['Vector'],noise.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*(v*.71 for v in c),1);ramp.color_ramp.elements[1].color=(*(min(1,v*1.12) for v in c),1);l.new(noise.outputs['Fac'],ramp.inputs['Fac']);l.new(ramp.outputs['Color'],p.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.000025;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
 M[role]=m
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.uv=[];self.roles=[]
 def vert(self,p):self.v.append(tuple(p));return len(self.v)-1
 def face(self,f,uv,role):self.f.append(f);self.uv.append(uv);self.roles.append(role)
 def finish(self,name,props):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();o=bpy.data.objects.new(name,me);C.objects.link(o)
  for m in M.values():me.materials.append(m)
  layer=me.uv_layers.new(name='MetricUV')
  for i,p in enumerate(me.polygons):
   p.material_index=self.roles[i]-71;p.use_smooth=True
   for j,k in enumerate(p.loop_indices):layer.data[k].uv=self.uv[i][j]
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
  for k,v in props.items():o[k]=v
  return o
def axes(d):
 d=d.normalized();a=d.cross(Z)
 if a.length<.001:a=d.cross(V((1,0,0)))
 a.normalize();return a,d.cross(a).normalized()
def tube(m,pts,rads,role,n=8):
 rings=[];dist=[0.]
 for i,p in enumerate(pts):
  if i:dist.append(dist[-1]+(p-pts[i-1]).length)
  tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  a,b=axes(tangent)
  if i:
   a=(last-a*0-tangent*tangent.dot(last))
   if a.length<.001:a,b=axes(tangent)
   else:a.normalize();b=tangent.cross(a).normalized()
  last=a.copy()
  rings.append([m.vert(p+rads[i]*(a*cos(2*pi*j/n)+b*sin(2*pi*j/n))) for j in range(n)])
 for i in range(len(pts)-1):
  for j in range(n):
   k=(j+1)%n;scale=pi*(rads[i]+rads[i+1]);u0=scale*j/n;u1=scale*(j+1)/n;m.face([rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]],[(u0,dist[i]),(u1,dist[i]),(u1,dist[i+1]),(u0,dist[i+1])],role)
 for i in (0,len(pts)-1):
  center=m.vert(pts[i]);r=rads[i]
  for j in range(n):
   k=(j+1)%n;m.face([center,rings[i][j],rings[i][k]],[(0,0),(r*cos(2*pi*j/n),r*sin(2*pi*j/n)),(r*cos(2*pi*k/n),r*sin(2*pi*k/n))],role)
def shell(m,fn,normal,L,W,th,role,N=10,K=8):
 # Smooth thickened curved panel with closed perimeter and distinct side UV strips.
 r=K+1;count=(N+1)*r;idx=[]
 for side in (1,-1):
  for i in range(N+1):
   for j in range(K+1):idx.append(m.vert(fn(i/N,(2*j/K-1))+normal*side*th/2))
 for off in (0,count):
  for i in range(N):
   for j in range(K):
    a=i*r+j;f=[a,a+1,a+r+1,a+r];uv=[(L*i/N,W*j/K),(L*i/N,W*(j+1)/K),(L*(i+1)/N,W*(j+1)/K),(L*(i+1)/N,W*j/K)]
    m.face([idx[x+off] for x in f],uv,role[bool(off)] if isinstance(role,tuple) else role)
 def edge(a,b):
  w=(V(m.v[idx[a]])-V(m.v[idx[b]])).length;m.face([idx[a],idx[b],idx[b+count],idx[a+count]],[(0,0),(w,0),(w,th),(0,th)],role[0] if isinstance(role,tuple) else role)
 for i in range(N):
  for j in (0,K):edge(i*r+j,(i+1)*r+j)
 for i in (0,N):
  for j in range(K):edge(i*r+j,i*r+j+1)
def bez(a,b,c,d,N):
 return [a*(1-t)**3+b*3*(1-t)**2*t+c*3*(1-t)*t*t+d*t**3 for t in [j/N for j in range(N+1)]]
bpy.context.preferences.filepaths.save_version=0
axesmesh=Mesh();blades=Mesh();sheaths=Mesh();florets=Mesh();glumes=Mesh()
MNF={'tillers':[],'blades':[],'spikes':[],'spikelets':[],'florets':[],'scope':'pre to early anthesis; no roots or exserted anthers represented'}
def sheath(p,d,rad,L,a,idx):
 # Open C-shaped tube around culm with a real split (closed, finite-thickness wall).
 b=Z.cross(a).normalized();u=d.cross(b).normalized()
 def fn(t,q):
  v=(q+1)*.5;ang=-pi+.15+(2*pi-.30)*v+.11*t
  return p+d*L*t+(a*cos(ang)+b*sin(ang))*(rad*(1+.13*t))
 # Solid arc wall, radial thickness.
 def curvedwall(m,fn,N,K,radrole,norm,th):
  inds={}
  for l in (0,1):
   for i in range(N+1):
    for j in range(K+1):
     t=i/N;q=2*j/K-1;inds[l,i,j]=m.vert(fn(t,q)+norm(t,q)*(l-.5)*th)
  def quad(keys,coords):m.face([inds[k] for k in keys],coords,radrole)
  for l in (0,1):
   for i in range(N):
    for j in range(K):
     quad([(l,i,j),(l,i+1,j),(l,i+1,j+1),(l,i,j+1)],[(L*i/N,rad*5.98*j/K),(L*(i+1)/N,rad*5.98*j/K),(L*(i+1)/N,rad*5.98*(j+1)/K),(L*i/N,rad*5.98*(j+1)/K)])
  for j in (0,K):
   for i in range(N):quad([(0,i,j),(1,i,j),(1,i+1,j),(0,i+1,j)],[(0,0),(th,0),(th,L/N),(0,L/N)])
  for i in (0,N):
   for j in range(K):quad([(0,i,j),(1,i,j),(1,i,j+1),(0,i,j+1)],[(0,0),(th,0),(th,rad*5.98/K),(0,rad*5.98/K)])
 curvedwall(sheaths,fn,4,14,74,lambda t,q:(fn(t,q)-p-d*L*t).normalized(),.00011)
 crown=p+d*L+a*rad
 # Small translucent truncate membranous flap rising from inner collar surface.
 lig=R.uniform(.00105,.00154)
 shell(sheaths,lambda t,q:crown+d*lig*t+b*q*.00105*(1-.21*t)-a*.00029*q*q+a*.00012*t*t,a,lig,.0021,.000065,77,4,6)
 for sign in [-1,1]:
  pts=[crown+b*sign*.00074,crown+b*sign*.00110-a*.00027+d*.00016,crown+b*sign*.00129-a*.00084+d*.00043,crown+b*sign*.00118-a*.00131+d*.00056]
  tube(sheaths,pts,[.00018,.00020,.00013,.000035],77,6)
 return crown,lig
def blade(p,a,L,W,raise_,fall,fold,tw):
 b=Z.cross(a).normalized()
 def mid(t):
  v=p+a*L*(.82*t+.11*t*t)+Z*L*(raise_*t-fall*t*t)
  # Smooth ground contact at drooping distal tips; no negative penetration of the growth plane.
  floor=.0024
  if v.z<floor+.006:v.z=floor+.006*math.exp((v.z-floor-.006)/.006)
  return v
 def fn(t,q):
  ww=W*.5*(.82+.18*sin(pi*t))*(1-.983*t**2.9)
  roll=tw*(t**1.2);bx=b*cos(roll)+Z*sin(roll)
  return mid(t)+bx*q*ww+Z*(ww*((fold*(1-.72*t))*abs(q)+.047*(.5+.5*cos(8*pi*q))))
 shell(blades,fn,Z,L,W,.000105,(72,73),15,16)
def plate(m,p,dir,lane,norm,L,W,curv,role):
 # Ear-shaped awnless keeled valve; narrow but nonzero tip and base keep metrics well-conditioned.
 def fn(t,q):
  w=.5*W*(.045+.955*sin(pi*(.12+.88*t))**.72)
  return p+dir*L*t+lane*q*w+norm*(curv*W*(1-q*q)*sin(pi*t)+.07*W*t*t)
 shell(m,fn,norm,L,W,.000052,role,6,4)
for h,(angle,L,tilt,head,nsp) in enumerate([(0.28,.306,.014,.147,21),(2.62,.234,.064,.115,18),(4.91,.29,.070,.134,20),(.8,.074,.019,0,0),(2.0,.054,.025,0,0),(3.52,.089,.035,0,0),(5.8,.066,.033,0,0),(1.52,.103,.041,0,0),(4.10,.051,.019,0,0)]):
 a=V((cos(angle),sin(angle),0));b=Z.cross(a);p=a*(.0023+.0005*h)+Z*(.00015+.0002*h)
 point=lambda t:p+Z*L*t+a*tilt*(.18*t+.82*t*t)+b*(.0022*sin(pi*t))
 top=point(1);up=(top-point(.96)).normalized()
 tube(axesmesh,[point(i/12) for i in range(13)],[.00117*(1-.56*j/12) for j in range(13)],71,8)
 for j,t in enumerate([.04,.34,.62] if head else [.045,.24,.43]):
  d=(point(t+.01)-point(t)).normalized();x=angle+j*pi+.31*sin(h+j)
  rad=V((cos(x),sin(x),0));sL=min(.028,L*.21);crown,lig=sheath(point(t),d,.00129*(1-.44*t),sL,rad,j)
  leafL=R.uniform(.084,.155)*(1-.13*j);W=R.uniform(.0026,.0040);incl=R.uniform(.36,1.25);droop=R.uniform(.48,.86);fold=.93 if (not head and j==2) else .24
  blade(crown,rad,leafL,W,incl,droop,fold,R.uniform(-.58,.58));MNF['blades'].append([h,j,leafL,W,lig])
 MNF['tillers'].append({'flowering':bool(head),'culm_m':L,'tilt_m':tilt})
 if not head:continue
 # One unbranched, slightly sinuous axis. Alternate bases nest within the concave side of the rachis.
 rank=V((cos(angle+.07),sin(angle+.07),0));lane=up.cross(rank).normalized();rank=lane.cross(up).normalized()
 def rp(t):return top+up*head*t+rank*(.007*t*t)+lane*(.0025*sin(pi*t))
 N=nsp-1
 pts=[rp(j/N)+rank*(.00037*(-1 if j%2 else 1)) for j in range(N+1)]
 tube(axesmesh,pts,[.00057-.00020*t/N for t in range(N+1)],71,8)
 MNF['spikes'].append({'tiller':h,'axis_m':head,'spikelets':nsp,'base':list(top),'top':list(rp(1))})
 for j in range(nsp):
  t=j/N;side=1 if j%2==0 else -1;out=rank*side;terminal=j==N;st=pts[j]+out*.00024
  axis=(up+out*(.32+.10*sin(pi*t) if not terminal else .06)).normalized()
  across=axis.cross(lane).normalized()
  nfl=R.choice([7,8,9]);step=R.uniform(.00090,.00112);LL=R.uniform(.0049,.0058)
  tube(axesmesh,[st,st+axis*(nfl-1)*step],[.00027,.00013],71,5)
  gL=R.uniform(.0068,.0079);gW=R.uniform(.00118,.00158)
  for k in range(2 if terminal else 1):
   outg=out*(1 if k==0 else -1);gd=(axis+outg*.152).normalized()
   plate(glumes,st+outg*.00029,gd,lane,outg,gL,gW,.22,76)
  for k in range(nfl):
   sg=1 if k%2==0 else -1;ld=(axis+out*(sg*.20+.07)).normalized();base=st+axis*k*step+out*(sg*.00022)
   ln=LL*(1-.15*(k/(nfl-1))**2);wid=.0013*(1-.16*k/(nfl-1));surf=ld.cross(lane).normalized()*sg
   plate(florets,base,ld,lane,surf,ln,wid,.33,75)
   plate(florets,base-surf*.00018,(ld-surf*.055).normalized(),lane,-surf,ln*.91,wid*.67,.18,75)
   MNF['florets'].append([h,j,k,ln,wid])
  MNF['spikelets'].append({'tiller':h,'node':j,'florets':nfl,'terminal':terminal,'glumes':2 if terminal else 1,'glume_m':gL,'length_m':step*(nfl-1)+ln,'awns':0,'side':side})
for m,n in [(axesmesh,'Tiller axes • rachides • rachillae'),(blades,'Blades • keeled ribbed upper and glossy lower faces'),(sheaths,'Split sheaths • ligules • paired auricles'),(florets,'Distichous florets • keeled lemma and palea'),(glumes,'Outward glumes • terminal spikelet pairs')]:m.finish(n,{'organ':n,'units':'m'})
S['asset_id']=C['asset_id'];S['quality']='HOLD';S['locality']='reference evidence only; not planted or surveyed in-game'
(D/'organ-manifest.json').write_text(json.dumps(MNF,separators=(',',':')))
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T021-V01.blend'),compress=True)
