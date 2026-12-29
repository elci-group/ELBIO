"""ELBIO T014 common nettle: morphology-based geometry, independent of texture/photo pixels."""
import bpy,math,random,json,os
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
R=random.Random(140021);D=Path('/tmp/elbio-wave21-nettle');bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
root=bpy.data.collections.new('ELBIO-T014-V02 | pistillate common nettle');scene.collection.children.link(root);root.asset_mark()
root['asset_id']='ELBIO-T014-V02';root['scientific_name']='Urtica dioica L.';root['growth_stage']='rhizomatous pistillate flowering perennial; source-informed not specimen reconstruction';root['material_scope']='external geometric proxy volumes; not measured tissues';root['quality']='HOLD'
review=bpy.data.collections.new('REVIEW STUDIO | excluded from native stream');scene.collection.children.link(review)
roles={
71:('Four-angled green stem and petiole',(.087,.19,.025),.49,.0005,'stem_petiole'),
72:('Deep green serrated lamina',(.024,.115,.015),.66,.00024,'lamina'),
73:('Pale underside vein and stipule',(.13,.23,.048),.58,.00018,'vein_stipule'),
74:('Green pistillate perianth',(.16,.24,.052),.58,.0001,'perianth'),
75:('Pale ovary and stigma',(.43,.44,.21),.67,.00008,'stigma_ovary'),
76:('Translucent-looking stinging hairs',(.52,.58,.30),.32,.000035,'hair_visual_proxy'),
77:('Ochre rhizome and roots',(.17,.10,.025),.76,.0004,'root')}
mats={}
for i,(name,c,r,t,role) in roles.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.10 if i in (72,75,76) else .16
 m['TexMat_role']=i;m['texmat.role']=role;m['texmat.thickness_m']=t;m['texmat.optical']='botanical_dielectric_visual_proxy';m['physical_scope']='appearance and closed shell proxy, no measured histology or BRDF'
 nd=m.node_tree.nodes;lk=m.node_tree.links;uv=nd.new('ShaderNodeTexCoord');tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=110 if i<74 else 420;tex.inputs['Detail'].default_value=3
 lk.new(uv.outputs['UV'],tex.inputs['Vector']);cr=nd.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*(x*.55 for x in c),1);cr.color_ramp.elements[1].color=(*(x*1.32 for x in c),1);lk.new(tex.outputs['Fac'],cr.inputs[0]);lk.new(cr.outputs['Color'],p.inputs['Base Color']);bn=nd.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.10 if i<74 else .23;bn.inputs['Distance'].default_value=.00004 if i<74 else .000025;lk.new(tex.outputs['Fac'],bn.inputs['Height']);lk.new(bn.outputs[0],p.inputs['Normal'])
 if i<74:p.inputs['Coat Weight'].default_value=.003;p.inputs['Subsurface Weight'].default_value=.005
 mats[i]=m
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.uv=[];self.r=[]
 def vert(self,p):self.v.append(tuple(p));return len(self.v)-1
 def face(self,ids,uv,role):self.f.append(ids);self.uv.append(uv);self.r.append(role)
 def close(self,name,coll,props={}):
  if not self.f:return
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();o=bpy.data.objects.new(name,me);coll.objects.link(o)
  for i in roles:me.materials.append(mats[i])
  lay=me.uv_layers.new(name='MetricUV')
  for i,f in enumerate(me.polygons):
   f.material_index=self.r[i]-71;f.use_smooth=True
   for j,li in enumerate(f.loop_indices):lay.data[li].uv=self.uv[i][j]
  for k,v in props.items():o[k]=v
  return o
