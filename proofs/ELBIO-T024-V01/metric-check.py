"""Reopen the actual Blender file. Measure principal span using two furthest mesh vertices, not nominal parameters."""
import bpy,bmesh,numpy as np,json,pathlib
from collections import Counter
D=pathlib.Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(D/'ELBIO-T024-V01.blend'));J=json.loads((D/'organ-manifest.json').read_text());C=next(c for c in bpy.data.collections if c.get('asset_id')==J['asset_id'])
rows={};sizes={};checks=0;toe=[]
def ok(condition):
 global checks
 assert condition;checks+=1
def measure(p):
 # longest vertex-to-vertex chord, comparable approximate proxy not a curved surface geodesic
 return float(np.sqrt(((p[:,None,:]-p[None,:,:])**2).sum(axis=2).max())*1000)
for o in C.all_objects:
 bm=bmesh.new();bm.from_mesh(o.data);remain=set(bm.verts);records=[]
 while remain:
  start=remain.pop();todo=[start];verts=[]
  while todo:
   v=todo.pop();verts.append(v)
   for e in v.link_edges:
    q=e.other_vert(v)
    if q in remain:remain.remove(q);todo.append(q)
  faces={f for v in verts for f in v.link_faces};roles={int(o.data.materials[f.material_index]['TexMat_role']) for f in faces};ok(len(roles)==1);role=roles.pop()
  p=np.array([v.co[:] for v in verts],dtype=np.float64);records.append([len(verts),role,measure(p)])
 bm.free();rows[o.name]=records
Ls=[];lates=[];terms=[]
for l in J['leaves']:
 r=rows[l['object']];leaves=[v[2] for v in r if v[1]==72];ok(len(leaves)==3)
 for L in leaves:ok(3<L<12);Ls.append(L)
 stalk=sorted(v[2] for v in r if v[1]==71);ok(len(stalk)==3 and max(stalk[:2])<1 and 1<stalk[2]<3)
 lates+=stalk[:2];terms.append(stalk[2]);ok(sum(v[1]==73 for v in r)==29)
F=[];stemc=[];spent=0
for h in J['heads']:
 r=rows[h['object']];n=h['flowers'];ok(5<=n<=25);sr=77 if h['spent'] else 75;wr=77 if h['spent'] else 76
 # shell grids: standards (11*7*2 verts), wings (8*5*2), keel halves (7*4*2), teeth (5*3*2)
 banners=[v[2] for v in r if v[:2]==[154,sr]];ok(len(banners)==n);F+=banners
 ok(sum(v[:2]==[80,wr] for v in r)==2*n);ok(sum(v[:2]==[56,wr] for v in r)==2*n)
 tooth=sorted(v[2] for v in r if v[:2]==[30,74]);ok(len(tooth)==5*n)
 ok(max(tooth[:2*n])<min(tooth[2*n:]));toe+=tooth
 ok(9<h['peduncle_arc_mm']<26);stemc.append(h['peduncle_arc_mm']);spent+=int(h['spent'])
ok(len(J['shoots'])==4 and len(Ls)==66 and len(F)==98 and len(rows[J['root']['object']])==43)
M={'asset_id':J['asset_id'],'source':'independent fresh read of final blend; per-component topology and vertex coordinates, plus manifest for peduncle arc only','mesh_assertions':checks,'counts':{'shoots':4,'compound_leaves':len(Ls)//3,'blades':len(Ls),'heads':len(J['heads']),'spent_heads':spent,'florets':len(F),'banner_petals':len(F),'wing_petals':2*len(F),'keel_halves':2*len(F),'calyx_teeth':len(toe),'root_components':43},'ranges_mm':{'blade_chord':[min(Ls),max(Ls)],'lateral_petiolule_including_radius':[min(lates),max(lates)],'terminal_petiolule_including_radius':[min(terms),max(terms)],'banner_chord_excluding_basal_portion':[min(F),max(F)],'calyx_teeth_chord':[min(toe),max(toe)],'peduncle_arc_manifest':[min(stemc),max(stemc)]},'limits':'Flower whole-corolla base-to-tip nominal 2.65–3.64 mm; banner chord excludes basal overlap. No tissue measurement, collection-level extent or photographic fit certification.'}
(D/'metric-check.json').write_text(json.dumps(M,indent=2));print(json.dumps(M))
