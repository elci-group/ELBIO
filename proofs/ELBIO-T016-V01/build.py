"""ELBIO T016 meadow foxtail: morphology-based geometry, independent of texture/photo pixels."""
import bpy,math,random,json,os
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
R=random.Random(160020);D=Path('/tmp/elbio-wave20-foxtail');bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
root=bpy.data.collections.new('ELBIO-T016-V01 | flowering meadow foxtail');scene.collection.children.link(root);root.asset_mark()
root['asset_id']='ELBIO-T016-V01';root['scientific_name']='Alopecurus pratensis L.';root['growth_stage']='flowering perennial tuft; source-informed not specimen reconstruction';root['material_scope']='external geometric proxy volumes; not measured tissues';root['quality']='HOLD'
review=bpy.data.collections.new('REVIEW STUDIO | excluded from native stream');scene.collection.children.link(review)
roles={
71:('Glabrous green culm',(.055,.14,.025),.49,.0005,'culm'),
72:('Ribbed green blade',(.034,.145,.023),.48,.00016,'lamina'),
73:('Pale sheath and ligule',(.16,.22,.065),.55,.00013,'sheath_ligule'),
74:('Compressed olive glumes',(.10,.14,.034),.59,.00010,'glume'),
75:('Pale olive lemma',(.17,.19,.065),.57,.00010,'lemma'),
76:('Fine ciliate keel, awn and cream anther',(.29,.27,.12),.64,.000035,'cilia_awn_anther'),
77:('Fibrous roots',(.18,.105,.035),.75,.0004,'roots')}
mats={}
for i,(name,c,r,t,role) in roles.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.17 if i in (72,75,76) else .23
 m['TexMat_role']=i;m['texmat.role']=role;m['texmat.thickness_m']=t;m['texmat.optical']='botanical_dielectric_visual_proxy';m['physical_scope']='appearance and closed shell proxy, no measured histology or BRDF'
 nd=m.node_tree.nodes;lk=m.node_tree.links;uv=nd.new('ShaderNodeTexCoord');tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11 if i<74 else 16;tex.inputs['Detail'].default_value=3
 lk.new(uv.outputs['UV'],tex.inputs['Vector']);cr=nd.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*(x*.55 for x in c),1);cr.color_ramp.elements[1].color=(*(x*1.32 for x in c),1);lk.new(tex.outputs['Fac'],cr.inputs[0]);lk.new(cr.outputs['Color'],p.inputs['Base Color']);bn=nd.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.10 if i<74 else .23;bn.inputs['Distance'].default_value=.00004 if i<74 else .000025;lk.new(tex.outputs['Fac'],bn.inputs['Height']);lk.new(bn.outputs[0],p.inputs['Normal'])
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
stem,leafmat,headmat,rootmat=Mesh(),Mesh(),Mesh(),Mesh()
manifest={'culms':[],'leaves':[],'heads':[],'spikelets':[],'roots':[]}
def ribbon(m,b,d,u,L,W,role,curve,th,N=12,M=4):
 d=d.normalized();u=u.normalized();v=d.cross(u).normalized();pts=[]
 def pos(t,q):
  w=W/2*max(.025,min(1,(1-t)*1.9))*min(1,.72+t*3)
  return b+d*L*t+V((0,0,curve*t*t))+u*q*w+v*(.19*w*(1-q*q)+.05*w*sin(3*pi*t)*q)
 for sign in [1,-1]:
  for i in range(N+1):
   for j in range(M+1):
    pts.append(m.vert(pos(i/N,j*2/M-1)+v*sign*th/2))
 S=(N+1)*(M+1);row=M+1
 for i in range(N):
  for j in range(M):
   a=i*row+j
   for side in [0,1]:
    ids=[a,a+1,a+row+1,a+row];uv=[(W*j/M,L*i/N),(W*(j+1)/M,L*i/N),(W*(j+1)/M,L*(i+1)/N),(W*j/M,L*(i+1)/N)]
    if side:ids=[x+S for x in ids[::-1]];uv=uv[::-1]
    m.face([pts[k] for k in ids],uv,role)
 def edge(a,b):
  length=(V(m.v[pts[b]])-V(m.v[pts[a]])).length
  m.face([pts[k] for k in [a,b,b+S,a+S]],[(0,0),(length,0),(length,th),(0,th)],role)
 for i in range(N):
  for j in [0,M]:edge(i*row+j,(i+1)*row+j)
 for i in [0,N]:
  for j in range(M):edge(i*row+j,i*row+j+1)
 return pos(1,0)