def tube(m,pts,rads,rs,n=8):
 rings=[];dist=[0.]
 for i,p in enumerate(pts):
  if i:dist.append(dist[-1]+(p-pts[i-1]).length)
  t=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized();u=t.cross(V((0,0,1)))
  if u.length<1e-5:u=t.cross(V((0,1,0)))
  u.normalize();v=t.cross(u).normalized();rings.append([m.vert(p+rads[i]*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n))) for j in range(n)])
 for i in range(len(pts)-1):
  rr=rs[i] if isinstance(rs,list) else rs
  for j in range(n):
   k=(j+1)%n;uv=[(j/n*2*pi*rads[i],dist[i]),((j+1)/n*2*pi*rads[i],dist[i]),((j+1)/n*2*pi*rads[i+1],dist[i+1]),(j/n*2*pi*rads[i+1],dist[i+1])];m.face((rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]),uv,rr)
 for i,rev in [(0,True),(-1,False)]:
  cen=m.vert(pts[i]);rr=(rs[0 if i==0 else -1] if isinstance(rs,list) else rs)
  for j in range(n):
   k=(j+1)%n;f=[cen,rings[i][j],rings[i][k]];uv=[(0,0),(rads[i]*cos(2*pi*j/n),rads[i]*sin(2*pi*j/n)),(rads[i]*cos(2*pi*k/n),rads[i]*sin(2*pi*k/n))]
   if rev:f.reverse();uv.reverse()
   m.face(f,uv,rr)
import bmesh
def frame(d):
 d=d.normalized();u=d.cross(V((0,0,1)))
 if u.length<1e-5:u=d.cross(V((0,1,0)))
 u.normalize();return u,d.cross(u).normalized()
stem,leafmesh,flower,roots=Mesh(),Mesh(),Mesh(),Mesh()
manifest={'shoots':[],'nodes':[],'leaves':[],'panicles':[],'flowers':[],'hairs':[],'roots':[]}
def hair(m,p,d,L,tag):
 d=d.normalized();q=p+d*L
 tube(m,[p,p+d*L*.2,q],[.000055,.000033,.000004],76,3)
 manifest['hairs'].append({'id':tag,'length_m':L})
def leaf(base,az,L,W,tag,young=False):
 d=V((cos(az),sin(az),R.uniform(.26,.62) if young else R.uniform(-.42,-.10))).normalized();u0=V((-sin(az),cos(az),0));n0=d.cross(u0).normalized();roll=R.uniform(-.31,.31);u=(u0*cos(roll)+n0*sin(roll)).normalized();normal=d.cross(u).normalized()
 pet=R.uniform(.025,.039);b=base+d*pet+normal*.002
 tube(stem,[base,base+d*pet*.45,b],[.0011,.0008,.00065],71,6)
 # Cordate basal notch, 18 alternating coarse serrations per margin, narrow acuminate apex.
 N=40;M=4;th=.00025;phase=R.uniform(0,6.28);droop=R.uniform(.18,.36)*L
 def pos(t,q):
  w=W*.5*(.68+.32*sin(pi*min(1,t/.42))) if t<.42 else W*.5*max(.018,((1-t)/.58)**1.25)
  if t>.05 and t<.94:w*=1-((.19+.04*sin(t*10+phase)) if round(t*N)%2==0 else 0)
  # base edge folds backward while midrib attachment remains at zero
  setback=-.16*L*abs(q)**1.5*max(0,1-t/.18)
  z=.075*W*(1-q*q)-.034*W*cos(12*pi*t+2.4*abs(q))*abs(q)**1.2+.018*W*sin(7*pi*t+phase)*abs(q)**1.8-droop*t*t
  return b+d*(t*L+setback)+u*(q*w)+normal*z
 ids=[]
 for side in [1,-1]:
  for i in range(N+1):
   for j in range(M+1):ids.append(leafmesh.vert(pos(i/N,j*2/M-1)+normal*(side*th/2)))
 S=(N+1)*(M+1);row=M+1
 for i in range(N):
  for j in range(M):
   k=i*row+j
   for side in [0,1]:
    ix=[k,k+1,k+row+1,k+row];uv=[(W*j/M,L*i/N),(W*(j+1)/M,L*i/N),(W*(j+1)/M,L*(i+1)/N),(W*j/M,L*(i+1)/N)]
    if side:ix=[x+S for x in ix[::-1]];uv=uv[::-1]
    leafmesh.face([ids[x] for x in ix],uv,72)
 def edge(a,c):
  l=(V(leafmesh.v[ids[a]])-V(leafmesh.v[ids[c]])).length
  leafmesh.face([ids[x] for x in [a,c,c+S,a+S]],[(0,0),(l,0),(l,th),(0,th)],72)
 for i in range(N):
  for j in [0,M]:edge(i*row+j,(i+1)*row+j)
 for i in [0,N]:
  for j in range(M):edge(i*row+j,i*row+j+1)
 # Midrib and 5 pairs of veins fan from near the base / midrib to edge, raised below.
 tube(leafmesh,[pos(t,0)-normal*.00013 for t in [0,.15,.32,.49,.66,.83,.98]],[.00062,.00048,.00036,.00026,.00019,.00012,.000035],73,5)
 for sign in [-1,1]:
  for k in range(5):
   t=.04+.136*k;end=min(.94,t+.26-.022*k)
   pp=[pos(t+(end-t)*j/4,sign*(j/4)**.77)-normal*.00012 for j in range(5)]
   tube(leafmesh,pp,[.00028,.00023,.00017,.00010,.000035],73,4)
 for k in range(22):
  t=R.uniform(.06,.91);q=R.uniform(-.87,.87);side=1 if k%3 else -1
  hair(leafmesh,pos(t,q)+normal*side*th/2,normal*side+d*.2,R.uniform(.00055,.00165),f'{tag}-H{k:02}')
 manifest['leaves'].append({'id':tag,'length_m':L,'width_m':W,'teeth_per_side':18,'petiole_m':pet,'base':list(b),'tip':list(pos(1,0)),'basal_shape':'cordate','vein_pairs':5})
 return b
