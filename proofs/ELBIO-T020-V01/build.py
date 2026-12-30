"""New authored Hordeum murinum morphology. No donor artwork or geometry."""
import bpy,math,random,json,bmesh
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
D=Path(__file__).resolve().parent
R=random.Random(200027);Z=V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new('ELBIO-T020-V01 | green awned wall barley')
S.collection.children.link(C);C.asset_mark()
C['asset_id']='ELBIO-T020-V01';C['scientific_name']='Hordeum murinum L.'
C['growth_stage']='Green awned annual, source-informed not a scanned individual';C['quality']='HOLD';C['source']='Woodberry Wetlands flora list (London Wildlife Trust); morphology Kew GrassBase / Flora NZ / attributed reference photos'
# Blender linear RGB: botanical dielectric colours, variation from independent UV microstructure.
Mspec={71:('Green culm and rachis',(.135,.21,.041),.58,.00025),72:('Folded leaf lamina',(.083,.17,.035),.53,.00010),73:('Leaf ribs and ligules',(.16,.24,.049),.55,.000045),74:('Leaf sheath and node',(.145,.19,.04),.55,.00015),75:('Spikelet lemma and palea',(.29,.38,.075),.57,.00007),76:('Glumes and slender awns',(.39,.43,.105),.62,.00004),77:('Fibrous roots',(.18,.105,.045),.8,.00020)}
M={}
for role,(name,c,r,d) in Mspec.items():
 m=bpy.data.materials.new(f'TexMat {role} | {name}');m.diffuse_color=(*c,1);m.use_nodes=True;m['TexMat_role']=role;m['texmat.thickness_m']=d;m['texmat.scope']='external organ visual proxy';m['texmat.layers']='surface cuticle | pigmented cell proxy | inner support proxy';m['texmat.layer_basis']='illustrative materials not measured histology'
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
bpy.context.preferences.filepaths.save_version=0
roots=Mesh();culms=Mesh();leafmesh=Mesh();heads=Mesh()
manifest={'asset_id':'ELBIO-T020-V01','shoots':[],'leaves':[],'spikelets':[],'spikes':[],'awn_count':0}
def lerp(a,b,t):return a+(b-a)*t
def ribbed_leaf(p,a,L,W):
 a=a.normalized();b=Z.cross(a).normalized();n=b.cross(a).normalized()
 # Arcuate blade: folded centre rib, taper at pointed tip, parallel veins.
 def fn(t,q):
  w=W*(.18+.82*sin(pi*(.12+.87*t))**.65)*(1-.96*t**4)/2
  mid=p+a*L*t+Z*(.23*L*sin(pi*t)-.24*L*t*t)
  return mid+b*q*w+n*(.18*abs(q)*w+.005*W*sin(10*pi*t))
 shell(leafmesh,fn,n,L,W,.0001,72,14,6)
 for q in [-.66,0,.66]:
  P=[fn(t/14,q)+n*.000062 for t in range(15)]
  tube(leafmesh,P,[.000034*(1-.90*i/14) for i in range(15)],73,4)
 manifest['leaves'].append({'length_mm':L*1000,'width_mm':W*1000,'parallel_ribs':3})
def lance(m,p,d,L,W,role,bend=.16):
 d=d.normalized();a,b=axes(d)
 def fn(t,q):
  return p+d*(L*t)+a*(q*W*.5*(.035+.965*sin(pi*t)**.75))+b*(W*(bend*sin(pi*t)*(1-q*q)+.09*t*t))
 shell(m,fn,b,L,W,.000066,role,7,4)
 return p+d*L+b*(W*.09)
def awn(p,d,L,r):
 d=d.normalized();b,_=axes(d)
 P=[p,p+d*L*.30+b*L*.012,p+d*L*.68+b*L*.04,p+d*L+b*L*.075]
 tube(heads,P,[r,r*.64,r*.34,max(.000023,r*.14)],76,5)
 manifest['awn_count']+=1
