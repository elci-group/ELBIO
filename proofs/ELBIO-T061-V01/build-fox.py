import bpy,numpy as np, math,json,hashlib,os
from pathlib import Path
from mathutils import Vector,Matrix
from collections import Counter
D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(D/'animated-donor.glb'))
s=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');body=bpy.data.objects['Object_48'];cards=bpy.data.objects['Object_49'];src=[body,cards]
for o in bpy.data.objects:
 if o.type=='MESH' and o not in src:o.hide_render=True
root=bpy.data.objects['Sketchfab_model'];assert root.parent is None and len([o for o in bpy.data.objects if not o.parent and o!=root])<3
s.frame_set(0);rig.data.pose_position='REST';bpy.context.view_layer.update()
rawmat=body.matrix_world.copy();rawscale=rawmat.to_scale().x;metric=.01/rawscale
assert abs(rawscale-2.9433577)<1e-4
img=bpy.data.images['Image_0'];ww,hh=img.size;pix=np.empty(ww*hh*4,np.float32);img.pixels.foreach_get(pix);pix=pix.reshape(hh,ww,4)
rough=bpy.data.images['Image_1'];rw,rh=rough.size;rpix=np.empty(rw*rh*4,np.float32);rough.pixels.foreach_get(rpix);rpix=rpix.reshape(rh,rw,4)
def sample(p,uv):
 h,w,_=p.shape;xy=(np.asarray(uv)%1)*np.array([w-1,h-1]);i=np.floor(xy).astype(np.int64);j=np.minimum(i+[1,1],[w-1,h-1]);t=xy-i
 return p[i[...,1],i[...,0]]*(1-t[...,0,None])*(1-t[...,1,None])+p[i[...,1],j[...,0]]*t[...,0,None]*(1-t[...,1,None])+p[j[...,1],i[...,0]]*(1-t[...,0,None])*t[...,1,None]+p[j[...,1],j[...,0]]*t[...,0,None]*t[...,1,None]
def linear(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def srgb(v):return np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,0)**(1/2.4)-.055)
assert img.colorspace_settings.name=='sRGB';assert rough.colorspace_settings.name=='Non-Color'
def arrays(o):
 me=o.data;me.calc_loop_triangles();V=np.array([v.co[:]for v in me.vertices],np.float32);F=np.array([p.vertices[:]for p in me.loop_triangles],np.int32);L=np.array([p.loops[:]for p in me.loop_triangles],np.int32);uv=np.array([u.uv[:]for u in me.uv_layers['UVMap'].data],np.float32);W=np.array([o.matrix_world@v.co for v in me.vertices])*metric
 return V,F,L,uv,W
orig={}
for o in src:
 V,F,L,uv,W=arrays(o);orig[o.name]=(V,F,L,uv,W)
# Unique source-role semantics are approximate art classifications, not measured optical constants.
pages={77:('Coat underfur',.78,18),78:('Tail plume / throat mantle',.82,24),79:('Face ear short coat',.64,12),80:('Dark lower legs / paws',.72,13),81:('Small exposed facial / mouth surfaces',.46,5),82:('Donor outer fur surface',.82,25),83:('Art guard hair geometry',.77,21)}
def define_role(W,uv,cards=False):
 if cards:return np.full(len(W),82,np.int32)
 x,y,z=W.T;c=sample(pix,uv)[...,:3];lum=np.mean(c,axis=-1)
 role=np.full(len(W),77,np.int32);role[(z<-.23)|((z>.10)&(z<.30)&(y<.32)&(y>.16))]=78;role[(z>.245)&(y>.28)]=79;role[y<.185]=80
 # Only the tip/mouth and very dark small facial surfaces. Avoid asserting exact eyes or hairless skin without source mask.
 role[((z>.395)&(y>.27))|((z>.30)&(y>.29)&(lum<.115))]=81
 return role
