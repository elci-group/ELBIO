import bpy,sys,math,random,struct,gzip,hashlib,json,collections
from pathlib import Path
from mathutils import Vector
from mathutils import geometry
D=Path(sys.argv[sys.argv.index('--')+1]);O=Path(sys.argv[sys.argv.index('--')+2]);BASE=D/'East-London-Herbaceous-003x3.blend';assert hashlib.sha256(BASE.read_bytes()).hexdigest()=='b5bc4dabe4abbd29a34953e0f4f1cb1d1a58fc64155a195c7390d96545533d58';bpy.ops.wm.open_mainfile(filepath=str(BASE));sc=bpy.context.scene;sc.unit_settings.system='METRIC'
PI=math.pi;UP=Vector((0,0,1));X=Vector((1,0,0));Y=Vector((0,1,0));M=json.load(open(O/'materials.json'));pages={x['page']:x for x in M['pages']}
def v(a):return Vector(a)
def polar(a,z=0):return v((math.cos(a),math.sin(a),z)).normalized()
def basis(d):
 d=d.normalized();e=d.cross(UP)
 if e.length<1e-6:e=d.cross(X)
 e.normalize();n=e.cross(d).normalized();return d,e,n
mats={}
def mat(n,page,c,rough,trans=0):
 if n in mats:return mats[n]
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;ns=m.node_tree.nodes;ls=m.node_tree.links;b=ns.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=rough
 if 'Subsurface Weight' in b.inputs:b.inputs['Subsurface Weight'].default_value=trans
 m['texmat_page']=page;m['texmat_scope']='authored optical proxy, not measured biological BRDF';m['reference_repeat_m']=pages[page]['repeat_m'];uv=ns.new('ShaderNodeUVMap');uv.uv_map='Metric';scale=ns.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=1/pages[page]['repeat_m'];ls.new(uv.outputs['UV'],scale.inputs[0])
 tex={}
 for k,suff in [('normal','n'),('roughness','r'),('cavity','ao')]:
  name=f'Flora-cooked-page{page}-{suff}';im=bpy.data.images.get(name)
  if not im:
   im=bpy.data.images.load(str(O/f'page{page}-{suff}.png'),check_existing=False);im.name=name;im.colorspace_settings.name='Non-Color';im.pack()
  t=ns.new('ShaderNodeTexImage');t.image=im;ls.new(scale.outputs['Vector'],t.inputs['Vector']);tex[k]=t
 nm=ns.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.35;ls.new(tex['normal'].outputs['Color'],nm.inputs['Color']);ls.new(nm.outputs['Normal'],b.inputs['Normal'])
 ls.new(tex['roughness'].outputs['Color'],b.inputs['Roughness']);mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.32;mix.inputs[1].default_value=m.diffuse_color;ls.new(tex['cavity'].outputs['Color'],mix.inputs[2]);ls.new(mix.outputs['Color'],b.inputs['Base Color']);mats[n]=m;return m
def material_set(spec):
 colors={'Caltha':(.055,.27,.075),'Lotus':(.09,.23,.056),'Centaurea':(.11,.22,.075)}
 return {'leaf':mat(spec+' fresh lamina',66,colors[spec],.4,.05),'stem':mat(spec+' stem',67,(.13,.29,.055),.60),'vein':mat(spec+' vascular midrib',68,(.21,.38,.096),.57),'sepal':mat(spec+' yellow petaloid tissue',69,(1.,.68,.018),.31,.07),'keel':mat(spec+' golden keel tissue',70,(.98,.39,.018),.36,.05),'pollen':mat(spec+' anther/reproductive tissue',71,(.95,.55,.05),.76),'follicle':mat(spec+' young fruit',72,(.35,.56,.025),.54),'floret':mat(spec+' purple corolla',73,(.62,.045,.37),.45,.05),'bract':mat(spec+' dark involucre',74,(.12,.071,.018),.76),'pod':mat(spec+' brown seed tissue',75,(.25,.12,.035),.68),'dryleaf':mat(spec+' senescent lamina',76,(.24,.22,.055),.76),'bud':mat(spec+' green floral bud',77,(.19,.35,.055),.50)}
