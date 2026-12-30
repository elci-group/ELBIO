"""New authored Lathyrus pratensis morphology. No donor artwork or geometry."""
import bpy,math,random,json,bmesh
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
D=Path(__file__).resolve().parent
R=random.Random(220024);Z=V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new('ELBIO-T022-V01 | flowering meadow vetchling')
S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T022-V01';C['scientific_name']='Lathyrus pratensis L.'
C['growth_stage']='Flowering perennial, source-informed not a scanned individual';C['quality']='HOLD';C['source']='Woodberry Wetlands flora list (London Wildlife Trust); morphology BSBI / Kew / UBC / licensed photos'
# Blender linear RGB: botanical dielectric colours, variation from independent UV microstructure.
Mspec={71:('Stem and peduncle',(.062,.185,.031),.52,.00045),72:('Leaf lamina and stipules',(.045,.175,.019),.49,.00012),73:('Vein ridges and tendril',(.125,.275,.065),.54,.0001),74:('Calyx green',(.22,.33,.055),.59,.00012),75:('Yellow standard petal',(.62,.43,.0027),.56,.000075),76:('Wing and keel petal',(.72,.56,.0035),.54,.000065),77:('Rhizome and fine root',(.22,.105,.038),.76,.0006)}
M={}
for role,(name,c,r,d) in Mspec.items():
 m=bpy.data.materials.new(f'TexMat {role} | {name}');m.diffuse_color=(*c,1);m.use_nodes=True;m['TexMat_role']=role;m['texmat.thickness_m']=d;m['texmat.scope']='external organ visual proxy'
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.26
 p.inputs['Subsurface Weight'].default_value=.035 if role in (75,76) else .014
 p.inputs['Coat Weight'].default_value=.025 if role==72 else .005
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
    m.face([idx[x+off] for x in f],uv,role)
 def edge(a,b):
  w=(V(m.v[idx[a]])-V(m.v[idx[b]])).length;m.face([idx[a],idx[b],idx[b+count],idx[a+count]],[(0,0),(w,0),(w,th),(0,th)],role)
 for i in range(N):
  for j in (0,K):edge(i*r+j,(i+1)*r+j)
 for i in (0,N):
  for j in range(K):edge(i*r+j,i*r+j+1)
def bez(a,b,c,d,N):
 return [a*(1-t)**3+b*3*(1-t)**2*t+c*3*(1-t)*t*t+d*t**3 for t in [j/N for j in range(N+1)]]
roots=Mesh();stems=Mesh();leaves=Mesh();flowers=Mesh()
J={'asset_id':'ELBIO-T022-V01','shoots':[],'paired_leaves':[],'racemes':[],'flowers':[],'roots':[],'leaflets':0,'stipules':0,'tendrils':0,'standard_petals':0,'wing_petals':0,'keel_petals':0,'calyx_teeth':0}
def blade(b,axis,w,L,W,role,sag=False):
 d=axis.normalized();wd=(w-d*d.dot(w)).normalized();v=d.cross(wd).normalized();tw=R.uniform(-.12,.12)
 # Leaf stipules have exaggerated basal lobes, narrow acute apex.
 def fn(t,q):
  width=W/2*(.045+.955*sin(pi*(.12+.88*t))**(.88 if not sag else .5))*(1-.35*t)
  if sag: width*=1+.8*math.exp(-((t-.16)/.15)**2)
  return b+d*(L*t-(.16*L*(1-t)*abs(q) if sag else 0))+wd*(q*width)+v*(.11*W*(1-q*q)*sin(pi*t)+.09*L*t*t+tw*q*width)
 shell(leaves,fn,v,L,W,.00010,role,14,6)
 # Physically model three veins converging to the lanceolate apex.
 if not sag:
  for j in (-1,0,1):
   coords=[fn(.05+.90*i/10,j*.44*sin(pi*i/10))+v*.000065 for i in range(11)]
   tube(leaves,coords,[.000052*(1-.82*i/10) for i in range(11)],73,5)
