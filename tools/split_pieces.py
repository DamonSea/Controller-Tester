# Step 2: split each mesh into connected pieces (each button, stick and trigger is its own piece) and list them by position.
# The piece ids it prints are what build_glb.py's PARTS table refers to. Run from the folder holding geos.pkl.
import numpy as np,pickle
M,geos=pickle.load(open('geos.pkl','rb'))
comps={}
for gid,g in geos.items():
    P=g['pos'];_,pid=np.unique(P.round(4),axis=0,return_inverse=True);pid=pid.reshape(-1)
    tri=pid[g['idx'].reshape(-1,3)];par=np.arange(pid.max()+1)
    def find(a):
        r=a
        while par[r]!=r:r=par[r]
        while par[a]!=r:par[a],a=r,par[a]
        return r
    for a,b,c in tri:
        ra=find(a);par[find(b)]=ra;par[find(c)]=ra
    tcomp=np.array([find(i) for i in range(len(par))])[tri[:,0]];comps[gid]=tcomp
    labs,cnt=np.unique(tcomp,return_counts=True)
    print(gid,'pieces',len(labs))
    for k in np.argsort(-cnt):
        v=np.unique(g['idx'].reshape(-1,3)[tcomp==labs[k]]);pp=P[v]
        print(f'  piece {labs[k]:6d} tris {cnt[k]:6d} center {((pp.min(0)+pp.max(0))/2).round(2)} size {(pp.max(0)-pp.min(0)).round(2)}')
pickle.dump(comps,open('comps.pkl','wb'))