class Bank:
 def __init__(self,C,ms):self.C=C;self.ms=ms;self.parts={};self.organs=collections.Counter();self.ids={}
 def add(self,k,organ,verts,faces):
  p=self.parts.setdefault(k,[[],[],[]]);id=int.from_bytes(hashlib.sha256(organ.encode()).digest()[:4],'little')&0x7fffffff
  assert id and (id not in self.ids or self.ids[id]==organ);self.ids[id]=organ
  off=len(p[0]);p[0].extend(tuple(x) for x in verts);p[1].extend(tuple(off+i for i in f) for f in faces);p[2].extend([id]*len(faces));self.organs[organ.split(':')[0]]+=1
 def tube(self,k,organ,pts,rad,seg=7):
  pts=list(map(Vector,pts));assert len(pts)==len(rad)
  verts=[];faces=[]
  for i,(p,r) in enumerate(zip(pts,rad)):
   d=pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)];assert d.length>1e-7 and r>0
   _,b,n=basis(d)
   for j in range(seg):verts.append(p+r*(b*math.cos(2*PI*j/seg)+n*math.sin(2*PI*j/seg)))
  for i in range(len(pts)-1):
   for j in range(seg):faces.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
  faces.extend([tuple(range(seg-1,-1,-1)),tuple((len(pts)-1)*seg+j for j in range(seg))]);self.add(k,organ,verts,faces)
 def branch(self,k,organ,a,b,ra,rb,curve=.18,seg=7):
  a,b=Vector(a),Vector(b);d=b-a;pts=[a+d*t+UP*(d.length*curve*math.sin(PI*t)) for t in (0,.22,.48,.72,1.)];self.tube(k,organ,pts,[ra+(rb-ra)*t for t in (0,.22,.48,.72,1.)],seg)
 def ribbon(self,k,organ,p,A,L,W,bend=0,camber=0,lobes=0,rows=8,cols=4,thick=.00014,shape='lance'):
  A,B,N=basis(Vector(A));p=Vector(p);vs=[];fs=[]
  def width(s):
   if shape=='round':return W*(.06+.94*math.sin(PI*s)**.65)
   if shape=='banner':return W*(.05+.95*math.sin(PI*s)**.60)
   return W*(.035+.965*math.sin(PI*s)**.9)*(1-(.30 if lobes else 0)*(.5+.5*math.cos(lobes*2*PI*s)))
  for side in (-1,1):
   for i in range(rows+1):
    s=i/rows
    for j in range(cols+1):
     t=-1+2*j/cols;z=camber*math.sin(PI*s)*(1-t*t)+bend*s*s
     vs.append(p+A*(L*s)+B*(width(s)*t)+N*(z+side*thick*.5))
  n=(rows+1)*(cols+1);R=cols+1
  for i in range(rows):
   for j in range(cols):
    a=i*R+j;f=(a,a+1,a+1+R,a+R);fs.append(f[::-1]);fs.append(tuple(q+n for q in f))
  edges=[]
  for j in range(cols):edges.append((j,j+1));edges.append((rows*R+j+1,rows*R+j))
  for i in range(rows):edges.extend(((i*R,(i+1)*R),((i+1)*R+cols,i*R+cols)))
  fs.extend((a,b,b+n,a+n) for a,b in edges);self.add(k,organ,vs,fs)
  return p+A*L+N*bend
 def kidney(self,k,organ,base,A,L,rr):
  A,B,N=basis(A);base=Vector(base);C=base+A*(.26*L);segs=32;rings=4;vs=[];fs=[];ph=rr.uniform(0,2*PI);thick=.00022
  def P(a,s,side=0):
   notch=.60*math.exp(-(((a-PI+PI)%(2*PI)-PI)/.46)**2)
   radius=(1-notch)*(1+.034*math.cos(16*a+ph)+.018*math.sin(7*a+ph))
   return C+A*(.65*L*radius*math.cos(a)*s)+B*(.59*L*radius*math.sin(a)*s)+N*(.075*L*(1-s*s)+.020*L*math.sin(4*a+ph)*s*s+side*thick*.5)
  for side in (-1,1):
   vs.append(C+N*(.075*L+side*thick*.5))
   for i in range(1,rings+1):
    for j in range(segs):vs.append(P(j*2*PI/segs,i/rings,side))
  n=1+rings*segs
  for side in (0,1):
   off=side*n
   for j in range(segs):
    q=(off,off+1+j,off+1+(j+1)%segs);fs.append(q if side else q[::-1])
   for i in range(rings-1):
    for j in range(segs):
     a=off+1+i*segs+j;b=off+1+i*segs+(j+1)%segs;q=(a,b,b+segs,a+segs);fs.append(q if side else q[::-1])
  o=1+(rings-1)*segs
  for j in range(segs):a=o+j;b=o+(j+1)%segs;fs.append((a,b,b+n,a+n))
  self.add(k,organ,vs,fs)
  # Petiole attachment to actual notch, and branching raised major venation.
  self.branch('vein','vein:'+organ+':notch',base,P(PI,0,1),.00034,.00022,0,5)
  for j,a in enumerate([-.9,-.4,0,.45,.95,1.65,4.60]):
   pts=[P(a%(2*PI),s,1)+N*.00016 for s in (.03,.28,.53,.78,.96)]
   self.tube('vein','vein:'+organ+':'+str(j),pts,[.00026*(1-.72*s) for s in (.03,.28,.53,.78,.96)],4)
 def finish(self):
  count={}
  for k,(vs,fs,ids) in self.parts.items():
   me=bpy.data.meshes.new(self.C.name+' | '+k);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(me.name,me);self.C.objects.link(ob);me.materials.append(self.ms[k])
   a=me.attributes.new('organ_id','INT','FACE');role=me.attributes.new('texmat_page','INT','FACE');uv=me.uv_layers.new(name='Metric')
   for p,id in zip(me.polygons,ids):
    a.data[p.index].value=id;role.data[p.index].value=int(self.ms[k]['texmat_page']);p.use_smooth=True
    norm=p.normal;k0=max(range(3),key=lambda i:abs(norm[i]));ij=[j for j in range(3) if j!=k0]
    for li in p.loop_indices:
     q=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(q[ij[0]],q[ij[1]])
   ob['material_page']=self.ms[k]['texmat_page'];ob['geometry_kind']=k;count[k]=len(fs)
  return count
