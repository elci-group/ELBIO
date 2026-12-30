"""ELBIO-T098-V01. Independent original, non-photographic male wood leopard moth.
Geometry authored in mm; Blender mesh and map coordinates stored in metres.
"""
import bpy, math, random, json, sys
from pathlib import Path
from math import sin, cos, pi, sqrt
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));import primitives as P
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='MILLIMETERS'
C=bpy.data.collections.new('ELBIO-T098-V01 | male leopard moth');S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T098-V01';C['scientific_name']='Zeuzera pyrina';C['stage']='male adult; roofed resting pose';C['source']='LWT reserve account; UKMoths; Barrett vol.II; Leillinger 2006 and Ustyantsev 2018 photographs';C['qualification']='HOLD; original uncalibrated external specimen, not a measured individual'
spec={71:('Forewing pale scales',(.70,.70,.66),.56,'fine scale ridges | chitinous membrane proxy'),72:('Blue-black pigmented scales',(.008,.021,.030),.32,'dark pigmented ridged scale | cuticle'),73:('Hindwing pale membrane',(.56,.57,.53),.65,'sparse scale field | translucent membrane intent'),74:('Ivory piliform scales',(.84,.81,.70),.79,'tapered filament | pale scale root'),75:('Wing veins and pale joints',(.53,.47,.37),.49,'vein lumen proxy | cuticular wall'),76:('Segmental sclerites and limbs',(.022,.025,.030),.40,'wax exterior | sclerotized cuticle'),77:('Black compound eye',(.009,.011,.012),.20,'faceted corneal surface | absorptive substrate')}
M={}
for role,(name,col,r,layers) in spec.items():
 m=bpy.data.materials.new(f'ELBIO.T098.{role} | {name}');m.diffuse_color=(*col,1);m.use_nodes=True;m['TexMat_role']=role;m['texmat.layers']=layers;m['texmat.scope']='External optical approximation; no measured BSDF or histology'
 nt=m.node_tree;n=nt.nodes;l=nt.links;p=n['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.34
 if role==73:p.inputs['Transmission Weight'].default_value=.19
 if role==72:p.inputs['Coat Weight'].default_value=.20
 t=n.new('ShaderNodeTexCoord');vm=n.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(14000 if role in(71,72) else 7000,4800 if role in(71,72) else 7400,1);l.new(t.outputs['UV'],vm.inputs[0])
 no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.75;no.inputs['Detail'].default_value=2.2;l.new(vm.outputs[0],no.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.15;b.inputs['Distance'].default_value=0.000012;l.new(no.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);M[role]=m
P.C=C;P.M=M;R=random.Random(34098);man={};Z=V((0,0,1))
def mesh():return P.Mesh()
def done(m,key,**kw):
 # Bake mm->m into mesh and MetricUV, not object scale.
 m.v=[tuple(v*.001 for v in p)for p in m.v];m.uv=[[tuple(v*.001 for v in p)for p in a]for a in m.uv]
 o=m.finish(key,dict(stable_id='ELBIO-T098-V01/'+key,**kw));man[key]=kw;return o
def tube(m,ps,rs,role,n=7):P.tube(m,[V(p)for p in ps],rs,role,n)
def sph(m,center,radii,role,nt=36,nl=22,fn=None):
 c=V(center);a,b,d=radii
 def coord(lat,t):return c+V((a*cos(lat)*cos(t),b*sin(lat),d*cos(lat)*sin(t)))
 lo=m.vert(c+V((0,-b,0)));hi=m.vert(c+V((0,b,0)));ring=[]
 for i in range(1,nl):
  lat=-pi/2+pi*i/nl;ring.append([m.vert(coord(lat,2*pi*j/nt))for j in range(nt)])
 for j in range(nt):
  k=(j+1)%nt;q=2*pi*(j+.5)/nt
  for i in range(nl):
   lat=-pi/2+pi*(i+.5)/nl;rr=fn(coord(lat,q))if fn else role;u0=j/nt*2*pi*a;u1=(j+1)/nt*2*pi*a;v0=i/nl*pi*b;v1=(i+1)/nl*pi*b
   if i==0:f=[lo,ring[0][j],ring[0][k]];uv=[((u0+u1)/2,v0),(u0,v1),(u1,v1)]
   elif i==nl-1:f=[ring[-1][j],hi,ring[-1][k]];uv=[(u0,v0),((u0+u1)/2,v1),(u1,v0)]
   else:f=[ring[i-1][j],ring[i][j],ring[i][k],ring[i-1][k]];uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)]
   m.face(f,uv,rr)
