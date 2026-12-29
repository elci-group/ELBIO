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
# Branching caltha clump: kidney lamina, 5-6 petaloid sepals, dense anthers/carpels, radial follicles.
def caltha(B,stage,rr):
 n=(5,9,8)[stage]
 for j in range(n):
  a=j*2.39996+rr.uniform(-.15,.15);d=polar(a,.20);L=rr.uniform(.055,.085) if stage==0 else rr.uniform(.075,.115);p=polar(a)*rr.uniform(.055,.11 if stage==0 else .17)+UP*rr.uniform(.07,.17 if stage==0 else .21)
  B.branch('stem',f'petiole:{j}',polar(a)*.012,p,.0020,.0009,.22);B.kidney('leaf',f'leaf:{j}',p,d,L,rr)
 if stage==0:return
 for j in range(4 if stage==1 else 3):
  a=j*2.39996+.4;d=polar(a);end=d*(.095+.025*j)+UP*(.23+.035*j);B.branch('stem',f'peduncle:{j}',d*.015,end,.003,.0015,.12)
  lp=end-UP*.065;pos=lp+polar(a+.9)*.036+UP*.012;B.branch('stem',f'caulinepetiole:{j}',lp,pos,.0013,.0007,.08);B.kidney('leaf',f'caulineleaf:{j}',pos,polar(a+.9,.18),.055,rr)
  if stage==1:
   for k in range(5+(j%2)):
    an=k*2*PI/(5+j%2)+.3*j;B.ribbon('sepal',f'sepal:{j}:{k}',end+polar(an)*.002,polar(an,.11),.019,.011,.006,-.001,rows=7,cols=4,thick=.00012,shape='round')
   for k in range(29):
    an=k*2.39996;rad=.002+.005*math.sqrt(k/29);base=end+polar(an)*rad;tip=base+UP*(.006+rr.uniform(-.001,.002))+polar(an)*.0015
    B.branch('pollen',f'stamen:{j}:{k}',base,tip,.00024,.00035,0,5)
   for k in range(6):B.branch('follicle',f'carpel:{j}:{k}',end+polar(k*PI/3)*.001,end+polar(k*PI/3)*.003+UP*.006,.00065,.00030,0,5)
  else:
   for k in range(8):
    d=polar(k*PI/4,.33);p=end+d*.002;tip=end+d*rr.uniform(.012,.017)+UP*.004;mid=(p+tip)*.5+UP*.001
    B.tube('follicle',f'fruit:{j}:{k}',[p,mid,tip],[.0011,.0022,.00030],7)
# Lotus has five leaflets (two basal + three terminal), pea corolla and radiating seed pods.
def lotus_leaf(B,p,a,L,i):
 d=polar(a,.27);tip=p+d*.013;B.branch('stem',f'leafaxis:{i}',p,tip,.00065,.00040,.02,5)
 for k,off in enumerate([-.95,.95]):B.ribbon('leaf',f'basalleaflet:{i}:{k}',p,polar(a+off,.32),L*.72,L*.25,.001,.0006,rows=6,cols=3,shape='round')
 for k,off in enumerate([-.65,0,.65]):B.ribbon('leaf',f'terminalleaflet:{i}:{k}',tip,polar(a+off,.23),L,L*.29,.001,.001,rows=6,cols=3,shape='round')
