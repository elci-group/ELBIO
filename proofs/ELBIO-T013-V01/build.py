"""ELBIO T013 curled dock: morphology-based geometry, independent of texture/photo pixels."""
import bpy,math,random,json,os
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
R=random.Random(130019);D=Path('/tmp/elbio-wave19-dock');bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
root=bpy.data.collections.new('ELBIO-T013-V01 | mature fruiting curled dock');scene.collection.children.link(root);root.asset_mark()
root['asset_id']='ELBIO-T013-V01';root['scientific_name']='Rumex crispus L.';root['growth_stage']='mature summer fruiting perennial dock; source-informed not specimen reconstruction';root['material_scope']='external geometric proxy volumes; not measured tissues';root['quality']='HOLD'
review=bpy.data.collections.new('REVIEW STUDIO | excluded from native stream');scene.collection.children.link(review)
roles={
 71:('Ridged olive-green mature stem',(.043,.11,.019),.52,.0008,'stem'),
 72:('Crisped glossy olive leaf lamina',(.026,.115,.021),.42,.00025,'leaf_lamina'),
 73:('Leaf midrib and pale lateral venation',(.09,.18,.035),.49,.0006,'leaf_vein'),
 74:('Petiole and membranous ocrea',(.10,.15,.033),.56,.0003,'petiole_ochrea'),
 75:('Copper-brown papery enlarged fruit valve',(.095,.035,.010),.66,.00012,'fruit_valve'),
 76:('Warm grain and dark achene',(.16,.065,.016),.52,.00055,'fruit_grain_achene'),
 77:('Fusiform ochre rootstock and rootlets',(.14,.075,.021),.74,.0011,'rootstock')}
mats={}
for i,(name,c,r,t,role) in roles.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.17 if i in (72,75,76) else .23
 m['TexMat_role']=i;m['texmat.role']=role;m['texmat.thickness_m']=t;m['texmat.optical']='botanical_dielectric_visual_proxy';m['physical_scope']='appearance and closed shell proxy, no measured histology or BRDF'
 nd=m.node_tree.nodes;lk=m.node_tree.links;uv=nd.new('ShaderNodeTexCoord');tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11 if i<74 else 16;tex.inputs['Detail'].default_value=3
 lk.new(uv.outputs['UV'],tex.inputs['Vector']);cr=nd.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*(x*.55 for x in c),1);cr.color_ramp.elements[1].color=(*(x*1.32 for x in c),1);lk.new(tex.outputs['Fac'],cr.inputs[0]);lk.new(cr.outputs['Color'],p.inputs['Base Color']);bn=nd.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.10 if i<74 else .23;bn.inputs['Distance'].default_value=.00004 if i<74 else .000025;lk.new(tex.outputs['Fac'],bn.inputs['Height']);lk.new(bn.outputs[0],p.inputs['Normal'])
 if i==75:
  vor=nd.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=7.;lk.new(uv.outputs['UV'],vor.inputs['Vector'])
  ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.005;ramp.color_ramp.elements[0].color=(.145,.072,.024,1);ramp.color_ramp.elements[1].position=.065;ramp.color_ramp.elements[1].color=(*c,1)
  lk.new(vor.outputs['Distance'],ramp.inputs[0]);lk.new(ramp.outputs['Color'],p.inputs['Base Color'])
 if i<74:p.inputs['Coat Weight'].default_value=.022;p.inputs['Subsurface Weight'].default_value=.015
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
   k=(j+1)%n;uv=[(j/n,dist[i]/.01),((j+1)/n,dist[i]/.01),((j+1)/n,dist[i+1]/.01),(j/n,dist[i+1]/.01)];m.face((rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]),uv,rr)
 for i,rev in [(0,True),(-1,False)]:
  cen=m.vert(pts[i]);rr=(rs[0 if i==0 else -1] if isinstance(rs,list) else rs)
  for j in range(n):
   k=(j+1)%n;f=[cen,rings[i][j],rings[i][k]];uv=[(.5,.5),(.5+.5*cos(2*pi*j/n),.5+.5*sin(2*pi*j/n)),(.5+.5*cos(2*pi*k/n),.5+.5*sin(2*pi*k/n))]
   if rev:f.reverse();uv.reverse()
   m.face(f,uv,rr)