def leaf(p,zaxis,a,L,W,tag):
 rad=V((cos(a),sin(a),0));u=V((-sin(a),cos(a),0));d=(rad*.75+zaxis*.66).normalized()
 # sheath wraps as a curved band, leaving an actual longitudinal slit rather than filling the culm
 sL=R.uniform(.025,.058);n=10;k=5;alpha=2*pi-.27;verts=[];th=.00016;r=.0019
 for sign in [1,-1]:
  for i in range(k+1):
   for j in range(n+1):
    q=a+alpha*j/n;rr=r+sign*th/2
    verts.append(stem.vert(p+zaxis*(sL*i/k)+V((cos(q)*rr,sin(q)*rr,0))))
 stride=(n+1)*(k+1);row=n+1
 for i in range(k):
  for j in range(n):
   A=i*row+j
   for side in [0,1]:
    ids=[A,A+1,A+row+1,A+row];uv=[(r*alpha*j/n,sL*i/k),(r*alpha*(j+1)/n,sL*i/k),(r*alpha*(j+1)/n,sL*(i+1)/k),(r*alpha*j/n,sL*(i+1)/k)]
    if side:ids=[q+stride for q in ids[::-1]];uv=uv[::-1]
    stem.face([verts[q] for q in ids],uv,73)
 def edge(A,B):
  l=(V(stem.v[verts[B]])-V(stem.v[verts[A]])).length
  stem.face([verts[q]for q in [A,B,B+stride,A+stride]],[(0,0),(l,0),(l,th),(0,th)],73)
 for i in range(k):
  for j in [0,n]:edge(i*row+j,(i+1)*row+j)
 for i in [0,k]:
  for j in range(n):edge(i*row+j,i*row+j+1)
 b=p+zaxis*sL+rad*r
 lig=R.uniform(.002,.0034)
 ribbon(leafmat,b,zaxis,u,lig,W*.65,73,-.0004,.00012,4,3)
 tip=ribbon(leafmat,b,d,u,L,W,72,-R.uniform(.22,.57)*L,.00017)
 manifest['leaves'].append(dict(id=tag,length_m=L,width_m=W,sheath_m=sL,ligule_m=lig,base=list(b),tip=list(tip)))
# Each spikelet is two equal laterally compressed glumes plus enclosed single lemma, dorsal bent awn, ciliate keels.
def spik(base,d,rad,side,L,tag,open_flower):
 d=d.normalized();side=side.normalized();normal=d.cross(side).normalized();W=R.uniform(.00115,.00165)
 # Glumes curve outward with raised keel; use closed lamina, each extends same length.
 for sign in [-1,1]:
  # spindle-shaped compressed solid, acute tip, elliptical cross-section
  cen=base+side*(sign*W*.30);ax=(d+side*sign*.09).normalized()
  pts=[cen+ax*L*t+normal*(.00028*sin(pi*t))for t in [0,.20,.46,.72,1]]
  tube(headmat,pts,[.00010,W*.35,W*.48,W*.33,.000055],74,5)
  # keel hairs bending out from apical glume; 4 per glume (not complete microscopic coverage)
  for j in range(4):
   t=.38+.14*j;p=cen+ax*L*t+normal*(.00028*sin(pi*t)+W*.35)
   h=R.uniform(.0009,.00145);tube(headmat,[p,p+normal*h*.66+d*h*.18,p+normal*h*.82+d*h*.55],[.000023,.000016,.000007],76,3)
 tube(headmat,[base+d*L*t for t in [0,.25,.56,.82,.96]],[.00010,W*.29,W*.36,W*.2,.00006],75,5)
 # Awn total 6–10mm, emerges dorsal at basal quarter and knees up/outwards.
 p=base+d*L*.25+rad*.00040;A=R.uniform(.006,.0095);q=p+d*A*.57+rad*A*.09
 end=q+d*A*.22+rad*A*.40
 tube(headmat,[p,p+(q-p)*.48,q,end],[.000065,.000052,.000037,.000013],76,4)
 if open_flower:
  # Three stamens, measured anther total nominal 2.2–3.5mm, dangling off slender filaments.
  for j in range(3):
   a=(rad+side*((j-1)*.72)).normalized();s=base+d*L*.79
   e=s+a*R.uniform(.0012,.0019)+d*.0005
   tube(headmat,[s,(s+e)*.5,e],[.000031,.000027,.000021],76,3)
   lng=R.uniform(.0022,.0035);ad=(d*-.76+a*.48).normalized()
   tube(headmat,[e,e+ad*lng*.25,e+ad*lng*.75,e+ad*lng],[.00010,.00022,.00020,.000075],76,4)
 manifest['spikelets'].append(dict(id=tag,base=list(base),glume_length_m=L,awn_nominal_m=A,open_floret=open_flower))
