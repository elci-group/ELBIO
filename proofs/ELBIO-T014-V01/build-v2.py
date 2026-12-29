import bpy,sys,math,random,struct,gzip,hashlib,json,collections
from pathlib import Path
from mathutils import Vector
from mathutils import geometry
D=Path(sys.argv[sys.argv.index('--')+1]);O=Path(sys.argv[sys.argv.index('--')+2]);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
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
 ls.new(tex['roughness'].outputs['Color'],b.inputs['Roughness']);mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.32;mix.inputs[1].default_value=m.diffuse_color;attr=ns.new('ShaderNodeVertexColor');attr.layer_name='TissueTint';ls.new(attr.outputs['Color'],mix.inputs[1]);ls.new(tex['cavity'].outputs['Color'],mix.inputs[2]);ls.new(mix.outputs['Color'],b.inputs['Base Color']);mats[n]=m;return m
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
   a=me.attributes.new('organ_id','INT','FACE');role=me.attributes.new('texmat_page','INT','FACE');col=me.color_attributes.new(name='TissueTint',type='FLOAT_COLOR',domain='CORNER');uv=me.uv_layers.new(name='Metric')
   for p,id in zip(me.polygons,ids):
    a.data[p.index].value=id;role.data[p.index].value=int(self.ms[k]['texmat_page']);p.use_smooth=True
    norm=p.normal;k0=max(range(3),key=lambda i:abs(norm[i]));ij=[j for j in range(3) if j!=k0]
    for li in p.loop_indices:
     q=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(q[ij[0]],q[ij[1]]);c=self.ms[k].diffuse_color;variation=.89+.22*((id*2654435761&65535)/65535)+.028*math.sin(q.x*44+q.y*29+q.z*18);col.data[li].color=tuple(min(1,max(0,x*variation)) for x in c[:3])+(1,)
   ob['material_page']=self.ms[k]['texmat_page'];ob['geometry_kind']=k;count[k]=len(fs)
  return count
# Species-specific materials all share metric UV/page bindings.
def materials():
 d={}
 for key,page,c,rough,trans in [
 ('n_leaf',66,(.07,.23,.041),.46,.05),('n_young',66,(.12,.32,.054),.46,.05),('n_stem',67,(.13,.28,.053),.56,0),('n_vein',68,(.16,.29,.064),.66,0),('n_flower',69,(.24,.36,.099),.69,0),('n_flower2',69,(.35,.43,.16),.69,0),('n_hair',70,(.47,.54,.29),.43,.03),('n_bud',71,(.22,.29,.045),.56,0),
 ('r_leaf',72,(.13,.25,.074),.47,.04),('r_leaf_young',72,(.18,.32,.105),.47,.04),('r_stem',73,(.24,.37,.095),.53,0),('r_sheath',74,(.32,.39,.13),.65,0),('r_glume',75,(.25,.13,.115),.63,0),('r_glume2',75,(.34,.19,.13),.63,0),('r_silk',76,(.54,.40,.27),.66,.02),('r_dry',77,(.43,.32,.13),.83,0)]:
  d[key]=mat(key,page,c,rough,trans)
 return d
# Finite, closed blade from longitudinal parametric grid; nettle margin teeth use uneven asymmetric sawtooth, reed parallel leaf profile.
def closed_blade(B,kind,organ,P,R,C,thick):
 vs=[];fs=[]
 for side in (-1,1):
  for i in range(R+1):
   for j in range(C+1):vs.append(P(i/R,-1+2*j/C,side*thick*.5))
 n=(R+1)*(C+1);W=C+1
 for i in range(R):
  for j in range(C):
   a=i*W+j;q=(a,a+1,a+1+W,a+W);fs.extend((q[::-1],tuple(x+n for x in q)))
 edges=[]
 for j in range(C):edges.extend(((j,j+1),(R*W+j+1,R*W+j)))
 for i in range(R):edges.extend(((i*W,(i+1)*W),((i+1)*W+C,i*W+C)))
 fs.extend((a,b,b+n,a+n) for a,b in edges);B.add(kind,organ,vs,fs)
