import bpy, math,random,json,os
from mathutils import Vector as V
from math import sin,cos,pi
from pathlib import Path
R=random.Random(26); D=Path('/dev/shm/elbio15'); D.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); scene=bpy.context.scene; scene.unit_settings.system='METRIC'; scene.unit_settings.length_unit='METERS'
root=bpy.data.collections.new('ELBIO-T026-V01 | fertile black spleenwort');scene.collection.children.link(root)
review=bpy.data.collections.new('REVIEW ONLY | excluded from native geometry');scene.collection.children.link(review)
roles={71:('Dark purplish black stipe',(0.020,0.007,0.005),.32),72:('Green rachis and petiolules',(0.065,.16,.026),.45),73:('Lamina adaxial glossy',(0.022,.104,.010),.32),74:('Lamina abaxial lighter',(0.063,.17,.036),.52),75:('Lamina edge cuticle',(0.076,.18,.034),.44),76:('Mature linear sori',(0.062,.027,.011),.59),77:('Rhizome and scale brown',(0.097,.053,.025),.63)}
mats={}
for role,(name,col,r) in roles.items():
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=0;p.inputs['Specular IOR Level'].default_value=.31;m['TexMat_role']=role;m['physical_scope']='botanical material visual proxy, not measured BRDF';p.inputs['Coat Weight'].default_value=.08 if role==73 else .015
 if role in (73,74,75):
  n=m.node_tree.nodes; l=m.node_tree.links; uv=n.new('ShaderNodeTexCoord'); tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5.0;tex.inputs['Detail'].default_value=3.;l.new(uv.outputs['UV'],tex.inputs['Vector']); ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.2;ramp.color_ramp.elements[0].color=(*(x*.70 for x in col),1);ramp.color_ramp.elements[1].position=.83;ramp.color_ramp.elements[1].color=(*(x*1.25 for x in col),1);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.000035;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
  p.inputs['Subsurface Weight'].default_value=.045;p.inputs['Subsurface Radius'].default_value=(.00025,.0005,.00012)
 mats[role]=m
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.uv=[];self.r=[]
 def vert(self,p):self.v.append(tuple(p));return len(self.v)-1
 def face(self,ids,uv,role):self.f.append(ids);self.uv.append(uv);self.r.append(role)
 def close(self,name,coll,props={}):
  if not self.f:return
  m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update();o=bpy.data.objects.new(name,m);coll.objects.link(o)
  for i in roles:m.materials.append(mats[i])
  lay=m.uv_layers.new(name='MetricUV');
  for i,f in enumerate(m.polygons):
   f.material_index=self.r[i]-71;f.use_smooth=self.r[i] in (71,72,73,74,76,77)
   for j,li in enumerate(f.loop_indices):lay.data[li].uv=self.uv[i][j]
  for k,v in props.items():o[k]=v
  return o
# tube along nonzero centreline with closed caps and local circumference metric map.
def tube(m,pts,rads,roles_,n=6):
 rings=[];dist=[0.]
 for i,p in enumerate(pts):
  if i:dist.append(dist[-1]+(p-pts[i-1]).length)
  a=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized();b=a.cross(V((0,0,1)))
  if b.length<1e-6:b=a.cross(V((0,1,0)))
  b.normalize(); c=a.cross(b).normalized();rings.append([m.vert(p+rads[i]*(b*cos(2*pi*j/n)+c*sin(2*pi*j/n))) for j in range(n)])
 for i in range(len(pts)-1):
  role=roles_[i] if isinstance(roles_,list) else roles_
  for j in range(n):
   k=(j+1)%n; uv=[(j/n,dist[i]/.003),((j+1)/n,dist[i]/.003),((j+1)/n,dist[i+1]/.003),(j/n,dist[i+1]/.003)];m.face((rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]),uv,role)
 for ii,rev in [(0,True),(-1,False)]:
  cc=m.vert(pts[ii]);role=(roles_[0 if ii==0 else -1] if isinstance(roles_,list) else roles_)
  for j in range(n):
   k=(j+1)%n; ids=[cc,rings[ii][j],rings[ii][k]];uv=[(.5,.5),(.5+.5*cos(2*pi*j/n),.5+.5*sin(2*pi*j/n)),(.5+.5*cos(2*pi*k/n),.5+.5*sin(2*pi*k/n))];
   if rev:ids.reverse();uv.reverse()
   m.face(ids,uv,role)
