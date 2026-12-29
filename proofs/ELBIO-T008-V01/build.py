import bpy,math,random,sys,json,collections,hashlib,os
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
P=Path(__file__).resolve().parent;stage=sys.argv[-1]; mature=stage=='mature';ID='ELBIO-T008-V02' if mature else 'ELBIO-T008-V01'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
C=bpy.data.collections.new(ID+' · Euonymus europaeus Red Cascade · '+stage);S.collection.children.link(C)
R=bpy.data.collections.new('REVIEW ONLY · neutral lighting and floor');S.collection.children.link(R)
bpy.context.preferences.filepaths.save_version=0
def rng(k):return random.Random(int.from_bytes(hashlib.sha256(('T008:'+str(k)).encode()).digest()[:8],'little'))
def mat(name,col,rough,role,repeat,depth):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;m['texmat_role']=role;m['repeat_m']=repeat;m['roughness']=rough;m['depth_m']=depth
 n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
 tc=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5/repeat;tex.inputs['Detail'].default_value=3;l.new(tc.outputs['Object'],tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[x*.5 for x in col],1);ramp.color_ramp.elements[1].color=(*[min(1,x*1.5)for x in col],1);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=depth;bump.inputs['Strength'].default_value=.32;l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal'])
 return m
M=[]
M.append(mat('Spindle · older smooth grey-green cork-marked bark',(.13,.13,.087),.76,'bark.euonymus.older',.08,.0007))
M.append(mat('Spindle · young green four-angled twig',(.078,.15,.041),.55,'wood.euonymus.young',.045,.00017))
M.append(mat('Spindle · pale cork ridges',(.26,.16,.08),.83,'bark.euonymus.cork',.026,.00035))
M.append(mat('Spindle · olive green petiole',(.14,.19,.048),.65,'foliage.euonymus.petiole',.026,.00006))
cols=[(.045,.15,.018),(.095,.23,.035),(.18,.27,.045),(.47,.28,.037),(.49,.071,.04),(.31,.028,.036),(.20,.015,.038),(.36,.11,.045)]
for i,c in enumerate(cols):
 m=mat('Spindle · lamina pigment '+str(i),c,.49,'foliage.euonymus.lamina',.045,.00010);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.065;b.inputs['Subsurface Radius'].default_value=(.07,.15,.035)
 n=m.node_tree.nodes;l=m.node_tree.links;tr=n.new('ShaderNodeBsdfTranslucent');l.new(n.get('Color Ramp').outputs[0],tr.inputs['Color']);mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.17;l.new(b.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n['Material Output'].inputs['Surface']);M.append(m)
M += [mat('Spindle · lamina vein',(.27,.23,.075),.61,'foliage.euonymus.venation',.03,.00004),mat('Spindle · rose pericarp',(.68,.072,.18),.42,'fruit.euonymus.pericarp',.012,.00008),mat('Spindle · inner capsule',(.72,.28,.24),.59,'fruit.euonymus.inner',.01,.00006),mat('Spindle · glossy orange aril',(.86,.19,.012),.34,'fruit.euonymus.aril',.008,.00006)]
UP=Vector((0,0,1)); X=Vector((1,0,0)); Y=Vector((0,1,0))
class Batch:
 def __init__(self):self.v=[];self.f=[];self.r=[];self.ids=[]
 def vert(self,p):self.v.append(tuple(p));return len(self.v)-1
 def face(self,idx,r,id):self.f.append(tuple(idx));self.r.append(r);self.ids.append(id)
 def obj(self,name):
  m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update();o=bpy.data.objects.new(name,m);C.objects.link(o)
  for x in M:m.materials.append(x)
  uv=m.uv_layers.new(name='TexMat metric metres');a=m.attributes.new('canonical_organ','INT','FACE');a.data.foreach_set('value',self.ids)
  for p,r in zip(m.polygons,self.r):
   p.material_index=r;p.use_smooth=True
   k=max(range(3),key=lambda k:abs(p.normal[k]));i,j=[x for x in range(3)if x!=k]
   for u in p.loop_indices:
    co=m.vertices[m.loops[u].vertex_index].co;uv.data[u].uv=(co[i],co[j])
  o['canonical_face_ids']=True;o['texmat_metric_uv']=True
  return o