import bmesh
def frame(d):
 d=d.normalized();u=d.cross(V((0,0,1)))
 if u.length<1e-5:u=d.cross(V((0,1,0)))
 u.normalize();return u,d.cross(u).normalized()
stem=Mesh();leafmat=Mesh();fruitmat=Mesh();rootmat=Mesh()
manifest={'leaves':[],'racemes':[],'fruits':[],'roots':[]}
def leaf(base,az,L,W,pet,angle,ident):
 # Non-planar tapered lamina with independent marginal undulations; external proxy, no measured histology.
 d=V((cos(az)*cos(angle),sin(az)*cos(angle),sin(angle))).normalized()
 u=V((-sin(az),cos(az),0));v=d.cross(u).normalized()
 b=base+d*pet+V((0,0,.007));tube(stem,[base,base+d*pet*.5+V((0,0,.003)),b],[.0021,.0016,.0011],74,6)
 N=24;M=8;pts=[];amp=R.uniform(.0018,.004);phase=R.uniform(0,2*pi);freq=R.uniform(6,9);curve=R.uniform(.02,.075)*L
 width=lambda t:W*.5*max(.018,sin(pi*t)**.84)*(1.28-.5*t)
 def pos(t,q):
  w=width(t);ir=1+.11*abs(q)**3*sin(2*pi*freq*t+(phase if q>=0 else phase+1.3))
  wave=amp*abs(q)**3*sin(2*pi*freq*t+(phase if q>=0 else phase+1.3))*sin(pi*t)**.5
  center=b+d*(L*t)+V((0,0,curve*sin(pi*t)-.11*L*t*t))
  return center+u*(q*w*ir)+v*(wave-.004*L*q*q+.0012*(1-q*q)*sin(pi*t))
 for side in [1,-1]:
  for i in range(N+1):
   t=i/N
   for j in range(M+1):
    q=j*2/M-1;pts.append(leafmat.vert(pos(t,q)+v*(side*.00013)))
 stride=(N+1)*(M+1);row=M+1
 for i in range(N):
  for j in range(M):
   a=i*row+j
   for side in [0,1]:
    ids=[a,a+1,a+row+1,a+row];uv=[(j/M,i*L/.01),((j+1)/M,i*L/.01),((j+1)/M,(i+1)*L/.01),(j/M,(i+1)*L/.01)]
    if side:ids=[x+stride for x in ids[::-1]];uv=uv[::-1]
    leafmat.face([pts[k] for k in ids],uv,72)
 # Closed margins and ends, nondegenerate per-face UV coordinates.
 for i in range(N):
  for j in [0,M]:
   a=i*row+j;b0=(i+1)*row+j;leafmat.face([pts[k] for k in [a,b0,b0+stride,a+stride]],[(0,0),(1,0),(1,1),(0,1)],72)
 for i in [0,N]:
  for j in range(M):
   a=i*row+j;leafmat.face([pts[k] for k in [a,a+1,a+1+stride,a+stride]],[(0,0),(1,0),(1,1),(0,1)],72)
 # Midrib and alternating secondary veins attached to real surface points, taper below 0.15mm.
 mp=[pos(i/12,0)+v*.00020 for i in range(13)]
 tube(leafmat,mp,[.00045*(1-.85*i/12) for i in range(13)],73,5)
 for i in range(2,12):
  t=i/13
  for sign in [-1,1]:
   tube(leafmat,[pos(t,0)+v*.00018,pos(t+.033,sign*.49)+v*.00016,pos(min(.985,t+.075),sign*.92)+v*.00014],[.00016,.000105,.000038],73,4)
 manifest['leaves'].append(dict(id=ident,length_m=L,max_nominal_width_m=W,petiole_m=pet,margin_wave_amplitude_m=amp,margin_cycles=freq,base=list(base),leaf_tip=list(pos(1,0))))
# fusiform vertical rootstock with non-uniform lateral rootlets.
tube(rootmat,[V((0,0,.008)),V((0,0,-.025)),V((.006,.003,-.075)),V((.012,.006,-.122)),V((.018,.011,-.192)),V((.03,.014,-.245))],[.008,.013,.009,.0058,.0028,.0007],77,10)
for i in range(14):
 a=R.uniform(0,2*pi);z=-R.uniform(.028,.16);p=V((.001,.002,z));L=R.uniform(.035,.10);t=p+V((cos(a)*L,sin(a)*L,-L*.65))
 tube(rootmat,[p,p*.5+t*.5+V((0,0,-.008)),t],[.00065,.00044,.00009],77,5);manifest['roots'].append(dict(length_proxy=(t-p).length,base=list(p),tip=list(t)))