# Mature clump only. Leaf blade origin is actual basal sinus not centre.
def caltha_leaf(B,p,A,L,rr,organ):
 A,T,N=basis(A);p=Vector(p);segments=48;rings=6;thick=.00022;phi=rr.uniform(0,2*PI)
 def rho(a):return (1-.55*math.exp(-(((a-PI+PI)%(2*PI)-PI)/.48)**2))*(1+.035*math.cos(18*a+phi)+.018*math.sin(5*a+phi))
 def height(x,y):
  a=math.atan2(y/(.63*L),(x-.2925*L)/(.65*L));s=math.hypot((x-.2925*L)/(.65*L),y/(.63*L))/rho(a)
  return .030*L*(1-s*s)+.015*L*math.sin(4*a+phi)*s*s+.018*L*(y/(.63*L))**2
 def P(x,y,delta=0):return p+A*x+T*y+N*(height(x,y)+delta)
 def xy(a,s):r=rho(a)*s;return .2925*L+.65*L*r*math.cos(a),.63*L*r*math.sin(a)
 vs=[];fs=[]
 for side in (-1,1):
  vs.append(P(.2925*L,0,side*thick*.5))
  for i in range(1,rings+1):
   for j in range(segments):vs.append(P(*xy(j*2*PI/segments,i/rings),side*thick*.5))
 n=1+rings*segments
 for side in (0,1):
  off=side*n
  for j in range(segments):
   q=(off,off+1+j,off+1+(j+1)%segments);fs.append(q if side else q[::-1])
  for i in range(rings-1):
   for j in range(segments):
    a=off+1+i*segments+j;b=off+1+i*segments+(j+1)%segments;q=(a,b,b+segments,a+segments);fs.append(q if side else q[::-1])
 o=1+(rings-1)*segments
 for j in range(segments):a=o+j;b=o+(j+1)%segments;fs.append((a,b,b+n,a+n))
 B.add('leaf',organ,vs,fs)
 # Capillary network: five main curved veins emanate at basal sinus, not middle.
 # Trace cubic curves inside the lamina and taper into subordinate laterals.
 bx,by=xy(PI,.965);start=Vector((bx,by));root=P(bx,by,.00014)
 B.branch('vein',f'vein:{organ}:attachment',p,root,.00033,.00026,0,5)
 def curve(a,b,c,t):return a*(1-t)**2+b*(2*t*(1-t))+c*t*t
 for j,theta in enumerate((-1.85,-.93,0,.93,1.85)):
  dest=Vector(xy(theta,.91));ctrl=Vector((max(.20*L,dest.x*.49),dest.y*.34));ts=(0,.17,.34,.51,.68,.84,1.)
  pts=[P(*curve(start,ctrl,dest,t),.00012) for t in ts]
  B.tube('vein',f'vein:{organ}:primary:{j}',pts,[.00030*(1-.86*t) for t in ts],5)
  # Fine branch veins fork towards neighbouring margin and remain low contrast.
  for k,t0 in enumerate((.45,.68)):
   for side in (-1,1):
    q=curve(start,ctrl,dest,t0);target=Vector(xy(theta+side*(.17+.07*k),.72+.12*k));mid=q.lerp(target,.48)+Vector((.028*L,0));seq=(0,.3,.65,1)
    pts=[P(*curve(q,mid,target,t),.00012) for t in seq]
    if (pts[-1]-pts[0]).length>.001:B.tube('vein',f'vein:{organ}:secondary:{j}:{k}:{side}',pts,[.00010*(1-.75*t) for t in seq],4)