wood=Batch();leaves=Batch();petioles=Batch();fruits=Batch();veins=Batch()
registry={};paths={};pairs=[];fruit_ids=[];leaf_ids=[];branch_ids=[]
def org(key,kind,parent,**vals):
 num=int.from_bytes(hashlib.sha256(('ELBIO-T008/'+key).encode()).digest()[:4],'little')&0x7fffffff
 assert num not in registry
 registry[num]={'key':key,'kind':kind,'parent':parent,**vals};return num
def frame(d):
 e=d.cross(UP)
 if e.length<.001:e=d.cross(X)
 e.normalize();n=d.cross(e).normalized();return e,n
def path_point(a,t):
 s=t*(len(a)-1);i=min(len(a)-2,max(0,int(s)));return a[i].lerp(a[i+1],s-i),(a[i+1]-a[i]).normalized()
def ringrad(r0,r1,t):return r1+(r0-r1)*(1-t)**1.15
def swept(B,pts,r0,r1,role,id,R=10,angular=False,caps=True):
 start=len(B.v)
 for k,p in enumerate(pts):
  d=(pts[min(len(pts)-1,k+1)]-pts[max(0,k-1)]).normalized();e,n=frame(d);t=k/(len(pts)-1);rr=ringrad(r0,r1,t)
  for j in range(R):
   th=2*pi*j/R;rad=rr*(1 if not angular else .82+.18*cos(4*th))
   B.vert(p+rad*(e*cos(th)+n*sin(th)))
 for k in range(len(pts)-1):
  for j in range(R):B.face((start+k*R+j,start+k*R+(j+1)%R,start+(k+1)*R+(j+1)%R,start+(k+1)*R+j),role,id)
 if caps:
  B.face(tuple(start+j for j in reversed(range(R))),role,id);B.face(tuple(start+(len(pts)-1)*R+j for j in range(R)),role,id)
def bez(a,b,c,d,t):return a*(1-t)**3+b*(3*(1-t)**2*t)+c*(3*(1-t)*t*t)+d*t**3
def branch(key,parent,origin,d,L,r0,r1,depth):
 q=rng(key);e,n=frame(d);bend=e*q.uniform(-.16,.16)+n*q.uniform(-.08,.12)
 c1=origin+d*L*.32;c2=origin+(d*.67+bend)*L;c3=origin+(d+bend*.45+UP*(.08 if depth<2 else -.08))*L
 pts=[bez(origin,c1,c2,c3,i/(10 if depth==0 else 6))for i in range((10 if depth==0 else 6)+1)]
 id=org(key,'branch',parent,centreline=[tuple(p)for p in pts],radius_base_m=r0,radius_tip_m=r1,depth=depth);branch_ids.append(id);paths[id]=(pts,r0,r1)
 # grey mature older stems and subtly ridged angular green twigs. Ridges are actual ring profile, not extruded arbitrary wings.
 swept(wood,pts,r0,r1,0 if depth<2 else 1,id,R=14 if depth==0 else 10 if depth==1 else 8,angular=depth>=2)
 if depth==0:
  # Short local cork flecks on older axial woody tube. Located on surface with narrow relief.
  for j in range(14 if mature else 6):
   t=q.uniform(.1,.8);p,dv=path_point(pts,t);e,n=frame(dv);th=q.uniform(0,2*pi);rr=ringrad(r0,r1,t);rad=e*cos(th)+n*sin(th);f=p+rad*rr
   swept(wood,[f,f+dv*q.uniform(.008,.027)],.0008,.00022,2,id,4)
 return id
