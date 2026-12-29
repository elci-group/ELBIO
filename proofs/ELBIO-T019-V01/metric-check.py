import json,math
a=json.load(open('organ-manifest.json'));checks=0;summary={}
def check(name,values,lo,hi):
 global checks
 v=list(values);assert v and all(lo-1e-8<=x<=hi+1e-8 for x in v),(name,min(v),max(v));checks+=len(v);summary[name]={'n':len(v),'min':min(v),'max':max(v),'source_range':[lo,hi]}
# Individual culm stems plus heads: whole plant morphology from NZ Flora 0.35–1.10 m.
check('leaf_authoring_nominal_length_m',[x['blade_length_m'] for x in a['leaves']],.045,.15)
check('leaf_nominal_width_m',[x['width_m'] for x in a['leaves']],.003,.010)
check('ligule_nominal_length_m',[x['ligule_m'] for x in a['leaves']],.001,.003)
check('panicle_axis_centerline_m',[x['axis_length_m'] for x in a['heads']],.04,.18)
check('panicle_authoring_target_width_m',[x['width_target_m'] for x in a['heads']],.015,.07)
check('spikelet_nominal_m',[x['spikelet_nominal_m'] for x in a['spikelets']],.0038,.0055)
check('lower_glume_nominal_m',[x['lower_glume_m'] for x in a['spikelets']],.0037,.0052)
check('upper_glume_nominal_m',[x['upper_glume_m'] for x in a['spikelets']],.004,.0055)
check('lower_lemma_nominal_m',[x['florets'][0]['lemma_m'] for x in a['spikelets']],.002,.0027)
check('upper_lemma_nominal_m',[x['florets'][1]['lemma_m'] for x in a['spikelets']],.0019,.0027)
check('upper_awn_arc_m',[x['florets'][1]['awn_m'] for x in a['spikelets']],.0014,.0028)
for h in a['spikelets']:
 assert len(h['florets'])==2 and h['florets'][0]['awn_m']==0 and h['florets'][1]['awn_m']>0 and h['lower_glume_m']<h['upper_glume_m'];checks+=4
assert a['spikelet_count']==460 and a['florets']==920 and a['upper_hooks']==460
print('authoring checks',checks)
json.dump({'checks':checks,'summary':summary,'scope':'Authoring nominal lengths and generated centerline arcs, source Flora of NZ and Kew/VicFlora descriptions; no specimen scale inferred. Fresh actual master geometry and head extent audit separate.'},open('metric-check.json','w'),indent=2)