# A mature flowering green tuft: four independent culms of different heights/tilts.
for turn,(bx,by,height,tilt,spike_len) in enumerate([(0,0,.315,.036,.057),(-.030,.016,.252,.057,.044),(.025,.031,.285,.05,.052),(.020,-.036,.226,.066,.039)]):
 phi=turn*1.62+.28;out=V((cos(phi),sin(phi),0));cross=Z.cross(out)
 p=V((bx,by,.005));end=p+Z*height+out*tilt
 P=[p+Z*height*t+out*tilt*t*t for t in [j/14 for j in range(15)]]
 tube(culms,P,[.00145*(1-.49*j/14) for j in range(15)],71,10)
 for i,t in enumerate([.19,.40,.64]):
  start=p+Z*height*t+out*tilt*t*t;node=end-p;node=node.normalized()
  tube(culms,[start-node*.0011,start,start+node*.0011],[.00168,.00184,.00167],74,12)
  # Separate leaf sheaths cover short portion above node. Upper edge attached to lamina base.
  sheath_L=.019+.003*i;stemtop=start+node*sheath_L
  tube(culms,[start,lerp(start,stemtop,.75),stemtop],[.00166,.00159,.00146],74,10)
  ph=phi+i*2.28
  a=V((cos(ph),sin(ph),.55+.12*i))
  ribbed_leaf(stemtop,a,.112-.019*i+R.uniform(-.008,.008),.0063-.0009*i+R.uniform(-.0005,.0005))
  ns=V((cos(ph),sin(ph),0))
  lance(leafmesh,stemtop+ns*.0013,Z+ns*.2,.003,.003,73,.08)
 # Culm terminus -> spine. Paired alternating ranks of actual spikelet triplets, each with distinct lemma/palea glumes/awns.
 up=(P[-1]-P[-2]).normalized();b,c=axes(up);axisbase=end;tip=end+up*spike_len
 tube(heads,[lerp(axisbase,tip,t/12) for t in range(13)],[.00065-.00030*t/12 for t in range(13)],71,7)
 nodes=max(8,round(spike_len/.0034));manifest['spikes'].append({'length_mm':spike_len*1000,'rachis_nodes':nodes,'triplets':nodes,'shoot':turn})
 for i in range(nodes):
  t=(i+.3)/nodes;site=axisbase+up*spike_len*t
  rad=b*(1 if i%2==0 else -1)
  extent=sin(pi*(.12+.82*t))
  for j in [-1,0,1]:
   w=.0026 if j==0 else .0019
   L=.0089+R.uniform(-.0012,.0012)
   spread=.16 if j==0 else .22
   direction=(up+rad*spread+c*j*.21).normalized()
   base=site+c*(j*.0007)+rad*(.00062+.00035*extent)
   # Distinct overlapping lemma and palea shells, not a single wheat-grain blob.
   endpoint=lance(heads,base,direction,L,w*extent+.0003,75,.35)
   lance(heads,base+c*.00035,direction,L*.78,w*.57,75,.22)
   l=R.uniform(.028,.041) if j==0 else R.uniform(.016,.031)
   awn(endpoint,(up+rad*(.09+.22*(1-t))+c*j*.21).normalized(),l,.00012)
   for side in [-1,1]:
    gdir=(direction+c*side*.13+rad*.07).normalized();gl=.009
    gend=lance(heads,base+c*.00065*side,gdir,gl,.00066+(side>0)*.0002,76,.08)
    awn(gend,(gdir+rad*.11+c*side*.045).normalized(),R.uniform(.009,.017),.000085)
   manifest['spikelets'].append({'shoot':turn,'node':i,'position':j,'lemma_mm':L*1000,'lemma_awn_mm':l*1000,'glume_count':2})
 for k in range(7):
  ph=phi+k*.89;d=V((cos(ph),sin(ph),-.66)).normalized();L=R.uniform(.019,.037)
  tube(roots,[p,p+d*L*.35,p+d*L+Z*-.005],[.00031,.00022,.000067],77,5)
 manifest['shoots'].append({'culm_height_mm':height*1000,'nodes':3,'tip':list(tip),'root_count':7})
for mesh,name,props in [(roots,'Fibrous root network',{'organ':'roots'}),(culms,'Four tapering culms and nodes',{'organ':'stem and sheath'}),(leafmesh,'Folded parallel-veined leaves',{'organ':'leaf, ligule, veins'}),(heads,'Compressed barley spikes and awns',{'organ':'triplet spikelets | lemma | palea | paired glumes | awns'})]:
 mesh.finish(name,props)
S['quality']='HOLD - source-informed geometry and optical fixture only';S['unit_scale']=1
for key in ['source','asset_id']:S[key]=C[key]
(D/'organ-manifest.json').write_text(json.dumps(manifest,indent=1)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T020-V01.blend'),compress=True)
