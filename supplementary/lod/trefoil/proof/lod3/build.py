"""New authored Lotus pedunculatus morphology. No donor artwork or geometry."""
import bpy,math,random,json,bmesh
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
D=Path(__file__).resolve().parent
LOD=3
R=random.Random(230025);Z=V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new('ELBIO-T023-V01 | flowering greater bird’s-foot trefoil')
S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T023-V01';C['lod_level']=LOD;C['lod_derivation']='Same source organ positions and seed; omit secondary-vein and margin-hair microgeometry, retain midribs; FAR ONLY';C['scientific_name']='Lotus pedunculatus L.'
C['growth_stage']='Flowering perennial, source-informed not a scanned individual';C['quality']='HOLD';C['source']='Woodberry Wetlands flora list (London Wildlife Trust); morphology Flora NZ / Museum für Naturkunde Berlin / licensed photos'
# Blender linear RGB: botanical dielectric colours, variation from independent UV microstructure.
Mspec={71:('Hollow stem and peduncle',(.056,.18,.028),.50,.00035),72:('Obovate leaf lamina',(.043,.145,.029),.48,.00012),73:('Leaf veins and margin hairs',(.105,.23,.061),.55,.00006),74:('Green calyx and bract',(.13,.255,.035),.56,.0001),75:('Golden upper standard',(.63,.41,.002),.49,.000075),76:('Golden wings and keel',(.72,.52,.003),.48,.000065),77:('Stolon and roots',(.21,.11,.035),.77,.00045)}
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
 n=min(n,3)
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
 N=max(3,math.ceil(N/4));K=max(3,math.ceil(K/4))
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
J={'asset_id':'ELBIO-T023-V01','shoots':[],'leaves':[],'umbels':[],'flowers':[],'roots':[],'leaflets':0,'margin_hairs':0,'veins':0,'hollow_stems':0,'calyx_teeth':0,'standard_petals':0,'wing_petals':0,'keel_petals':0}
def hollow(m,P,rads,role,n=12):
 n=8 if LOD==1 else 6
 # Inner and outer wall sheets share annular end boundaries; lumen remains empty.
 rr=[];ds=[0.]
 for i,p in enumerate(P):
  if i:ds.append(ds[-1]+(p-P[i-1]).length)
  d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
  if i==0:a,b=axes(d)
  else:
   a=(last-d*d.dot(last)).normalized();b=d.cross(a).normalized()
  last=a.copy();rr.append([[m.vert(p+rads[i]*frac*(a*cos(2*pi*j/n)+b*sin(2*pi*j/n))) for j in range(n)] for frac in (1,.60)])
 for i in range(len(P)-1):
  for layer,frac in enumerate((1,.60)):
   scale=frac*pi*(rads[i]+rads[i+1])
   for j in range(n):
    k=(j+1)%n;u0=j*scale/n;u1=(j+1)*scale/n
    m.face([rr[i][layer][j],rr[i][layer][k],rr[i+1][layer][k],rr[i+1][layer][j]],[(u0,ds[i]),(u1,ds[i]),(u1,ds[i+1]),(u0,ds[i+1])],role)
 for i in (0,len(P)-1):
  r=rads[i]
  for j in range(n):
   k=(j+1)%n;u=2*pi*r*j/n;v=u+2*pi*r/n
   m.face([rr[i][0][j],rr[i][0][k],rr[i][1][k],rr[i][1][j]],[(u,0),(v,0),(v,.4*r),(u,.4*r)],role)
 J['hollow_stems']+=1