def lotus(B,stage,rr):
 count=(2,4,3)[stage];length=(.105,.21,.25)[stage]
 for j in range(count):
  a=j*2.39996+.3;d=polar(a);end=d*(length*.61)+UP*(length*.56+.018*j);steps=[d*.006,end*.30+UP*.008,end*.60+UP*.015,end]
  B.tube('stem',f'stem:{j}',steps,[.0016,.0014,.0012,.0008],7)
  for k,t in enumerate((.30,.50,.72,.90) if stage else (.42,.76)):
   p=end*t+UP*.01;lotus_leaf(B,p,a+(-1)**k*.95,rr.uniform(.014,.021),f'{j}:{k}')
  if stage==0:continue
  head=end+UP*.032+polar(a)*.008;B.branch('stem',f'flowerstalk:{j}',end,head,.0010,.0006,.03,5)
  for k in range(4):
   an=a+k*PI/2;rad=polar(an,.13);p=head+rad*.004;B.branch('stem',f'pedicel:{j}:{k}',head,p,.00055,.00035,0,5)
   if stage==1:
    # Upright banner, lateral wings and forward curved keel; not generic radial daisy.
    B.ribbon('sepal',f'banner:{j}:{k}',p,polar(an+.20,1.9),.012,.006,.003,.001,rows=7,cols=4,shape='banner')
    for side in (-1,1):B.ribbon('sepal',f'wing:{j}:{k}:{side}',p+polar(an+side*PI/2)*.001,polar(an+side*.40,.20),.011,.0038,.003,.001,rows=6,cols=3,shape='round')
    B.ribbon('keel',f'keel:{j}:{k}',p+UP*.001,rad,.010,.0034,.005,.0015,rows=7,cols=3,shape='round')
   else:
    tip=p+polar(an,.28)*rr.uniform(.022,.037)-UP*.002;B.tube('pod',f'pod:{j}:{k}',[p,p.lerp(tip,.34)+UP*.001,p.lerp(tip,.75)+UP*.002,tip],[.00065,.00105,.0010,.00022],7)
# Centaurea: alternate lanceolate lobed leaves, actual imbricate bracts, many slender tubular florets.
def knap_head(B,p,j,stage,rr):
 p=Vector(p);B.tube('bud',f'involucrecore:{j}',[p,p+UP*.005,p+UP*.012,p+UP*.017],[.0038,.0086,.0093,.0068],12)
 for row in range(4):
  n=8+row*2
  for k in range(n):
   a=k*2*PI/n+row*.3;d=polar(a);root=p+d*(.0035+row*.0014)+UP*(row*.003);A=(d*.40+UP).normalized()
   tip=B.ribbon('bract',f'bract:{j}:{row}:{k}',root,A,.0065,.0023,.0008,.00045,rows=5,cols=3,shape='lance')
   # Small comb fringe, attached to bract edge; glinting fine ridges.
   for s in (-1,1):
    q=root+A*.004+polar(a+s*PI/2)*.0012;B.branch('pod',f'fringe:{j}:{row}:{k}:{s}',q,q+UP*.002+polar(a+s*.45)*.001,.00010,.00003,0,4)
 if stage==1:
  for k in range(34):
   a=k*2.39996;rad=.0068*math.sqrt((k+.5)/34);root=p+polar(a)*rad+UP*.014;tip=root+UP*rr.uniform(.012,.021)+polar(a)*(.003+.007*rad/.0068)
   mid=root.lerp(tip,.56);B.tube('floret',f'floret:{j}:{k}',[root,mid,tip],[.00043,.00049,.00077],6)
   for l in range(5):
    d=polar(a+l*2*PI/5,.9);B.ribbon('floret',f'floretlobe:{j}:{k}:{l}',tip-UP*.0004,d,.004,.00045,.00025,0,rows=2,cols=2,thick=.00007)
 else:
  for k in range(21):
   a=k*2.39996;rad=.006*math.sqrt((k+.5)/21);q=p+polar(a)*rad+UP*.015;B.tube('pod',f'achene:{j}:{k}',[q,q+UP*.004],[.00075,.00045],5)
   for l in range(3):
    t=q+UP*.003;B.branch('pollen',f'pappus:{j}:{k}:{l}',t,t+polar(a+l*2*PI/3,2.5)*.0025,.00009,.000025,0,4)