def set_attrs(me,role,metric_xyz,pig,loops_face):
 for k in ('texmat_page','TexMatPage'):
  a=me.attributes.new(k,'INT','FACE');a.data.foreach_set('value',role)
 u=me.uv_layers.new(name='TexMatUV',do_init=False);u.active_render=False
 dst=np.empty((len(me.loops),2),np.float32)
 for poly,loops in zip(me.polygons,loops_face):
  q=metric_xyz[np.array(poly.vertices)];normal=np.cross(q[1]-q[0],q[2]-q[0]);keep=[i for i in range(3)if i!=int(np.argmax(np.abs(normal)))];dst[loops]=q[:,keep]/.021
 u.data.foreach_set('uv',dst.ravel())
 a=me.color_attributes.new(name='Pigment',domain='CORNER',type='FLOAT_COLOR');rgba=np.ones((len(me.loops),4),np.float32);rgba[:,:3]=pig;a.data.foreach_set('color',rgba.ravel())
# Copy original shader per role, exact source images/normal/metalRough links and source UV active render.
counts={}
for o in src:
 V,F,L,uv,W=orig[o.name];me=o.data;assert len(me.polygons)==len(F) and np.array_equal(np.array([p.vertices[:]for p in me.polygons]),F)
 role=define_role(W[F].mean(1),uv[L].mean(1),o==cards);base=o.data.materials[0];mapping={}
 for pg in sorted(set(role)):
  n=base.copy();n.name='T061 TexMat %d | %s | original %s'%(pg,pages[pg][0],base.name)
  n['texmat_page']=int(pg);n['texmat_id']=int(pg);n['texmat_role']=pages[pg][0];n['source_optics']='Actual donor PBR atlas. Semantic proxy code not measured fox optical constants.'
  me.materials.append(n);mapping[pg]=len(me.materials)-1
 for poly,pg in zip(me.polygons,role):poly.material_index=mapping[pg]
 set_attrs(me,role,W,linear(sample(pix,uv)[:,:3]),L)
 me.uv_layers['UVMap'].active_render=True;me.uv_layers.active=me.uv_layers['UVMap'];o['source_uid']='4e37c303f8a241aaa2511bd9f3019273';o['source_mesh_exact']='Source local vertices, topology, original UV, weights preserved. PBR material copy only for semantic TexMat IDs.'
 counts[o.name]={str(k):int(v)for k,v in Counter(role).items()}
