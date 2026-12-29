"""ELBIO T019 Yorkshire fog: morphology-based geometry, independent of texture/photo pixels."""
import bpy,math,random,json,os
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
R=random.Random(190023);D=Path('/tmp/elbio-wave23-yorkshire-fog');bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
root=bpy.data.collections.new('ELBIO-T019-V01 | flowering Yorkshire fog');scene.collection.children.link(root);root.asset_mark()
root['asset_id']='ELBIO-T019-V01';root['scientific_name']='Holcus lanatus L.';root['growth_stage']='flowering perennial velvety basal tuft; source-informed not specimen reconstruction';root['material_scope']='external geometric proxy volumes; not measured tissues';root['quality']='HOLD'
review=bpy.data.collections.new('REVIEW STUDIO | excluded from native stream');scene.collection.children.link(review)
roles={
71:('Fine green hairy culm and branching',(.065,.18,.045),.53,.00016,'culm_branch'),
72:('Velvety grey-green blade',(.095,.225,.095),.64,.00012,'lamina'),
73:('Pinkish basal sheath and pale ligule',(.19,.235,.12),.62,.00013,'sheath_ligule'),
74:('Rose-purple glume body',(.28,.145,.16),.59,.000055,'glume_pigment'),
75:('Yellow-green lemma and palea',(.22,.34,.085),.56,.000045,'lemma_palea'),
76:('Pale fine hairs hooked awn and anthers',(.50,.48,.30),.71,.000025,'hair_awn_anther'),
77:('Fine brown fibrous roots',(.18,.105,.035),.75,.00025,'roots'),
78:('Pale straw-green glume margin',(.40,.44,.22),.59,.000055,'glume_margin'),
79:('Purple longitudinal sheath stripe',(.26,.09,.125),.62,.00013,'sheath_stripe'),
80:('Dusty blush glume body',(.36,.235,.22),.59,.000055,'glume_blush')}
nativeRole={78:74,79:73,80:74}
mats={}
for i,(name,c,r,t,role) in roles.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.16 if i in (72,75,76) else .22
 m['TexMat_role']=nativeRole.get(i,i);m['texmat.role']=role;m['texmat.thickness_m']=t;m['texmat.optical']='botanical_dielectric_visual_proxy';m['physical_scope']='appearance and closed shell proxy, no measured histology or BRDF'
 nd=m.node_tree.nodes;lk=m.node_tree.links;uv=nd.new('ShaderNodeTexCoord');tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11 if i<74 else 16;tex.inputs['Detail'].default_value=3
 lk.new(uv.outputs['UV'],tex.inputs['Vector']);cr=nd.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*(x*.55 for x in c),1);cr.color_ramp.elements[1].color=(*(x*1.32 for x in c),1);lk.new(tex.outputs['Fac'],cr.inputs[0]);lk.new(cr.outputs['Color'],p.inputs['Base Color']);bn=nd.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.10 if i<74 else .23;bn.inputs['Distance'].default_value=.00004 if i<74 else .000025;lk.new(tex.outputs['Fac'],bn.inputs['Height']);lk.new(bn.outputs[0],p.inputs['Normal'])
 if i<74:p.inputs['Coat Weight'].default_value=.013;p.inputs['Subsurface Weight'].default_value=.009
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
manifest={'culms':[],'leaves':[],'heads':[],'spikelets':[],'roots':[],'leaf_hairs':0,'node_hairs':0,'glume_hairs':0,'florets':0,'upper_hooks':0,'visible_anthers':0,'open_spikelets':0,'source_note':'new species-specific geometry; no prior whole plant reused'}
def arclen(pts):return sum((b-a).length for a,b in zip(pts,pts[1:]))
def cubic(a,b,c,d,n):
 return [a*(1-t)**3+b*(3*(1-t)**2*t)+c*(3*(1-t)*t*t)+d*t**3 for t in (i/n for i in range(n+1))]
def tinyhair(m,p,axis,L):
 d=axis.normalized();tube(m,[p,p+d*L],[.000024,.000006],76,3)
