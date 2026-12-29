"""ELBIO T027 common club-rush: morphology-based geometry, independent of texture/photo pixels."""
import bpy,math,random,json,os
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
R=random.Random(280017);D=Path('/tmp/elbio-wave17');bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
root=bpy.data.collections.new('ELBIO-T028-V01 | fruiting fennel pondweed');scene.collection.children.link(root);root.asset_mark()
root['asset_id']='ELBIO-T028-V01';root['scientific_name']='Stuckenia pectinata (L.) Börner';root['growth_stage']='summer fruiting submerged rhizomatous shoot cluster; reference-informed, not specimen reconstruction';root['material_scope']='external geometric proxy volumes; not measured tissues';root['quality']='HOLD'
review=bpy.data.collections.new('REVIEW STUDIO | excluded from native stream');scene.collection.children.link(review)
roles={
 71:('Olive-brown submerged stem',(.095,.135,.027),.42,.0008,'stem'),
 72:('Linear olive leaf lamina',(.075,.21,.022),.36,.00012,'leaf_lamina'),
 73:('Young bright leaf lamina',(.16,.26,.034),.39,.00010,'young_leaf'),
 74:('Green-pale ligulate sheath',(.32,.29,.095),.49,.00013,'sheath_ligule'),
 75:('Brown-green fruit body',(.31,.19,.055),.53,.0006,'fruit'),
 76:('Fruit beak and fine peduncle',(.28,.31,.11),.50,.0005,'fruit_beak_peduncle'),
 77:('Rhizome and adventitious roots',(.17,.10,.039),.65,.0011,'rhizome_root')}
mats={}
for i,(name,c,r,t,role) in roles.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.32
 m['TexMat_role']=i;m['texmat.role']=role;m['texmat.thickness_m']=t;m['texmat.optical']='botanical_dielectric_visual_proxy';m['physical_scope']='appearance and closed shell proxy, no measured histology or BRDF'
 nd=m.node_tree.nodes;lk=m.node_tree.links;uv=nd.new('ShaderNodeTexCoord');tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11 if i<74 else 16;tex.inputs['Detail'].default_value=3
 lk.new(uv.outputs['UV'],tex.inputs['Vector']);cr=nd.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*(x*.55 for x in c),1);cr.color_ramp.elements[1].color=(*(x*1.32 for x in c),1);lk.new(tex.outputs['Fac'],cr.inputs[0]);lk.new(cr.outputs['Color'],p.inputs['Base Color']);bn=nd.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.10 if i<74 else .23;bn.inputs['Distance'].default_value=.00004 if i<74 else .000025;lk.new(tex.outputs['Fac'],bn.inputs['Height']);lk.new(bn.outputs[0],p.inputs['Normal'])
 if i<74:p.inputs['Coat Weight'].default_value=.06;p.inputs['Subsurface Weight'].default_value=.022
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
# Phyllotaxy and branching are generated from species-specific described organ topology.
# Each attachment is at a parent node. Core model dimensions chosen within regional flora ranges.
leaves=[];branches=[];fruits=[];roots=[];fruit_tips=[];sheaths=[];rng=R
def frame(d):
 d=d.normalized();u=d.cross(V((0,0,1)))
 if u.length<1e-6:u=d.cross(V((0,1,0)))
 u.normalize();return u,d.cross(u).normalized()
def oval(m,pts,widths,thicks,role,n=8):
 # Flattened closed lamina cross sections. Width and thickness independently specified.
 rings=[];length=[0.]
 for i,p in enumerate(pts):
  if i:length.append(length[-1]+(p-pts[i-1]).length)
  t=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
  u,v=frame(t)
  # Project width axis horizontally; front/back taper ends retain finite area.
  rings.append([m.vert(p+u*(widths[i]*.5*cos(2*pi*j/n))+v*(thicks[i]*.5*sin(2*pi*j/n)+thicks[i]*.18*cos(2*pi*j/n)**2)) for j in range(n)])
 for i in range(len(rings)-1):
  for j in range(n):
   k=(j+1)%n;m.face([rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]],[(j/n,length[i]/.01),((j+1)/n,length[i]/.01),((j+1)/n,length[i+1]/.01),(j/n,length[i+1]/.01)],role)
 for i,rev in [(0,True),(-1,False)]:
  cen=m.vert(pts[i])
  for j in range(n):
   k=(j+1)%n;f=[cen,rings[i][j],rings[i][k]];uv=[(.5,.5),(.5+.5*cos(2*pi*j/n),.5+.5*sin(2*pi*j/n)),(.5+.5*cos(2*pi*k/n),.5+.5*sin(2*pi*k/n))]
   if rev:f.reverse();uv.reverse()
   m.face(f,uv,role)