# Create restrained source-barycentric surface guard hairs, no anatomy edits.
V,F,L,uv,W=orig[body.name];tri=W[F].astype(float);nrm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);areas=np.linalg.norm(nrm,axis=1)*.5;nrm/=np.maximum(2*areas[:,None],1e-30)
rng=np.random.default_rng(610810);roles=define_role(tri.mean(1),uv[L].mean(1));faceprob=areas*np.where(roles==78,1.5,np.where(roles==77,1.,np.where(roles==79,.18,np.where(roles==80,.15,0.))))
faceprob/=faceprob.sum();fi=rng.choice(len(F),size=7200,p=faceprob)
u=rng.random((len(fi),2));b=np.column_stack([1-np.sqrt(u[:,0]),np.sqrt(u[:,0])*(1-u[:,1]),np.sqrt(u[:,0])*u[:,1]])
roots=np.einsum('ni,nij->nj',b,tri[fi]);normal=nrm[fi];rootuv=np.einsum('ni,nij->nj',b,uv[L[fi]]);cols=linear(sample(pix,rootuv)[:,:3]);rootroles=roles[fi]
# Exclude upper jaw/tip, inner face, eyes and lower feet, choose only strong source triangle surfaces.
valid=(roots[:,1]>.065)&~((roots[:,2]>.285)&(roots[:,1]>.32)&(np.mean(cols,1)<.055))&~((roots[:,2]>.355)&(roots[:,1]<.36))&(areas[fi]>1e-11)
fi,b,roots,normal,cols,rootroles=[a[valid]for a in (fi,b,roots,normal,cols,rootroles)]
# Oriented tangent flow rearwards, down flank. Tapered short art above source surface; lengths are not measured.
vert=[];faces=[];cp=[]; hairroot=[];weights=[]
rawinv=rawmat.inverted()
srcweights=[{g.group:float(g.weight)for g in v.groups if g.weight>0}for v in body.data.vertices]
for j,(fidx,bary,pos,n,c,pg) in enumerate(zip(fi,b,roots,normal,cols,rootroles)):
 # Delicate outer coat fibers 2–16 mm above the authentic donor, no new fur anatomy.
 ll=(.003+.007*rng.random())if pg in (79,80) else ((.008+.010*rng.random())if pg==78 else(.005+.007*rng.random()))
 flow=np.array([0.,-.27,-1.]);flow-=n*np.dot(flow,n)
 if np.linalg.norm(flow)<1e-8:flow=np.cross(n,[1.,0.,0.])
 if np.linalg.norm(flow)<1e-8:flow=np.cross(n,[0.,1.,0.])
 flow/=np.linalg.norm(flow);direction=.70*flow+.42*n;direction/=np.linalg.norm(direction)
 r1=np.cross(direction,n);r1/=max(1e-9,np.linalg.norm(r1));r2=np.cross(direction,r1);r2/=max(1e-9,np.linalg.norm(r2))
 rad=.00010+.00011*rng.random();start=pos-n*.00035;middle=start+ll*(.47*direction+.19*n);tip=start+ll*(direction*.97+.04*n)
 off=len(vert);hairroot.append(off);hue=np.clip(c*(.77+.45*rng.random()),0,1)
 for center,mul in ((start,1.),(middle,.53)):
  for k in range(3):
   a=2*math.pi*k/3;point=center+rad*mul*(math.cos(a)*r1+math.sin(a)*r2);vert.append(tuple(rawinv@Vector(point/metric)));cp.append(hue)
 vert.append(tuple(rawinv@Vector(tip/metric)));cp.append(hue*.95)
 faces.append((off+2,off+1,off))
 for k in range(3):a=off+k;d=off+(k+1)%3;aa=a+3;dd=d+3;faces.extend(((a,d,dd),(a,dd,aa),(aa,dd,off+6)))
 w={}
 for v,bw in zip(F[fidx],bary):
  for g,ww in srcweights[v].items():w[g]=w.get(g,0)+bw*ww
 sw=sum(w.values());assert sw>0
 weights.append({g:x/sw for g,x in w.items() if x>0})
# The groom stays optional and separately selectable, never changes donor points.
me=bpy.data.meshes.new('T061 outward groom exact source barycentric roots');me.from_pydata(vert,[],faces);me.update();hair=bpy.data.objects.new('T061 GROOM | source-rooted guard fibers',me);s.collection.objects.link(hair);hair.parent=body.parent;hair.matrix_parent_inverse=body.matrix_parent_inverse.copy();hair.matrix_basis=body.matrix_basis.copy()
for vg in body.vertex_groups:hair.vertex_groups.new(name=vg.name)
for j,w in enumerate(weights):
 ids=list(range(7*j,7*j+7))
 for g,x in w.items():hair.vertex_groups[g].add(ids,float(x),'REPLACE')
