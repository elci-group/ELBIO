"""Shared mesh primitives; Trifolium dubium morphology below. No donor artwork or geometry."""
import bpy,math,random,json,bmesh
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
D=Path(__file__).resolve().parent
R=random.Random(240028);Z=V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new('ELBIO-T024-V01 | lesser trefoil')
S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T024-V01';C['scientific_name']='Trifolium dubium Sibth.'
C['growth_stage']='Flowering annual, source-informed not a scanned individual';C['quality']='HOLD';C['source']='Woodberry Wetlands flora list (London Wildlife Trust); morphology Flora NZ / Harry Rose CC BY 2.0 / licensed photos'
# Blender linear RGB: botanical dielectric colours, variation from independent UV microstructure.
Mspec={71:('Stem, petiole, peduncle',(.056,.18,.028),.50,.00035),72:('Obovate leaf lamina',(.042,.126,.031),.62,.00012),73:('Leaf veins and stipule',(.105,.23,.061),.55,.00006),74:('Green calyx and bract',(.13,.255,.035),.56,.0001),75:('Golden upper standard',(.60,.55,.006),.49,.000075),76:('Golden wings and keel',(.72,.66,.018),.48,.000065),77:('Reflexed pale spent corolla',(.46,.38,.19),.77,.00045)}
M={}
for role,(name,c,r,d) in Mspec.items():
 m=bpy.data.materials.new(f'TexMat {role} | {name}');m.diffuse_color=(*c,1);m.use_nodes=True;m['TexMat_role']=role;m['texmat.thickness_m']=d;m['texmat.scope']='external organ visual proxy'
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.26
 p.inputs['Subsurface Weight'].default_value=.035 if role in (75,76) else .014
 p.inputs['Coat Weight'].default_value=.025 if False else .005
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
J={'asset_id':C['asset_id'],'shoots':[],'leaves':[],'heads':[],'flowers':[]}
Z0=V((0,0,0))
def finish(m,name,organ):
 return m.finish(name,{'organ':organ,'source_scope':'Original measured-range exterior; not a scan','asset_id':C['asset_id']})
def leaflet(m,p,d,L,W,roll):
 d=d.normalized();side=Z.cross(d).normalized();n=d.cross(side)*cos(roll)+side*sin(roll);w=n.cross(d).normalized()
 def pt(t,q):
  # Alternate-width sampling of shallow triangular marginal teeth beyond midpoint; indented obtuse apex.
  env=.025+.975*(sin(pi*(.87*t+.006))**.67)*(.39+.90*t)
  serr=(1 if t<.37 else .977+.023*cos(24*pi*t))*env
  x=t-(.035*(1-abs(q))**2+.095*abs(q)**2.8)*t**6
  return p+d*(L*x)+w*(q*W*.5*serr)+n*(W*(.12*abs(q)**1.3*sin(pi*t)+.042*t*t+.028*q*sin(2*pi*t)))
 shell(m,pt,n,L,W,.000069,72,24,4)
 for branch in [0,-1,1,-2,2,-3,3,-4,4]:
  if branch==0:P=[pt(i/8,0)+n*.000043 for i in range(9)];r=.000040
  else:
   t=.1+.145*abs(branch);P=[pt(t+.20*k/4,math.copysign(.91,branch)*k/4)+n*.000039 for k in range(5)];r=.000018
  tube(m,P,[r*(1-.64*k/(len(P)-1)) for k in range(len(P))],73,4)
def whole_leaf(stem,p,rad,ix):
 m=Mesh();d=(rad+Z*R.uniform(.16,.57)).normalized();side=Z.cross(d).normalized();pet=R.uniform(.0020,.0050);base=p+d*pet
 tube(stem,[p,base],[.00020,.00010],71,6)
 # Paired pointed ovate stipules at the actual node; lower margins overlap stem visually.
 for sgn in (-1,1):
  def stip(t,q):return p+Z*.0022*t+rad*.00045*t+side*(sgn*.00027+q*(.000025+.00029*sin(pi*t)**.7))
  shell(m,stip,rad,.0022,.0006,.000051,73,6,3)
 lengths=[];stalk=[]
 for sgn in [-1,0,1]:
  f=(d*(1 if not sgn else .18)+side*sgn*.96+Z*R.uniform(-.16,.16)).normalized()
  ll=R.uniform(.00032,.00068) if sgn else R.uniform(.0015,.0023)
  tip=base+f*ll;tube(m,[base,tip],[.000094,.000076],71,6)
  L=R.uniform(.0054,.0092)*(1 if not sgn else .94);W=L*R.uniform(.52,.70)
  leaflet(m,tip,f,L,W,R.uniform(-.50,.5));lengths.append(L*1000);stalk.append(ll*1000)
 name='Leaf %02d | 3 serrate notched blades'%ix;finish(m,name,'compound leaf');J['leaves'].append({'object':name,'leaflet_mm':lengths,'petiolule_mm':stalk,'petiole_mm':pet*1000,'node_m':list(p)})