# closed individual lamina: 9 profile stations, asymmetric genuine serrated margin, adaxial/abaxial/edge roles.
# Source photo 410120039 shows tapered narrowly rhombic ultimate segments, pointed small teeth, not circular leaves.
def lamina(m,p,d,n,L,W,phase):
 d=d.normalized(); n=(n-d*n.dot(d)).normalized();side=n.cross(d).normalized(); t=.000125;N=11
 widths=[.10,.40,.72,.91,1,.88,.92,.64,.69,.34,.018]
 top=[];bot=[]
 # centre and edges form nonplanar closed strips; asymmetric serration and forward margin cant.
 for i,ww in enumerate(widths):
  s=i/(N-1); ctr=p+d*(L*s)+n*(L*(.10*sin(pi*s)+.07*s*s));wl=W*.5*ww*(1+.08*sin(i*1.8+phase));wr=W*.5*ww*(1+.09*cos(i*1.3+phase))
  row=[ctr-side*wl-n*(.09*wl),ctr+n*(.12*W*sin(pi*s)),ctr+side*wr-n*(.13*wr)]
  top.append([m.vert(q+n*t/2) for q in row]);bot.append([m.vert(q-n*t/2) for q in row])
 def uv(i,j):return (i/(N-1)*L/.003,j/2*W/.003)
 for i in range(N-1):
  for j in (0,1):
   U=[uv(i,j),uv(i+1,j),uv(i+1,j+1),uv(i,j+1)]
   m.face([top[i][j],top[i+1][j],top[i+1][j+1],top[i][j+1]],U,73)
   m.face([bot[i][j+1],bot[i+1][j+1],bot[i+1][j],bot[i][j]],list(reversed(U)),74)
  # long edges with vertical thickness coordinate
  for j in (0,2):
   ids=[top[i][j],bot[i][j],bot[i+1][j],top[i+1][j]]
   if j==2:ids.reverse()
   m.face(ids,[(i,0),(i,1),(i+1,1),(i+1,0)],75)
 for i in (0,N-1):
  for j in (0,1):
   ids=[top[i][j],top[i][j+1],bot[i][j+1],bot[i][j]]
   if i==N-1:ids.reverse()
   m.face(ids,[(0,j),(1,j),(1,j+1),(0,j+1)],75)
 return d,n,side,bot
# hand-authored distinct frond axes from source plate: stipe:blade ratio 0.8–1.0, basal broad pair, alternate attachments.
# length, stipe proportion, azimuth, base lean, apex lean, 8–11 lateral levels; metric botanical envelope from Kew and BSBI.
specs=[(.269,.43,18,.33,.68,9),(.241,.46,82,.27,.46,9),(.224,.45,144,.41,.73,8),(.194,.48,204,.56,.88,8),(.257,.46,266,.35,.60,10),(.213,.43,329,.40,.74,8)]
# Natural print: 6 real branches with differing lengths, spiral and out-of-plane curvature, not six identical clones.
manifest=[]
rh=Mesh();tube(rh,[V((0,0,-.005)),V((.0008,0,-.001)),V((0,0,.007))],[.002,.0021,.0017],77,8)
for i in range(15):
 a=i*2.39996;p=V((.0018*cos(a),.0018*sin(a),-.001+R.random()*.004));q=p+V((.0015*cos(a),.0015*sin(a),.002+R.random()*.002));tube(rh,[p,q],[.00032,.000045],77,4)
