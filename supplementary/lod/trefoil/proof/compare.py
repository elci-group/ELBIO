from pathlib import Path
import numpy as np,json,statistics as st
from PIL import Image
D=Path(__file__).resolve().parent
r=json.load(open(D/'native-results.json'));old=json.load(open(D/'prior-native-raw-hashes.json'))
for mode in ('0','1'): assert [r['0'][mode][0]['hashes'][p] for p in ['on','off']]==old[mode]
a=[json.load(open(D/f'lod{l}/audit.json')) for l in range(4)]
assert [x['closed_consistent_manifold_components'] for x in a]==[3028,3028,3028,814]
j=json.load(open(D/'lod0/organ-manifest.json'))
assert 3028-(8*123+10*123)==814
assert j['leaflets']==123 and j['margin_hairs']==1230 and j['veins']==1107
for l in range(4):
 assert len(json.load(open(D/f'lod{l}/lumen-check.json'))['three_genus_one_components'])==3
 assert (D/f'lod{l}/organ-manifest.json').read_bytes()==(D/'lod0/organ-manifest.json').read_bytes()
assert a[0]['blend_sha256']=='06df7729a535b512e9de847d84123ffed8add9b0631652d427d5280ae6113b1b'
out={'prior_raw_exact':True,'all_source_organ_manifests_exact':True,'far_geometry_omissions':{'secondary_veins':984,'margin_hairs':1230},'lods':[]}
for lod in range(4):
 x=a[lod]; q=dict(lod=lod,triangles=x['triangles'],triangle_reduction_pct=100*(1-x['triangles']/a[0]['triangles']),stream_reduction_pct=100*(1-x['native_gzip_bytes']/a[0]['native_gzip_bytes']),components=x['closed_consistent_manifold_components'],lumen_components=len(json.load(open(D/f'lod{lod}/lumen-check.json'))['three_genus_one_components']),aabb_max_delta_mm=float(np.max(np.abs(np.array([x['aabb_min_m'],x['aabb_max_m']])-np.array([a[0]['aabb_min_m'],a[0]['aabb_max_m']])))*1000),views={})
 for mode in range(3):
  ref=np.array(Image.open(D/f'lod0/{mode}-on.png'),np.int16);now=np.array(Image.open(D/f'lod{lod}/{mode}-on.png'),np.int16)
  bg=ref[0,0];f=(ref!=bg).any(2);g=(now!=bg).any(2);inter=(f&g).sum();union=(f|g).sum()
  assert f.sum()==r['0'][str(mode)][0]['metrics'][1]['visible'] and g.sum()==r[str(lod)][str(mode)][0]['metrics'][1]['visible']
  errs=np.abs((ref-now)[f|g]);q['views'][str(mode)]=dict(mask_iou=float(inter/union),union_pixels=int(union),rgb_mae=float(errs.mean()),rgb_p95=float(np.percentile(errs,95)),baseline_on_ms_median=st.median(x['metrics'][1]['ms'] for x in r['0'][str(mode)]),on_ms_median=st.median(x['metrics'][1]['ms'] for x in r[str(lod)][str(mode)]),on_pixels_changed_by_texmat=r[str(lod)][str(mode)][0]['metrics'][1]['changed'],on_texmat_samples=r[str(lod)][str(mode)][0]['metrics'][1]['samples'])
 out['lods'].append(q)
(D/'comparison.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