def tepal(p,d,role,L,W):
 # Separate narrow closed lobes, taper from actual small basal width
 pts=[p+d*L*t for t in [0,.4,.77,1]]
 tube(flower,pts,[W*.17,W*.50,W*.43,W*.04],role,4)
def panicle(base,a,L,tag):
 rad=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0));up=V((0,0,1))
 def ax(t):return base+rad*(L*t)+up*(.019*sin(pi*t)-.047*t*t)
 points=[ax(i/8) for i in range(9)]
 tube(flower,points,[.00085*(1-i/10) for i in range(9)],71,5)
 manifest['panicles'].append({'id':tag,'center':list(ax(.55)),'span_m':L,'branches':6})
 for k in range(6):
  t=.18+.136*k;p=ax(t);sign=1 if k%2 else -1
  branch=side*sign*R.uniform(.004,.013)+rad*.003+up*R.uniform(-.006,.004)
  end=p+branch;tube(flower,[p,p+branch*.55,end],[.00035,.00024,.00010],71,4)
  for j in range(7):
   ang=2*pi*j/7+R.uniform(-.4,.4);rr=R.uniform(.0005,.00155)
   center=p+branch*(.45+.55*(j%3)/2)+side*cos(ang)*rr+up*sin(ang)*rr+rad*.00024*j
   axis=(rad*.2+up*.5+side*cos(ang)*.45).normalized();u,v=frame(axis)
   # four unequal tepals around one ovary; no petals or stamens on this female plant
   L0=R.uniform(.0025,.0039);L1=R.uniform(.0012,.0015)
   for q in range(4):
    dd=u*cos(pi*q/2)+v*sin(pi*q/2)
    tepal(center+dd*.00028,(axis+dd*.32).normalized(),74,L0 if q%2==0 else L1,.0007 if q%2==0 else .00055)
   tube(flower,[center,center+axis*.00065,center+axis*.0013],[.00014,.00042,.00021],75,5)
   # compact pale brush stigma using few minute arms, not full histology
   for q in range(3):
    dd=u*cos(2*pi*q/3)+v*sin(2*pi*q/3);p0=center+axis*.0012
    tube(flower,[p0,p0+axis*.00045+dd*.0002,p0+axis*.00064+dd*.00035],[.00007,.000045,.000015],75,3)
   manifest['flowers'].append({'id':f'{tag}-{k}-{j}','outer_tepal_m':L1,'inner_tepal_m':L0,'sex':'pistillate','tepal_count':4})
 # sparsely spaced rachis hairs
 for k in range(8):hair(flower,ax((k+.2)/8)+up*.00045,up+side*.25,R.uniform(.0004,.0012),f'{tag}-H{k}')
