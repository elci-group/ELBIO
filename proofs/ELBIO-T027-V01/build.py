"""ELBIO T027 common club-rush: morphology-based geometry, independent of texture/photo pixels."""
import bpy,math,random,json,os
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
R=random.Random(270016);D=Path('/tmp/elbio-wave16');bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
root=bpy.data.collections.new('ELBIO-T027-V01 | fertile club-rush clump');scene.collection.children.link(root);root.asset_mark()
root['asset_id']='ELBIO-T027-V01';root['scientific_name']='Schoenoplectus lacustris (L.) Palla';root['growth_stage']='summer flowering emergent rhizomatous clump, biologically plausible but not specimen reconstruction';root['material_scope']='external geometric proxy volumes; not measured tissues';root['quality']='HOLD'
review=bpy.data.collections.new('REVIEW STUDIO | excluded from native stream');scene.collection.children.link(review)
roles={
 71:('Culm epidermal cuticle • dark green',(0.066,.153,.019),.34,.0015,'culm_skin'),
 72:('Branch peduncle / young culm green',(.105,.245,.029),.43,.001,'peduncle'),
 73:('Culm-like acute bract and short basal lamina',(.115,.212,.045),.39,.00035,'bract_lamina'),
 74:('Basal papery dry sheaths',(.23,.14,.045),.57,.00025,'sheath_dry'),
 75:('Chestnut imbricated spikelet glume',(.115,.035,.012),.47,.00012,'glume'),
 76:('Scarious glume margin / fertile filament',(.46,.375,.174),.61,.000045,'glume_margin_filament'),
 77:('Rhizome and fibrous root',(.105,.053,.021),.66,.0008,'rhizome_root')}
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
# Glume is a thick curved ovate scale: two leaf faces plus thin closed edge. Every scale distinct.
def glume(m,p,axis,n,L,W,role=75):
 axis=axis.normalized();n=(n-axis*n.dot(axis)).normalized();side=n.cross(axis).normalized();th=.000075
 # longitudinal stations widen to rounded shoulders and taper to slight rounded notch; convex keel
 wd=[.11,.55,.89,1,.87,.51,.085];top=[];bot=[]
 for i,w in enumerate(wd):
  u=i/(len(wd)-1);ctr=p+axis*(L*u)+n*(.00035*sin(pi*u)-.00022*u*u)
  row=[ctr-side*W*.5*w-n*(.00019*w),ctr+n*(.000095*sin(pi*u)),ctr+side*W*.5*w-n*(.00019*w)]
  top.append([m.vert(x+n*th*.5) for x in row]);bot.append([m.vert(x-n*th*.5) for x in row])
 def uv(i,j):return (i/(len(wd)-1)*L/.002,j/2*W/.002)
 for i in range(len(wd)-1):
  for j in (0,1):
   u=[uv(i,j),uv(i+1,j),uv(i+1,j+1),uv(i,j+1)];m.face([top[i][j],top[i+1][j],top[i+1][j+1],top[i][j+1]],u,role);m.face([bot[i][j+1],bot[i+1][j+1],bot[i+1][j],bot[i][j]],list(reversed(u)),role)
  for j in (0,2):
   f=[top[i][j],bot[i][j],bot[i+1][j],top[i+1][j]]
   if j==2:f.reverse()
   m.face(f,[(i,0),(i,1),(i+1,1),(i+1,0)],76)
 for i in (0,len(wd)-1):
  for j in (0,1):
   f=[top[i][j],top[i][j+1],bot[i][j+1],bot[i][j]]
   if i==len(wd)-1:f.reverse()
   m.face(f,[(0,j),(1,j),(1,j+1),(0,j+1)],76)
# Actual visual morphology: hand-listed stem stature, base positions, axis lean, fertile state.
specs=[
 (-.105,-.040,1.68,.11,.018,1),(-.062,-.090,1.46,-.18,.025,1),(-.111,.040,1.92,-.08,.12,1),(-.084,.111,1.67,-.16,.15,1),
 (-.021,-.120,1.36,.062,-.21,0),(-.032,-.050,1.99,-.03,-.16,1),(.009,.041,1.82,.04,.02,1),(.080,-.102,1.51,.14,-.08,0),
 (.073,.014,2.03,.14,.07,1),(.101,.073,1.68,.12,.14,1),(.111,-.020,1.54,.25,-.11,1),(.036,.107,1.49,-.03,.19,1),
 (-.135,-.014,1.24,-.24,-.06,0),(-.035,.091,1.39,-.07,.18,0),(.041,-.060,1.78,.06,-.05,1),(.006,.13,1.25,.08,.23,0),
 (.128,.024,1.22,.22,.06,0),(-.011,-.006,1.90,-.03,.10,1)]