# A mature main stem with slight curved and tapering axis. Basal leaves persist but several are oriented outward/down.
def main(t):return V((.019*t*t+.012*sin(pi*t),.014*sin(2*pi*t),1.08*t))
st=[main(.84*i/28)for i in range(29)]
tube(stem,st,[.0064*(1-.86*i/28) for i in range(29)],71,10)
for i in range(10):
 az=i*2.399963+R.uniform(-.25,.25);L=R.uniform(.13,.235);W=R.uniform(.035,.054);leaf(main(.018+.0034*i),az,L,W,R.uniform(.038,.077),R.uniform(.25,.85),'B%02d'%i)
for i,t in enumerate([.13,.21,.29,.35,.42,.49,.55,.61,.68]):
 L=R.uniform(.066,.145)*(1-.36*t);W=R.uniform(.013,.027)*(1-.3*t)
 az=i*2.399963+1.1;leaf(main(t),az,L,W,R.uniform(.012,.027),R.uniform(.14,.45),'C%02d'%i)
 # Membranous stipule collar: thin closed annulus around stem, optional sparse dry ocreae.
 p=main(t);r=.0064*(1-.86*t);h=.008*(1-.35*t)
 rings=[];n=8
 for z,rr in [(0,r*1.26),(h,r*1.07),(h,r*.96),(0,r*1.10)]:
  rings.append([stem.vert(p+V((rr*cos(2*pi*k/n),rr*sin(2*pi*k/n),z)))for k in range(n)])
 for j in range(4):
  for k in range(n):
   n0=(k+1)%n;j0=(j+1)%4;stem.face([rings[j][k],rings[j][n0],rings[j0][n0],rings[j0][k]],[(0,0),(1,0),(1,1),(0,1)],74)
def valve(m,origin,d,radial,L,W):
 # Broad ovate three-part papery perianth valve with shallow radial concavity, central keel.
 d=d.normalized();r=radial.normalized();u=d.cross(r).normalized()
 positions=[];N=4;M=3
 for side in [1,-1]:
  for i in range(N+1):
   t=i/N;w=W*.5*max(.08,sin(pi*t)**.73)*(1.18-.36*t)
   for j in range(M+1):
    q=2*j/M-1;off=.00030+.0010*sin(pi*t)**.8-.00032*q*q+side*.000065
    pp=origin+d*(L*t)+r*off+u*(w*q);positions.append(m.vert(pp))
 row=M+1;stride=(N+1)*row
 for i in range(N):
  for j in range(M):
   k=i*row+j
   m.face([positions[k],positions[k+1],positions[k+row+1],positions[k+row]],[(j/M,i/N),((j+1)/M,i/N),((j+1)/M,(i+1)/N),(j/M,(i+1)/N)],75)
   m.face([positions[k+stride+row],positions[k+stride+row+1],positions[k+stride+1],positions[k+stride]],[(j/M,(i+1)/N),((j+1)/M,(i+1)/N),((j+1)/M,i/N),(j/M,i/N)],75)
 for i in range(N):
  for j in [0,M]:
   a=i*row+j;b=(i+1)*row+j;m.face([positions[a],positions[b],positions[b+stride],positions[a+stride]],[(0,0),(1,0),(1,1),(0,1)],75)
 for i in [0,N]:
  for j in range(M):
   a=i*row+j;m.face([positions[a],positions[a+1],positions[a+1+stride],positions[a+stride]],[(0,0),(1,0),(1,1),(0,1)],75)
 # Raised oval grain/tubercle on the outside of each enlarged inner tepal.
 gl=R.uniform(.0015,.00195);gp=origin+d*(L*.33)+r*.00127
 tube(m,[gp,gp+d*gl*.48+r*.00022,gp+d*gl],[.00019,.00043,.00011],76,4)
 return gl