def sheath(m,pos,d,length,radius,n=8):
 # Closed thin annular sheath surrounding the stem, not a solid tube hidden inside it.
 d=d.normalized();u,v=frame(d);outer=[];inner=[]
 for i,t in enumerate([-.25,.35,.85]):
  c=pos+d*length*t;outer_r=radius*(1.22-.18*i/2);inner_r=radius*(1.01-.08*i/2)
  outer.append([m.vert(c+outer_r*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n))) for j in range(n)])
  inner.append([m.vert(c+inner_r*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n))) for j in range(n)])
 for i in (0,1):
  for j in range(n):
   k=(j+1)%n;uv=[(j/n,i*.5),((j+1)/n,i*.5),((j+1)/n,(i+1)*.5),(j/n,(i+1)*.5)]
   m.face((outer[i][j],outer[i][k],outer[i+1][k],outer[i+1][j]),uv,74);m.face((inner[i][k],inner[i][j],inner[i+1][j],inner[i+1][k]),list(reversed(uv)),74)
 for i in (0,2):
  for j in range(n):
   k=(j+1)%n;ids=[outer[i][j],outer[i][k],inner[i][k],inner[i][j]];uv=[(j/n,0),((j+1)/n,0),((j+1)/n,1),(j/n,1)]
   if i==0:ids.reverse();uv.reverse()
   m.face(ids,uv,74)
def branch(m,p,axis,L,nodes,rad,depth,ident):
 axis=axis.normalized();u,v=frame(axis);bend=u*rng.uniform(-.13,.13)+v*rng.uniform(-.13,.13)
 pts=[p+axis*(L*i/nodes)+bend*(L*(i/nodes)**2) for i in range(nodes+1)]
 tube(m,pts,[rad*(1-.6*i/nodes) for i in range(nodes+1)],71,8)
 branches.append({'id':ident,'depth':depth,'length_m':L,'base':list(p),'direction':list(axis),'nodes':nodes,'stem_radius_m':rad})
 for i in range(1,nodes+1):
  pos=pts[i];d=(pts[i]-pts[i-1]).normalized();a,b=frame(d);phi=i*pi+rng.uniform(-.38,.38);side=(a*cos(phi)+b*sin(phi)).normalized()
  # Narrow, sessile, alternate leaves; attached sheath follows stem before free blade.
  leafL=rng.uniform(.046,.095) if depth<2 else rng.uniform(.034,.072);leafW=rng.uniform(.00076,.00148)
  if leafL/leafW>200:leafW=leafL/200
  sheathL=rng.uniform(.008,.013)
  localRad=rad*(1-.6*i/nodes);sheath(m,pos,d,sheathL,localRad,8)
  sheaths.append({'parent':ident,'node':i,'length_m':sheathL})
  lbase=pos+d*sheathL*.7;ld=(d*rng.uniform(.64,.97)+side*rng.uniform(.48,.83)).normalized();curve=(side*.20+d*.13)*rng.uniform(.5,1.2)
  lp=[lbase+ld*(leafL*t/10)+curve*(leafL*(t/10)**2) for t in range(11)]
  w=[leafW*q for q in [.53,.79,1,1,.98,.92,.81,.64,.42,.18,.04]]
  thick=[.00012*q for q in [1,1,1,1,1,.9,.8,.7,.6,.4,.18]]
  oval(m,lp,w,thick,72 if i<nodes else 73)
  leaves.append({'parent':ident,'node':i,'length_m':sum((b-a).length for a,b in zip(lp[:-1],lp[1:])),'width_m':leafW,'base':list(lbase),'tip':list(lp[-1])})
  if depth<2 and i in ([3,5,7,9] if nodes>=9 else [2,4]):
   # Distal repeatedly forked shoot pattern, not whorled grass.
   nd=(d*rng.uniform(.60,.84)+side*rng.uniform(.55,.87)+b*rng.uniform(-.15,.15)).normalized()
   childL=L*rng.uniform(.32,.44) if depth==0 else L*rng.uniform(.36,.51)
   branch(m,pos,nd,childL,5 if depth==0 else 3,rad*.61,depth+1,ident+'-'+str(i))
 return pts[-1],axis