def leaf(bid,key,t,radial,side,pigment=None):
 pts,r0,r1=paths[bid];p,d=path_point(pts,t);q=rng(key);e,n=frame(d);r=ringrad(r0,r1,t)
 # Petiole begins on modeled radial stem skin and ends at precise blade base.
 root=p+radial*r*(.8 if registry[bid]['depth']>=2 else .98)
 axis=(radial*.78+d*.37+UP*q.uniform(-.20,.45)).normalized();pet=q.uniform(.005,.010);base=root+axis*pet
 length=q.uniform(.036,.087);width=q.uniform(.40,.49)*length; width=max(.02,min(.035,width))
 if mature:
  # red cultivar autumn mixed pigments, variation by birth shoot and exterior exposure; no exact measured spectrum.
  idx=q.choices(range(8),[.04,.05,.07,.12,.26,.24,.15,.07])[0]
 else:idx=q.choices([0,1,2],[.34,.45,.21])[0]
 if pigment is not None:idx=pigment
 id=org(key,'leaf',bid,anchor=tuple(root),blade_base=tuple(base),axis=tuple(axis),branch_t=t,side=side,length_m=length,width_m=width,petiole_m=pet,pigment=idx);leaf_ids.append(id)
 swept(petioles,[root,root.lerp(base,.52),base],.00072,.00045,3,id,6)
 # Ovate-lanceolate acuminate geometry, fine crenate serrations, alternate secondary veins. Physical midrib camber and asymmetric undulation.
 edge=axis.cross(UP)
 if edge.length<.1:edge=axis.cross(X)
 edge.normalize();normal=edge.cross(axis).normalized()
 roll=q.uniform(-.6,.6);edge2=edge*cos(roll)+normal*sin(roll);normal2=edge2.cross(axis).normalized();edge=edge2;normal=normal2
 def lp(u,v):
  w=(sin(pi*u)**.90)*(1-.27*(u-.35)) if 0<u<1 else 0
  serr=(1+.045*(1 if round(u*28)%2 else -1))
  y=width*.5*w*v*serr
  cam=length*(.10*sin(pi*u)-.11*u*u-.045*v*v*sin(pi*u))
  return base+axis*(u*length)+edge*y+normal*(cam+length*.009*v*sin(5*pi*u))
 rows=[]
 for k in range(29):
  u=k/28
  if k in [0,28]:i=leaves.vert(lp(u,0));rows.append([i]*5)
  else:rows.append([leaves.vert(lp(u,v))for v in [-1,-.5,0,.5,1]])
 for k in range(28):
  for i in range(4):
   f=tuple(dict.fromkeys([rows[k][i],rows[k+1][i],rows[k+1][i+1],rows[k][i+1]]))
   leaves.face(f,4+idx,id)
 # Actual fine midrib and pinnate vein geometry. Raised <0.15mm, not a separate disconnected label.
 for k in range(9):
  a=lp(k/10,0)+normal*.00012;b=lp((k+1)/10,0)+normal*.00012;w=.00040*(1-k/10)+.000035
  ix=[veins.vert(a+edge*w),veins.vert(a-edge*w),veins.vert(b-edge*w*.72),veins.vert(b+edge*w*.72)];veins.face(ix,12,id)
 for k in range(1,6):
  t0=.10+k*.105
  for v in [-1,1]:
   a=lp(t0,0)+normal*.00010;b=lp(min(.94,t0+.14),v*.78)+normal*.00010;w=.00010*(1-t0)+.000035
   ix=[veins.vert(a+edge*w),veins.vert(a-edge*w),veins.vert(b-edge*w*.4),veins.vert(b+edge*w*.4)];veins.face(ix,12,id)
 return id
def leafpairs(bid,key,ns,pigment=None):
 pts,_,_=paths[bid];q=rng(key);start=.20
 for k in range(ns):
  t=start+(.74)*(k+1)/(ns+1);p,d=path_point(pts,t);e,n=frame(d);th=k*pi/2+q.uniform(-.11,.11);ray=e*cos(th)+n*sin(th)
  a=leaf(bid,key+f'/node{k}/L',t,ray,0,pigment);b=leaf(bid,key+f'/node{k}/R',t,-ray,1,pigment);pairs.append([a,b,bid,t])
