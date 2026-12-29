"""Scan-driven winter branch scaffold; holes/unobserved geometry remain inferred."""
import numpy as np, json, glob, laspy
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
origin=np.array(json.load(open('tree.json'))['properties']['measurements'][-1]['position_xyz'])
p=laspy.read(glob.glob('*2019-12-04*')[0]).xyz-origin
hold=laspy.read(glob.glob('*2020-03-27*')[0]).xyz-origin
# Keep basal stem only within .40m for lowest 0.5m; no survey ground patch.
p=p[(p[:,2]>.48)|((p[:,2]>-.12)&(np.linalg.norm(p[:,:2],axis=1)<.4))]
hold=hold[(hold[:,2]>.48)|((hold[:,2]>-.12)&(np.linalg.norm(hold[:,:2],axis=1)<.4))]
s=.13
_,idx,inv,n=np.unique(np.floor(p/s).astype(int),axis=0,return_index=True,return_inverse=True,return_counts=True)
v=np.column_stack([np.bincount(inv,weights=p[:,i])/n for i in range(3)])
tree=cKDTree(v); root=int(np.argmin(np.linalg.norm(v,axis=1)))
pairs=tree.query_pairs(.31,output_type='ndarray')
a,b=pairs.T;w=np.linalg.norm(v[a]-v[b],axis=1)
# density-weighted graph: dense wood candidates preferred mildly, avoid artificially expensive sparse crowns
g=coo_matrix((np.r_[w,w],(np.r_[a,b],np.r_[b,a])),shape=(len(v),len(v))).tocsr()
dist,pred=dijkstra(g,indices=root,return_predecessors=True)
valid=np.isfinite(dist); print('root',v[root],'reachable',int(valid.sum()),len(v),'points',int(n[valid].sum()),len(p))
bins=np.full(len(v),-1,dtype=int);bins[valid]=np.floor(dist[valid]/.36).astype(int)
nodes=[];group=np.full(len(v),-1,dtype=int)
for bi in range(bins.max()+1):
 ids=np.flatnonzero(bins==bi)
 if len(ids)==0:continue
 nc,lab=connected_components(g[ids][:,ids],directed=False)
 for k in range(nc):
  sel=ids[lab==k]; weight=n[sel]
  pos=np.average(v[sel],weights=weight,axis=0)
  group[sel]=len(nodes)
  nodes.append(dict(bin=bi,p=pos.tolist(),support=int(weight.sum()),voxels=len(sel),par=-1))
rootgroup=group[root]
# choose parent based on previous-node predecessor crossings; if components span several bins, actual predecessor chain.
from collections import Counter
for i,node in enumerate(nodes):
 if i==rootgroup:continue
 sel=np.flatnonzero(group==i)
 candidates=Counter()
 for j in sel:
  k=pred[j]
  if k>=0 and group[k]!=i and group[k]>=0 and nodes[group[k]]['bin']<node['bin']:
   candidates[int(group[k])]+=int(n[j])
 if candidates:node['par']=candidates.most_common(1)[0][0]
# collect supported terminals and retain ancestry, remove miniature spur fragments
children=[[] for _ in nodes]
for i,no in enumerate(nodes):
 if no['par']>=0:children[no['par']].append(i)
for i in reversed(range(len(nodes))):
 nodes[i]['subsupport']=nodes[i]['support']+sum(nodes[j]['subsupport'] for j in children[i])
keep=[i for i,no in enumerate(nodes) if no['subsupport']>=10 and (i==rootgroup or no['par']>=0)]
kept=set(keep); edges=[]
for i in keep:
 a=nodes[i]['par']
 if a<0:continue
 assert a in kept
 d=float(np.linalg.norm(np.array(nodes[i]['p'])-nodes[a]['p']))
 if d<.01: continue
 # Lateral radii inferred using pipe-model 0.2075m DBH and descendant support.
 r0=.2075*(nodes[a]['subsupport']/nodes[rootgroup]['subsupport'])**.5
 r1=.2075*(nodes[i]['subsupport']/nodes[rootgroup]['subsupport'])**.5
 # parent branch split: child's area, flare only modestly at join.
 r0=max(.005,min(r0,r1*1.32));r1=max(.004,r1)
 edges.append([a,i,r0,r1,d])
# Ground connection to measured base, only a short extrapolated stem.
nodes.append(dict(bin=-1,p=[0,0,0],support=0,voxels=0,par=-1,subsupport=0))
rp=np.array(nodes[rootgroup]['p']);edges.insert(0,[len(nodes)-1,int(rootgroup),.245,.2075,float(np.linalg.norm(rp))])
print('nodes',len(nodes),'edges',len(edges),'total length',sum(e[4] for e in edges),'max unsupported inferred link',max(e[4] for e in edges))
# point-to-segment verification, distances include true holdout and closest points along mesh scaffold.
def check(q):
 e=np.array(edges); a=np.array([nodes[int(i)]['p'] for i in e[:,0]]);b=np.array([nodes[int(i)]['p'] for i in e[:,1]])
 # sample along edges at 0.04m (bounded nearest-center error); compare surface residual approximation
 ss=[];rr=[]
 for i in range(len(e)):
  t=np.linspace(0,1,max(2,int(np.ceil(e[i,4]/.04))+1))
  ss.extend(a[i]+(b[i]-a[i])*t[:,None]); rr.extend(e[i,2]+(e[i,3]-e[i,2])*t)
 d,i=cKDTree(ss).query(q);err=np.abs(d-np.array(rr)[i])
 return dict(count=len(q),axis_nn_quantiles_m=np.quantile(d,[.5,.9,.95,.99]).tolist(),surface_proxy_quantiles_m=np.quantile(err,[.5,.9,.95,.99]).tolist(),fraction_within_20cm=float(np.mean(err<.2)))
qa=dict(source_points=len(p),holdout_points=len(hold),reachable_voxels=int(valid.sum()),total_voxels=len(v),connected_source_points=int(n[valid].sum()),nodes=len(nodes),edges=len(edges),total_branch_length_m=sum(e[4] for e in edges),longest_link_m=max(e[4] for e in edges),source=check(p),holdout=check(hold),radius_method='inferred pipe proxy, field DBH 41.5cm; not measured individual branch radii',source_origin=origin.tolist())
json.dump(dict(nodes=nodes,edges=edges,qa=qa),open('scaffold.json','w'),indent=2)
print(json.dumps(qa,indent=2))
