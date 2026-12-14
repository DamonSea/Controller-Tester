# Minimal GLB reader + point-splat preview (texture colour, simple lighting) to sanity-check the conversion.
import json,struct,io,numpy as np,colorsys
from PIL import Image
d=open('dualsense.glb','rb').read();jl=struct.unpack('<I',d[12:16])[0];G=json.loads(d[20:20+jl]);B=d[20+jl+8:]
def acc(i):
    a=G['accessors'][i];v=G['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    dt={5126:np.float32,5123:np.uint16,5125:np.uint32}[a['componentType']]
    return np.frombuffer(B,dt,a['count']*n,v['byteOffset']).reshape(-1,n) if n>1 else np.frombuffer(B,dt,a['count'],v['byteOffset'])
imgs={}
def tex(ti):
    if ti not in imgs:
        v=G['bufferViews'][G['images'][G['textures'][ti]['source']]['bufferView']];imgs[ti]=np.asarray(Image.open(io.BytesIO(B[v['byteOffset']:v['byteOffset']+v['byteLength']])).convert('RGB'))
    return imgs[ti]
def render(path,rotx,roty,partcolors=False,W=900,H=640):
    pts=[];cols=[];nrms=[]
    names=[n['name'] for n in G['nodes'] if 'mesh' in n];hue={nm:i/len(names) for i,nm in enumerate(names)}
    for n in G['nodes']:
        if 'mesh' not in n:continue
        t=np.array(n['translation'])
        for p in G['meshes'][n['mesh']]['primitives']:
            P=acc(p['attributes']['POSITION'])+t;N=acc(p['attributes']['NORMAL']);UV=acc(p['attributes']['TEXCOORD_0'])
            if partcolors:
                c=np.array(colorsys.hsv_to_rgb(hue[n['name']],.8,1))*255 if n['name']!='body' else np.array([200,200,205]);C=np.tile(c,(len(P),1))
            else:
                T=tex(G['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']);h,w,_=T.shape
                C=T[np.clip((UV[:,1]*h).astype(int),0,h-1),np.clip((UV[:,0]*w).astype(int),0,w-1)].astype(float)
            pts.append(P);cols.append(C);nrms.append(N)
    P=np.concatenate(pts);C=np.concatenate(cols);N=np.concatenate(nrms)
    cx,sx,cy,sy=np.cos(rotx),np.sin(rotx),np.cos(roty),np.sin(roty)
    Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);R=Rx@Ry
    Q=P@R.T;Nn=N@R.T;L=np.array([.4,.6,.7]);L/=np.linalg.norm(L);sh=np.clip(Nn@L,0,1)*.65+.35
    s=380;X=(Q[:,0]*s+W/2).astype(int);Y=(-Q[:,1]*s+H/2).astype(int);Z=Q[:,2]
    img=np.full((H,W,3),18,np.uint8);zb=np.full((H,W),-9.0)
    order=np.argsort(Z)
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            x=X[order]+dx;y=Y[order]+dy;ok=(x>=0)&(x<W)&(y>=0)&(y<H);o=order[ok];x=x[ok];y=y[ok]
            img[y,x]=np.clip(C[o]*sh[o,None],0,255).astype(np.uint8)
    Image.fromarray(img).save(path)
render('front.png',0,0);render('angle.png',-.55,.6);render('parts.png',-.3,.25,True);render('side.png',0,1.35)
print('rendered')