for i in range(5):
 a=i*2.399963+.2;r=R.uniform(.019,.044);b=V((cos(a)*r,sin(a)*r,0));lean=V((cos(a)*R.uniform(.035,.105),sin(a)*R.uniform(.035,.105),0))
 H=R.uniform(.42,.72);HL=R.uniform(.052,.075);axis=(V((0,0,1))+lean/H*.9).normalized()
 def path(t):return b+V((0,0,H*t))+lean*(.35*t+.65*t*t)
 ps=[path(j/16)for j in range(17)];tube(stem,ps,[.00140-(.00063*j/16)for j in range(17)],71,8)
 for j,t in enumerate([.06,.25,.49,.71]):
  L=R.uniform(.105,.25)*(1-.32*j/3);W=R.uniform(.0038,.0070)
  leaf(path(t),axis,a+j*2.399963,L,W,f'C{i}-L{j}')
 # Panicle axis with tightly spaced imbricate whorls, independently varied radial position and phase.
 start=ps[-1];top=start+axis*HL;u,v=frame(axis);N=round(HL/.0025)
 tube(headmat,[start+axis*HL*j/N for j in range(N+1)],[.00072*(1-.60*j/N)for j in range(N+1)],71,6)
 for j in range(N):
  t=(j+.5)/N;rr=.00265*(.53+.47*sin(pi*t)**.45);n=7 if .12<t<.88 else 5
  for k in range(n):
   th=2*pi*k/n+j*.48+R.uniform(-.09,.09);rad=u*cos(th)+v*sin(th);side=axis.cross(rad).normalized()
   p=start+axis*(HL*t-.0018)+rad*rr;d=(axis*.90+rad*.28).normalized()
   # tiny ascending pedicel ray from central rachis
   p0=start+axis*(HL*t-.0025);tube(headmat,[p0,(p0+p)*.5,p],[.000095,.000082,.000055],71,3)
   spik(p,d,rad,side,R.uniform(.0041,.0057),f'H{i}-{j}-{k}',R.random()<.075)
 manifest['culms'].append(dict(id=f'C{i}',height_m=H,base=list(b),tip=list(start)))
 manifest['heads'].append(dict(id=f'H{i}',base=list(start),tip=list(top),length_m=HL,whorls=N,center=list((start+top)*.5)))
for i in range(8):
 a=i*2.399963+.3;rad=V((cos(a),sin(a),0));b=rad*R.uniform(.016,.046)
 leaf(b,V((0,0,1)),a,R.uniform(.14,.29),R.uniform(.0035,.0065),f'B{i}')
for i in range(26):
 a=i*2.399963;rad=V((cos(a),sin(a),0));b=rad*R.uniform(.006,.036);L=R.uniform(.038,.099)
 pts=[b+rad*(L*t*.49)+V((0,0,-L*t*.86))for t in [0,.19,.47,.75,1]]
 tube(rootmat,pts,[.00052,.00043,.00031,.00019,.00006],77,5)
 manifest['roots'].append(dict(id=f'R{i}',length_m=L,base=list(b),tip=list(pts[-1])))
for m,n in [(stem,'Culms with split sheaths'),(leafmat,'Grass laminae and ligules'),(headmat,'Fertile spikelets glumes awns cilia and stamens'),(rootmat,'Fibrous roots')]:m.close(n,root)
for o in root.all_objects:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
root['source_scope']='Original morphology from Sturm 1796 fig1 and actual CC BY-SA photograph plus Kew/WFO biometric data; no source pixels or scan mesh.'
manifest.update(culm_count=len(manifest['culms']),leaf_count=len(manifest['leaves']),head_count=len(manifest['heads']),spikelet_count=len(manifest['spikelets']),glume_count=len(manifest['spikelets'])*2,open_flower_count=sum(s['open_floret']for s in manifest['spikelets']))
(D/'organ-manifest.json').write_text(json.dumps(manifest,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T016-V01.blend'),compress=True)
print('FOXTail', {k:v for k,v in manifest.items() if isinstance(v,int)})