# Curved broad petaloid sepal on tilted floral plane, no separate radial star blades.
def petal(B,organ,p,A,T,N,L,W,rr):
 p=Vector(p);R=10;C=8;vs=[];fs=[];phase=rr.random()*2*PI
 for side in (-1,1):
  for i in range(R+1):
   s=i/R;w=W*(.11+.89*math.sin(PI*s)**.52)*(1+.03*math.sin(phase+6*s))
   for j in range(C+1):
    t=-1+2*j/C;z=.0038*s*s+.0018*t*t*math.sin(PI*s)+.0006*math.cos(4*t+phase)*s*s
    vs.append(p+A*(L*s)+T*(w*t)+N*(z+side*.000065))
 n=(R+1)*(C+1);stride=C+1
 for i in range(R):
  for j in range(C):a=i*stride+j;q=(a,a+1,a+1+stride,a+stride);fs.extend([q[::-1],tuple(x+n for x in q)])
 edges=[]
 for j in range(C):edges.extend([(j,j+1),(R*stride+j+1,R*stride+j)])
 for i in range(R):edges.extend([(i*stride,(i+1)*stride),((i+1)*stride+C,i*stride+C)])
 fs.extend((a,b,b+n,a+n) for a,b in edges);B.add('sepal',organ,vs,fs)
def caltha_bloom(B,q,normal,rr,j):
 q=Vector(q);N,E,T=basis(normal);T=N.cross(E).normalized();n=5+(1 if rr.random()<.14 else 0);ph=rr.uniform(0,2*PI);size=rr.uniform(.86,1.10)
 def along(a):return E*math.cos(a)+T*math.sin(a)
 for k in range(n):
  a=ph+k*2*PI/n+rr.uniform(-.04,.04)
  petal(B,f'sepal:{j}:{k}',q+along(a)*.0017,along(a),along(a+PI/2),N,.0195*size*rr.uniform(.93,1.06),.0117*size,rr)
 # Real separate filament and fusiform anther, with gently radially curved orientation.
 for k in range(51):
  a=k*2.399963+ph;radius=(.0015+.0065*math.sqrt((k+.5)/51))*size;d=along(a);base=q+d*radius;tip=base+N*(.0060-.0015*(radius/.008)+rr.uniform(-.0007,.0012))+d*.002
  B.tube('pollen',f'filament:{j}:{k}',[base,base.lerp(tip,.5)+N*.0005,tip],[.00011,.000105,.00012],5)
  a0=tip-N*.00055;a1=tip+N*.0010+d*.0003
  B.tube('pollen',f'anther:{j}:{k}',[a0,tip+N*.0002,a1],[.00024,.00048,.00019],6)
 for k in range(7):
  d=along(k*2*PI/7+ph);B.tube('follicle',f'carpel:{j}:{k}',[q+N*.001+d*.0008,q+N*.004+d*.0013,q+N*.006+d*.0023],[.00055,.00078,.00015],7)