rh.close('01 | rooted crown and rhizome scale points',root,{'TexMat_scope':'external rooted crown only'})
for fi,(length,sprop,az,lean,apex,pairs) in enumerate(specs):
 coll=bpy.data.collections.new(f'Frond {fi+1:02d} | '+('fertile' if fi in (0,4) else 'vegetative'));root.children.link(coll)
 ax=V((cos(math.radians(az)),sin(math.radians(az)),0));lateral=V((-ax.y,ax.x,0));z=V((0,0,1)); start=V((ax.x*.0015,ax.y*.0015,.003))
 def path(s):
  # arch from short clustered stipe base, leaf plane opens toward sun; modest curling apex.
  return start+length*(ax*(lean*s+.26*s*s) + z*(.92*s-.27*s*s+.08*sin(pi*s)))+lateral*(.008*sin(pi*s)*(1 if fi%2 else -1))
 def tang(s):return (path(min(1,s+.001))-path(max(0,s-.001))).normalized()
 def norm(s):return tang(s).cross(lateral).normalized()
 stems=Mesh();leaves=Mesh();veins=Mesh();sori=Mesh();pts=[path(i/24) for i in range(25)];rads=[.0012*((1-i/24)**.72)+.00012 for i in range(25)];tube(stems,pts,rads,[71 if i/24<sprop*.95 else 72 for i in range(24)],8)
 levels=[];leaf_count=0;sorus_count=0
 for j in range(pairs):
  v=j/(pairs-1);size=(.049*(length/.269))*(1-v*.86)**.90*(1+.065*sin(j*2.3+fi));levels.append(size)
  for sign in (-1,1):
   s=sprop+(1-sprop)*(.025+.89*v)+sign*.006*(1-v)
   q=path(s);d=(lateral*sign*.84+tang(s)*(.48+.16*v)+norm(s)*(.12*sin(fi+j*.85))).normalized(); n=norm(s);pn=(n-d*n.dot(d)).normalized();pSide=pn.cross(d).normalized()
   # pinna compound rachis; taper + arch; actual attached stalk at each point
   def pp(t):return q+d*size*t+pn*(.12*size*sin(pi*t)-.055*size*t*t)
   tube(stems,[pp(k/5) for k in range(6)],[size*.007*(1-k/5)+.00007 for k in range(6)],72,5)
   rows=6 if j<3 else (5 if j<pairs-3 else 3)
   for k in range(rows):
    f=.095+.72*k/max(1,rows-1);pl=size*(.49*(1-f*.79))*(1+.05*cos(k*3+fi+j));
    for ps in (-1,1):
     t0=f+(.022*ps if k else .0);p0=pp(t0);ld=(pSide*ps*.62+d*.78+pn*(.18*sin(k+j+fi+ps))).normalized();ln=(pn+ld*.05*ps).normalized()
     leafbase=p0+ld*pl*.045;tube(stems,[p0,leafbase],[.00011,.000065],72,5)
     lp=pl*(1+.11*ps*cos(j+fi));lw=lp*(.48+.065*cos(fi+k+j));a,b,c,bot=lamina(leaves,leafbase,ld,ln,lp,lw,fi+j*.9+k);leaf_count+=1
     # small midrib follows centre of blade, slight crest. Source macro visible midvein but not raised heavy wire.
     if k<2 and j<6:
      vv=[leafbase+a*(lp*t)+b*(lp*(.10*sin(pi*t)+.07*t*t)+.12*lw*sin(pi*t)+.000075) for t in (.04,.35,.69,.89)];tube(veins,vv,[.000055,.000045,.000028,.000015],72,4)
     # actual sori elongated and paired on abaxial sides toward forked veins, only fertile fronds.
     if fi in (0,4) and j<7 and lp>.005 and k<3:
      for side in (-1,1):
       for st in (.32,.57):
        sl=min(.00165,lp*.21); ii=int(st*10); aa=st*10-ii
        # Exact interpolated underside support at the quarter width of the actual emitted lamina mesh.
        ed=0 if side<0 else 2
        w0=V(leaves.v[bot[ii][1]]).lerp(V(leaves.v[bot[ii][ed]]),.38);w1=V(leaves.v[bot[ii+1][1]]).lerp(V(leaves.v[bot[ii+1][ed]]),.38)
        centre=w0.lerp(w1,aa)-b*.00007;e=(a*.92+c*side*.39).normalized();tube(sori,[centre-e*sl*.5,centre,centre+e*sl*.5],[.000085,.00019,.000075],76,5);sorus_count+=1
   # distal terminal pinna lobe (always distinct in length)
   pl=size*.27;lamina(leaves,pp(.84),d,pn,pl,pl*.33,fi+j);leaf_count+=1
 # apical terminal leaf at 0.97; varying from source plate
 lamina(leaves,path(.965),tang(.97),norm(.97),length*.041,length*.012,fi);leaf_count+=1
 for m,name in [(stems,'stipes and attached pinna axes'),(leaves,'closed serrated laminae'),(veins,'raised fine veins'),(sori,'abaxial linear fertile sori')]:m.close(f'F{fi+1:02d} | {name}',coll,{'frond_id':fi+1,'source':'Moore1857 morphology and Kew metric bounds','fertile':fi in (0,4)})
 manifest.append({'frond_id':fi+1,'parameter_length_m':length,'actual_rachis_arc_m':sum((pts[k+1]-pts[k]).length for k in range(len(pts)-1)),'stipe_fraction':sprop,'pinna_alternate_levels':pairs,'longest_pinna_m':max(levels),'ultimate_laminae':leaf_count,'sori_geometry_count':sorus_count,'fertile':fi in (0,4)})