manifest=[];rootmesh=Mesh()
# Rooted perennial clonal rhizome: irregular woody continuation and individually modeled fibrous roots.
pts=[V((-.17,-.035,-.046)),V((-.10,-.021,-.038)),V((-.043,.017,-.036)),V((.027,.001,-.041)),V((.102,.029,-.036)),V((.17,.042,-.046))]
tube(rootmesh,pts,[.0051,.0061,.0057,.006,.0055,.004],77,10)
for i in range(42):
 s=i/(41);p=V((-.15+.3*s,.011+.018*sin(i*.7),-.041));az=i*2.39996;q=p+V((.014*cos(az),.015*sin(az),-.023-R.random()*.025));r=q+V((.012*cos(az+.6),.011*sin(az+.6),-.027-R.random()*.024));tube(rootmesh,[p,q,r],[.00095,.00045,.00016],77,6)
# Each observed culm base now intersects an individual rhizome offshoot rather than floating near the main root.
for fi,(bx,by,h,dx,dy,fert) in enumerate(specs):
 # Origin on the primary rhizome at nearest x, intermediate living bud, final root crown overlapping culm base.
 ix=min(range(len(pts)),key=lambda i:abs(pts[i].x-bx));a=pts[ix];b=V((bx*.78,(by+a.y)*.52,-.047));c=V((bx,by,-.030));d=V((bx,by,-.017))
 if (a-b).length<.002:b.z-=.008
 tube(rootmesh,[a,b,c,d],[.0042,.0037,.0040,.00365],77,8)
 for j in range(3):
  az=fi*2.39996+j*2.0943;e=c+V((.012*cos(az),.013*sin(az),-.021));f=e+V((.009*cos(az+.6),.007*sin(az+.6),-.026))
  tube(rootmesh,[c,e,f],[.0007,.00032,.00013],77,5)
rootmesh.close('00 • rooted rhizome and fibrous root network',root,{'rooted_culm_branches':18})
for fi,(bx,by,h,dx,dy,fert) in enumerate(specs):
 coll=bpy.data.collections.new(f'Culm {fi+1:02d} | '+('fertile' if fert else 'vegetative'));root.children.link(coll)
 base=V((bx,by,-.025));bend=V((dx,dy,0))
 def path(s):return base+V((0,0,h*s)) + bend*(s*s)+V((.012*sin(pi*s)*(1 if fi%2 else -1),.009*sin(pi*s+fi)*s,0))
 stem=Mesh();leaf=Mesh();branch=Mesh();spikes=Mesh();scaleMesh=Mesh();filaments=Mesh()
 rad=.0044+R.random()*.0010;mid=.97;end=mid if fert else 1.0
 st=[path(end*i/26) for i in range(27)];ra=[rad*(1-.42*(i/26)**1.2) for i in range(27)];tube(stem,st,ra,[71 if i<23 else 72 for i in range(26)],10)
 # Actual leaf morphology: very short basal sheath margins, no faux broad reed leaves.
 for k in range(2):
  start=path(.005+k*.030);axis=(path(.18)-start).normalized();target=start+axis*(.075+.020*k);L=.075+.020*k
  # sheathing outer stem sleeves have slight tapered profile and distinct papery material.
  tube(leaf,[start,start.lerp(target,.50),target],[rad+.00065,rad+.0005,rad+.00012],74,10)
  aa=fi*2.39996+k*2.0;vv=V((cos(aa),sin(aa),.6)).normalized();t=start+axis*(L*.93);glume(leaf,t,vv+axis*.8,V((cos(aa),sin(aa),-.1)),.039+.013*k,.0051,73)
 spcount=0;glcount=0;flcount=0;raycount=0;spstats=[]
 if fert:
  p=path(.97);axis=(path(.98)-path(.94)).normalized();bractlen=.040+R.random()*.013;bract=axis*bractlen
  tube(branch,[p,p+bract*.55,p+bract],[ra[-1]*.90,.00115,.00019],73,8)
  raycount=4+(fi%3)
  for j in range(raycount):
   aa=fi*2.39996+j*2*pi/raycount+R.uniform(-.22,.22);out=V((cos(aa),sin(aa),R.uniform(.20,.65))).normalized()
   plen=.025+R.random()*.032;endp=p+out*plen+axis*(R.uniform(-.003,.012));midp=p+out*plen*.45+axis*.004
   tube(branch,[p+out*.0015,midp,endp],[.00075,.0005,.00031],72,6)
   # Terminal clusters of unequal spreading red-brown ovoid spikelets.
   kmax=2+(j+fi)%2
   for k in range(kmax):
    phi=aa+(k-(kmax-1)/2)*.64;di=V((cos(phi)*.75,sin(phi)*.75,.60+R.random()*.3)).normalized()
    q=endp+V((cos(phi),sin(phi),.7)).normalized()*(.003+k*.002);d0=(q-endp).normalized()
    tube(branch,[endp,q],[.00031,.00020],72,5)
    L=.0058+R.random()*.0035;W=.0026+R.random()*.0017
    # Underlying small spikelet axis with glume scales shaped from botanical dimensions.
    tube(spikes,[q+di*(L*f) for f in (0,.18,.48,.78,.96,1.0)],[W*.20,W*.37,W*.48,W*.39,W*.17,W*.045],75,8)
    cross=di.cross(V((0,0,1))).normalized();cross2=di.cross(cross).normalized()
    ng=8+(j+k+fi)%3
    for g in range(ng):
     frac=.05+.78*g/(ng-1);theta=g*2.39996+phi;normal=cross*cos(theta)+cross2*sin(theta)
     taper=sin(pi*(.14+.72*frac))**.75;pos=q+di*(L*frac)+normal*(W*.42*taper)
     gl=.00285+R.random()*.00108;gw=.00135+R.random()*.00055
     # broad papery ovate scales shingle forward, connected to underlying spikelet core via their own geometry.
     glume(scaleMesh,pos,(di+normal*.15).normalized(),normal,gl,gw)
     glcount+=1
     if (fi+j+k+g)%5==0 and 1<=g<=ng-3:
      # sparse real-looking protruding floral structures; thin irregular pale curved filaments visible in macro reference.
      z=pos+di*gl*.68;outf=(normal*.64+di*.55).normalized();flen=.0018+R.random()*.0016
      e=z+outf*flen;tip=e+di*.0005+cross*.00023
      tube(filaments,[z,z+outf*flen*.48,e,tip],[.000075,.000065,.000052,.000036],76,5);flcount+=1
    spcount+=1;spstats.append([round(L,5),round(W,5)])
 name=f'{fi+1:02}'
 stem.close(name+' • cylindrical tapered culm',coll,{'height_m':h,'base_diameter_m':rad*2})
 leaf.close(name+' • basal sheaths and reduced blades',coll)
 if fert:
  branch.close(name+' • pseudolateral bract and peduncles',coll)
  spikes.close(name+' • genuine ovoid spikelet axes',coll)
  scaleMesh.close(name+' • separate overlapping chestnut glumes',coll)
  filaments.close(name+' • flowering filaments',coll)
 manifest.append({'culm':fi+1,'fertile':bool(fert),'height_m':h,'base_diameter_m':rad*2,'branch_rays':raycount,'spikelets':spcount,'closed_glumes':glcount,'floral_filaments':flcount,'spikelet_dimensions_m':spstats,
  'inflorescence_anchor_m':list(path(.97))})
