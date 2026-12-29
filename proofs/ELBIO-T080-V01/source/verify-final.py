import bpy,numpy as np,sys,os,json,hashlib
slot=sys.argv[sys.argv.index('--')+1];D=os.path.dirname(os.path.abspath(__file__));out=f'{D}/{slot}';qa=json.load(open(f'{out}/final-qa.json'))
objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(objs)==1;obj=objs[0];mesh=obj.data;assert len(mesh.polygons)==qa['editable_faces']==260000
r=np.empty(len(mesh.polygons),np.int32);p=np.empty_like(r);m=np.empty_like(r);mesh.attributes['TexMatRole'].data.foreach_get('value',r);mesh.attributes['TexMatPage'].data.foreach_get('value',p);mesh.polygons.foreach_get('material_index',m)
assert np.all(r+74==p);assert np.array_equal(np.array([int(a['native_isolated_page']) for a in mesh.materials])[m],p);assert np.array_equal(np.array([int(a['texmat_semantic']) for a in mesh.materials])[m],r)
co=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',co);uv=np.empty(len(mesh.uv_layers.active.data)*2,np.float32);mesh.uv_layers.active.data.foreach_get('uv',uv);tri=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',tri);assert len(tri)==len(mesh.polygons)*3 and np.isfinite(co).all() and np.isfinite(uv).all()
imgs={}
for mat in mesh.materials:
 n=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image);im=n.image;assert im.packed_file is not None;imgs[im.name]={'size':list(im.size),'packed_bytes':im.packed_file.size}
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');assert len(arm.data.bones)==qa['rig_bones']==8;assert arm.animation_data.action is None;assert any(a.type=='ARMATURE' and a.object==arm for a in obj.modifiers);assert bpy.data.actions.get('Indicative aquatic axial cycle').use_fake_user
weight_error=max(abs(1-sum(g.weight for g in v.groups)) for v in mesh.vertices);assert weight_error<1e-5
p.astype(np.uint8).tofile(f'{out}/face-pages.u8');r.astype(np.uint8).tofile(f'{out}/face-roles.u8');
hasharray=lambda a:hashlib.sha256(a.tobytes()).hexdigest();verified={'actual_saved_file_reopened':True,'vertices':len(mesh.vertices),'faces':len(mesh.polygons),'triangles':len(tri)//3,'finite_uv_loops':len(uv)//2,'role_page_material_exact':True,'vertex_coordinate_sha256_float32':hasharray(co),'tri_index_sha256_int32':hasharray(tri),'uv_loop_sha256_float32':hasharray(uv),'face_pages_sha256_u8':hasharray(p.astype(np.uint8)),'face_roles_sha256_u8':hasharray(r.astype(np.uint8)),'packed_actual_atlases':imgs,'weight_error_max':weight_error,'armature_bones':len(arm.data.bones),'rest_action_disabled_preserved':True,'action_available_for_opt_in':True,'face_page_order_contract':'one uint8 for each saved Blender mesh polygon, existing polygon sequence; not an engine-loaded bank'}
open(f'{out}/saved-file-verification.json','w').write(json.dumps(verified,indent=2));print(json.dumps(verified),flush=True)