def mature_caltha(B,rr):
 # Basal crown with asymmetrical outer leaves and branching flower shoots.
 for j in range(23):
  a=j*2.399963+rr.uniform(-.24,.24);d=polar(a);outer=(j%4!=0);L=rr.uniform(.078,.117) if outer else rr.uniform(.048,.076)
  tip=d*rr.uniform(.10,.20 if outer else .125)+UP*rr.uniform(.085,.175 if outer else .23);start=d*rr.uniform(.004,.037)
  B.branch('stem',f'petiole:{j}',start,tip,rr.uniform(.0015,.0025),.0010,.15)
  A=polar(a+rr.uniform(-.35,.35),rr.uniform(-.12,.42));caltha_leaf(B,tip,A,L,rr,f'leaf:{j}')
 j=0
 for sh in range(6):
  a=sh*2.399963+rr.uniform(-.14,.14);d=polar(a);h=rr.uniform(.205,.30);foot=d*.022;fork=d*.075+UP*(h*.69)
  B.branch('stem',f'flower_shoot:{sh}',foot,fork,.0030,.0019,.09)
  for node in range(2):
   p=foot.lerp(fork,.48+.39*node);d2=polar(a+(-1)**node*1.12);tip=p+d2*rr.uniform(.025,.044)+UP*.025;B.branch('stem',f'caulinepetiole:{sh}:{node}',p,tip,.0011,.0007,.06);caltha_leaf(B,tip,polar(a+(-1)**node*1.12,.32),rr.uniform(.04,.064),rr,f'caulineleaf:{sh}:{node}')
  for k in range(2+(1 if sh%2==0 else 0)):
   da=polar(a+(k-1)*.72);end=fork+da*rr.uniform(.055,.105)+UP*rr.uniform(.07,.12);B.branch('stem',f'peduncle:{sh}:{k}',fork,end,.0016,.00095,.08)
   caltha_bloom(B,end,polar(a+(k-1)*.9,rr.uniform(1.8,5.5)),rr,j);j+=1
 # Four actual unopened buds on separate stalks.
 for k in range(4):
  a=k*2.399963+.6;d=polar(a);p=d*.087+UP*.19;q=p+d*.04+UP*.061
  B.branch('stem',f'budstem:{k}',p,q,.0015,.0008,.12)
  B.tube('bud',f'unopenedbud:{k}',[q,q+UP*.004,q+UP*.008,q+UP*.011],[.002,.0039,.0035,.00018],10)
# Lotus pea flowers: wing petals close around raised boat keel, banner folds back.
def lotus_leaf2(B,p,a,L,i):
 d=polar(a,.26);tip=p+d*.010;B.branch('stem',f'leafaxis:{i}',p,tip,.00045,.00024,.02,5)
 for k,off in enumerate((-.95,.95)):B.ribbon('leaf',f'basalleaflet:{i}:{k}',p,polar(a+off,.34),L*.67,L*.18,.001,.0005,rows=8,cols=4,shape='round')
 for k,off in enumerate((-.64,0,.64)):B.ribbon('leaf',f'terminalleaflet:{i}:{k}',tip,polar(a+off,.22),L,L*.25,.001,.0006,rows=8,cols=4,shape='round')
def pea(B,p,a,rr,j):
 d=polar(a,.15);T=UP.cross(d).normalized();Z=d.cross(T).normalized();p=Vector(p)
 B.tube('bud',f'calyx:{j}',[p-d*.0015,p,p+d*.003],[.0007,.0016,.0021],8)
 for k in range(5):
  z=T*math.cos(k*2*PI/5)+Z*math.sin(k*2*PI/5);q=p+d*.002+z*.0017
  B.ribbon('bud',f'calyx_tooth:{j}:{k}',q,d*.88+z*.25,.0030,.00063,.0001,.00009,rows=4,cols=2,thick=.00008)
 # Central bilabiate closed keel; physically cupped shell, wing sheets face outward rather than radial star.
 B.tube('keel',f'keelboat:{j}',[p+d*.0018,p+d*.005+Z*.0012,p+d*.009+Z*.0025,p+d*.0105+Z*.0040],[.0010,.0022,.0018,.00021],10)
 for side in (-1,1):
  origin=p+d*.001+T*(side*.0012)
  # Wing wraps progressively toward centre around central keel.
  B.ribbon('sepal',f'wing:{j}:{side}',origin,(d+Z*.27+T*(side*.10)).normalized(),.0105,.0028,.0022,.0018,rows=12,cols=5,shape='round')
 # Standard is erect with an overturned upper portion behind the keel.
 A=(Z*.86-d*.51).normalized();B.ribbon('sepal',f'standard:{j}',p+d*.002+Z*.001,A,.0105,.0056,-.0043,.0018,rows=12,cols=6,shape='banner')
