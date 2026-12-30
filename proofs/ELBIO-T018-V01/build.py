"""Original Festuca rubra; shared metric primitive routines only, no reused donor geometry."""
import bpy,math,random,json,bmesh
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
D=Path(__file__).resolve().parent
R=random.Random(180030);Z=V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new('ELBIO-T018-V01 | tufted red fescue')
S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T018-V01';C['scientific_name']='Festuca rubra L.'
C['growth_stage']='Unmown mature, pre-/early anthesis tuft; no subspecies assigned';C['quality']='HOLD';C['source']='Woodberry Wetlands LWT, Newham SINC Review 2025 Epping Forest South p32; Kew GrassBase and Flora NZ, oliveoligarchy 2012 CC BY 2.0'
# Blender linear RGB: botanical dielectric colours, variation from independent UV microstructure.
Mspec={71:('Slender culm and panicle branch',(.122,.179,.043),.47,.00013),72:('Fine folded green blade',(.064,.128,.028),.49,.00008),73:('Glaucous narrow rounded outer blade',(.085,.150,.039),.38,.000085),74:('Fibrous reddish brown sheaths',(.153,.061,.035),.65,.00010),75:('Purple suffused keeled lemma and palea',(.184,.118,.083),.48,.000055),76:('Membranous straw green unequal glumes',(.23,.234,.102),.52,.00005),77:('Pale terminal lemma awn',(.36,.29,.147),.48,.00004)}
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
axesmesh=Mesh();blades=Mesh();sheaths=Mesh();florets=Mesh();glumes=Mesh();awns=Mesh()
MNF={'tillers':[],'blades':[],'panicles':[],'spikelets':[],'florets':[],'sheaths':[],'scope':'Tuft architecture within species-level morphology. Root system and internal floral organs omitted.'}
def blade(p,d,L,W,k):
 # Narrow angular/rounded folded leaf cross-section; closed in section; actual metric width is 0.3–0.7 mm. 
 a=V((cos(d),sin(d),0));b=Z.cross(a);phase=R.uniform(-.4,.4)
 ra=R.uniform(.26,.92);arc=R.uniform(.2,.65)
 pts=bez(p,p+Z*L*ra*.55+a*L*.10,p+Z*L*(ra+.14)+a*L*.40,p+Z*L*(ra-arc*.72)+a*L*(1-ra*.32),20)
 # rescale path to exact desired arc length while maintaining start; cap floor before re-scaling.
 pts=[V((v.x,v.y,max(.001,v.z))) for v in pts]
 total=sum((pts[j]-pts[j-1]).length for j in range(1,len(pts)))
 pts=[p+(v-p)*L/total for v in pts]
 if min(v.z for v in pts)<.0008:pts=[V((v.x,v.y,max(.0008,v.z))) for v in pts]
 rings=[];ss=[0];n=10
 # cross section outer arc with groove across adaxial middle, non-degenerate polygon.
 cross=[(-1,-.20),(-.90,-.57),(-.4,-.84),(.4,-.84),(.9,-.57),(1,-.20),(.76,.67),(.30,.44),(0,.02),(-.30,.44)]
 cross.append((-.76,.67));n=len(cross)
 for i,q in enumerate(pts):
  if i:ss.append(ss[-1]+(q-pts[i-1]).length)
  tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  x=(b-tangent*tangent.dot(b)).normalized();y=tangent.cross(x).normalized()
  t=i/(len(pts)-1);wid=W*.5*(.82+.18*sin(pi*t))*(1-.95*t**4)
  tw=phase*t;x,y=x*cos(tw)+y*sin(tw),y*cos(tw)-x*sin(tw)
  rings.append([blades.vert(q+x*u*wid+y*v*wid*.83) for u,v in cross])
 for i in range(len(pts)-1):
  for j in range(n):
   j2=(j+1)%n;w=(V(blades.v[rings[i][j]])-V(blades.v[rings[i][j2]])).length
   blades.face([rings[i][j],rings[i][j2],rings[i+1][j2],rings[i+1][j]],[(0,ss[i]),(w,ss[i]),(w,ss[i+1]),(0,ss[i+1])],72 if j>=5 else 73)
 for i in (0,len(pts)-1):
  # Concave section uses single n-gon and metric projected coordinates; Blender triangulates shape.
  scale=W*.5*(.82+.18*sin(pi*i/(len(pts)-1)))*(1-.95*(i/(len(pts)-1))**4)
  blades.face(rings[i],[(u*scale,v*scale*.83) for u,v in cross],73)
 MNF['blades'].append({'tiller':k,'path_m':ss[-1],'max_width_m':W,'shape':'angular folded section with upper groove'})
