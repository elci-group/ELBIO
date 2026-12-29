import bpy,math,random,sys,json,collections,hashlib,os
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
P=Path(__file__).resolve().parent;stage='juvenile';mature=False;ID='ELBIO-T008-V01';S=bpy.context.scene;C=bpy.data.collections[ID+' · Euonymus europaeus Red Cascade · juvenile']
bpy.context.preferences.filepaths.save_version=0
source=(P/'build.py').read_text()
exec(source[source.index('def rng(k)'):source.index('def mat(name')]);M=[bpy.data.materials[name]for name in ['Spindle · older smooth grey-green cork-marked bark','Spindle · young green four-angled twig','Spindle · pale cork ridges','Spindle · olive green petiole']]+[bpy.data.materials['Spindle · lamina pigment '+str(i)]for i in range(8)]+[bpy.data.materials[name]for name in ['Spindle · lamina vein','Spindle · rose pericarp','Spindle · inner capsule','Spindle · glossy orange aril']]
exec(source[source.index('UP=Vector'):source.index('# Multi-stem individual.')])
old=json.load(open(P/'juvenile-canonical.json'));registry={int(k):v for k,v in old['organs'].items()};pairs=old['pairs'][:];ids={v['key']:i for i,v in registry.items()}
paths={i:(list(map(Vector,v['centreline'])),v['radius_base_m'],v['radius_tip_m'])for i,v in registry.items()if v['kind']=='branch'}
before=set(registry)
for k in range(3):
 key=f'axis{k}';bid=ids[key];pts,_,_=paths[bid];q=rng(key+'/apical-revision')
 for j,t in enumerate([.83,.88,.93,.975]):
  p,d=path_point(pts,t);e,n=frame(d);th=j*pi/2+.25;ray=e*cos(th)+n*sin(th)
  a=leaf(bid,key+f'/apical-tip-v2/node{j}/L',t,ray,0,1);b=leaf(bid,key+f'/apical-tip-v2/node{j}/R',t,-ray,1,2);pairs.append([a,b,bid,t])
 for j,t in enumerate([.71,.87]):
  p,d=path_point(pts,t);e,n=frame(d);th=j*pi/2+.7;ray=e*cos(th)+n*sin(th)
  for side in [-1,1]:
   akey=key+f'/apical-lateral-v2/{j}/{side}';q=rng(akey);di=(ray*side*.68+d*.55+UP*.12).normalized();ll=q.uniform(.10,.17)*(1-.25*j)
   b1=branch(akey,bid,p,di,ll,.0011,.00038,2);leafpairs(b1,akey+'/leaves',3)
for o in [wood.obj('Spindle · apical current-year angular shoots V2'),leaves.obj('Spindle · expanded apex laminae V2'),petioles.obj('Spindle · apex petiole V2'),veins.obj('Spindle · apex pinnate veins V2')]:
 o['asset_id']=ID;o['taxon']='Euonymus europaeus Red Cascade';o['stage']=stage
assert all(registry[int(k)]==v for k,v in old['organs'].items())
(P/'juvenile-v2-canonical.json').write_text(json.dumps(dict(id=ID,organs=registry,pairs=pairs),separators=(',',':')))
stats=dict(asset_id=ID,collection=C.name,old_organ_count=len(before),preserved_exact=len(before),new_organ_count=len(registry),added_branches=len(branch_ids),added_leaves=len(leaf_ids),pairs=len(pairs),actual_revision='apical current-year leafy brown/green shoot correction',stage=stage)
(P/'juvenile-v2-qa.json').write_text(json.dumps(stats,indent=2));print(stats,flush=True)
S['geometry_status']='candidate V2 apex revision, not SOTA admitted';S.cycles.use_denoising=False;S.cycles.samples=32;S.render.filepath=str(P/'juvenile-v2-whole.jpg')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'ELBIO-T008-V01-r2.blend'),compress=True);bpy.ops.render.render(write_still=True)