def mature_lotus(B,rr):
 j=0
 for sh in range(9):
  a=sh*2.399963+rr.uniform(-.20,.20);d=polar(a);L=rr.uniform(.14,.27);end=d*L*.69+UP*L*.60
  pts=[d*.006,end*.30+UP*.006,end*.64+UP*.009,end];B.tube('stem',f'stem:{sh}',pts,[.0013,.0011,.0009,.00065],7)
  for k,t in enumerate((.24,.42,.60,.77,.90)):
   p=end*t+UP*.006;lotus_leaf2(B,p,a+(-1)**k*.98,rr.uniform(.012,.019),f'{sh}:{k}')
  if sh in (1,7):continue
  head=end+UP*rr.uniform(.022,.045)+polar(a)*.008;B.branch('stem',f'flowerstalk:{sh}',end,head,.00075,.00043,.03,6)
  for k in range(3+sh%3):
   an=a+k*2*PI/(3+sh%3)+rr.uniform(-.10,.10);p=head+polar(an,.20)*.004;B.branch('stem',f'pedicel:{sh}:{k}',head,p,.00043,.00023,0,5);pea(B,p,an,rr,j);j+=1
# Centaurea involucre: overlapping green lower phyllaries and dark triangular fringed appendages.
def knap_head2(B,p,j,rr):
 p=Vector(p);B.tube('bud',f'head_core:{j}',[p,p+UP*.005,p+UP*.012,p+UP*.018],[.0035,.0073,.0091,.0065],16)
 for row in range(5):
  n=9+row*2
  for k in range(n):
   a=k*2*PI/n+row*.27;d=polar(a);t=UP.cross(d).normalized();root=p+d*(.0038+row*.00095)+UP*(row*.0023);A=(d*.35+UP).normalized()
   B.ribbon('bud',f'phyllary:{j}:{row}:{k}',root,A,.0070,.00155,.0004,.0003,rows=7,cols=4,shape='lance')
   b=root+A*.0041+d*.00025
   B.ribbon('bract',f'dark_appendage:{j}:{row}:{k}',b,A,.0045,.0016,.00045,.00012,rows=6,cols=3,shape='lance')
   # Five comb teeth per edge, progressively shorter/tapered and physically connected.
   for side in (-1,1):
    for l in range(6):
     s=l/6;w=.0016*math.sin(PI*(.13+.69*s))**.9;q=b+A*(.0040*s)+t*(side*w)+d*.00015
     tip=q+UP*(.00165*(1-.45*s))+t*(side*.0010*(1-.40*s))+d*.00050
     B.tube('pod',f'comb:{j}:{row}:{k}:{side}:{l}',[q,q.lerp(tip,.52)+t*(side*.00015),tip],[.000065,.000045,.000014],4)
 for k in range(58):
  a=k*2.399963;rad=.0067*math.sqrt((k+.5)/58);d=polar(a);root=p+d*rad+UP*.015;tip=root+UP*rr.uniform(.011,.019)+d*(.0038+.0062*rad/.0067)
  B.tube('floret',f'tubular_floret:{j}:{k}',[root,root.lerp(tip,.58),tip],[.00036,.00043,.00060],6)
  for l in range(5):
   A=polar(a+l*2*PI/5,rr.uniform(.7,1.3));B.ribbon('floret',f'corolla_lobe:{j}:{k}:{l}',tip-UP*.00022,A,rr.uniform(.004,.0057),.00034,.00045,0,rows=4,cols=2,thick=.00007)