mod=hair.modifiers.new('Original fox skin | inherited root weights','ARMATURE');mod.object=rig
mat=bpy.data.materials.new('T061 TexMat 83 | subtle source-pigment guard hair');mat.use_nodes=True;mat['texmat_page']=83;mat['texmat_id']=83;mat['texmat_role']=pages[83][0]
n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.78;bs.inputs['Specular IOR Level'].default_value=.24;cc=n.new('ShaderNodeVertexColor');cc.layer_name='Pigment';l.new(cc.outputs['Color'],bs.inputs['Base Color']);me.materials.append(mat)
gg=np.array([p.vertices[:]for p in me.polygons]);gl=np.array([p.loop_indices[:]for p in me.polygons]);gW=np.array([rawmat@Vector(v)for v in vert])*metric;set_attrs(me,np.full(len(gg),83,np.int32),gW,np.asarray(cp)[gg].reshape(-1,3),gl)
hair['source_roots']='body Object_48 triangle barycentric attached; interpolated source skin; not measured coat density.'
hair['optional']='Art extension can be disabled; original source coat remains untouched.'
# Canonical root: preserve original source transformations and animation exactly, add only a parent map to metres.
s.frame_set(369);rig.data.pose_position='POSE';bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def posed(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();p=np.array([e.matrix_world@v.co for v in q.vertices],float);e.to_mesh_clear();return p
pre=[posed(o)for o in src]
H=rig.matrix_world@next(b.head for b in rig.pose.bones if 'Head_016'in b.name);P=rig.matrix_world@next(b.head for b in rig.pose.bones if 'Pelvis_02'in b.name);f=H-P;f.z=0;f.normalize();yaw=-math.atan2(f.y,f.x)
R=Matrix.Rotation(yaw,4,'Z');S=Matrix.Scale(metric,4);C=R@S
preall=np.concatenate(pre);M=np.array(C)[:3,:3];p=preall@M.T;translation=Vector((-(M@np.array(P))[0],-(M@np.array(P))[1],-p[:,2].min()))
C.translation=translation
parent=bpy.data.objects.new('ELBIO T061 V01 | metre coordinate root',None);s.collection.objects.link(parent);parent.matrix_world=C;parent.empty_display_size=.07
oldbasis=root.matrix_basis.copy();root.parent=parent;root.matrix_parent_inverse=Matrix.Identity(4);root.matrix_basis=oldbasis
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1;s.frame_start=0;s.frame_end=493;s.render.fps=24
parent['registry_slot']='T061-V01';parent['taxon']='Vulpes vulpes';parent['license']='CC BY 4.0; adapted from Fox by Alexei Ostapenko';parent['source']='https://sketchfab.com/3d-models/fox-4e37c303f8a241aaa2511bd9f3019273';parent['physical_count']=1;parent['status']='Staged candidate only | no production admission, no SOTA/gait claim';parent['scale_basis']='Original glTF centimetre art geometry interpreted /100. Wrapper scale removed, original body proportion retained; sex and actual individual not asserted.';parent['native_pose']='Original waking action sample 369. Source rig/animation not native locomotion.'
bpy.context.view_layer.update()
post=[posed(o)for o in src];err=max(float(np.max(np.linalg.norm(q-(p@M.T+np.array(translation)),axis=1)))for p,q in zip(pre,post));assert err<1e-5,err
# Verify groom skin drift with actual posed source across source action. Center of first ring vs attached root.
att=[]
for fr in (0,41,82,123,164,205,246,287,328,369,410,451,493):
 s.frame_set(fr);bpy.context.view_layer.update();bpos=posed(body);hpos=posed(hair);target=np.einsum('ni,nij->nj',b,bpos[F[fi]]);actual=hpos[np.array(hairroot)[:,None]+np.arange(3)].mean(1);deviation=np.linalg.norm(target-actual,axis=1)
 att.append({'frame':fr,'median_m':float(np.median(deviation)),'p95_m':float(np.percentile(deviation,95)),'max_m':float(deviation.max())})
s.frame_set(369);bpy.context.view_layer.update()
# Source anatomy scale of original rest, not chosen standing posture.
tail=next(b for b in rig.data.bones if 'Tail_027' in b.name)
# raw rest rig matrix equals body raw coordinate wrapper
tail_m=np.array(rawmat@tail.head_local)*metric;allW=np.concatenate([a[4]for a in orig.values()]);headbody=allW[:,2].max()-tail_m[2]
length=np.ptp(allW[:,2])
# Actual source attribution visible in embedded Blender text, no photo-derived texture use.
license_note="""ELBIO T061-V01 RED FOX — STAGED, NOT SOTA ADMITTED
Adapted from Fox by Alexei Ostapenko (https://sketchfab.com/alexanders823), source https://sketchfab.com/3d-models/fox-4e37c303f8a241aaa2511bd9f3019273; CC BY 4.0 https://creativecommons.org/licenses/by/4.0/.
Exact public Objaverse donor snapshot https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-112/4e37c303f8a241aaa2511bd9f3019273.glb
Modifications: unit conversion/canonical parent, semantic optical face tags/metric UV/Pigment, separately editable source-rooted guard fibers (if enabled), packed textures and inspection rig. Original source vertex coordinates, triangles, source UVs, skeleton and waking action retained. Not a scientific fox scan, actual sex/individual not stated, no field measurements or live game integration.
Living morphology reference only: London Wildlife Trust Red Fox (species dimensions); Mammal Society Red Fox; Mike Prince UK fox photographs, CC BY 2.0; USFWS Public Domain Vulpes vulpes standing/face. No reference photograph copied into material. 
"""
bpy.data.texts.new('ELBIO_SOURCE_AND_LICENSE.txt').write(license_note)
# Compact scene lighting in metric space. Camera can inspect donor + optional guard fibers.
w=bpy.data.worlds.new('Fox neutral studio');w.use_nodes=True;s.world=w;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.13,.16,.19,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.43
cam=bpy.data.objects.new('Source matched visual inspection',bpy.data.cameras.new('Source matched visual inspection'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.001;cam.data.clip_end=40
lights=[]
for name,c,pow in [('Key',(1,.94,.85),35),('Fill',(.82,.91,1),18),('Rim',(1,.90,.76),24)]:d=bpy.data.lights.new(name,'AREA');d.color=c;d.shape='DISK';o=bpy.data.objects.new(name,d);s.collection.objects.link(o);lights.append((o,pow))
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=700;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.50;s.render.threads_mode='FIXED';s.render.threads=2
qc=np.concatenate(post);center=Vector((qc.min(0)+qc.max(0))/2);diag=float(np.max(np.ptp(qc,axis=0)));up=Vector((0,0,1));f=Vector((1,0,0));side=f.cross(up).normalized();cam.data.ortho_scale=diag*1.34
for (o,pow),delta in zip(lights,[side*.9+up+f*.6,-side*.9+up*.65,-f*.8+up*.75]):o.data.energy=pow*diag*diag;o.data.size=diag*1.1;o.location=center+delta*diag;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
def view(delta):
 cam.location=center+delta*diag;fw=(center-cam.location).normalized();right=fw.cross(up).normalized();cu=right.cross(fw).normalized();cam.rotation_euler=Matrix((right,cu,-fw)).transposed().to_euler()
view(side*1.4+f*1.05+up*.35);bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T061-V01-RedFox-Source-Rig-Candidate.blend'),compress=True)
np.savez_compressed(D/'groom-roots.npz',triangles=fi,barycentric=b,first_vertices=np.asarray(hairroot),source_body_triangles=F)
audit={'source_sha256':hashlib.sha256((D/'animated-donor.glb').read_bytes()).hexdigest(),'metric_factor_to_wrapped_blender':metric,'canonical_parent_matrix':np.array(C).tolist(),'original_bind_dimensions_m':np.ptp(allW,0).tolist(),'rest_nose_to_tail_root_art_m':float(headbody),'rest_tail_root_to_tip_art_m':float(tail_m[2]-allW[:,2].min()),'sample369_source_extent_m':np.ptp(qc,0).tolist(),'sample369_source_lowest_z_m':float(qc[:,2].min()),'source_scale_pose_max_error_m':err,'orig_source_triangles':{o.name:len(o.data.polygons)for o in src},'semantic_role_counts':counts,'source_images':{'color_size':[ww,hh],'roughness_size':[rw,rh],'color_space':img.colorspace_settings.name},'groom_hair_count':int(len(fi)),'groom_vertices':len(vert),'groom_triangles':len(faces),'groom_root_drift':att,'source_action':rig.animation_data.action.name,'source_frame_range':[0,493],'new_count':1,'status':'HOLD: no verified locomotion / physical fur optics / SOTA.'}
(D/'build-qa.json').write_text(json.dumps(audit,indent=2));print('FOX BUILD',json.dumps(audit))
if os.environ.get('FOX_RENDER')=='1':
 for key,delta in [('profile',side*1.7+up*.14),('three-quarter',side*1.4+f*1.05+up*.35)]:
  view(delta)
  for include in (False,True):
   hair.hide_render=not include;s.render.filepath=str(D/('groom-'+('on'if include else'off')+'-'+key+'.jpg'));bpy.ops.render.render(write_still=True)
 hair.hide_render=False