def leaflet(p,d,L,W,roll):
 d=d.normalized();a,b=axes(d);n=(b*cos(roll)+a*sin(roll)).normalized();w=n.cross(d).normalized()
 def fn(t,q):
  # Widen toward blunt apex, narrow cuneate base; subtle bowl and rippling margin.
  env=.035+.965*(sin(pi*t)**.67)*(0.70+.47*t)
  return p+d*(L*t)+w*(q*W*.5*env)+n*(W*(.14*(1-q*q)*sin(pi*t)+.08*t*t+.025*q*sin(4*pi*t)))
 shell(leaves,fn,n,L,W,.00012,72,18,10);J['leaflets']+=1
 # main midrib and paired curved lateral veins.
 P=[fn(i/18,0)+n*.00008 for i in range(19)]
 tube(leaves,P,[.00008*(1-.86*i/18) for i in range(19)],73,5);J['veins']+=1
 for i in range(1,5):
  for side in (-1,1):
   t0=.12+i*.145;end=min(.97,t0+.17)
   P=[fn(t0+(end-t0)*k/6,side*.87*(k/6)**.8)+n*.000067 for k in range(7)]
   # Source secondary-vein coordinates remain deterministic, but omit subpixel tube geometry.
   J['veins']+=1
 for k in range(2,12,2):
  for side in (-1,1):
   t=k/13;b=fn(t,side); e=b+w*side*R.uniform(.00012,.00033)+n*.00007
   # Preserve random e evaluation and source counts; omit subpixel hairs in this tier.
   J['margin_hairs']+=1
 return L*1000
def leaf(p,d,rad):
 # two basal sessile leaflets plus three distally grouped leaflets, no tendril.
 a=rad.normalized();b=Z.cross(a).normalized();tip=p+a*.005+Z*.002
 tube(stems,[p,tip],[.00039,.00024],71,6)
 ls=[]
 for s in (-1,1):ls.append(leaflet(p,(a*.26+b*s*.88-Z*.12),R.uniform(.009,.015),R.uniform(.0045,.0075),R.uniform(-.7,.7)))
 for s in (-1,0,1):
  ls.append(leaflet(tip,(a*(1-abs(s)*.31)+b*s*.66+Z*R.uniform(.09,.39)),R.uniform(.014,.022),R.uniform(.0067,.0105),R.uniform(-.45,.45)))
 J['leaves'].append({'site':list(p),'leaflet_lengths_mm':ls,'arrangement':'2 basal + 3 distal'})
def flower(p,d,k,s):
 f=d.normalized();h=(Z-f.dot(Z)*f).normalized();a=h.cross(f).normalized()
 # Cylindrical bell with spreading pointed tips.
 tube(flowers,[p,p+f*.0021*s,p+f*.0037*s],[.00085*s,.0016*s,.00195*s],74,10)
 for i in range(5):
  ang=2*pi*i/5;out=a*cos(ang)+h*sin(ang);q=f.cross(out).normalized()
  def sepal(t,u):return p+f*(.003+.0031*t)*s+out*(.0016+.0012*t*t)*s+q*(u*.00075*(1-.95*t)*s)
  shell(flowers,sepal,out,.0031*s,.0015*s,.00010*s,74,8,4);J['calyx_teeth']+=1
 # standard curved back, with upright rounded fan and fine concave bowl.
 def std(t,q):
  width=(.00025+.00415*sin(pi*t)**.66)*s
  return p+f*((.004+.0027*sin(pi*t)-.0009*t-.0014*q*q*t)*s)+h*((.0001+.0094*t-.00038*t**7*(1-q*q))*s)+a*q*width
 shell(flowers,std,f,.010*s,.0083*s,.00008*s,75,22,14);J['standard_petals']+=1
 for side in (-1,1):
  def wing(t,q):
   width=(.00016+.0021*sin(pi*t)**.58)*s
   return p+f*((.0037+.0088*t)*s)+h*((-.00065+.0011*sin(pi*t)-.00185*t)*s+q*width)+a*side*(.0010+.0020*sin(pi*t)+.0013*t)*s+a*side*.00055*(1-q*q)*s
  shell(flowers,wing,a*side,.0088*s,.0042*s,.000076*s,76,20,10);J['wing_petals']+=1
  def keel(t,q):
   width=(.00011+.00125*sin(pi*t)**.65)*s
   return p+f*((.0038+.0084*t)*s)+h*((-.0011-.0021*sin(pi*t)+.00095*t**4)*s+q*width)+a*side*(.0003+.00068*sin(pi*t))*s
  shell(flowers,keel,a*side,.0084*s,.0025*s,.00007*s,76,16,8);J['keel_petals']+=1
 J['flowers'].append({'umbel':k,'base_m':list(p),'nominal_corolla_mm':12.5*s})