def mature_knap(B,rr):
 for j in range(9):
  a=j*2.39996;d=polar(a,.16);B.ribbon('leaf',f'basalleaf:{j}',polar(a)*.012+UP*.017,d,rr.uniform(.09,.14),rr.uniform(.015,.023),-.009,.007,lobes=5,rows=17,cols=5)
 for sh in range(3):
  a=sh*2.39996+.3;d=polar(a);h=rr.uniform(.48,.68);end=d*rr.uniform(.055,.12)+UP*h;B.branch('stem',f'mainstem:{sh}',d*.008,end,.0024,.00125,.035,8)
  for k,t in enumerate((.13,.25,.36,.48,.60,.72,.82,.91)):
   p=end*t;B.ribbon('leaf',f'alternate:{sh}:{k}',p,polar(a+(-1)**k*1.26,.30),.095*(1-.62*t),.014*(1-.55*t),-.006,.003,lobes=4 if k<3 else 0,rows=12,cols=4)
  for k in range(2):
   base=end*(.48+.19*k);tip=base+polar(a+(-1)**k*1.21)*rr.uniform(.07,.112)+UP*rr.uniform(.105,.155);B.branch('stem',f'branch:{sh}:{k}',base,tip,.00135,.00063,.08);knap_head2(B,tip,f'{sh}:{k}',rr)
  knap_head2(B,end,f'{sh}:main',rr)
# Revise only flowering collections while preserving exact other six, stable names and registry IDs.
prior=json.load(open(D/'prior/qa.json'));metadata={k:dict(v) for k,v in prior.items()}
revisions=[('EL-HERB-001','Caltha','T025',mature_caltha),('EL-HERB-002','Lotus','T030',mature_lotus),('EL-HERB-003','Centaurea','T029',mature_knap)]
for ix,(id,tag,reg,fn) in enumerate(revisions):
 C=next(c for c in sc.collection.children if c.name.startswith(id+'-flowering'))
 for ob in list(C.objects):bpy.data.objects.remove(ob,do_unlink=True)
 # New materials only: leave old editable stage assets exactly unchanged.
 ms=material_set(tag)
 if tag=='Caltha':
  ms['vein']=mat('Caltha subdued basal venation V2',68,(.074,.278,.070),.57);ms['leaf']=mat('Caltha deep glossy lamina V2',66,(.032,.18,.043),.4,.06)
 if tag=='Centaurea':
  ms['bract']=mat('Centaurea dark pectinate appendage V2',74,(.062,.031,.008),.76);ms['pod']=mat('Centaurea fine tawny comb fringe V2',75,(.28,.155,.058),.68)
 B=Bank(C,ms);fn(B,random.Random(812004+ix*915));cnt=B.finish();C['registry_id']=reg;C['revision']='Wave02 mature flowering only; original six other stage assets retained exact';C['botanical_scope']='Photo-led exemplar, not surveyed individual or SOTA claim';metadata[C.name].update(organ_surface_counts=cnt,organ_counts=dict(B.organs),unique_organ_ids=len(B.ids),registry_id=reg,revision='V02 flowering replacement')
for C in sc.collection.children:
 if C.name.startswith('EL-HERB'):C.hide_render=not C.name.startswith('EL-HERB-001-flowering');C.hide_viewport=C.hide_render
