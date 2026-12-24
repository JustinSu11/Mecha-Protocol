import sys; sys.path.insert(0,'/tmp/w/act/moon')
from lib import *
import time
t=time.time()
V,Q = cube_sphere(); print('verts',len(V),'quads',len(Q),time.time()-t)
h,alb = terrain(V); print('terrain',time.time()-t, h.min(), h.max())
# cavity: difference from neighbourhood mean, two scales
E = np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]])
deg = np.bincount(E[:,0],minlength=len(V))+np.bincount(E[:,1],minlength=len(V))
def blur(x,it):
    for _ in range(it):
        x = (np.bincount(E[:,0],x[E[:,1]],len(V))+np.bincount(E[:,1],x[E[:,0]],len(V)))/deg
    return x
b1 = blur(h,3); b2 = blur(b1,14)
cav = np.clip((h-b1)/0.0006,-1,1)*0.5 + np.clip((h-b2)/0.004,-1,1)
import lib
H = np.zeros((6,lib.N+1,lib.N+1),np.float32)
H[:5] = np.where(lib.GRID>=0, h[lib.GRID], 0)
print('hmap',time.time()-t)
lab,dist = cells(V); print('cells',time.time()-t, np.bincount(lab,minlength=16))
np.savez('/tmp/w/act/moon/base.npz',V=V,Q=Q,h=h,alb=alb.astype(np.float32),cav=cav.astype(np.float32),lab=lab,dist=dist,H=H)