# Cranial capsule, two distinct corneal volumes, segmented abdomen and thick collared thorax.
m=mesh();sph(m,(0,4.65,2.82),(1.54,1.07,1.37),74);done(m,'01-Head')
for s in (-1,1):
 m=mesh();sph(m,(1.30*s,4.94,2.82),(.79,.91,.83),77,40,24);done(m,f'02-Eye-{s}',side=s)
def thoraxrole(p):
 x,y,z=p
 if z<3:return 74
 return 72 if any(((abs(x)-.97)/rx)**2+((y-cy)/ry)**2<1 for cy,rx,ry in [(2.91,.50,.53),(.93,.58,.68),(-1.13,.56,.63)]) else 74
m=mesh();sph(m,(0,.85,3.10),(2.30,3.60,1.75),74,104,78,thoraxrole);done(m,'03-Thorax',dorsal_markings=6)
m=mesh()
for i in range(9):
 t=i/8;w=1.76*(1-.48*t)+.12*sin(pi*t);z=2.78-.28*t;y=-2.45-1.30*i
 sph(m,(0,y,z),(w,1.08-.24*t,1.27-.35*t),76,36,18,lambda p,y=y,w=w:74 if p.y<y-.45 and abs(p.x)<w*.80 else 76)
done(m,'04-Abdomen',external_segments=9)
# Directional piliform scales dense across the cushion. Color determined from attachment.
m=mesh()
for i in range(2360):
 t=R.uniform(0,2*pi);h=R.uniform(-.84,.98);fac=sqrt(1-h*h)
 unit=V((fac*cos(t),h,fac*sin(t)))
 if unit.z<-.44:continue
 a=V((2.30*unit.x,.85+3.60*unit.y,3.1+1.75*unit.z));n=V((unit.x/2.3,unit.y/3.6,unit.z/1.75)).normalized();d=(.48*n+V((R.uniform(-.26,.26),-.78,R.uniform(-.14,.18)))).normalized()
 L=R.uniform(.17,.39);tube(m,[a-n*.025,a+d*L*.45+n*.025,a+d*L], [.031,.028,.009],thoraxrole(a),4)
done(m,'05-Thorax-pile',scale_population='discrete directional guard-scale sample, not total scale count')
# Short head pile, lateroposterior scales, and tuft on distal abdomen break up the smooth capsule.
m=mesh()
for c,r,num in [((0,4.65,2.82),(1.54,1.07,1.37),450),((0,-12.85,2.50),(.88,.83,.94),230)]:
 for _ in range(num):
  t=R.uniform(0,2*pi);h=R.uniform(-.96,.96);fac=sqrt(1-h*h);un=V((fac*cos(t),h,fac*sin(t)))
  if un.z<-.40:continue
  pos=V(c)+V(tuple(un[i]*r[i] for i in range(3)));norm=V(tuple(un[i]/r[i] for i in range(3))).normalized()
  d=(norm*.53+V((.16*un.x,-.67,.04))).normalized();L=R.uniform(.14,.28);tube(m,[pos-.018*norm,pos+.56*L*d+.025*norm,pos+L*d],[.030,.024,.007],74,4)