def knap(B,stage,rr):
 for j in range(6 if stage==0 else 5):
  a=j*2.39996;d=polar(a,.25);base=polar(a)*.008+UP*.012;B.ribbon('leaf' if stage<2 else 'dryleaf',f'basalleaf:{j}',base,d,rr.uniform(.085,.14),rr.uniform(.016,.024),-.009,.008,lobes=5,rows=14,cols=4)
 if stage==0:return
 for j in range(2):
  a=j*2.4+.5;d=polar(a);h=.50+.13*j;end=d*(.045+j*.025)+UP*h;B.branch('stem',f'mainstem:{j}',d*.009,end,.0029,.00145,.02,8)
  for k,t in enumerate((.16,.30,.43,.57,.70,.82)):
   p=end*t;B.ribbon('leaf' if stage==1 else 'dryleaf',f'alternateleaf:{j}:{k}',p,polar(a+(-1)**k*1.1,.35),.095*(1-.60*t),.014*(1-.55*t),-.007,.003,lobes=4 if k<2 else 0,rows=10,cols=3)
  for k in range(1 if j==0 else 0):
   base=end*(.54+.17*k);tip=base+polar(a+(-1)**k*1.35)*(.07-.015*k)+UP*(.12-.02*k);B.branch('stem',f'floralbranch:{j}:{k}',base,tip,.0018,.0010,.05);knap_head(B,tip,f'{j}:{k}',stage,rr)
  knap_head(B,end,f'{j}:main',stage,rr)
species=[('EL-HERB-001','Caltha palustris','Caltha',caltha),('EL-HERB-002','Lotus corniculatus','Lotus',lotus),('EL-HERB-003','Centaurea nigra','Centaurea',knap)]
collections_= [];metadata={};stages=['juvenile','flowering','fruit_seed']
for k,(id,latin,tag,fn) in enumerate(species):
 ms=material_set(tag)
 for st,n in enumerate(stages):
  C=bpy.data.collections.new(f'{id}-{n} | {latin}');sc.collection.children.link(C);C['stable_species_id']=id;C['stage']=n;C['botanical_scope']='source-led authored example, not measured individual or proven runtime SOTA';C['real_scale']='metres'
  bank=Bank(C,ms);fn(bank,st,random.Random(28301+k*151));counts=bank.finish();collections_.append(C)
  metadata[C.name]={'id':id,'species':latin,'stage':n,'organ_surface_counts':counts,'organ_counts':dict(bank.organs),'unique_organ_ids':len(bank.ids)}
# One visible collection saved; all are separate editable at same root origin.
for c in collections_:c.hide_render=c!=collections_[1];c.hide_viewport=c!=collections_[1]
sc['catalogue_scope']='3 species, 9 separately realized stage meshes. No inferred population locations. No live placement.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'East-London-Herbaceous-003x3.blend'),compress=True)
# Reopen, all physical mesh faces bound, finite UV and unique collection hashes; export flowering only native.
bpy.ops.wm.open_mainfile(filepath=str(O/'East-London-Herbaceous-003x3.blend'));sc=bpy.context.scene;pack=struct.Struct('<BBBB15f').pack;digests=[]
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
(O/'qa.json').write_text(json.dumps(metadata,indent=2));print('TOTAL',sum(x['polygon_faces'] for x in metadata.values()),sum(x['native_triangles'] for x in metadata.values()),flush=True)
# Preview only, actual reopened geometry. Render nine separate stages, normalized framing, not same comparative scale.
camd=bpy.data.cameras.new('QC camera');cam=bpy.data.objects.new('QC camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO'
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH';sc.display.shading.show_specular_highlight=True;sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('QC neutral');sc.world.color=(.055,.075,.068)
sc.render.resolution_x=480;sc.render.resolution_y=480;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88
for c in list(sc.collection.children):
 if not c.name.startswith('EL-HERB'):continue
 for x in sc.collection.children:
  if x.name.startswith('EL-HERB'):x.hide_render=x!=c;x.hide_viewport=x!=c
 m=metadata[c.name];lo,hi=map(Vector,m['bounds']);target=(lo+hi)/2;span=max(hi-lo);cam.location=target+Vector((.75,-1,.65)).normalized()*span*3;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=span*1.42
 sc.render.filepath=str(O/(m['id']+'-'+m['stage']+'.jpg'));bpy.ops.render.render(write_still=True)