# Explicit basal notch, serrate pointed tip, six curving lateral vein pairs and fine actual hairs.
def nettle_leaf(B,p,A,L,W,rr,organ,young):
 A,T,N=basis(Vector(A));p=Vector(p);phi=rr.uniform(0,2*PI);teeth=12 if L>.065 else 9
 def width(s,side):
  # broad oval-lanceolate base, tapered apical third; serrations biologically uneven.
  env=(.035+.965*(math.sin(math.pi*s)**.78))*((1-.58*s)+.23*math.sin(math.pi*s));phase=(s*teeth+(0 if side>0 else .27));f=phase%1
  saw=(f/.22 if f<.22 else (1-f)/.78);return W*env*(.83+.21*saw+.018*math.sin(6*math.pi*s+phi+side))
 def P(s,t,q=0):
  # Bilaterally folded leaf, soft raised intervein texture and pointed drooping apex.
  side=1 if t>=0 else -1;x=L*s;y=width(s,side)*t
  z=.012*L*math.sin(2*math.pi*s+phi)*abs(t)**2+.075*L*math.sin(math.pi*s)*(1-abs(t)**.82)-.085*L*s*s+.005*L*math.sin(17*math.pi*s+2*abs(t))*abs(t)
  return p+A*x+T*y+N*(z+q)
 closed_blade(B,'n_young' if young else 'n_leaf',organ,P,40,8,.00020)
 ts=(.025,.18,.35,.52,.69,.82,.95,.985);B.tube('n_vein','midrib:'+organ,[P(s,0,.00017) for s in ts],[max(.00006,.0005*(L/.09)*(1-.86*s)) for s in ts],5)
 for j,s0 in enumerate((.13,.25,.39,.52,.64,.75)):
  for side in (-1,1):
   path=[]
   for f in (0,.25,.5,.75,1):
    s=s0+.12*f+.045*f*f;u=side*.88*f;path.append(P(s,u,.00014))
   B.tube('n_vein',f'lateral_vein:{organ}:{j}:{side}',path,[.00017,.00013,.00010,.000065,.000035],4)
 # Fine sparse separate hairs carried by surface (not exhaustive trichome density).
 for i in range(16 if young else 30):
  s=rr.uniform(.08,.86);t=rr.uniform(-.86,.86);q=P(s,t,.00012);tip=q+N*rr.uniform(.00055,.00105)+A*.00018
  B.tube('n_hair',f'leaf_hair:{organ}:{i}',[q,tip],[.000047,.000013],4)