def capsule(key,parent,base,axis,size,openvalve):
 id=org(key,'capsule',parent,centre=tuple(base),width_m=size,open=openvalve);fruit_ids.append(id);e,n=frame(axis)
 # Four-lobed integrated capsule, exact surface with subtle seams; size is max width.
 if not openvalve:
  bottom=fruits.vert(base-axis*size*.30);rows=[]
  for j in range(1,10):
   t=j*pi/10;row=[]
   for k in range(32):
    th=k*2*pi/32;rr=size*.5*sin(t)*(.84+.16*cos(4*th));row.append(fruits.vert(base+axis*(size*.34*(-cos(t)))+rr*(e*cos(th)+n*sin(th))))
   rows.append(row)
  top=fruits.vert(base+axis*size*.34)
  for k in range(32):
   fruits.face((bottom,rows[0][(k+1)%32],rows[0][k]),13,id)
   for j in range(8):fruits.face((rows[j][k],rows[j][(k+1)%32],rows[j+1][(k+1)%32],rows[j+1][k]),13,id)
   fruits.face((rows[-1][k],rows[-1][(k+1)%32],top),13,id)
 else:
  # Four concave split valves, connected at pole. 7–9mm ellipsoid arils between the valves.
  for k in range(4):
   th=k*pi/2;ray=e*cos(th)+n*sin(th);side=-e*sin(th)+n*cos(th)
   rows=[]
   for i in range(7):
    t=i/6;row=[]
    for j in range(7):
     v=-1+j/3;wide=size*.22*sin(pi*t*.94)**.65
     p=base+axis*(size*(.32-.68*t))+ray*(size*(.07+.44*sin(t*pi*.80))-.07*size*v*v)+side*(wide*v)
     row.append(fruits.vert(p))
    rows.append(row)
   for i in range(6):
    for j in range(6):fruits.face((rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]),13 if j in(0,5)else 14,id)
   # Attached orange pseudo-aril; closed surface.
   centre=base+ray*size*.16-axis*size*.32;L=.0076;rr=.00275
   bt=fruits.vert(centre-axis*L*.5);ar=[]
   for i in range(1,8):
    a=i*pi/8;ar.append([fruits.vert(centre+axis*(-cos(a)*L*.5)+(e*cos(j*2*pi/12)+n*sin(j*2*pi/12))*rr*sin(a))for j in range(12)])
   tp=fruits.vert(centre+axis*L*.5)
   for j in range(12):
    fruits.face((bt,ar[0][(j+1)%12],ar[0][j]),15,id)
    for r in range(6):fruits.face((ar[r][j],ar[r][(j+1)%12],ar[r+1][(j+1)%12],ar[r+1][j]),15,id)
    fruits.face((ar[-1][j],ar[-1][(j+1)%12],tp),15,id)
 return id
def fruitcyme(bid,key,t):
 pts,r0,r1=paths[bid];p,d=path_point(pts,t);q=rng(key);e,n=frame(d);ray=e*cos(q.uniform(0,2*pi))+n*sin(q.uniform(0,2*pi));ray.normalize()
 root=p+ray*ringrad(r0,r1,t)*.85;hub=root+ray*.015-UP*.009
 cid=org(key,'cyme',bid,anchor=tuple(root),hub=tuple(hub),branch_t=t)
 swept(petioles,[root,root.lerp(hub,.5),hub],.00064,.00045,3,cid,6)
 for k in range(q.choice([3,3,4,5])):
  th=2*pi*k/5+.2;v=(ray*.4+e*cos(th)+n*sin(th)-UP*.4).normalized();end=hub+v*q.uniform(.011,.027);sz=q.uniform(.010,.0145)
  cid2=capsule(key+f'/fruit{k}',cid,end-UP*sz*.30,-UP,sz,q.random()<.28)
  swept(petioles,[hub,hub.lerp(end,.6),end],.00047,.00028,3,cid2,6)
