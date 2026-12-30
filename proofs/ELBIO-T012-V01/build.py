"""Original bramble aggregate fruiting cane external morphology. No donor geometry."""
import bpy,bmesh,math,random,json
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
D=Path(__file__).resolve().parent; R=random.Random(120031)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new('ELBIO-T012-V01 | fruiting bramble aggregate');S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T012-V01';C['scientific_name']='Rubus fruticosus agg.'; C['growth_stage']='Summer fruiting aggregate, mixed ripeness; microspecies indeterminate';C['quality']='HOLD'
C['source']='LWT Woodberry Wetlands reedbed patches; Newham SINC 2025 Forest Lane Park aggregate; Flora NZ aggregate dimensions; Emoke Denes London reference images, 5 July 2011'
Mspec={71:('Angled woody cane and recurved prickles',(.17,.092,.044),.64,.001),72:('Dentate leaflet adaxial',(.052,.12,.028),.36,.00025),73:('Leaflet abaxial pubescent',(.105,.19,.085),.68,.00025),74:('Leaf midrib, stipules, calyx and pedicel',(.19,.25,.095),.55,.0004),75:('Green unripe drupelets',(.17,.29,.046),.25,.001),76:('Red veraison drupelets',(.29,.029,.025),.22,.001),77:('Glossy purple-black ripe drupelets',(.018,.009,.027),.19,.001)}
M={}
for role,(name,c,r,d) in Mspec.items():
 m=bpy.data.materials.new(f'TexMat {role} | {name}'); m.diffuse_color=(*c,1);m.use_nodes=True;m['TexMat_role']=role;m['texmat.thickness_m']=d;m['texmat.scope']='external organ visual proxy';m['texmat.layers']='cuticle | pigmented tissue | underlying support proxy';m['texmat.layer_basis']='illustrative materials not measured histology'
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.30
 p.inputs['Coat Weight'].default_value=.24 if role>=75 else .06;p.inputs['Coat Roughness'].default_value=.17
 p.inputs['Subsurface Weight'].default_value=.06 if role>=75 else .035
 uv=n.new('ShaderNodeTexCoord');vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(420,230,1);l.new(uv.outputs['UV'],vec.inputs[0])
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=3.;l.new(vec.outputs['Vector'],noise.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*(v*.58 for v in c),1);ramp.color_ramp.elements[1].color=(*(min(1,v*1.22) for v in c),1);l.new(noise.outputs['Fac'],ramp.inputs['Fac']);l.new(ramp.outputs['Color'],p.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.00009 if role<=74 else .000025;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal']);M[role]=m
import sys;sys.path.insert(0,str(D));import primitives as P
P.M=M;P.C=C
Mesh=P.Mesh;tube=P.tube;shell=P.shell;bez=P.bez;axes=P.axes; Z=V((0,0,1))
woody=Mesh();leaf=Mesh();veins=Mesh();fruit=Mesh();calyx=Mesh();prickles=Mesh()
manifest={'canes':[],'leaves':[],'fruits':[],'prickles':0,'scope':'original aggregate-informed external morphology; no exact microspecies or surveyed plant; no roots or internal seed anatomy'}
def ellipsoid(m,center,d,rxy,rz,role,N=8,K=6):
 d=d.normalized();a,b=axes(d); rings=[]
 top=m.vert(center+d*rz);bottom=m.vert(center-d*rz)
 for k in range(1,K):
  phi=pi*k/K
  rings.append([m.vert(center+d*(rz*cos(phi))+(a*cos(2*pi*j/N)+b*sin(2*pi*j/N))*rxy*sin(phi)) for j in range(N)])
 # UV metric sphere approximate circumference and longitudinal distance; no pole degeneracy.
 U=2*pi*rxy;L=pi*rz
 for j in range(N):
  k=(j+1)%N;u0=U*j/N;u1=U*(j+1)/N
  m.face([top,rings[0][j],rings[0][k]],[((u0+u1)/2,0),(u0,L/K),(u1,L/K)],role)
  for i in range(len(rings)-1):m.face([rings[i][j],rings[i+1][j],rings[i+1][k],rings[i][k]],[(u0,L*(i+1)/K),(u0,L*(i+2)/K),(u1,L*(i+2)/K),(u1,L*(i+1)/K)],role)
  m.face([bottom,rings[-1][k],rings[-1][j]],[((u0+u1)/2,L),(u1,L*(K-1)/K),(u0,L*(K-1)/K)],role)
def thorn(p,d,axis,L):
 a=d.normalized();u=axis.normalized()
 pts=[p,p+a*L*.53+u*L*.11,p+a*L*.77+u*L*.45,p+a*L*.61+u*L*.76]
 tube(prickles,pts,[L*.24,L*.18,L*.09,L*.022],71,6);manifest['prickles']+=1
def cane(points,rad,tag,prickle=1):
 tube(woody,points,[rad*(1-.68*i/(len(points)-1)) for i in range(len(points))],71,8)
 ss=sum((b-a).length for a,b in zip(points,points[1:]))
 manifest['canes'].append({'name':tag,'path_m':ss,'base_radius_m':rad})
 if prickle:
  for i in range(2,len(points)-2,2):
   q=points[i];d=(points[i+1]-points[i-1]).normalized();u,v=axes(d);ang=R.uniform(0,2*pi);out=(u*cos(ang)+v*sin(ang));r=rad*(1-.68*i/(len(points)-1))
   thorn(q+out*r*.80,out,-d,R.uniform(.003,.008))
def leaflet(origin,d,L,W,group,terminal):
 d=d.normalized();side=d.cross(Z).normalized();n=side.cross(d).normalized()
 # broad ovate taper, serration along true margins, slightly rugose cross-section.
 f=R.uniform(.85,1.15);phase=R.uniform(-.7,.7);curv=R.uniform(.12,.23)
 def fn(t,q):
  s=.035+.965*sin(pi*(.07+.93*t))**.82
  tooth=(.88+.12*(.5+.5*cos(2*pi*12*t+phase))) if .08<t<.94 else 1.
  return origin+d*L*t+side*(q*W*.5*s*(1-(1-tooth)*abs(q)**3))+n*L*(curv*sin(pi*t)-.14*t*t+.028*q*q*sin(pi*t)+.008*sin(t*14*pi)*abs(q))
 # finite tip width avoids degenerate UV geometry
 shell(leaf,fn,n,L,W,.00024,(72,73),36,8)
 pts=[fn(i/16,0)+n*.00016 for i in range(17)]
 tube(veins,pts,[.00065*(1-.93*i/16) for i in range(17)],74,6)
 for t in [.18,.32,.47,.62,.74]:
  for q in [-1,1]:
   a=fn(t,0)+n*.0002;b=fn(min(.95,t+.10),q*.57)+n*.00017;c=fn(min(.97,t+.17),q*.9)+n*.00015
   tube(veins,[a,b,c],[.00018,.000105,.000035],74,5)
 manifest['leaves'].append({'group':group,'terminal':terminal,'length_m':L,'width_m':W,'origin':list(origin),'direction':list(d)})
def compound(p,d,L,group,count=5):
 d=d.normalized();side=d.cross(Z).normalized();hub=p+d*.055+Z*.012
 tube(veins,[p,(p+hub)*.5+Z*.005,hub],[.0017,.00135,.0010],74,7)
 # paired narrow stipules and actual petiolules at shared hub
 for j in (-1,1):
  u=(d*.25+side*j*.90+Z*.28).normalized();n=u.cross(side).normalized()
  shell(calyx,lambda t,q:p+u*.012*t+side*q*.0017*(.08+.92*sin(pi*t)),n,.012,.0034,.00018,74,7,4)
 specs=[(0,1.0)]
 if count==5:specs+=[(-1,.83),(1,.83),(-2,.57),(2,.57)]
 else:specs +=[(-1,.79),(1,.79)]
 for j,k in specs:
  orient=(d*(1 if j==0 else .54 if abs(j)==1 else -.14)+side*j*.72+Z*R.uniform(-.18,.20)).normalized()
  start=hub+orient*(.014 if j==0 else .009)
  tube(veins,[hub,start],[.0011,.00078],74,6)
  l=L*k*R.uniform(.94,1.06);w=l*R.uniform(.46,.68)
  leaflet(start,orient,l,w,group,j==0)
# 3 tangled arching canes with differentiated height, arc and branching.
cpr=[((-.09,-.04,.009),(-.24,.02,.44),(-.27,-.13,.88),(.22,-.29,.65),.010),((.025,.03,.008),(.21,.22,.35),(.48,.16,.74),(.57,-.04,.48),.0085),((-.04,.06,.008),(-.32,.31,.30),(-.55,.25,.58),(-.61,.03,.29),.0075)]
for k,(a,b,c,d,r) in enumerate(cpr):
 pts=bez(V(a),V(b),V(c),V(d),32);cane(pts,r,f'cane_{k}')
 for j,i in enumerate([7,11,15,19,23,27,30]):
  p=pts[i];tangent=(pts[min(i+1,32)]-pts[i-1]).normalized()
  ang=(j*2.4+k*1.7)% (2*pi);out=V((cos(ang),sin(ang),R.uniform(-.14,.40))).normalized()
  # short secondary lateral with a further leaf cluster for fullness.
  q=p+out*R.uniform(.07,.115)+Z*.014
  cane([p,p.lerp(q,.5)+Z*.022,q],.0025,f'lateral_{k}_{j}',0)
  compound(q,out,R.uniform(.059,.096),f'{k}-{j}',5 if j%4!=0 else 3)
  if j in [2,4,5]:
   u=(out*.4+V((-sin(ang),cos(ang),.6))*.8).normalized();qq=q+u*.115
   cane([q,q.lerp(qq,.5),qq],.002,f'extension_{k}_{j}',0);compound(qq,u,R.uniform(.055,.081),f'{k}-{j}-2',5)
# Deliberate mature fruiting panicles: branched pedicels, reflexed five-sepal calyces, individual volume drupelets.
def berry(base,d,diam,length,ripeness,tag):
 d=d.normalized();a,b=axes(d)
 core=base+d*length*.39
 ellipsoid(calyx,core,d,diam*.26,length*.40,74,10,6)
 for j in range(5):
  ang=j*2*pi/5+R.uniform(-.07,.07);u=a*cos(ang)+b*sin(ang);side=d.cross(u).normalized();normal=side.cross(u).normalized()
  L=.0055
  shell(calyx,lambda t,q:base+u*L*t-d*.003*t*t+side*q*.0018*(.06+.94*sin(pi*t)),normal,L,.0036,.00018,74,8,4)
 # irregular compact overlapping drupelets on receptacle, no independent fruit balls.
 count=0;rad=diam*.5
 for row,(h,n,rr) in enumerate([(0.10,7,.62),(.29,9,.83),(.50,10,.84),(.70,8,.76),(.87,5,.47)]):
  for j in range(n):
   angle=2*pi*(j+.42*(row%2))/n+R.uniform(-.055,.055)
   out=a*cos(angle)+b*sin(angle)
   p=base+d*length*h+out*(rad*rr*.79)
   r=rad*R.uniform(.23,.285)
   role=ripeness
   if ripeness==76 and R.random()<.13: role=75
   ellipsoid(fruit,p,(out*.8+d*.48).normalized(),r,r*R.uniform(.9,1.18),role,8,6);count+=1
 ellipsoid(fruit,base+d*length*.96,d,rad*.24,rad*.26,ripeness,8,6);count+=1
 manifest['fruits'].append({'id':tag,'base':list(base),'axis':list(d),'nominal_length_m':length,'nominal_diameter_m':diam,'drupelets':count,'ripeness':ripeness})
# Front-facing fruit cluster intentionally available for macro inspection; exact origin tied to actual cane.
for k,(aa,bb,cc,dd,rr) in enumerate(cpr):
 basepts=bez(V(aa),V(bb),V(cc),V(dd),32)
 for j,point in enumerate([basepts[24],basepts[30]]):
  out=V((.16 if k==0 else -.12 if k==1 else -.18,-.92,.31+j*.08)).normalized();tip=point+out*.125
  cane([point,point.lerp(tip,.5)+Z*.013,tip],.0026,f'panicle_{k}_{j}',0)
  a,b=axes(out)
  for i in range(5):
   attach=point.lerp(tip,.34+.15*i);direction=(out*.55+a*cos(i*2.4)*.74+b*sin(i*2.4)*.74+V((0,0,-.45))).normalized()
   end=attach+direction*R.uniform(.027,.055);tube(veins,[attach,attach.lerp(end,.55)+Z*.007,end],[.0009,.00078,.00058],74,6)
   role=[75,76,77,76,77][(i+j+k)%5]
   berry(end,direction,R.uniform(.0105,.0158),R.uniform(.0125,.0178),role,f'panicle{k}{j}-fruit{i}')
# six editable organ groups with separate topology for local edits.
for mesh,name,meta in [(woody,'01 Angled branching canes',{'group':'canes'}),(leaf,'02 Serrate compound leaflets',{'group':'leaflets'}),(veins,'03 Petioles and raised venation',{'group':'veins and rachises'}),(calyx,'04 Receptacles calyces and stipules',{'group':'fertile stalk and stipules'}),(prickles,'05 Recurved cane prickles',{'group':'prickles'}),(fruit,'06 Individual aggregate drupelets',{'group':'drupelets'})]:mesh.finish(name,meta)
json.dump(manifest,open(D/'organ-manifest.json','w'),indent=2)
S.unit_settings.scale_length=1;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T012-V01.blend'),compress=True)