sc['catalogue_scope']='3 species, 9 actual stages, flowering V2 replacements only, no count increase or live placement'
OUT=O/'East-London-Herbaceous-003x3-V2.blend';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(OUT));sc=bpy.context.scene
pack=struct.Struct('<BBBB15f').pack;digests=[]
def srgb(x):return max(0,min(255,round(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055))))
for c in sc.collection.children:
 if not c.name.startswith('EL-HERB'):continue
 h=hashlib.sha256();native=bytearray();tri=deg=uvbad=faces=nm=0;positions=[];matcnt=collections.Counter()
 for ob in c.objects:
  me=ob.data;me.calc_loop_triangles();uv=me.uv_layers.active;assert uv;role=me.attributes['texmat_page'];organ=me.attributes['organ_id'];mat=me.materials[0];page=int(mat['texmat_page']);assert 66<=page<78
  assert all(n.image.packed_file for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
  ec=collections.Counter()
  for p in me.polygons:
   assert role.data[p.index].value==page and organ.data[p.index].value>0;faces+=1
   for a,b in zip(p.vertices,tuple(p.vertices)[1:]+tuple(p.vertices)[:1]):ec[tuple(sorted((a,b)))]+=1
  nm+=sum(x!=2 for x in ec.values())
  for vx in me.vertices:
   assert all(math.isfinite(q) for q in vx.co);h.update(struct.pack('<3f',*vx.co));positions.append(tuple(vx.co))
  for p in me.polygons:h.update(struct.pack('<I',len(p.vertices))+struct.pack('<'+'I'*len(p.vertices),*p.vertices))
  for t in me.loop_triangles:
   if t.area<1e-12:deg+=1;continue
   rgb=tuple(srgb(x) for x in mat.diffuse_color[:3]);row=[];rep=pages[page]['repeat_m']
   for j in (0,2,1):
    x,y,z=me.vertices[t.vertices[j]].co;u,v=uv.data[t.loops[j]].uv;row.extend((x,z,-y,u/rep,v/rep))
   a,b,cq=[Vector(row[i:i+3]) for i in (0,5,10)]
   if (b-a).cross(cq-a).length<1e-12:deg+=1;continue
   if abs((row[8]-row[3])*(row[14]-row[4])-(row[13]-row[3])*(row[9]-row[4]))<1e-12:uvbad+=1;continue
   assert all(math.isfinite(x) for x in row);native.extend(pack(page,*rgb,*row));tri+=1;matcnt[page]+=1
 assert deg==0 and uvbad==0 and nm==0,(c.name,deg,uvbad,nm)
 m=metadata[c.name];m.update(mesh_objects=len(c.objects),polygon_faces=faces,native_triangles=tri,degenerate=deg,uv_degenerate=uvbad,nonmanifold_edges=nm,unbound=0,geometry_sha256=h.hexdigest(),bounds=[[min(q[i] for q in positions) for i in range(3)],[max(q[i] for q in positions) for i in range(3)]],native_page_counts=dict(matcnt));digests.append(m['geometry_sha256'])
 if m['stage']=='flowering':
  with gzip.open(O/(m['id']+'-flowering.tri.gz'),'wb',compresslevel=5) as f:f.write(struct.pack('<8sI',b'WLTRI01\0',tri));f.write(native)
 print('PASS',c.name,faces,tri,nm,flush=True)
assert len(digests)==9 and len(set(digests))==9
for name,q in metadata.items():
 ref=prior[name]
 if q['stage']!='flowering':assert q['geometry_sha256']==ref['geometry_sha256'] and q['polygon_faces']==ref['polygon_faces'] and q['native_triangles']==ref['native_triangles'],name
 else:assert q['geometry_sha256']!=ref['geometry_sha256'] and q['native_triangles']>ref['native_triangles'],name
assert hashlib.sha256(BASE.read_bytes()).hexdigest()=='b5bc4dabe4abbd29a34953e0f4f1cb1d1a58fc64155a195c7390d96545533d58'

(O/'qa.json').write_text(json.dumps(metadata,indent=2));print('TOTAL',sum(x['polygon_faces'] for x in metadata.values()),sum(x['native_triangles'] for x in metadata.values()),flush=True)
# Preview only, actual reopened geometry. Render nine separate stages, normalized framing, not same comparative scale.
camd=bpy.data.cameras.new('QC camera');cam=bpy.data.objects.new('QC camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO'
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH';sc.display.shading.show_specular_highlight=True;sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('QC neutral');sc.world.color=(.055,.075,.068)
sc.render.resolution_x=480;sc.render.resolution_y=480;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88
for c in list(sc.collection.children):
 if not c.name.startswith('EL-HERB') or 'flowering' not in c.name:continue
 for x in sc.collection.children:
  if x.name.startswith('EL-HERB'):x.hide_render=x!=c;x.hide_viewport=x!=c
 m=metadata[c.name];lo,hi=map(Vector,m['bounds']);target=(lo+hi)/2;span=max(hi-lo);cam.location=target+Vector((.75,-1,.65)).normalized()*span*3;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=span*1.42
 sc.render.filepath=str(O/(m['id']+'-'+m['stage']+'.jpg'));bpy.ops.render.render(write_still=True)