def sheath(p,d,L,rad,a):
 b=d.cross(a).normalized();a=b.cross(d).normalized()
 # Tubular red-brown sheath as finite radial wall around basal culm. Seam region broad but continuous.
 n=12;N=6;v={};th=.00007
 for side in range(2):
  for i in range(N+1):
   for j in range(n):
    t=i/N;theta=2*pi*j/n;rr=rad*(1-.10*t)+(side-.5)*th
    v[side,i,j]=sheaths.vert(p+d*(L*t)+(a*cos(theta)+b*sin(theta))*rr)
 for i in range(N):
  for j in range(n):
   k=(j+1)%n
   for side in range(2):sheaths.face([v[side,i,j],v[side,i,k],v[side,i+1,k],v[side,i+1,j]],[(2*pi*rad*j/n,L*i/N),(2*pi*rad*(j+1)/n,L*i/N),(2*pi*rad*(j+1)/n,L*(i+1)/N),(2*pi*rad*j/n,L*(i+1)/N)],74)
 for i in (0,N):
  for j in range(n):
   k=(j+1)%n;sheaths.face([v[0,i,j],v[0,i,k],v[1,i,k],v[1,i,j]],[(0,0),(2*pi*rad/n,0),(2*pi*rad/n,th),(0,th)],74)
 # Ligule 0.25mm low membranous lip, not tall ryegrass ligule; no invented large auricles.
 crown=p+d*L+a*rad
 shell(sheaths,lambda t,q:crown+d*.00025*t+b*q*rad*.72*(1-.18*t)+a*.000035*q*q,a,.00025,rad*1.44,.000032,76,3,4)
 return p+d*L
def plate(m,p,u,a,L,W,role,curv=.3):
 n=u.cross(a).normalized()
 def fn(t,q):
  shape=.045+.955*sin(pi*(.095+.905*t))**.84
  return p+u*L*t+a*q*W*.5*shape+n*(curv*W*(1-q*q)*sin(pi*t)+.045*W*t)
 shell(m,fn,n,L,W,.000040,role,7,4)
 return p+u*L+n*.045*W