def raceme(stem,p,d,ix,count,old):
 m=Mesh();L=R.uniform(.010,.0195);h=R.uniform(.52,.83);end=p+d*(L*(1-h)*1.2)+Z*h*L
 P=bez(p,p+d*.65*L+Z*.12*L,end-d*.35*L-Z*.58*L,end,10)
 tube(stem,P,[.00019*(1-.35*k/10) for k in range(11)],71,7)
 axis=(Z+d*.23).normalized();aa,bb=axes(axis);axlen=.00165
 tube(m,[end,end+axis*axlen],[.00019,.00010],74,7)
 for j in range(count):
  u=j/(count-1);a=j*2.39996+ix*.8+R.uniform(-.24,.24);rad=aa*cos(a)+bb*sin(a)
  ped=R.uniform(.00020,.00064);pb=end+axis*axlen*u;f=(rad*(1-.52*u)+axis*((-.88 if old else .72)+.76*u)+aa*.035).normalized();b=pb+f*ped; tube(m,[pb,b],[.000080,.000066],74,5)
  # Dorsal standard faces away from axillary axis; wings flank keeled belly.
  N=(rad-f.dot(rad)*f).normalized();w=f.cross(N).normalized();L=R.uniform(.00265,.00364);role=77 if old else 75;role2=77 if old else 76
  tube(m,[b,b+f*.00042,b+f*.00076],[.00016,.00027,.00030],74,8)
  for k in range(5):
   a=2*pi*k/5;nr=N*cos(a)+w*sin(a);sr=f.cross(nr);sl=.00068 if k in (1,2,3) else .00031
   def tooth(t,q):return b+f*(.00063+sl*t)+nr*(.00026+.000085*t)+sr*(q*(.000012+.00011*(1-t)))
   shell(m,tooth,nr,sl,.00025,.000025,74,4,2)
  def standard(t,q):
   width=L*(.027+.210*sin(pi*(.83*t+.018))**.68*(.49+.64*t))
   return b+f*(L*(.12+.88*t-.095*abs(q)**2*t**6))+N*(L*(.065+.16*sin(.64*pi*t)-.068*q*q*t+.006*cos(3*pi*q)*t))+w*q*width
  shell(m,standard,N,L,.43*L,.000042,role,10,6)
  for sg in (-1,1):
   def wing(t,q):return b+f*(L*(.14+.65*t))+N*(L*(.05+.048*sin(pi*t))+q*L*(.019+.081*sin(pi*t)**.7))+w*sg*L*(.048+.095*sin(pi*t)+.065*t)
   shell(m,wing,w*sg,L*.65,L*.2,.000035,role2,7,4)
   def keel(t,q):return b+f*(L*(.14+.62*t))+N*(L*(-.018-.065*sin(pi*t)+.032*t**4)+q*L*(.012+.052*sin(pi*t)))+w*sg*L*(.017+.030*sin(pi*t))
   shell(m,keel,w*sg,L*.62,L*.14,.000032,role2,6,3)
  J['flowers'].append({'head':ix,'corolla_mm':L*1000,'pedicel_mm':ped*1000,'calyx_upper_mm':.31,'calyx_lower_mm':.68,'spent':old})
 name='Axillary head %02d | %s'%(ix,'spent' if old else 'flowering');finish(m,name,'raceme');J['heads'].append({'object':name,'top_m':list(end+axis*.0011),'flowers':count,'spent':old,'peduncle_arc_mm':sum((P[j]-P[j-1]).length for j in range(1,len(P)))*1000})