def leaf(p,forward,rad,idx):
 a=rad.normalized();b=(a.cross(Z)).normalized();L=R.uniform(.021,.034);W=R.uniform(.0058,.0095)
 rach=p+a*.008+Z*.004;tube(stems,[p,rach],[.00065,.00040],73,6)
 for side in (-1,1):
  direction=(a*.91+b*side*.60+Z*R.uniform(.07,.52)).normalized()
  blade(rach,direction,(b*side*.86+Z*.29),L*R.uniform(.93,1.04),W,72)
  blade(p,(a*.50+b*side*.73+Z*.23),Z,.012*R.uniform(.85,1.2),.005,72,True)
 J['leaflets']+=2;J['stipules']+=2
 # Narrow, branched incurved terminal tendril growing from rachis between leaflets.
 tip=rach+a*.020+Z*.004;tube(stems,[rach,rach+a*.009,tip],[.00030,.00023,.00019],73,6)
 for side in (-1,1):
  d=(a*.9+b*side*.27+Z*.28).normalized();n=d.cross(b).normalized();origin=tip+d*.014
  pts=[tip,tip+d*.006,origin]
  radius=R.uniform(.0028,.0043)
  for i in range(1,19):
   t=i/18;angle=t*2*pi*(1.15 if idx%3 else .78);rr=radius*(1-.42*t)
   pts.append(origin + d*(rr*sin(angle))+n*(radius-rr*cos(angle))+b*side*.003*t)
  tube(stems,pts,[.00020*(1-.81*i/(len(pts)-1)) for i in range(len(pts))],73,6)
 J['tendrils']+=1;J['paired_leaves'].append({'node':list(p),'leaf_mm':L*1000,'nominal_width_mm':W*1000})
def flower(p,rad,k,scale):
 f=(rad+Z*.13).normalized();a=f.cross(Z).normalized();h=a.cross(f).normalized();s=scale
 # Calyx: narrow green tube and 5 pointed, radiating teeth.
 tube(flowers,[p,p+f*.0028*s,p+f*.0038*s],[.00095*s,.0020*s,.00205*s],74,12)
 for i in range(5):
  ang=2*pi*i/5;out=a*cos(ang)+h*sin(ang);tan=f.cross(out).normalized()
  def sepal(t,q):return p+f*(.0024+.0047*t)*s+out*(.0017+.00075*t)*s+tan*(q*.00084*(1-.94*t)*s)
  shell(flowers,sepal,out,.0047*s,.0017*s,.00012*s,74,7,4);J['calyx_teeth']+=1
 # The standard has a narrow claw, a broad ovate curved fan and slight apical notch.
 def banner(t,q):
  width=(.0004+.0057*sin(pi*t)**.50)*s
  return p+f*((.003+.0030*sin(pi*t*.86)+.0022*t-.0009*(t*t)-.0010*q*q*t)*s)+h*((.0001+.0104*t-.00060*t**5*(1-q*q))*s)+a*q*width
 shell(flowers,banner,f,.012*s,.0107*s,.00010*s,75,18,12);J['standard_petals']+=1
 # Scimitar shaped side wings and the close lower keel.
 for side in (-1,1):
  def wing(t,q):
   w=(.00022+.0025*sin(pi*t)**.70)*s
   return p+f*((.0032+.0107*t)*s)+h*((-.0003+.0008*sin(pi*t)-.0032*t)*s+q*w)+a*side*((.0012+.0018*sin(pi*t))*s+.0008*(1-q*q)*s)
  shell(flowers,wing,a*side,.0107*s,.0054*s,.000085*s,76,15,7);J['wing_petals']+=1
  def keel(t,q):
   w=(.00014+.0015*sin(pi*t)**.75)*s
   return p+f*((.0035+.0087*t)*s)+h*((-.00095-.0031*sin(pi*t*.82)+.0011*t*t)*s+q*w)+a*side*((.00028+.0006*sin(pi*t))*s+.00048*(1-q*q)*s)
  shell(flowers,keel,a*side,.0087*s,.0033*s,.00007*s,76,13,6);J['keel_petals']+=1
 J['flowers'].append({'base_m':list(p),'scale':s,'corolla_length_mm':13.9*s,'raceme':k})