def nettle(B,stage,seed):
 rr=random.Random(seed);stems=3 if stage==0 else 5
 for j in range(stems):
  a=j*2.399963+.4;root=polar(a)*(.031+.018*j);H=rr.uniform(.20,.31) if stage==0 else rr.uniform(.57,.81);lean=polar(a+.22)*H*.11
  count=5 if stage==0 else 9+j%3
  def S(t):return root+UP*H*t+lean*t*t+polar(a+1.1)*(.012*math.sin(math.pi*t))
  ts=[i/14 for i in range(15)];B.tube('n_stem',f'culm:{j}',[S(t) for t in ts],[.0033*(1-.70*t)*(1 if stage else .64) for t in ts],8)
  for k in range(count):
   t=.15+.76*k/(count-1) if stage==0 else .10+.86*(k/(count-1))**.83;node=S(t);az=a+k*math.pi/2+rr.uniform(-.18,.18);L=(.080 if stage==0 else .150)*(1-(.61 if stage==0 else .45)*t)*rr.uniform(.87,1.18);W=L*rr.uniform(.31,.40) if stage==0 else L*rr.uniform(.37,.46);L*=1 if stage==0 or k<count-2 else (.70 if k==count-2 else .35);W*=1 if stage==0 or k<count-2 else (.70 if k==count-2 else .35)
   for side in (0,1):
    ang=az+side*math.pi;d=polar(ang,.16);end=node+polar(ang)*L*.30+UP*.012
    B.branch('n_stem',f'petiole:{j}:{k}:{side}',node,end,.00115*(1-.4*t),.0006,.025,6)
    nettle_leaf(B,end,polar(ang,rr.uniform(-.19,.13) if stage==0 else rr.uniform(-.48,.27)+(0.40 if k==count-1 else 0)),L,W,rr,f'leaf:{j}:{k}:{side}',stage==0 or k>=count-2)
    B.ribbon('n_bud',f'stipule:{j}:{k}:{side}',node,polar(ang+.47,.7),.008,.0010,.0005,.0001,rows=4,cols=2,thick=.00006)
    if stage==1 and k>=max(3,count-5) and k<count-1:
     # Female inflorescence at leaf axil: pendent branching strands with small clustered sepals and stigmas.
     p=node+polar(ang)*.003;Lh=rr.uniform(.025,.057);tip=p+polar(ang)*Lh*.68-UP*Lh*.56
     B.branch('n_stem',f'inflorescence_axis:{j}:{k}:{side}',p,tip,.00048,.00020,.05,5)
     for l in range(4):
      q=p.lerp(tip,.27+.19*l);a2=ang+(-1)**l*.77;w=q+polar(a2)*rr.uniform(.007,.015)-UP*rr.uniform(.004,.009);B.branch('n_stem',f'flowerlet_branch:{j}:{k}:{side}:{l}',q,w,.00021,.00011,.08,4)
      for m in range(4):
       z=q.lerp(w,.27+.21*m)
       for g in range(3):
        zz=z+polar(a2+g*2.399963)*(.00085+.00025*(g%2));key='n_flower' if (m+l+g)%3 else 'n_flower2'
        # Three tightly grouped female flowers, each flattened perianth with four pointed lobes.
        B.tube(key,f'female_perianth:{j}:{k}:{side}:{l}:{m}:{g}',[zz-UP*.00055,zz,zz+UP*.00068],[.00040,.00085,.00037],5)
        for a3 in range(4):
         out=polar(a3*PI/2+g,.65);B.ribbon('n_flower2',f'female_tepal:{j}:{k}:{side}:{l}:{m}:{g}:{a3}',zz+out*.00040,out,.00078,.00027,.0001,0,rows=2,cols=2,thick=.000045)
        B.tube('n_hair',f'stigma:{j}:{k}:{side}:{l}:{m}:{g}',[zz+UP*.00064,zz+UP*.0013+polar(a2)*.00032],[.00008,.000021],4)
  for k in range(34 if stage else 15):
   t=rr.uniform(.08,.9);d=polar(rr.uniform(0,2*PI));q=S(t)+d*(.0030*(1-.70*t)*(1 if stage else .64));B.tube('n_hair',f'stem_hair:{j}:{k}',[q,q+d*.0012+UP*.0006],[.000065,.000015],4)
# Reed blade: long folded lance, drooping distal half, variable twist.
def reed_leaf(B,p,a,L,W,rr,organ,young,dry=False):
 p=Vector(p);d=polar(a);T=UP.cross(d).normalized();phase=rr.uniform(-.18,.18)
 def P(s,t,q=0):
  center=p+d*(L*(.58*s+.19*s*s))+UP*L*(.64*s-.95*s*s)
  tangent=(d*(.58+.38*s)+UP*(.64-1.90*s)).normalized();N=tangent.cross(T).normalized();twist=phase+.27*math.sin(math.pi*s)
  lateral=T*math.cos(twist)+N*math.sin(twist);normal=tangent.cross(lateral).normalized()
  width=W*(.035+.965*(math.sin(math.pi*s)**.65))*(1-.4*s);off=t*width
  return center+lateral*off+normal*(W*.15*(1-abs(t))*math.sin(math.pi*s)+q)
 role='r_dry' if dry else 'r_leaf_young' if young else 'r_leaf'
 closed_blade(B,role,organ,P,20,6,.00018)
 # slender midrib trace and attached basal sheath.
 ts=(.04,.15,.30,.45,.60,.75,.90,.98);B.tube('r_sheath' if not dry else 'r_dry','midrib:'+organ,[P(s,0,.00012) for s in ts],[.0004*(1-.92*s) for s in ts],4)