done(m,'05b-Cranial-and-tail-pile',scope='subsampled exterior pile')
for s in [-1,1]:
 m=mesh();tube(m,[(.84*s,5.19,2.30),(1.12*s,5.81,2.31),(1.10*s,6.05,2.58)],[.20,.19,.09],74,10);done(m,f'05c-Labial-palp-{s}')
# Compound appendages: proximal paired pectinations and slender distal thread.
for s in (-1,1):
 m=mesh();pts=[]
 for i in range(28):
  t=i/27;pts.append(V((s*(.93+2.18*sin(pi*.72*t)+.58*t),5.26+5.38*t,3.25+.22*t+.82*sin(pi*t)-.30*t*t)))
 tube(m,pts,[.105-.076*i/27 for i in range(28)],75,8)
 for i in range(2,17):
  t=i/27;p=pts[i];L=.22+.77*sin(pi*i/19)**.85
  for side in [-1,1]:
   q=p+V((s*side*.72*L,-.25*L,-.39*L))
   tube(m,[p,p.lerp(q,.46)+Z*.055,q],[.048,.035,.012],76,5)
 done(m,f'06-Antenna-{s}',proximal_paired_combs=15,distal_thread=True)
# Six walking legs, each with three proximal segments and five separately defined tarsomeres, terminal paired claws.
for s in [-1,1]:
 for i,(y,kx,ky,fx,fy) in enumerate([(2.65,3.0,4.8,4.4,6.6),(.75,3.6,1.1,5.7,-.4),(-1.30,3.1,-2.8,5.4,-6.3)]):
  m=mesh();j=[V((s*1.10,y,2.28)),V((s*1.71,y+.30,1.77)),V((s*kx,ky,2.0)),V((s*fx,fy,.28))]
  for h in range(3):tube(m,[j[h],j[h].lerp(j[h+1],.35),j[h+1]],[[.25,.29,.20],[.21,.29,.17],[.16,.16,.12]][h],76,9);sph(m,j[h],(.22,.20,.20),75,14,9)
  direction=(j[3]-j[2]);direction.z=0;direction.normalize();p=j[3]
  for L in [.70,.48,.37,.33,.29]:
   q=p+L*direction;q.z=.16;tube(m,[p,p.lerp(q,.78),q],[.10,.086,.047],76,7);p=q
  for d0 in [-1,1]:
   q=p+direction*.26+V((d0*.055,0,-.07));tube(m,[p,q,q+direction*.06-Z*.06],[.055,.035,.015],76,5)
  done(m,f'07-Leg-{s}-{i+1}',tarsomeres=5,terminal_claws=2)
