# clouds.py <size> <name> <eye height> <cover> <hole x> <hole z> <hole radius>: the six sides of a moonlit sky.
import numpy as np,cv2,subprocess,sys,time
from scipy.spatial import cKDTree
N=int(sys.argv[1]); name=sys.argv[2]; eye,cov,hx,hz,hr=sys.argv[3:8]; V=128; O='/tmp/w/paint/'
def fbm(p,seed):
    g=np.random.default_rng(seed); k=np.fft.rfftn(g.standard_normal((V,V,V)),axes=(0,1,2)); f=np.fft.fftfreq(V)*V; r=np.sqrt(f[:,None,None]**2+f[None,:,None]**2+(np.fft.rfftfreq(V)*V)[None,None]**2); r[0,0,0]=1; k*=r**-p*(r>1.5); k[0,0,0]=0; n=np.fft.irfftn(k,(V,V,V),axes=(0,1,2)); return n/n.std()
def worley(n,seed):
    g=np.random.default_rng(seed); p=g.random((n,3)); t=cKDTree(p,boxsize=1.0); u=(np.arange(V)+.5)/V; q=np.stack(np.meshgrid(u,u,u,indexing='ij'),-1).reshape(-1,3); d,_=t.query(q,workers=-1); d=d.reshape(V,V,V); return 1-np.clip(d/(d.mean()*2.1),0,1)
import os
if not os.path.exists(O+'va.bin'):
    a=np.clip(.5+.20*fbm(2.3,1),0,1)*.5+worley(260,2)*.33+worley(1900,3)*.17; a=(a-a.min())/(a.max()-a.min()); 
    r=np.argsort(np.argsort(a.ravel()[::97])); lo,hi=np.percentile(a,[2,98]); a=np.clip((a-lo)/(hi-lo),0,1); a.astype(np.float32).tofile(O+'va.bin')
    b=np.clip(.5+.2*fbm(1.9,5),0,1)*.35+worley(900,6)*.4+worley(7000,7)*.25; lo,hi=np.percentile(b,[2,98]); np.clip((b-lo)/(hi-lo),0,1).astype(np.float32).tofile(O+'vb.bin')
moon=np.array([.42,.52,-1.]); moon/=np.linalg.norm(moon)
u=(np.arange(N)+.5)/N*2-1; X,Y=np.meshgrid(u,-u); I=np.ones_like(X)
S=[('Ft',X,Y,-I),('Bk',-X,Y,I),('Rt',I,Y,X),('Lf',-I,Y,-X),('Up',X,I,Y),('Dn',X,-I,-Y)]
C=lambda *c:np.array(c,np.float32)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
t=time.time(); view={}
for i,(s,x,y,z) in enumerate(S):
    subprocess.check_call([O+'clouds',str(N),str(i),eye,cov,*map(str,moon),hx,hz,hr,O+'va.bin',O+'vb.bin',O+'c.raw'])
    r=np.fromfile(O+'c.raw',np.float32).reshape(N,N,4); d=np.stack([x,y,z],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); mu=d@moon; h=np.clip(d[...,1],-1,1); e=lambda a:a[...,None]
    sky=C(.006,.014,.046)*e(1-sm(0,.9,h))*1.2+C(.002,.004,.016)
    hor=np.exp(-np.abs(h)/.13); warm=np.clip(.5+.5*(d@np.array([-.75,0,-.66])),0,1)**2
    haze=C(.014,.030,.075)*e(hor)+C(.150,.045,.036)*e(hor*warm)*.45; sky=sky+haze
    g=np.random.default_rng(50+i); px=np.zeros((N,N,3),np.float32); n=int(2600*(N/1024)**2); X0,Y0=g.integers(2,N-2,(2,n)); m=np.minimum(g.pareto(1.7,n)*.05+.03,1.6); hu=g.random(n)[:,None]; px[Y0,X0]=np.where(hu<.2,C(1,.82,.62),np.where(hu<.7,C(.72,.84,1),C(1,1,1)))*m[:,None]
    stars=cv2.GaussianBlur(px,(0,0),.8*N/1024)*2.2+cv2.GaussianBlur(np.maximum(px-.4,0),(0,0),3*N/1024)*8; sky=sky+stars*e(sm(.02,.25,h))
    a=np.arccos(np.clip(mu,-1,1)); disc=sm(.0275,.0262,a); lim=np.sqrt(np.clip(1-(a/.027)**2,0,1))
    crater=.80+.20*np.clip(cv2.GaussianBlur(g.standard_normal((N,N)).astype(np.float32),(0,0),6*N/1024)*9,-1,1)
    moonL=C(.90,.95,1.)*e(disc*(.75+.25*lim)*crater*1.35); halo=C(.42,.58,.95)*e(.55*np.exp(-a/.045)+.16*np.exp(-a/.20)+.05*np.exp(-a/.6))
    T=r[...,2:3]; sky=sky*(1-e(disc)*.95)+halo
    L=np.maximum(r[...,0:1]-.045,0)**1.45; L=L/(1+.95*L); cl=C(.52,.70,1.05)*L*1.9+(C(.007,.014,.042)+C(.030,.010,.016)*e(warm))*r[...,1:2]*1.1+halo*.30*(1-T)*L*2.2+haze*r[...,3:4]*.8
    col=sky*T+moonL*T**1.5+cl
    col=1-np.exp(-col*1.35); p=np.where(col<.0031308,col*12.92,1.055*np.maximum(col,1e-6)**(1/2.4)-.055)
    o=np.clip(p*255+g.random((N,N,1))-.5,0,255).round().astype(np.uint8); view[s]=o
    P={'Lf':('Rt',0),'Rt':('Lf',0),'Up':('Up',1),'Dn':('Dn',-1)}.get(s,(s,0)); cv2.imwrite(f'{O}out/{name}-{P[0]}.png',np.rot90(o,P[1])[...,::-1])
print('painted in',round(time.time()-t,1))
Zr=np.zeros_like(view['Ft']); w=np.vstack([np.hstack([Zr,view['Up'],Zr,Zr]),np.hstack([view[k] for k in ['Lf','Ft','Rt','Bk']]),np.hstack([Zr,view['Dn'],Zr,Zr])]); w=cv2.resize(w,(1920,1440),interpolation=cv2.INTER_AREA); cv2.imwrite(f'/tmp/w/{name}.jpg',w[...,::-1],[1,90])
