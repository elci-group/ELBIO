exec(open('recover_tree_v1.py').read().split('bins=np.full')[0])
# Use the actual predecessor graph, not centroid chords. Iteratively add
# longest uncovered path candidates; retain source voxel support for every segment.
chosen={root}; paths=[]
nearest=np.linalg.norm(v-v[root],axis=1)
for _ in range(1400):
 score=np.where(valid & (nearest>.24),nearest*(1+.02*dist),-1)
 score[~np.isfinite(score)]=-1
 i=int(np.argmax(score))
 if score[i]<=0:break
 path=[]
 while i not in chosen and i>=0:
  path.append(i);i=int(pred[i])
 if i<0 or not path:break
 path.append(i)
 path=path[::-1]
 # preserve actual waypoint geometry. Reject paths with poor sampling only via fixed adjacency.
 chosen.update(path);paths.append(path)
 d,_=cKDTree(v[path]).query(v)
 nearest=np.minimum(nearest,d)
print('paths',len(paths),'chosen',len(chosen),'coverage',np.quantile(nearest[valid],[.5,.9,.95,.99]))
ids=sorted(chosen);mapping={i:j for j,i in enumerate(ids)}
nodes=[dict(p=v[i].tolist(),source_voxel=int(i),support=int(n[i]),par=mapping.get(int(pred[i]),-1),d=float(dist[i])) for i in ids]
# subtree leaf/occupied mass approximate via nearest chosen vertex assignment to scan points
d,ind=cKDTree(v[ids]).query(v[valid]); support=np.bincount(ind,weights=n[valid],minlength=len(ids))
mass=support.copy()
for k in sorted(range(len(ids)),key=lambda j:nodes[j]['d'],reverse=True):
 par=nodes[k]['par']
 if par>=0:mass[par]+=mass[k]
edges=[]
rroot=.2075
for k,no in enumerate(nodes):
 a=no['par']
 if a<0:continue
 r1=max(.003,rroot*(mass[k]/mass[mapping[root]])**.5)
 rp=max(.004,min(rroot*(mass[a]/mass[mapping[root]])**.5,1.15*r1))
 edges.append([a,k,rp,r1,float(np.linalg.norm(v[ids[k]]-v[ids[a]]))])
nodes.append(dict(p=[0,0,0],source_voxel=-1,support=0,par=-1,d=-1))
edges.insert(0,[len(nodes)-1,mapping[root],.24,rroot,float(np.linalg.norm(v[root]))])
# sample axis points at 0.025m. Reject vague chords entirely, separate material radius assumptions.
ss=[];rr=[]
for a,b,r0,r1,length in edges:
 A=np.asarray(nodes[a]['p']);B=np.asarray(nodes[b]['p'])
 t=np.linspace(0,1,max(2,int(np.ceil(length/.025))+1))
 ss.extend(A+(B-A)*t[:,None]);rr.extend(r0+(r1-r0)*t)
T=cKDTree(ss);rr=np.array(rr)
def check(q):
 d,i=T.query(q);err=np.abs(d-rr[i])
 return dict(count=len(q),axis_nn_quantiles_m=np.quantile(d,[.5,.9,.95,.99]).tolist(),surface_proxy_quantiles_m=np.quantile(err,[.5,.9,.95,.99]).tolist(),fraction_within_20cm=float(np.mean(err<.2)))
qa=dict(source_points=len(p),holdout_points=len(hold),reachable_voxels=int(valid.sum()),total_voxels=len(v),connected_source_points=int(n[valid].sum()),nodes=len(nodes),edges=len(edges),paths=len(paths),total_axis_length_m=sum(e[4] for e in edges),longest_link_m=max(e[4] for e in edges),source=check(p),holdout=check(hold),radius_method='pipe proxy from observed nearest support; DBH 41.5cm nominal; not measured branch radii',source_origin=origin.tolist())
json.dump(dict(nodes=nodes,edges=edges,paths=[[mapping[i] for i in path] for path in paths],qa=qa),open('scaffold.json','w'),indent=2)
print(json.dumps(qa,indent=2))