def raceme(p,d,idx,count):
 d=(d+Z*.8).normalized();length=R.uniform(.075,.113);tip=p+d*length
 # Long branchless peduncle, then staggered flower attachments to a curved rachis.
 points=bez(p,p+d*length*.29,p+d*length*.72+Z*.007,tip,15)
 tube(stems,points,[.00085*(1-.52*i/15) for i in range(16)],71,7)
 ax=(d*.22+Z).normalized();side=d.cross(Z).normalized();front=Z.cross(side).normalized()
 head=[tip+ax*.005*i+side*.002*sin(i*.42) for i in range(count)]
 tube(stems,[tip-ax*.002]+head[1:],[.00038*(1-.55*i/count) for i in range(count)],71,7)
 for i,b in enumerate(head):
  ang=(i%3-1)*.66+R.uniform(-.50,.50);rad=(front*cos(ang)+side*sin(ang)).normalized()
  end=b+rad*.0033+Z*.0015
  tube(stems,[b,end],[.00034,.00025],74,6);flower(end,rad,idx,R.uniform(.86,1.03))
 J['racemes'].append({'index':idx,'stem_base':list(p),'tip':list(tip),'flowers':count,'peduncle_mm':length*1000,'axis':list(ax),'head_mid':list(head[count//2])})
def curve(a,h,angle,amp):
 d=V((cos(angle),sin(angle),0));side=Z.cross(d)
 return [a+d*(amp*t**1.4)+side*(.033*sin(pi*t*1.4)*t)+Z*h*t for t in [i/48 for i in range(49)]]
def shoot(i,h,angle,amp,N):
 start=V((.014*cos(angle),.014*sin(angle),0));P=curve(start,h,angle,amp);tube(stems,P,[.0011*(1-.58*i/48) for i in range(49)],71,6)
 J['shoots'].append({'height_m':h,'nodes':N,'root':list(start),'terminal':list(P[-1])})
 for j in range(N):
  u=.13+j*.81/(N-1);k=round(u*48);p=P[k];d=(P[min(48,k+1)]-P[k-1]).normalized()
  phi=angle+j*pi+R.uniform(-.45,.45);rad=V((cos(phi),sin(phi),.18))
  leaf(p,d,rad,j)
  if j in (N-2,N-4,N-5):raceme(p+Z*.001,rad,len(J['racemes']),R.randrange(5,9))
 # Fine terminal leaves and tendril orientation follows same axis.
 leaf(P[-1],Z,V((cos(angle+.9),sin(angle+.9),.4)),N)
for i,(h,a,amp,n) in enumerate([(.57,0.25,.18,8),(.49,2.50,.19,7),(.40,4.8,.165,6)]):shoot(i,h,a,amp,n)
# Inferred below-ground perennial rhizome and modest lateral roots; not an excavated specimen.
rh=[V((-.07+.14*i/16,.011*sin(i/3),-.018-.005*sin(i/6))) for i in range(17)]
tube(roots,rh,[.0024*(.8+.2*sin(pi*i/16)) for i in range(17)],77,8)
for sh in J['shoots']:
 a=V(sh['root']);k=min(range(len(rh)),key=lambda i:(rh[i]-a).length);q=rh[k]
 # Join visibly at both ends; proxy organic overlapping volumes are intentional.
 pts=bez(q,q+Z*.008,a-Z*.006,a+Z*.001,8)
 tube(roots,pts,[.00145-.00028*i/8 for i in range(9)],77,8)
J['root_to_shoot_connections']=len(J['shoots'])
for i in range(21):
 a=rh[i%17]+V((0,0,-.0007));ang=R.uniform(0,2*pi);length=R.uniform(.035,.079);d=V((cos(ang),sin(ang),0))
 P=[a+d*(length*t*.70)+Z*(-length*t*(.63+.12*sin(t*pi))) for t in [k/12 for k in range(13)]]
 tube(roots,P,[.0006*(1-.94*j/12) for j in range(13)],77,6);J['roots'].append({'base':list(a),'length_proxy_mm':length*1000})
for o,n in [(stems,'Angled shoots, peduncles and tendrils'),(leaves,'Paired acute leaflets, sagittate stipules and veins'),(flowers,'Five-part papilionaceous corollas and calyces'),(roots,'Subsoil rhizome and roots')]:o.finish(n,{'asset_id':C['asset_id'],'unit':'metre','stage':'flowering','quality':'HOLD'})
J['note']='Source-led organ model. Above-ground traits referenced. Roots inferred; no exact site, measured tissues, photogrammetry or life-cycle.'
(D/'organ-manifest.json').write_text(json.dumps(J,indent=2))
S.render.engine='CYCLES';S.world=bpy.data.worlds.new('Neutral');S.world.color=(.2,.2,.2);S.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T022-V01.blend'),compress=True)
print('MODEL',len(J['shoots']),len(J['paired_leaves']),len(J['racemes']),len(J['flowers']),J['leaflets'])