def sheath(b,axis,a,L,rt=.0012):
 # A true slit and closed double-walled membrane proxy, instead of a fictitious solid collar.
 u,v=frame(axis);n=12;k=4;th=.00010;arc=2*pi-.24;verts=[]
 for sign in (1,-1):
  for i in range(k+1):
   for j in range(n+1):
    q=a+arc*j/n;rr=rt+sign*th*.5
    verts.append(stem.vert(b+axis*(L*i/k)+rr*(u*cos(q)+v*sin(q))))
 stride=(k+1)*(n+1);row=n+1
 for i in range(k):
  for j in range(n):
   A=i*row+j;col=79 if j in (1,5,9) else 73
   for side in (0,1):
    ids=[A,A+1,A+row+1,A+row];uv=[(rt*arc*j/n,L*i/k),(rt*arc*(j+1)/n,L*i/k),(rt*arc*(j+1)/n,L*(i+1)/k),(rt*arc*j/n,L*(i+1)/k)]
    if side:ids=[q+stride for q in ids[::-1]];uv=uv[::-1]
    stem.face([verts[q]for q in ids],uv,col)
 def edge(A,B):
  l=(V(stem.v[verts[B]])-V(stem.v[verts[A]])).length
  stem.face([verts[q]for q in [A,B,B+stride,A+stride]],[(0,0),(l,0),(l,th),(0,th)],73)
 for i in range(k):
  for j in (0,n):edge(i*row+j,(i+1)*row+j)
 for i in (0,k):
  for j in range(n):edge(i*row+j,i*row+j+1)
def blade(b,a,L,W,tag,sL):
 rad=V((cos(a),sin(a),0));u=V((-sin(a),cos(a),0));axis=V((0,0,1));d=(rad*.76+axis*.62).normalized();v=d.cross(u).normalized()
 sheath(b,axis,a,sL,rt=R.uniform(.00116,.00142))
 start=b+axis*sL
 # blade from collar top, with verifiable tapered curve and bend as in habit photograph
 curve=-L*.33;th=.00010;tip=ribbon(leafmat,start,d,u,L,W,72,curve,th,N=13,M=4)
 def surf(t,q):
  w=W/2*max(.025,min(1,(1-t)*1.9))*min(1,.72+t*3)
  return start+d*L*t+V((0,0,curve*t*t))+u*q*w+v*(.19*w*(1-q*q)+.05*w*sin(3*pi*t)*q)
 for j,t in enumerate((.17,.29,.41,.52,.64,.76,.87)):
  for q in (-.84,-.30,.30,.84):
   for side in (-1,1):
    p=surf(t,q)+v*side*th*.5
    Lh=R.uniform(.000105,.00025) if (j+side)%3 else R.uniform(.00055,.00093)
    tinyhair(leafmat,p,(v*side+d*.35+u*(q*.12)),Lh);manifest['leaf_hairs']+=1
 # truncate, narrow membranous ligule at transition with fringed hair proxy
 lig=R.uniform(.0012,.0026);ligbase=start-rad*.0006
 tiplig=ribbon(leafmat,ligbase,(axis+rad*.16).normalized(),u,lig,.0027,73,0,.000055,N=4,M=2)
 for q in (-.70,-.25,.25,.70):
  tinyhair(leafmat,tiplig+u*(q*.00075),axis+rad*.12,R.uniform(.00014,.00040));manifest['leaf_hairs']+=1
 manifest['leaves'].append(dict(id=tag,base=list(start),tip=list(tip),blade_length_m=L,width_m=W,ligule_m=lig,sheath_length_proxy_m=sL))
def pod(m,b,d,u,L,W,T,tag,n=6,nr=5,glume=False):
 # Tapered closed 3-D bract: ridge/boat cross-section on a curved spine, no flat image card.
 d=d.normalized();u=(u-d*u.dot(d)).normalized();v=d.cross(u).normalized();rings=[]
 for i in range(nr+1):
  t=i/nr;w=W*.5*max(.045,sin(pi*t)**.67);th=T*.5*max(.065,sin(pi*t)**.80)
  center=b+d*(L*t)+v*(W*.15*sin(pi*t))
  rings.append([m.vert(center+u*(w*cos(2*pi*j/n))+v*(th*sin(2*pi*j/n))) for j in range(n)])
 for i in range(nr):
  for j in range(n):
   k=(j+1)%n;mat=78 if glume and (i==nr-1 or j==0 or j==n-1) else tag
   if glume and i==0 and j%3==1:mat=80
   m.face((rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]),[(j/n,L*i/nr),((j+1)/n,L*i/nr),((j+1)/n,L*(i+1)/nr),(j/n,L*(i+1)/nr)],mat)
 for i,rev in [(0,True),(-1,False)]:
  a=b+d*L*(0 if i==0 else 1);cc=m.vert(a)
  for j in range(n):
   k=(j+1)%n;f=[cc,rings[i][j],rings[i][k]];uv=[(.5,.5),(.5+.5*cos(2*pi*j/n),.5+.5*sin(2*pi*j/n)),(.5+.5*cos(2*pi*k/n),.5+.5*sin(2*pi*k/n))]
   if rev:f.reverse();uv.reverse()
   m.face(f,uv,78 if glume and i==-1 else tag)
 return b+d*L
