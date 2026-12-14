# Parse the Assimp-exported COLLADA DualSense into numpy arrays per material, split into connected pieces.
import numpy as np,pickle
from lxml import etree
ns={'c':'http://www.collada.org/2005/11/COLLADASchema'}
t=etree.parse('source/model/model.dae')
def floats(src):return np.array(src.find('.//c:float_array',ns).text.split(),dtype=np.float32)
node=t.find('.//c:visual_scene/c:node',ns);M=np.array(node.find('c:matrix',ns).text.split(),dtype=np.float64).reshape(4,4)
geos={}
for g in t.findall('.//c:geometry',ns):
    m=g.find('c:mesh',ns);srcs={s.get('id'):s for s in m.findall('c:source',ns)}
    vtx=m.find('c:vertices',ns);vsrc=vtx.find('c:input[@semantic="POSITION"]',ns).get('source')[1:]
    pl=m.find('c:polylist',ns);vc=np.array(pl.find('c:vcount',ns).text.split(),dtype=np.int32)
    p=np.array(pl.find('c:p',ns).text.split(),dtype=np.int64);inputs=pl.findall('c:input',ns);stride=max(int(i.get('offset')) for i in inputs)+1
    data={}
    for i in inputs:
        sem=i.get('semantic');off=int(i.get('offset'));sid=i.get('source')[1:]
        arr=floats(srcs[vsrc if sem=='VERTEX' else sid]);dim=3 if sem in('VERTEX','NORMAL') else int(srcs[sid].find('.//c:accessor',ns).get('stride'))
        data[sem if sem!='TEXCOORD' or 'TEXCOORD' not in data else sem+'1']=(arr.reshape(-1,dim),p[off::stride])
    assert (vc==3).all(),set(vc)
    pos,pi=data['VERTEX'];nrm,ni=data['NORMAL'];uv,ti=data['TEXCOORD']
    P=pos[pi];N=nrm[ni];T=uv[ti][:,:2]
    # weld identical corners into an indexed mesh
    key=np.concatenate([P,N,T],1);u,inv=np.unique(key.round(6),axis=0,return_inverse=True)
    geos[g.get('id')]=dict(pos=u[:,:3].astype(np.float32),nrm=u[:,3:6].astype(np.float32),uv=u[:,6:8].astype(np.float32),idx=inv.reshape(-1).astype(np.uint32),posidx=pi.reshape(-1,3))
    print(g.get('id'),'tris',len(vc),'verts',len(u))
pickle.dump((M,geos),open('geos.pkl','wb'))
print('root matrix\n',M.round(3))
