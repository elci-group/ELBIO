import json
m=json.load(open('organ-manifest.json'));n=0
for s in m['shoots']:assert .5<s['height_m']<2 and s['four_angled'] and s['sex']=='pistillate';n+=3
for l in m['leaves']:
 assert .05<=l['length_m']<=.15 and .025<=l['width_m']<=.06 and 15<=l['teeth_per_side']<=21 and .025<=l['petiole_m']<=.04 and l['basal_shape']=='cordate' and l['vein_pairs']==5;n+=6
for a in m['nodes']:assert a['opposite_leaf_count']==2;n+=1
for p in m['panicles']:assert .03<p['span_m']<.10;n+=1
for f in m['flowers']:assert .0012<=f['outer_tepal_m']<=.0015 and 2*f['outer_tepal_m']-.0005<=f['inner_tepal_m']<=3*f['outer_tepal_m']+.0005 and f['tepal_count']==4 and f['sex']=='pistillate';n+=4
print('biometric checks',n)
json.dump({'checks':n,'scope':'nominal authored organ dimensions from WFO/FNA, not independent specimen measurements','leaf_length_range_m':[min(x['length_m']for x in m['leaves']),max(x['length_m']for x in m['leaves'])], 'leaf_width_range_m':[min(x['width_m']for x in m['leaves']),max(x['width_m']for x in m['leaves'])],'source':'WFO Urtica dioica'},open('metric-check.json','w'),indent=2)