# One aerial plant from a shared crown; four asymmetric axes, basal low runs and distal bends, no rooting at nodes.
for i,(ang,length,ht,bow,n) in enumerate([(0.3,.073,.038,.012,6),(2.16,.062,.056,-.010,6),(3.40,.075,.032,.009,5),(5.05,.056,.045,-.008,5)]):
 m=Mesh();D0=V((cos(ang),sin(ang),0));side=Z.cross(D0);P=[]
 for k in range(33):
  t=k/32;P.append(D0*length*(.87*t+.13*sin(pi*t/2))+side*(bow*sin(1.2*pi*t)+.0017*sin(3.2*pi*t))+Z*(.0005+ht*(.15*t+.85*t*t)+.0035*sin(2*pi*t)))
 tube(m,P,[.00052*(1-.74*k/32) for k in range(33)],71,8)
 for k in range(n):
  p=P[round(3+k*28/(n-1))];angle=ang+(.86 if k%2 else -.98)+R.uniform(-.35,.35);v=V((cos(angle),sin(angle),0))
  whole_leaf(m,p,v,len(J['leaves']))
  if k in (n-1,n-3) or (i==1 and k==n-4):raceme(m,p,v,len(J['heads']),R.randint(7,13),k==n-3 and i in (1,3))
 name='Non-rooting shoot %02d'%i;finish(m,name,'shoot');J['shoots'].append({'object':name,'nodes':n})
# Slender taproot and attached fibrous laterals, no nodal roots. Proportions illustrative.
roots=Mesh();P=[]
for i in range(19):
 t=i/18;P.append(V((.0028*sin(1.5*pi*t)*t,.0012*sin(3*pi*t),.0005-.036*t)))
tube(roots,P,[.00069*(1-.94*(i/18)**.74) for i in range(19)],77,8)
for j in range(14):
 k=1+j;start=P[k];a=2.4*j+R.uniform(-.4,.4);d=V((cos(a),sin(a),0));side=Z.cross(d);L=R.uniform(.004,.015)*(1-.52*k/18)
 line=[start+d*L*t+side*(.00081*t*sin(t*8+j))+Z*(-.65*L*t**1.6) for t in [i/9 for i in range(10)]]
 tube(roots,line,[.00014*(1-.87*i/9) for i in range(10)],77,5)
 for k0 in (3,6):
  start2=line[k0];F=(d*.32+side*(1 if k0==3 else -1)*.65-Z*.72).normalized();tip=start2+F*L*.46
  tube(roots,[start2,start2+(tip-start2)*.49+side*.00022,tip],[.000073,.000046,.000015],77,4)
o=finish(roots,'Crown | slender primary and fibrous laterals','root proxy');rm=M[77].copy();rm.name='TexMat 77 | dry root periderm colour override';rm.diffuse_color=(.22,.12,.045,1)
for n in rm.node_tree.nodes:
 if n.type=='VALTORGB':
  n.color_ramp.elements[0].color=(.14,.081,.024,1);n.color_ramp.elements[1].color=(.28,.17,.068,1)
o.data.materials[6]=rm
J['root']={'object':o.name,'main_root_mm_nominal':36,'laterals':14,'secondary_fibres':28,'scope':'descriptive topology; size, branching, surface and optics inferred, not measured or site-specific'}
# Correct component winding using actual Blender loop triangles and a local double-precision origin.
import numpy as np
fixed=0
for o in C.all_objects:
 me=o.data;me.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
 remain=set(bm.verts);label=np.empty(len(me.vertices),np.int32);cc=0
 while remain:
  todo=[remain.pop()]
  while todo:
   v=todo.pop();label[v.index]=cc
   for e in v.link_edges:
    v2=e.other_vert(v)
    if v2 in remain:remain.remove(v2);todo.append(v2)
  cc+=1
 idx=np.array([t.vertices[:] for t in me.loop_triangles]);pts=np.array([tuple(v.co) for v in me.vertices],dtype=np.float64);ids=label[idx[:,0]]
 center=np.array([np.bincount(label,weights=pts[:,k])/np.bincount(label) for k in range(3)]).T
 local=pts[idx]-center[ids,None];Vv=np.bincount(ids,weights=np.einsum('ij,ij->i',local[:,0],np.cross(local[:,1],local[:,2]))/6);bad=set(np.flatnonzero(Vv<=0))
 if bad:
  bmesh.ops.reverse_faces(bm,faces=[f for f in bm.faces if label[f.verts[0].index] in bad]);bm.to_mesh(me);me.update();fixed+=len(bad)
 bm.free()
J['component_winding_corrections']=fixed
(D/'organ-manifest.json').write_text(json.dumps(J,indent=2))
S.render.engine='CYCLES';S.world=bpy.data.worlds.new('Neutral');S.view_settings.view_transform='AgX'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T024-V01.blend'),compress=True)
print('COUNTS',len(J['shoots']),len(J['leaves']),len(J['heads']),len(J['flowers']))