# Reproductive panicle: multiple branching tiers; terminal many spikelets made of glume pair and fine silky awns.
def panicle(B,p,a,L,rr,key,dry=False):
 p=Vector(p);lean=polar(.62)*L*.41;top=p+UP*L*.82+lean
 B.branch('r_dry' if dry else 'r_sheath',f'panicle_axis:{key}',p,top,.0018,.00033,.02,7)
 for k in range(11):
  t=.09+.83*k/10;root=p.lerp(top,t);ang=a+k*2.399963+rr.uniform(-.12,.12);d=polar(ang);span=L*(.23*(1-t)**.60+.035)*rr.uniform(.85,1.15);tip=root+d*span+UP*(span*.92+.017)+lean*.24
  B.branch('r_dry' if dry else 'r_sheath',f'primary_branch:{key}:{k}',root,tip,.00060*(1-.55*t),.00014,.10,5)
  for m in range(4):
   q=root.lerp(tip,.17+.23*m);az=ang+(-1)**m*rr.uniform(.46,.86);d2=polar(az);e=q+d2*span*.29+UP*span*.62+lean*.20
   B.branch('r_glume' if not dry else 'r_dry',f'branchlet:{key}:{k}:{m}',q,e,.00020,.000075,.06,4)
   for n in range(6):
    s=.25+.14*n;z=q.lerp(e,s);v=polar(az+(-1)**n*.37,.60);length=rr.uniform(.009,.016)
    # Narrow pointed overlapping glumes, then 2 elongated fine silky basal hairs per spikelet.
    role='r_dry' if dry else ('r_glume' if (n+m)%3 else 'r_glume2')
    for side in (-1,1):
     d3=polar(az+side*.22,.78);B.ribbon(role,f'glume:{key}:{k}:{m}:{n}:{side}',z,d3,length*(1 if side==1 else .82),.00125,.00055,.00012,rows=3,cols=2,shape='lance',thick=.00008)
    for h in range(3):
     hh=polar(az+h*2.399963,rr.uniform(.35,1.3));e2=z+hh*rr.uniform(.012,.024)
     B.tube('r_silk',f'silky_rachilla:{key}:{k}:{m}:{n}:{h}',[z,z.lerp(e2,.5)+UP*.0015,e2],[.000055,.000035,.000013],4)
def reed(B,stage,seed):
 rr=random.Random(seed)
 stems=6 if stage==0 else 8
 for j in range(stems):
  a=j*2.399963+.5;root=polar(a)*(.04+.041*j);H=rr.uniform(.78,1.21) if stage==0 else rr.uniform(1.55,2.24);lean=polar(a+rr.uniform(-.35,.35))*H*rr.uniform(.045,.13)
  def S(t):return root+UP*(H*t)+lean*t*t
  tlist=[i/18 for i in range(19)];r0=rr.uniform(.005,.008)
  B.tube('r_stem',f'culm:{j}',[S(t) for t in tlist],[r0*(1-.69*t) for t in tlist],9)
  for k,t in enumerate((.16,.28,.40,.52,.64,.75,.84) if stage else (.13,.28,.44,.58,.73,.85)):
   node=S(t);rad=r0*(1-.69*t);a2=a+k*math.pi+rr.uniform(-.35,.35);d=polar(a2)
   # tubular overlapping sheath at lower petiole, slightly flared nodal joint.
   q=S(max(.012,t-.07));B.tube('r_sheath',f'sheath:{j}:{k}',[q,q.lerp(node,.58),node],[rad*1.22,rad*1.14,rad*1.34],8)
   p=node+d*rad;L=rr.uniform(.31,.49) if stage else rr.uniform(.26,.41);W=rr.uniform(.013,.019) if stage==0 else rr.uniform(.020,.028)
   reed_leaf(B,p,a2,L*(1-.24*t),W,rr,f'blade:{j}:{k}',stage==0 or k>=5)
  if stage and j!=2:panicle(B,S(1),a,rr.uniform(.24,.33),rr,str(j))