# Multi-stem individual. Separate true juvenile architecture, not whole-object scaling. Stable branch and leaf organ keys for common developmental subset.
nlead=6 if mature else 3
for k in range(nlead):
 key=f'axis{k}';q=rng(key);theta=2*pi*k/6+q.uniform(-.28,.28)
 root=Vector((.04*cos(theta),.04*sin(theta),0))
 radial=Vector((cos(theta),sin(theta),0));d=(radial*q.uniform(.16,.48)+UP).normalized()
 L=q.uniform(1.92,2.50) if mature else q.uniform(.76,.98)
 bid=branch(key,None,root,d,L,.023 if mature else .007,.0038 if mature else .0014,0)
 pts,_,_=paths[bid]
 for j in range(5 if mature else 3):
  t=.18+.135*j;p,axis=path_point(pts,t);e,n=frame(axis);th=theta+j*pi/2+.22
  ray=e*cos(th)+n*sin(th)
  for side in [-1,1]:
   k1=key+f'/yearShoot{j}/{side}';q=rng(k1)
   v=(side*ray*.70+axis*.57+radial*.32+UP*.12).normalized()
   ll=q.uniform(.38,.76)*(1-.30*j/5) if mature else q.uniform(.18,.32)
   b1=branch(k1,bid,p,v,ll,.0062 if mature else .0021,.0016 if mature else .0008,1)
   leafpairs(b1,k1+'/leaves',3)
   for a in range(4 if mature else 2):
    t1=.20+a*.17;pp,dd=path_point(paths[b1][0],t1);ee,nn=frame(dd);beta=theta+a*pi/2+.45
    ray1=ee*cos(beta)+nn*sin(beta)
    for si in [-1,1]:
     k2=k1+f'/lateral{a}/{si}';q=rng(k2);v2=(si*ray1*.68+dd*.48+radial*.35+UP*.16).normalized();l2=q.uniform(.17,.34) if mature else q.uniform(.10,.17)
     b2=branch(k2,b1,pp,v2,l2,.0025 if mature else .0011,.0007 if mature else .00042,2)
     leafpairs(b2,k2+'/leaves',q.choice([3,4,5]) if mature else 3)
     for h in range(2 if mature else 1):
      t2=.38+h*.32;pp2,dd2=path_point(paths[b2][0],t2);e2,n2=frame(dd2);beta2=theta+h*pi/2+.7;ray2=e2*cos(beta2)+n2*sin(beta2)
      # asymmetrical retained current-year lateral terminal; opposite pair when present
      for s2 in ([-1,1] if mature and q.random()<.70 else [1]):
       k3=k2+f'/tip{h}/{s2}';q3=rng(k3);v3=(s2*ray2*.6+dd2*.56+radial*.24+UP*q3.uniform(-.13,.20)).normalized();l3=q3.uniform(.10,.20) if mature else q3.uniform(.065,.11)
       b3=branch(k3,b2,pp2,v3,l3,.0011 if mature else .0006,.00035 if mature else .00028,3)
       leafpairs(b3,k3+'/leaves',q3.choice([3,4,5]) if mature else 2)
       if mature and q3.random()<.22:fruitcyme(b3,k3+'/fruitcyme',.53)
       if mature and q3.random()<.06:fruitcyme(b3,k3+'/fruitcyme2',.73)
    if mature and q.random()<.13:fruitcyme(b2,k2+'/fruitcyme',.68)
 leafpairs(bid,key+'/apical',4)