def hook(b,d,u,L):
 # The upper floret's short, curved, recurved hook, rescaled by actual polyline arc.
 pts=cubic(V((0,0,0)),d*.60,d*.94+u*.18,d*.67+u*.49,5)
 f=L/arclen(pts);pts=[b+q*f for q in pts]
 tube(headmat,pts,[.000053,.000046,.000037,.000028,.000019,.000008],76,4)
 return arclen(pts)
def spikelet(b,d,tag,open_):
 d=d.normalized();u,v=frame(d);angle=R.uniform(-1.4,1.4);u=(u*cos(angle)+v*sin(angle)).normalized();v=d.cross(u).normalized()
 Lg=R.uniform(.00415,.00505);lg=Lg*R.uniform(.92,.98);ug=Lg
 # Two unequal glumes enclose separate paired florets; opening at anthesis limited to a subset.
 tilt=R.uniform(.34,.50) if open_ else R.uniform(.025,.065)
 for side,L in [(-1,lg),(1,ug)]:
  a=(d+u*(side*tilt)).normalized();pos=b+u*(side*.00008);ww=R.uniform(.0010,.0015) if side<0 else R.uniform(.00135,.00165)
  r=74 if R.random()<.56 else 80
  gtip=pod(headmat,pos,a,v,L,ww,.00051,r,n=6,nr=5,glume=True)
  for t in (.32,.71):
   p=pos+a*(t*L)+u*side*.00028
   tinyhair(headmat,p,(u*side+d*.20),R.uniform(.00009,.00026));manifest['glume_hairs']+=1
 # Lower bisexual floret awnless; upper male floret with a short hooked awn.
 ll=R.uniform(.00205,.00255);ul=R.uniform(.00195,.00235)
 florets=[]
 for index,F in enumerate((ll,ul)):
  fb=b+d*(.00045+index*.00115)+u*(.00012 if index else -.00010)
  axis=(d+u*((-.24 if index==0 else .34) if open_ else .04*(-1 if index==0 else 1))).normalized()
  # Open view still contains real separate green lemma and palea model volumes.
  ft=pod(headmat,fb,axis,v,F,.00084,.00032,75,n=4,nr=3)
  pt=pod(headmat,fb+u*(-.00018 if index else .00016),axis,v,F*.84,.00064,.00022,75,n=4,nr=3)
  j=dict(lemma_m=F,palea_proxy_m=F*.84,awn_m=0,sex='lower_bisexual' if index==0 else 'upper_male')
  if index==1:
   j['awn_m']=hook(ft-axis*.00039,axis,u,R.uniform(.00140,.00150));manifest['upper_hooks']+=1
  if open_:
   for k in range(3):
    r=(u*cos(k*2*pi/3)+v*sin(k*2*pi/3))
    p=fb+axis*(F*.69)+r*.00022
    e=p+axis*.00061+r*.00055
    tube(headmat,[p,e],[.000026,.000016],76,3)
    al=R.uniform(.00105,.00150);pod(headmat,e,(axis*.8+r*.4).normalized(),v,al,.00029,.00020,76,n=4,nr=3);manifest['visible_anthers']+=1
  florets.append(j);manifest['florets']+=1
 if open_:manifest['open_spikelets']+=1
 manifest['spikelets'].append(dict(id=tag,base=list(b),axis=list(d),spikelet_nominal_m=Lg,lower_glume_m=lg,upper_glume_m=ug,florets=florets,open=open_))
