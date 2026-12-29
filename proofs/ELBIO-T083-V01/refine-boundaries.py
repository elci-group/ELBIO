"""V2 anatomical pigment-mask/lighting refinement on immutable V1 CT surface."""
import bpy,bmesh,math,numpy as np,hashlib,json,collections,os
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;s=bpy.context.scene;P=json.loads((D/'palette.json').read_text());pages=json.loads((D/'bee-optics.json').read_text())['pages'];source=Path(bpy.data.filepath);assert hashlib.sha256(source.read_bytes()).hexdigest()=='d859cc17919c7776adfdc774d6cd26df62f449b2525a87121e804d044512c431'
asset=next(c for c in bpy.data.collections if c.name.startswith('FAUNA |'));ob=next(o for o in asset.objects if o.name.startswith('01 |'));m=ob.data;m.calc_loop_triangles()
# Reuse exact source-only palette and core helper functions from original generation script.
src=(D/'build-bee.py').read_text();a=src.index('def coords(m):');b=src.index('import collections',a);exec(src[a:b]);a=src.index('def ell(p,c,r):');b=src.index('M={}',a);exec(src[a:b]);
verts=coords(m);ix=loop_ix(m).reshape(-1,3);geom=verts.astype(float)[ix]*1000;c=geom.mean(1);oldroles=np.zeros(len(m.polygons),dtype=np.int32);m.attributes['texmat_page'].data.foreach_get('value',oldroles);source_before=hashlib.sha256(verts.tobytes()+ix.tobytes()).hexdigest()
# Anatomical region expansion guided by real CT side/dorsal projections: complete abdomen
# envelope and lateral thorax. Regions are metric masks only, not tissue segmentation.
x,y,z=c.T
core=np.array([-2.31,-.015,-.69]);ax=np.array([-.825,0,-.565]);ax/=np.linalg.norm(ax);perp=np.array([-.565,0,.825]);dv=c-core
ell_ab=((dv@ax)/2.10)**2+(dv[:,1]/1.34)**2+((dv@perp)/1.10)**2
abd=(x<-.64)&(z<1.00)&(np.abs(y)<1.43)&(ell_ab<1.33)
# Preserve recognized wing faces unless clearly inside body envelope. Exclude actual legs
# below the core envelope; source geometry itself does not change.
abd &= ~((oldroles==81)&(z>.82)&(np.abs(y)>.65))
thor=ell(c,(.26,.01,.41),(1.20,1.16,1.02))<1.26;thor &= ~abd & ~((oldroles==81)&(z>.99)) & (z>-.65)
headnew=(ell(c,(1.91,0,.42),(.92,.92,.99))<1.13)&~abd&~thor&(z>-.48)&~((oldroles==83)|(oldroles==79))
roles=oldroles.copy();roles[abd]=78;roles[((oldroles==80)|(oldroles==77))&(thor|headnew)]=77
# Eyes remain exact previously assigned anatomical region; membrane receives separate role.
roles[oldroles==79]=79;roles[oldroles==83]=83
m.polygons.foreach_set('material_index',(roles-77).astype('i4'))
for attr in ('texmat_page','TexMatPage'):m.attributes[attr].data.foreach_set('value',roles)
allp=geom.reshape(-1,3);pointt=np.clip((allp-abd_base)@reference/(reference@reference),0,1);colors=color(allp,np.repeat(roles,3),pointt).reshape(-1,3,3)
# Known photo shows dark eyes; art palette was reddish due image reflection. Use neutral
# dark brown with retained hue, not optical metrology. Additional color mask discontinuity
# at abdomen base is addressed by entire source-surface region above.
colors[roles==79]*=np.array([.52,.65,.66]);alpha=np.ones((len(ix),3,4),np.float32);alpha[:,:,:3]=colors;m.color_attributes['Pigment'].data.foreach_set('color',alpha.ravel());m.update()
changed=(roles!=oldroles);print('ROLE_REFINEMENT',collections.Counter(map(int,roles)),int(changed.sum()),flush=True)
# Additional source-rooted fine setae on the corrected previously bald region only.
norm=np.cross(geom[:,1]-geom[:,0],geom[:,2]-geom[:,0]);area=np.linalg.norm(norm,axis=1);nv=norm/area[:,None];ts=np.clip((c-abd_base)@reference/(reference@reference),0,1)
rr=c-np.where(headnew[:,None],np.array((1.9,0,.42)),np.where(abd[:,None],abd_base+ts[:,None]*reference,np.array((.27,.02,.44))));outward=np.sum(nv*rr,axis=1)>.015
available=np.where(changed&((roles==77)|(roles==78))&outward)[0];weight=area[available]*np.where(roles[available]==77,6.,1.);weight/=weight.sum()
rng=np.random.default_rng(8302);selected=rng.choice(available,size=1500,replace=True,p=weight);VV=[];FF=[];CC=[];hairrgb=np.asarray(palette['thorax_hair_lit'])/255.;darkhair=np.asarray(palette['thorax_hair_shadow'])/255.
a=src.index('def tapered(');b=src.index('for j,k in enumerate(selected):',a);exec(src[a:b]);a=b;b=src.index('hm=bpy.data.meshes.new(',a);exec(src[a:b]);
M={int(ma['texmat_page']):ma for ma in bpy.data.materials if ma.get('texmat_page')};a=src.index('def bind(');b=src.index('m.calc_loop_triangles();assert',a);exec(src[a:b]);hm=bpy.data.meshes.new('Refinement source-rooted lateral fine setae mesh');hm.from_pydata(VV,[],FF);hm.update();ho=bpy.data.objects.new('03 | additional source-rooted lateral body setae',hm);asset.objects.link(ho);bind(hm,np.full(len(FF),82,dtype=np.int32),np.repeat(np.asarray(CC)[:,None,:],3,axis=1));ho['scope']='New art setae only on revised actual source surface; fine geometry inferred and not CT resolved.'
# V1 source shape and face order exact. Original authored hair untouched.
assert source_before==hashlib.sha256(coords(m).tobytes()+loop_ix(m).reshape(-1,3).tobytes()).hexdigest()
for l in bpy.data.objects:
 if l.type=='LIGHT':l.data.energy*=.070
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.37
for pg,ma in M.items():
 bs=ma.node_tree.nodes['Principled BSDF']
 if pg in(77,78,80):bs.inputs['Specular IOR Level'].default_value=.27
 if pg==79:bs.inputs['Specular IOR Level'].default_value=.25;bs.inputs['Coat Weight'].default_value=.10
 if pg==81:bs.inputs['Transmission Weight'].default_value=.94;bs.inputs['Coat Weight'].default_value=.04