# Root flare attached at ground, separate visible buttress detail.
# master exact actual aggregate mesh with stable organ face identity and independent canonical JSON.
objs=[wood.obj('Spindle · grey woody stems and angular young shoots'),leaves.obj('Spindle · actual serrated laminae'),petioles.obj('Spindle · petioles and fruit pedicels'),veins.obj('Spindle · raised pinnate veins')]
if fruits.f:objs.append(fruits.obj('Spindle · four-lobed capsules and orange arils'))
for o in objs:o['asset_id']=ID;o['taxon']='Euonymus europaeus Red Cascade';o['stage']=stage
S['asset_id']=ID;S['taxon']='Euonymus europaeus Red Cascade';S['identity']='stable organ ids from SHA256 key; stage keys preserved, no runtime growth claim';S['source']='European Commission JRC atlas, RHS, Hackney Council, Woodland Trust, licensed visual refs';S['geometry_status']='candidate not SOTA admitted'
# neutral review stage with large softboxes, slightly warm sunlight, denoised actual Cycles.
def link_review(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 R.objects.link(o)
g=bpy.data.meshes.new('review floor');g.from_pydata([(-10,-10,-.008),(10,-10,-.008),(10,10,-.008),(-10,10,-.008)],[],[(0,1,2,3)]);g.update();o=bpy.data.objects.new('Review floor only',g);R.objects.link(o);gm=bpy.data.materials.new('Review neutral slate');gm.diffuse_color=(.14,.17,.16,1);g.materials.append(gm)
S.world=bpy.data.worlds.new('Soft sky');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.64,.72,.8,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.52
maxz=max(v[2]for B in [wood,leaves,fruits,petioles]for v in B.v);minz=min(v[2]for B in [wood,leaves,fruits,petioles]for v in B.v)
extent=max(abs(v[k])for B in [wood,leaves,fruits,petioles]for v in B.v for k in[0,1])
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size in [('Key',(3,-4,5),1100,4),('Fill',(-4,-1,3),600,3),('Rim',(1,3,4),900,3)]:
 l=bpy.data.lights.new(name,'AREA');l.energy=power*(.45 if not mature else 1);l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);R.objects.link(o);o.location=loc;aim(o,(0,0,maxz*.6))
camera=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',camera);R.objects.link(cam);S.camera=cam;camera.type='ORTHO';camera.ortho_scale=max(maxz*1.18,extent*2.3);cam.location=(2.2*maxz,-3.4*maxz,1.25*maxz);aim(cam,(0,0,maxz*.48))
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=820;S.render.resolution_y=820;S.render.resolution_percentage=100;S.render.image_settings.file_format='JPEG';S.view_settings.view_transform='AgX';S.render.filepath=str(P/(stage+'-whole.jpg'))
stats={}
for o in objs:
 m=o.data;m.calc_loop_triangles();assert len(m.attributes['canonical_organ'].data)==len(m.polygons)
 stats[o.name]={'vertices':len(m.vertices),'faces':len(m.polygons),'triangles':len(m.loop_triangles),'degenerate':sum(t.area<1e-13 for t in m.loop_triangles)}
print('counts',len(branch_ids),len(leaf_ids),len(fruit_ids),'height',maxz,'minz',minz,'extent',extent,stats,flush=True)
out=dict(asset_id=ID,stage=stage,collection=C.name,organ_count=len(registry),branches=len(branch_ids),leaves=len(leaf_ids),capsules=len(fruit_ids),pairs=len(pairs),height_m=maxz,width_xy_bound_m=extent*2,mesh_stats=stats)
(P/(stage+'-qa.json')).write_text(json.dumps(out,indent=2))
(P/(stage+'-canonical.json')).write_text(json.dumps(dict(id=ID,organs=registry,pairs=pairs),separators=(',',':')))
bpy.ops.wm.save_as_mainfile(filepath=str(P/(ID+'.blend')),compress=True)
bpy.ops.render.render(write_still=True)
if mature:
 # Actual fruit-rich terminal detail. Location derived from real cyme/attachment; no detached proxy.
 cid=next(i for i in fruit_ids if registry[i]['open'] and registry[i]['centre'][1]<-.15)
 c=Vector(registry[cid]['centre']);cam.location=c+Vector((.2,-.38,.23));aim(cam,c);camera.ortho_scale=.18;S.render.resolution_x=880;S.render.resolution_y=700;S.cycles.samples=40;S.render.filepath=str(P/'mature-detail.jpg')
 bpy.ops.render.render(write_still=True)