(D/'culm-manifest.json').write_text(json.dumps(manifest,indent=2))
# Review studio, water-cue ground deliberately excluded from scientific geometry.
def link(obj,c):c.objects.link(obj);return obj
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);return m
def camera(pos,target,ortho):
 d=bpy.data.cameras.new('Review camera');o=link(bpy.data.objects.new('Review camera',d),review);o.location=pos;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=ortho;scene.camera=o;return o
def light(pos,w,sz,target):
 d=bpy.data.lights.new('Area','AREA');d.energy=w;d.size=sz;o=link(bpy.data.objects.new('Area',d),review);o.location=pos;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
world=bpy.data.worlds.new('Review environment');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.58,.64,.71,1);world.node_tree.nodes['Background'].inputs[1].default_value=.75;scene.world=world
light((2,-3,4),350,2,(0,0,1));light((-2,2,3),250,2,(0,0,1));light((1,4,2),180,1.3,(0,0,1))
camera((3.1,-4,2.3),(0,0,1.04),2.55)
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.cycles.sample_clamp_indirect=1.5;scene.cycles.max_bounces=4
scene.render.resolution_x=900;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T027-V01.blend'),compress=True)
scene.render.filepath=str(D/'whole.jpg');bpy.ops.render.render(write_still=True)
# Macro uses one actual upper inflorescence from the same master, never substitute geometry.
q=V(manifest[8]['inflorescence_anchor_m']);camera(q+V((.24,-.27,.18)),q+V((0,0,.016)),.18);scene.render.resolution_x=1000;scene.render.resolution_y=800;scene.cycles.samples=24
scene.render.filepath=str(D/'macro.jpg');bpy.ops.render.render(write_still=True)
print('PASS',len(manifest),'culms',sum(q['spikelets'] for q in manifest),'spikelets',sum(q['closed_glumes'] for q in manifest),'glumes',sum(q['floral_filaments'] for q in manifest),'filaments',flush=True)