# Two actual developmental geometries per taxon. Stable plant cohort seed & organ IDs retained for shared common names.
MATS=materials();metadata={};sc=bpy.context.scene;sc['catalogue_scope']='ELBIO biological source exemplars, four new stage slots, no installed placements; seeds for persistent identity only, no growth simulation'
for taxon,latin,fn in [('ELBIO-T014','Urtica dioica',nettle),('ELBIO-T015','Phragmites australis',reed)]:
 seed=283012 if taxon.endswith('14') else 489212
 for stage,title in enumerate(('vegetative shoot cluster','female flowering clump' if taxon.endswith('14') else 'late summer flowering reed clump')):
  aid=f'{taxon}-V{stage+1:02d}';C=bpy.data.collections.new(f'{aid} | {latin} | {title}');sc.collection.children.link(C);C['registry_taxon_id']=taxon;C['registry_asset_id']=aid;C['cohort_seed']=seed;C['stage']=title;C['scope']='authored source-led biological exemplar, not measured individual, no inferred placement; stage geometry independently authored using stable shared organ names'
  B=Bank(C,MATS);fn(B,stage,seed);counts=B.finish();metadata[C.name]={'id':aid,'taxon':taxon,'species':latin,'stage':title,'cohort_seed':seed,'organ_counts':dict(B.organs),'unique_organ_ids':len(B.ids),'organ_surface_counts':counts}
for C in sc.collection.children:C.hide_render=C.name!=list(metadata)[1];C.hide_viewport=C.hide_render
OUT=O/'ELBIO-Wetland-T014-T015-4-Stages-V2.blend';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(OUT));sc=bpy.context.scene
pack=struct.Struct('<BBBB15f').pack;digests=[]
def srgb(x):return max(0,min(255,round(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055))))
for c in sc.collection.children:
 if not c.name.startswith('ELBIO-T'):continue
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
   attr=me.color_attributes['TissueTint'];rgb=tuple(srgb(sum(attr.data[i].color[j] for i in t.loops)/3) for j in range(3));row=[];rep=pages[page]['repeat_m']
   for j in (0,2,1):
    x,y,z=me.vertices[t.vertices[j]].co;u,v=uv.data[t.loops[j]].uv;row.extend((x,z,-y,u/rep,v/rep))
   a,b,cq=[Vector(row[i:i+3]) for i in (0,5,10)]
   if (b-a).cross(cq-a).length<1e-12:deg+=1;continue
   if abs((row[8]-row[3])*(row[14]-row[4])-(row[13]-row[3])*(row[9]-row[4]))<1e-12:uvbad+=1;continue
   assert all(math.isfinite(x) for x in row);native.extend(pack(page,*rgb,*row));tri+=1;matcnt[page]+=1
 assert deg==0 and uvbad==0 and nm==0,(c.name,deg,uvbad,nm)
 m=metadata[c.name];m.update(mesh_objects=len(c.objects),polygon_faces=faces,native_triangles=tri,degenerate=deg,uv_degenerate=uvbad,nonmanifold_edges=nm,unbound=0,geometry_sha256=h.hexdigest(),bounds=[[min(q[i] for q in positions) for i in range(3)],[max(q[i] for q in positions) for i in range(3)]],native_page_counts=dict(matcnt));digests.append(m['geometry_sha256'])
 if True:
  with gzip.open(O/(m['id']+'.tri.gz'),'wb',compresslevel=5) as f:f.write(struct.pack('<8sI',b'WLTRI01\0',tri));f.write(native)
 print('PASS',c.name,faces,tri,nm,flush=True)
assert len(digests)==4 and len(set(digests))==4
(O/'qa.json').write_text(json.dumps(metadata,indent=2));print('TOTAL',sum(x['polygon_faces'] for x in metadata.values()),sum(x['native_triangles'] for x in metadata.values()),flush=True)