def spike(m,p,d,ident):
 d=d.normalized();u,v=frame(d);ped=rng.uniform(.046,.078);base=p+d*ped;L=rng.uniform(.023,.033)
 tube(m,[p,p+d*ped*.5+u*.004,base], [.00065,.00062,.0005],76,8)
 nw=rng.choice([4,5,6]);tube(m,[base,base+d*L], [.00052,.00037],76,8)
 for i in range(nw):
  z=L*(i+.3)/(nw-.4)
  for j in range(4):
   theta=2*pi*j/4+i*.39;q=u*cos(theta)+v*sin(theta);a=(q*.70+d*.72).normalized()
   # Mature fruit ellipsoid taper with short abaxial beak; not a flower display.
   o=base+d*z+q*.0011;size=rng.uniform(.0036,.0041);bw=rng.uniform(.0025,.0031)
   kp=[o+a*(size*t/6)for t in range(7)]
   w=[bw*z for z in [.18,.70,.99,1,.88,.50,.12]]
   oval(m,kp,w,[z*.76 for z in w],75,8)
   beak=rng.uniform(.0005,.001);tube(m,[kp[-1]-a*.0002,kp[-1]+a*beak+q*.00015],[.00019,.000045],76,6)
   fruits.append({'spike':ident,'whorl':i,'fruit_length_m':size,'width_m':bw,'beak_m':beak})
 fruit_tips.append(list(base+d*L*.5))
# One rhizomatous clump with three physically distinct shoot axes, no generic duplicate variant.
rm=Mesh();rh=[V((-.09,-.016,-.055)),V((-.035,.004,-.052)),V((.027,.013,-.051)),V((.084,.002,-.049))]
tube(rm,rh,[.0022,.002,.0018,.0015],77,10)
for i,p in enumerate(rh):
 for j in range(7):
  phi=2*pi*j/7+rng.uniform(-.28,.28);d=V((cos(phi)*.44,sin(phi)*.44,-.9)).normalized();L=rng.uniform(.028,.078)
  tube(rm,[p,p+d*L*.5,p+d*L+V((0,0,-L*.10))],[.00031,.00023,.00008],77,6);roots.append({'node':i,'length_m':L})
rm.close('Rhizome and 28 adventitious roots',root,{'organ':'rhizome'})
for i,start in enumerate(rh[:3]):
 m=Mesh();stemL=[.47,.59,.52][i];axis=V(([-.23,.12,.32][i],[-.09,.14,-.11][i],1)).normalized()
 tip,a=branch(m,start,axis,stemL,10,.00082,0,f'S{i+1}')
 spike(m,tip,(a+V((.06,0,.18))).normalized(),f'S{i+1}-fruit')
 obj=m.close(f'Shoot {i+1} | branched leaves, sheaths and fruit',root,{'organ':'shoot','stem_length_m':stemL})
# Recalculate consistent orientation without changing topology. Separate closed components retained.
for o in root.all_objects:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
root['source_scope']='Original parametric organ geometry from reference cues; not scan, not selected waterbody placement'
root['physical_scope']='External organ volumes, temporary overlapping attachments; not histology'
manifest={'leaves':leaves,'branches':branches,'sheaths':sheaths,'fruits':fruits,'roots':roots,'fruit_spike_centres':fruit_tips,'leaf_count':len(leaves),'branch_count':len(branches),'sheath_count':len(sheaths),'fruit_count':len(fruits),'rhizome_root_count':len(roots)}
(D/'organ-manifest.json').write_text(json.dumps(manifest,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T028-V01.blend'),compress=True)
print('PONDWEED',len(branches),len(leaves),len(fruits),len(roots),len(root.all_objects))