s['optical_candidate_revision']='V2 revised anatomical material masks, supplemental source rooted hair, corrected macro lighting; exact CT face geometry'
s.cycles.samples=32;s.render.resolution_percentage=100;s.camera.location=(.005,-.016,.012);s.camera.rotation_euler=(Vector((-.00015,0,0))-s.camera.location).to_track_quat('-Z','Y').to_euler()
qa={'prior_master':str(source),'prior_master_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_surface_exact_geometry_index_sha256_before_after':source_before,'retagged_source_faces':int(changed.sum()),'source_roles_after':{str(k):int(v)for k,v in collections.Counter(roles).items()},'new_source_rooted_hairs':1500,'new_hair_triangles':len(FF),'lamp_energy_scale':.070,'wing_scope':'Blender transmission visual proxy; native still opaque surrogate','scope':'Color/mask and authored hair update, source raw/CT surface unchanged.'};(D/'bee-refine.json').write_text(json.dumps(qa,indent=2));bpy.context.preferences.filepaths.save_version=0;s.render.filepath=str(D/'bee-hero-final.jpg');bpy.ops.wm.save_as_mainfile(filepath=str(D/'ELBIO-T083-V01-Honeybee-CT-Candidate-V2.blend'),compress=True);print('SAVED',json.dumps(qa),flush=True);bpy.ops.render.render(write_still=True)
s.camera.location=(.0005,-.0005,.024);s.camera.rotation_euler=(Vector((-.00015,0,0))-s.camera.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/'bee-dorsal-final.jpg');bpy.ops.render.render(write_still=True)