# Dense basal tuft; rising slender flowering culms.
for i in range(4):
 a=.8+i*2.399963;rad=V((cos(a),sin(a),0));base=rad*R.uniform(.012,.026);H=[.44,.56,.63,.51][i]
 ax=(V((0,0,1))+rad*[.07,.10,.085,.13][i]).normalized()
 def stempos(t):return base+ax*H*t+rad*.026*t*t
 pts=[stempos(t)for t in (0,.14,.32,.51,.69,.85,1)]
 tube(stem,pts,[.00158,.00135,.00119,.00104,.00085,.00067,.00048],[73,71,71,71,71,71],8)
 for j,t in enumerate((.14,.32,.51,.69)):
  n=stempos(t)
  tube(stem,[n-ax*.0009,n+ax*.0010],[.00128*(1-.4*t),.00123*(1-.4*t)],73,8)
  for k in range(10):
   aa=2*pi*k/10;rr=V((cos(aa),sin(aa),0));tinyhair(stem,n+rr*.0011,rr+ax*.23,R.uniform(.00012,.00075));manifest['node_hairs']+=1
 for j,t in enumerate((.025,.18,.37)):
  blade(stempos(t),a+j*2.36,R.uniform(.075,.143),R.uniform(.0042,.0085),f'C{i}L{j}',R.uniform(.025,.055))
 start=pts[-1];manifest['culms'].append(dict(id=f'C{i}',base=list(base),tip=list(start),length_m=arclen(pts)))
 PL=[.111,.136,.124,.102][i];W=[.043,.052,.049,.037][i]
 # Ovoid/lanceolate moderately dense panicle, rising and gently nodding.
 end=start+ax*PL+rad*.018
 main=cubic(start,start+ax*PL*.31,start+ax*PL*.74,end,12)
 tube(headmat,main,[.00050*(1-.78*j/12) for j in range(13)],71,6)
 head={'id':f'H{i}','base':list(start),'tip':list(end),'axis_length_m':arclen(main),'width_target_m':W,'center':list(main[6]),'branches':[]}
 for k in range(1,12):
  t=k/12
  radius=W*.5*(sin(pi*t)**.68)
  n=3 if k in (1,10,11) else 4
  for j in range(n):
   az=a+k*1.98+j*2*pi/n+R.uniform(-.15,.15);r=V((cos(az),sin(az),0));bb=main[k]
   reach=radius*R.uniform(.68,.90)
   b_end=bb+r*reach+ax*R.uniform(.010,.014)
   bp=cubic(bb,bb+r*reach*.25+ax*.002,b_end-r*reach*.29-ax*.003,b_end,5)
   tube(headmat,bp,[.000155*(1-.67*q/5)for q in range(6)],71,5)
   count=3 if 2<=k<=9 else 2
   for q in range(count):
    pp=bp[2+q] if q<count-1 else b_end
    tangent=(b_end-bb).normalized();cross=r.cross(ax).normalized();side=-1 if q%2 else 1
    term=pp+(r*.0007+cross*.0013*side+ax*.0019)
    tube(headmat,[pp,(pp+term)*.5,term],[.000077,.000052,.000034],71,4)
    sd=(ax*.85+r*.29+cross*(side*.20)).normalized()
    spikelet(term,sd,f'H{i}-B{k}-{j}-S{q}',R.random()<.09)
   head['branches'].append(dict(length_m=arclen(bp),spikelet_count=count))
 spikelet(end,ax,f'H{i}-terminal',True)
 manifest['heads'].append(head)
# Additional basal leaves: unmistakable dense low, softly hairy tuft.
for i in range(18):
 a=i*2.399963+.17;rad=V((cos(a),sin(a),0));b=rad*R.uniform(.006,.040)
 blade(b,a,R.uniform(.065,.148),R.uniform(.0035,.009),f'B{i}',R.uniform(.013,.032))
for i in range(28):
 a=i*2.399963;rad=V((cos(a),sin(a),0));b=rad*R.uniform(.003,.042);L=R.uniform(.038,.083)
 pts=cubic(b,b+rad*L*.18-V((0,0,L*.13)),b+rad*L*.31-V((0,0,L*.60)),b+rad*L*.52-V((0,0,L*.84)),5)
 tube(rootmat,pts,[.00036*(1-.87*q/5)for q in range(6)],77,5)
 manifest['roots'].append(dict(id=f'R{i}',length_m=arclen(pts),base=list(b),tip=list(pts[-1])))
for m,n in [(stem,'Culms hairy nodes and purple striped slit sheaths'),(leafmat,'Velvety leaf laminae ligules and fine hairs'),(headmat,'Ovoid branched panicles two-floret spikelets and recurved awns'),(rootmat,'Fibrous roots')]:m.close(n,root)
for o in root.all_objects:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
root['source_scope']='Original model derived from local Wildlife Trust occurrence, primary botanical descriptions and interpreted morphology of Sten Porse and Stefan.lefnaer licensed photos; no reference pixel texture, no scan or specimen reconstruction.'
manifest.update(culm_count=len(manifest['culms']),leaf_count=len(manifest['leaves']),head_count=len(manifest['heads']),spikelet_count=len(manifest['spikelets']),glume_count=2*len(manifest['spikelets']),root_count=len(manifest['roots']))
(D/'organ-manifest.json').write_text(json.dumps(manifest,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T019-V01.blend'),compress=True)
print('FOG',manifest['culm_count'],manifest['leaf_count'],manifest['head_count'],manifest['spikelet_count'],manifest['florets'],manifest['upper_hooks'])
