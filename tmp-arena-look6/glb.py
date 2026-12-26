import json, struct, glob, os, hashlib
import numpy as np
T={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(path):
    d=open(path,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); b=d[28+n:]
    def get(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k=N[a['type']]
        return np.frombuffer(b,T[a['componentType']],a['count']*k,o).reshape(-1,k)
    for node in j['nodes']:
        m=j['meshes'][node['mesh']]
        assert len(m['primitives'])==1 and not any(k in node for k in ('translation','rotation','scale','matrix')),(path,node)
        p=m['primitives'][0]; A=p['attributes']; uv=get(A['TEXCOORD_0']).astype(float).copy(); uv[:,1]=1-uv[:,1]
        yield node['name'].rsplit('.',1)[0] if node['name'][-4:-3]=='.' else node['name'], get(A['POSITION']), get(A['NORMAL']), uv, get(p['indices']).reshape(-1,3)
def every(folder):
    r={}
    for f in sorted(glob.glob(folder+'/map/*/*.glb')):
        for name,*shape in read(f): assert name not in r,name; r[name]=shape
    return r
def key(shape):
    p,n,u,t=shape; c=np.round(np.c_[p[t.reshape(-1)],n[t.reshape(-1)],u[t.reshape(-1)]],2)+0.0
    c=c.reshape(-1,3,8); m=c.sum((1,2)); return hashlib.sha1(np.round(np.sort(m),1).tobytes()+str(len(t)).encode()).hexdigest()
