# Two sheets of four moments of the blast, and one small sheet with the heat of all eight.
import numpy as np,cv2
O='/tmp/w/paint/out/'; g=np.random.default_rng(5); F=[np.fromfile(f'blast{i}.raw',np.float32).reshape(3,512,512) for i in range(8)]
b=np.ones((512,512),np.float32); e=np.clip(np.minimum(np.arange(512),511-np.arange(512))/10,0,1); b*=e[None]*e[:,None]
def out(n,L,A): cv2.imwrite(O+n+'.png',np.clip(np.dstack([L*255]*3+[A*255+g.random(A.shape)-.5]),0,255).round().astype(np.uint8))
for s in range(2):
    L=np.vstack([np.hstack([F[s*4+r*2+c][0] for c in range(2)]) for r in range(2)]); A=np.vstack([np.hstack([F[s*4+r*2+c][1]*b for c in range(2)]) for r in range(2)])
    # The light goes on past the edge, so no dark line shows there.
    w=cv2.GaussianBlur(A,(0,0),4)+1e-4; Lb=cv2.GaussianBlur(np.clip(L,0,1)*A,(0,0),4)/w; L=np.where(A>.02,L,Lb); out(f'blast{s+1}',np.clip(L,0,1),A)
H=np.vstack([np.hstack([cv2.resize(cv2.GaussianBlur(F[r*4+c][2]*b,(0,0),1.2),(256,256),interpolation=cv2.INTER_AREA) for c in range(4)]) for r in range(2)]); out('heat',np.ones_like(H),H)
# Rays of light behind the part: long and short ones, uneven, soft at both ends.
N=1024; X,Y=np.meshgrid((np.arange(N)+.5)/N*2-1,(np.arange(N)+.5)/N*2-1); R=np.hypot(X,Y); T=(np.arctan2(Y,X)/np.pi+1)/2
def ring(n,p,seed):
    q=np.random.default_rng(seed); k=np.fft.rfft(q.standard_normal(n)); f=np.arange(len(k)); f[0]=1; k=k*(1/(1+(f/p)**2.2)); k[0]=0; v=np.fft.irfft(k,n); return v/v.std()
a1,a2,a3=ring(4096,26,1),ring(4096,90,2),ring(4096,7,3); idx=(T*4095).astype(int)
ray=np.clip(.25+.55*a1[idx]+.28*a2[idx]+.35*a3[idx],0,2.2); ln=np.clip(.55+.16*a1[idx]+.14*a3[idx],.25,.95)
a=ray*np.exp(-(R/ln)**2.2)*np.clip((R-.02)/.16,0,1)**.8*.62; a*=np.clip((1-R)/.2,0,1); out('rays',np.ones_like(a),cv2.GaussianBlur(a,(0,0),1.0))
v=np.array([70,60,235.]); r=np.array(a[...,None]*v+(1-a[...,None])*np.array([50,28,18.])); cv2.imwrite('/tmp/w/rays.jpg',cv2.resize(np.clip(r,0,255).astype(np.uint8),(600,600)))