for si,(origin,H,phase) in enumerate([(V((-.055,-.025,0)),.78,.18),(V((.075,.035,0)),.66,1.1)]):
 def point(z):return origin+V((.060*(z/H)**2*cos(phase)+.010*sin(pi*z/H),.047*(z/H)**2*sin(phase),z))
 ns=9;zs=[.055+(H-.095)*i/8+R.uniform(-.012,.012) for i in range(ns)]
 pts=[point(z) for z in [0]+zs+[H]]
 tube(stem,pts,[.0034*(1-.78*i/(len(pts)-1)) for i in range(len(pts))],71,4)
 manifest['shoots'].append({'id':f'S{si}','height_m':H,'nodes':ns,'sex':'pistillate','four_angled':True})
 for k,z in enumerate(zs):
  p=point(z);a=phase+k*pi/2+R.uniform(-.08,.08)
  L=R.uniform(.088,.136)*(1-.41*max(0,(k-4)/4));L=max(.055,L);W=R.uniform(.43,.53)*L
  W=max(.025,min(.06,W))
  manifest['nodes'].append({'id':f'S{si}-N{k}','z_m':z,'azimuth_rad':a,'opposite_leaf_count':2})
  for q in range(2):
   az=a+pi*q;rad=V((cos(az),sin(az),0));offset=rad*(.0033*(1-.73*k/8))
   leaf(p+offset,az,L*R.uniform(.95,1.02),W, f'S{si}-N{k}-L{q}',k>=7)
   # paired linear stipules on each side of petiole base (4 per node)
   for v in [-1,1]:
    dd=V((cos(az+.5*v),sin(az+.5*v),1)).normalized();pl=R.uniform(.005,.008)
    tube(stem,[p+offset,p+offset+dd*pl*.55,p+offset+dd*pl],[.0008,.0006,.00004],73,5)
   if 4<=k<=7:panicle(p+offset,az+(.66 if q==0 else -.66),R.uniform(.041,.068),f'S{si}-N{k}-P{q}')
  for j in range(16):
   zz=z-(z-(zs[k-1] if k else 0))*(j+.35)/16
   a0=a+j*2.39996;rad=V((cos(a0),sin(a0),0));hair(stem,point(zz)+rad*(.0031*(1-.74*zz/H)),rad+V((0,0,.36)),R.uniform(.00065,.0018),f'S{si}-N{k}-H{j}')
 # young terminal folded pair
 for q in range(2):leaf(point(H),phase+q*pi,.055,.025,f'S{si}-AP{q}',True)
# connected horizontal rhizome and multiple fibrous lateral roots
baseA=V((-.055,-.025,-.021));baseB=V((.075,.035,-.023));mid=(baseA+baseB)*.5+V((0,.018,-.007))
tube(roots,[baseA,mid,baseB],[.004,.0038,.0038],77,8)
for i,b in enumerate([baseA,baseB]):
 tube(roots,[b,b+V((0,0,.026))],[.0038,.0032],77,6)
 for j in range(9):
  a=j*2.39996;rad=V((cos(a),sin(a),0));L=R.uniform(.045,.10);tip=b+rad*L*.72+V((0,0,-L*.52))
  tube(roots,[b,b+rad*L*.30+V((0,0,-.012)),tip],[.0011,.00065,.00012],77,5)
  manifest['roots'].append({'id':f'R{i}-{j}','length_proxy_m':L})
for m,n in [(stem,'STEM | decussate nodes / petioles / hairs'),(leafmesh,'LEAVES | cordate serrate lamina / veins / hairs'),(flower,'PISTILLATE | branched panicles / tepals / stigmas'),(roots,'RHIZOME | belowground support')]:
 o=m.close(n,root,{'asset_id':'ELBIO-T014-V02','physical_scope':'closed organ proxies; separate components not unioned'})
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();o.data.update()
root['local_source']='London Wildlife Trust Woodberry Wetlands wildlife, reedbed common nettle';root['source_morphology']='WFO wfo-0000416616; Thomé 1885; Flogaus-Faust 2012'
(D/'organ-manifest.json').write_text(json.dumps(manifest,indent=2))
print('ORGANS',[(k,len(v)) for k,v in manifest.items()])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T014-V02.blend'),compress=True)