def fruit(p,tangent,radial,tag):
 # Pedicel outward and slightly downward, articulated proxy; length within 1cm+ regional flora bounds.
 d=(radial*.80+V((0,0,-.40))+tangent*.15).normalized();L=R.uniform(.0033,.0062);base=p+d*L
 tube(fruitmat,[p,p+d*L*.56+V((0,0,.0003)),base],[.000105,.000088,.00006],71,4)
 axis=(d+V((0,0,-.23))).normalized();u,v=frame(axis)
 fl=R.uniform(.0038,.0055);fw=R.uniform(.0032,.0046)
 # Protected triangular/three-sided achene, separate geometry under 3 valves; not histology.
 tube(fruitmat,[base+axis*.0006,base+axis*.0015,base+axis*.00250],[.00032,.00086,.00030],76,3)
 gl=[];rot=R.uniform(0,2*pi)
 for k in range(3):
  a=rot+2*pi*k/3;r=(u*cos(a)+v*sin(a)).normalized()
  gl.append(valve(fruitmat,base,axis,r,fl*R.uniform(.96,1.03),fw*R.uniform(.96,1.03)))
 manifest['fruits'].append(dict(id=tag,base=list(base),valve_nominal_length_m=fl,valve_nominal_width_m=fw,tubercle_lengths_m=gl,pedicel_m=L))
def raceme(base,axis,L,whorls,tag):
 axis=axis.normalized();u,v=frame(axis);bend=u*R.uniform(.03,.09)*L+v*R.uniform(-.08,.08)*L
 ps=[base+axis*(L*i/whorls)+bend*((i/whorls)**2)for i in range(whorls+1)]
 tube(stem,ps,[.0021*(1-.72*i/whorls)for i in range(whorls+1)],71,6)
 manifest['racemes'].append(dict(id=tag,base=list(base),tip=list(ps[-1]),length_m=L,whorls=whorls))
 for i in range(1,whorls+1):
  p=ps[i];tangent=(ps[i]-ps[i-1]).normalized();u,v=frame(tangent)
  n=R.choice([7,8,9]) if i<whorls-2 else R.choice([5,6])
  for k in range(n):
   a=2*pi*k/n+i*.45+R.uniform(-.16,.16);radial=u*cos(a)+v*sin(a)
   fruit(p+radial*.0012+V((0,0,R.uniform(-.0025,.0025))),tangent,radial,f'{tag}-{i}-{k}')
# Central elongated clustered seedhead, six asymmetrical ascending side racemes.
raceme(main(.84),V((.04,.015,1)),.235,18,'CENTRE')
# Additional congested whorls on the actual upper main stem; no duplicate parallel central stalk.
for i in range(1,16):
 t=.50+.34*i/16;p=main(t);axis=(main(min(.84,t+.015))-main(t-.015)).normalized();u,v=frame(axis);n=R.choice([7,8,9])
 for k in range(n):
  a=2*pi*k/n+i*.45+R.uniform(-.12,.12);radial=u*cos(a)+v*sin(a)
  fruit(p+radial*.0018+V((0,0,R.uniform(-.0025,.0025))),axis,radial,f'MAIN-{i}-{k}')
for i,t in enumerate([.48,.54,.60,.65,.72,.79,.84]):
 a=i*2.399963+.63;axis=V((.48*cos(a),.48*sin(a),.88));L=R.uniform(.15,.255)*(1-.19*t)
 raceme(main(t),axis,L,R.randint(7,10),f'R{i+1}')
for m,n in [(rootmat,'Fusiform rootstock and fine roots'),(stem,'Main ridged stem, petioles, raceme axes and ocrea'),(leafmat,'19 crisply undulate leaf laminae and venation'),(fruitmat,'Three-valved achenes and grain tubercles')]:m.close(n,root)
for o in root.all_objects:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
root['source_scope']='Independent authored morphology from 1796 illustration, actual CC photos and WFO/Kew dimensions; not scanned individual.'
root['physical_scope']='External separate solid organ proxy including fruit valve shells; no measured histological density or tissue mechanics'
manifest['mainstem_additional_fruit_whorls']=15
manifest.update(leaf_count=len(manifest['leaves']),raceme_count=len(manifest['racemes']),fruit_count=len(manifest['fruits']),valve_count=3*len(manifest['fruits']),root_count=len(manifest['roots']))
(D/'organ-manifest.json').write_text(json.dumps(manifest,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T013-V01.blend'),compress=True)
print('CURLED DOCK',manifest['leaf_count'],manifest['raceme_count'],manifest['fruit_count'],manifest['valve_count'])