# Continuous wing shell with pigment patches constrained into the mesh (no decal planes).
def wing(s,fore):
 name='Fore'if fore else'Hind';m=mesh();vmesh=mesh();L=22.55 if fore else 16.65
 def loc(u,v):
  swell=max(0,sin(pi*u))**(.56 if fore else .68)
  width=(5.40 if fore else 4.85)*swell*(.70+.69*u) +.10
  x=(.030+.90*(1-u)**4 if fore else .024+.68*(1-u)**4)+width*v
  y=(2.62 if fore else .24)-L*u-(2.9 if fore else 3.7)*v*sin(pi*u)**.73
  z=(4.63 if fore else 4.10)-1.73*u+.52*sin(pi*u)-(.49 if fore else .49)*width*v+.26*sin(pi*u)*sin(pi*v)
  return V((s*x,y,z))
 # Maculae lie between pale longitudinal veins; marginal dark markings are narrower.
 spots=[]
 for j in range(6 if fore else 4):
  n=(10+j%3)if fore else 6+j%2
  for i in range(n):
   u=.065+.87*(i+(.1 if j%2 else .56))/n+R.uniform(-.012,.012);v=(j+.52)/(6 if fore else 4)+R.uniform(-.025,.025)
   ru=R.uniform(.011,.025) if fore else R.uniform(.008,.017);rv=R.uniform(.033,.068) if fore else R.uniform(.023,.047)
   if (j in (0,5)) and fore:rv*=.77
   spots.append((u,v,ru,rv,R.uniform(-.65,.65),R.uniform(0,6)))
 # Use actual CDT edges for patch boundaries, share topological vertices and UVs with membrane.
 # Explicit border subdivisions retain curved leading/trailing edges after UV-to-world mapping.
 pts=[(i/96,0) for i in range(96)]+[(1,j/8) for j in range(8)]+[(1-i/96,1) for i in range(96)]+[(0,1-j/8) for j in range(8)];edges=[(j,(j+1)%len(pts)) for j in range(len(pts))];contours=[]
 for u,v,ru,rv,tilt,phase in spots:
  ring=[];n=14
  for j in range(n):
   q=2*pi*j/n;rel=1+.095*sin(3*q+phase)+.035*sin(5*q-phase);dx=cos(q)*ru*rel;dy=sin(q)*rv*rel
   ring.append(len(pts));pts.append((u+dx+tilt*dy*.16,v+dy))
  contours.append(ring);edges += [(ring[j],ring[(j+1)%n]) for j in range(n)]
 for i in range(1,48):
  for j in range(1,15):
   u=(i+.21*sin(4*j+i))/48;v=(j+.19*cos(j+2*i))/15
   if all(abs((((u-cx-tilt*(v-cy)*.16)/ru)**2+((v-cy)/rv)**2)-1)>.32 for cx,cy,ru,rv,tilt,ph in spots):pts.append((u,v))
 vs,es,fs,ov,oe,of=delaunay_2d_cdt([V(p)for p in pts],edges,contours,0,1e-6,True)
 uv=[tuple(q)for q in vs];ids=[];th=.040 if fore else .033
 for d in [1,-1]:ids.append([m.vert(loc(u,v)+Z*d*.5*th) for u,v in uv])
 def metric(f):return [(uv[k][0]*L,uv[k][1]*4.2)for k in f]
 count=0;boundary={}
 for j,f in enumerate(fs):
  T=list(f);rr=72 if of[j] else 71 if fore else 73
  if of[j]:count+=1
  for side in [0,1]:m.face([ids[side][k]for k in T],metric(T),rr)
  for a,b in zip(T,T[1:]+T[:1]):
   edge=tuple(sorted([a,b]));boundary[edge]=boundary.get(edge,0)+1
 for (a,b),freq in boundary.items():
  if freq!=1:continue
  w=(loc(*uv[a])-loc(*uv[b])).length;m.face([ids[0][a],ids[0][b],ids[1][b],ids[1][a]],[(0,0),(w,0),(w,th),(0,th)],75)
 # Three trunk veins and multiple divergent terminal sectors; explicitly illustrative venation.
 for j in range(7 if fore else 5):
  v=(j+.51)/(7 if fore else 5)
  ps=[loc(.035+.925*t/19, .40*(1-t/19)*math.exp(-t/8)+v*(1-(1-t/19)*math.exp(-t/8)))+Z*.028 for t in range(20)]
  tube(vmesh,ps,[.066*(1-t/19)+.019*t/19 for t in range(20)],75,6)
 for j in range(6):
  u=.54+.055*j;ps=[loc(u+.11*t/9,.13+.69*(j+t/9)/7)+Z*.026 for t in range(10)]
  tube(vmesh,ps,[.027-.009*t/9 for t in range(10)],75,5)
 done(m,f'08-{name}wing-{s}',maculae=len(spots),pigment_triangles_per_side=count,closed_membrane=True,axis_length_mm=L)
 done(vmesh,f'09-{name}wing-veins-{s}',venation='original structural proxy, not a taxonomic vein map')
for s in [-1,1]:
 wing(s,False);wing(s,True)
json.dump(man,open(D/'organ-manifest.json','w'),indent=2);S['description']='Editable metric original. Species reference specimen only. No ecological placement or production activation.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T098-V01.blend'),compress=True)