# Asset identity and camera setup. No environment within actual asset collection.
root['asset_id']='ELBIO-T026-V01';root['taxon']='Asplenium adiantum-nigrum';root['canonical_state']='fertile adult tuft, candidate';root['units']='m';root['scope']='botanical morphology inferred from references, not exact measured individual; no geographic placement'
scene.world=bpy.data.worlds.new('Dark neutral studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.22,.18,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
# photo studio plane only, to show leaves at natural scale.
g=bpy.data.meshes.new('Studio board');g.from_pydata([(-2,-2,-.006),(2,-2,-.006),(2,2,-.006),(-2,2,-.006)],[],[(0,1,2,3)]);ob=bpy.data.objects.new('Studio board (review only)',g);review.objects.link(ob);gm=bpy.data.materials.new('Studio slate');gm.diffuse_color=(.075,.082,.071,1);gm.use_nodes=True;gm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.075,.082,.071,1);g.materials.append(gm)
def area(name,loc,power,size,target=(0,0,.12)):
 a=bpy.data.lights.new(name,'AREA');a.energy=power;a.shape='DISK';a.size=size;o=bpy.data.objects.new(name,a);review.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Soft daylight key',(-.20,-.28,.46),13.,.24);area('Side leaf rim',(.27,.17,.25),7,.18);area('Soft fill',(.36,-.35,.34),4,.35)
def camera(name,loc,target,scale):
 c=bpy.data.cameras.new(name);c.type='ORTHO';c.ortho_scale=scale;c.clip_start=.0001;c.clip_end=10;o=bpy.data.objects.new(name,c);review.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
cam=camera('Whole mature tuft',(.42,-.54,.49),(0,0,.105),.355)
# inspect leaf macro of frond F01 from below, approximate just at a pinna on lower blade
scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
scene.view_settings.view_transform='AgX';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T026-V01.blend'),compress=True);json.dump(manifest,open(D/'frond-manifest.json','w'),indent=2)
scene.render.filepath=str(D/'whole.jpg');bpy.ops.render.render(write_still=True)
# second camera from opposite side to show undersides; actual model and only review camera changes.
ob.hide_render=True;scene.camera=camera('Leaf side underside',(0.30,.18,.025),(.068,.026,.128),.146);scene.render.filepath=str(D/'detail.jpg');bpy.ops.render.render(write_still=True)