# Dense filiform basal tuft with uneven tiller distribution; no cloned plants / no arbitrary grass planar cards.
for k in range(27):
 fertile=k<7;ang=(k*2.399963+R.uniform(-.19,.19))%(2*pi);a=V((cos(ang),sin(ang),0));b=Z.cross(a)
 r=.005+.0014*k;start=a*r+Z*.0008
 L=R.uniform(.22,.37) if fertile else R.uniform(.048,.079)
 bend=R.uniform(.035,.105) if fertile else R.uniform(.004,.025)
 def cp(t):return start+Z*L*t+a*bend*(.41*t+.59*t**2)+b*.007*sin(pi*t)
 d0=(cp(.03)-start).normalized()
 rr=R.uniform(.00044,.00066)
 tube(axesmesh,[cp(i/14) for i in range(15)],[rr*(1-.50*i/14) for i in range(15)],71,7)
 tss=[.02,.13,.30] if fertile else [.01,.12,.24,.36]
 for j,t in enumerate(tss):
  p=cp(t);d=(cp(t+.01)-p).normalized();sL=R.uniform(.030,.052);sL=min(sL,L*(1-t)-.001)
  z=sheath(p,d,sL,rr*1.15,a)
  angle=ang+R.uniform(-.55,.55)+(j%2)*pi+R.uniform(-.18,.18)
  crown=z+V((cos(angle),sin(angle),0))*rr*1.05
  blade(crown,angle,R.uniform(.09,.225)*(1-.07*j),R.uniform(.00042,.00069),k)
  MNF['sheaths'].append({'tiller':k,'length_m':sL,'ligule_m':.00025})
 MNF['tillers'].append({'id':k,'fertile':fertile,'culm_m':L})
 if not fertile:continue
 P=R.uniform(.068,.125);N=R.randint(8,11);top=cp(1);up=(top-cp(.95)).normalized();
 base_dir=up.cross(a).normalized();rank=base_dir.cross(up).normalized()
 def rach(t):return top+up*P*t+rank*(.010*t*t)+base_dir*.0016*sin(pi*t)
 tube(axesmesh,[rach(j/(N-1)) for j in range(N)],[.00025-.00011*j/(N-1) for j in range(N)],71,6)
 group=[]
 for j in range(N):
  t=j/(N-1);u=j*2.399963+ang;rad=rank*cos(u)+base_dir*sin(u)
  branches=2 if j==0 and k%2==0 else 1
  for bj in range(branches):
   if bj:rad=-rad
   nsp=R.choice([3,4]) if j<2 else R.choice([1,2]) if j<4 else 1
   branchlen=R.uniform(.014,.033)*(1-.62*t) if j<4 else R.uniform(.002,.006)*(1-.40*t)
   st=rach(t)
   # Basal branch long/naked, distal spikelets on short pedicels; flowering narrow panicle with asymmetric basal branching.
   direct=(up+rad*(R.uniform(.36,.75)*(1-.45*t))).normalized()
   pts=[st+direct*branchlen*(q/5)+rad*.0018*(q/5)**2 for q in range(6)]
   tube(axesmesh,pts,[.00014-.00007*q/5 for q in range(6)],71,5)
   for m in range(nsp):
    pr=.53+.47*m/max(1,nsp-1);sg=-1 if m%2 else 1;local=st+direct*branchlen*pr+rad*.0018*pr**2
    side=up.cross(rad).normalized()*sg
    ped=R.uniform(.001,.003);sp=local+(up*.65+side*.30+rad*.23)*ped
    tube(axesmesh,[local,sp],[.000085,.000058],71,5)
    axis=(up+rad*.16+side*.32*(1-t*.5)).normalized()
    lane=axis.cross(rad).normalized();norm=axis.cross(lane).normalized()
    nf=R.randint(3,6);lstep=R.uniform(.00105,.00131);ll=R.uniform(.00405,.00492)
    tube(axesmesh,[sp,sp+axis*(nf-1)*lstep],[.00009,.000055],71,5)
    g0=R.uniform(.00265,.0034);g1=R.uniform(.00365,.00515)
    plate(glumes,sp+norm*.000135,(axis+norm*.12).normalized(),lane,g0,.00083,76)
    plate(glumes,sp-norm*.000135,(axis-norm*.11).normalized(),-lane,g1,.00100,76)
    for f in range(nf):
     out=norm*(1 if f%2==0 else -1);l=ll*(1-.115*f/max(1,nf-1));w=R.uniform(.0010,.00125)*(1-.14*f/max(1,nf-1));du=(axis+out*.19).normalized();la=lane*(1 if f%2==0 else -1)
     off=sp+axis*lstep*f+out*.00014
     gtip=plate(florets,off,du,la,l,w,75,.45)
     plate(florets,off-out*.00018,(du-out*.035).normalized(),-la,l*.91,w*.7,76,.22)
     aw=R.uniform(.00052,.00146);tip=gtip+du*aw+out*.00018
     tube(awns,[gtip,gtip+du*.55*aw+out*.00007,tip],[.000047,.000030,.000009],77,5)
     MNF['florets'].append({'spikelet':len(MNF['spikelets']),'lemma_m':l,'awn_m':aw})
    sid=len(MNF['spikelets']);group.append(sid)
    MNF['spikelets'].append({'tiller':k,'node':j,'florets':nf,'length_m':ll+(nf-1)*lstep,'lower_glume_m':g0,'upper_glume_m':g1})
 MNF['panicles'].append({'tiller':k,'axis_m':P,'nodes':N,'spikelet_ids':group,'base':list(top),'top':list(rach(1))})
for m,n in [(axesmesh,'Tiller axes / panicle rachides and pedicels'),(blades,'Filiform folded and grooved blade sections'),(sheaths,'Tubular red basal sheaths and low ligules'),(florets,'Distichous florets / purple lemmas and pale paleas'),(glumes,'Unequal lower and upper glumes'),(awns,'Short projecting lemma awns')]:m.finish(n,{'organ':n,'units':'m'})
S['asset_id']=C['asset_id'];S['quality']='HOLD';S['locality']='reference evidence only; not planted or surveyed in-game'
(D/'organ-manifest.json').write_text(json.dumps(MNF,separators=(',',':')))
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T018-V01.blend'),compress=True)