def umbel(p,rad,count):
 d=(rad*.54+Z*.94).normalized();L=R.uniform(.075,.122);top=p+d*L
 P=bez(p,p+d*L*.35,top-Z*.029,top,20);tube(stems,P,[.00065*(1-.43*i/20) for i in range(21)],71,8)
 # Involucral three broad bracts, all from common peduncle end.
 a,b=axes(Z)
 for j in range(3):leaflet(top,(a*cos(j*2*pi/3)+b*sin(j*2*pi/3)-Z*.14),.009,.0035,0)
 k=len(J['umbels']);phase=R.uniform(0,2*pi)
 for j in range(count):
  ang=phase+2*pi*j/count;rad=V((cos(ang),sin(ang),0));d=(rad+Z*R.uniform(.28,.70)).normalized()
  end=top+rad*R.uniform(.0045,.0065)+Z*R.uniform(.0013,.0031)
  tube(stems,[top,top+(end-top)*.49,end],[.00029,.00026,.00022],74,6)
  flower(end,d,k,R.uniform(.86,1.02))
 J['umbels'].append({'top_m':list(top),'peduncle_mm':L*1000,'flowers':count})
for i,(angle,height,spread,n) in enumerate([(0.8,.52,.13,7),(3.0,.45,.105,6),(4.9,.34,.11,5)]):
 d=V((cos(angle),sin(angle),0));side=Z.cross(d);start=d*.012
 P=[start+d*spread*(t**1.6)+side*(.016*sin(t*pi*1.6))+Z*height*t for t in [k/48 for k in range(49)]]
 hollow(stems,P,[.0013*(1-.56*k/48) for k in range(49)],71)
 J['shoots'].append({'base_m':list(start),'height_m':height,'nodes':n})
 for j in range(n):
  p=P[round(5+j*37/max(1,n-1))];phi=angle+2.4*j+R.uniform(-.2,.2);rad=V((cos(phi),sin(phi),.19))
  leaf(p,Z,rad)
  if j in (n-2,n-4):umbel(p,rad,R.randrange(6,10))
 leaf(P[-1],Z,(d+Z*.75).normalized())
# Low horizontal stolon (not a measured excavated root).
rh=[V((-.056+.112*k/22,.013*sin(k/7),-.009-.002*sin(k/9))) for k in range(23)]
tube(roots,rh,[.0015*(.9+.1*sin(k*pi/22)) for k in range(23)],77,9)
for sh in J['shoots']:
 a=V(sh['base_m']);p=min(rh,key=lambda r:(r-a).length);P=bez(p,p+Z*.003,a-Z*.005,a,8)
 tube(roots,P,[.00105-.00015*k/8 for k in range(9)],77,8)
for k in range(18):
 p=rh[k];ang=R.uniform(0,2*pi);d=V((cos(ang),sin(ang),0));L=R.uniform(.035,.068)
 P=[p+d*(L*.55*t)+Z*(-L*t*.74) for t in [i/10 for i in range(11)]]
 tube(roots,P,[.00037*(1-.93*i/10) for i in range(11)],77,6);J['roots'].append({'length_proxy_mm':L*1000})
for o,n in [(stems,'Hollow stems and radiating peduncles'),(leaves,'Five-part compound leaves and lateral veins'),(flowers,'Radiating yellow five-petal umbels'),(roots,'Stolon and fine root proxy')]:
 o.finish(n,{'asset_id':C['asset_id'],'unit':'metre','stage':'flowering','quality':'HOLD','lod_level':LOD})
J['note']='Original source-informed external form. Stem lumen geometry is explicit, wall thickness stylised. Stolons and roots inferred; no measured site or histology.'
(D/'organ-manifest.json').write_text(json.dumps(J,indent=2))
S.render.engine='CYCLES';S.world=bpy.data.worlds.new('Neutral');S.world.color=(.2,.2,.2);S.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T023-V01.blend'),compress=True)
print('MODEL',len(J['shoots']),len(J['leaves']),len(J['umbels']),len(J['flowers']),J['leaflets'])
