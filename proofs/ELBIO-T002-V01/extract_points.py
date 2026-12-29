import laspy,numpy as np,glob,json
o=np.array(json.load(open('tree.json'))['properties']['measurements'][-1]['position_xyz'])
for f in glob.glob('*.laz'):
 np.save(f.replace('.laz','.npy'),laspy.read(f).xyz-o)
