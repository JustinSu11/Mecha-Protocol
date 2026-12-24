# dawn.py <size> [out name]: the six sides of a dawn sky. Run with OMP_NUM_THREADS=2.
import numpy as np,cv2,subprocess,sys,time,os
from scipy.spatial import cKDTree
N=int(sys.argv[1]); M=N*3//2 if N>=1024 else N; name='dawn'; V=128; W='/tmp/w/act/sky/'; O='/tmp/w/paint/'
OUT=O+'out/' if N>=1024 else W+'small/'; os.makedirs(OUT,exist_ok=True)
def fbm(p,seed):
    g=np.random.default_rng(seed); k=np.fft.rfftn(g.standard_normal((V,V,V)),axes=(0,1,2)); f=np.fft.fftfreq(V)*V; r=np.sqrt(f[:,None,None]**2+f[None,:,None]**2+(np.fft.rfftfreq(V)*V)[None,None]**2); r[0,0,0]=1; k*=r**-p*(r>1.5); k[0,0,0]=0; n=np.fft.irfftn(k,(V,V,V),axes=(0,1,2)); return (n/n.std()).astype(np.float32)
def worley(n,seed):
    g=np.random.default_rng(seed); p=g.random((n,3)); t=cKDTree(p,boxsize=1.0); u=(np.arange(V)+.5)/V; q=np.stack(np.meshgrid(u,u,u,indexing='ij'),-1).reshape(-1,3); d,_=t.query(q,workers=2); d=d.reshape(V,V,V); d=d/(d.mean()*1.75); return np.sqrt(np.clip(1-d*d,0,1))  # round domes
if not os.path.exists(W+'va.bin'):
    np.clip(worley(230,2)*.9+.06*fbm(2.3,1),0,1).astype(np.float32).tofile(W+'va.bin')
    np.clip(worley(1400,6)*.9+.06*fbm(2.0,5),0,1).astype(np.float32).tofile(W+'vb.bin')
NA=fbm(2.1,21); NB=fbm(1.6,33)
def noise(vol,p):  # periodic trilinear lookup, p in tile units
    q=(p%1.0)*V; i=np.floor(q).astype(np.int32); f=(q-i).astype(np.float32); i&=V-1; j=(i+1)&(V-1); out=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                out=out+vol[(j if a else i)[...,0],(j if b else i)[...,1],(j if c else i)[...,2]]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return out
def nz(v): v=np.array(v,np.float32); return v/np.linalg.norm(v)
sun=nz([.42,.2305,-1]); card=nz([.10,.38,-1])
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
C=lambda *c:np.array(c,np.float32)/255
def ramp(x,stops):
    xs=[s[0] for s in stops]; return np.stack([np.interp(x,xs,[s[1][k]/255 for s in stops]) for k in range(3)],-1).astype(np.float32)
def mix(a,b,t): t=t[...,None]; return a+(b-a)*t
def screen(a,c,k): return 1-(1-a)*(1-c*np.clip(k,0,1)[...,None])
g=np.random.default_rng(7); SD=g.standard_normal((900,3)); SD/=np.linalg.norm(SD,axis=1,keepdims=True); SD=SD[SD[:,1]>.45]; SM=np.minimum(g.pareto(2.0,len(SD))*.22+.12,1.0); SC=g.random(len(SD))
def skycol(d):
    h=d[...,1]; hl=np.hypot(d[...,0],d[...,2])+1e-6; az=(d[...,0]*sun[0]+d[...,2]*sun[2])/hl/np.hypot(sun[0],sun[2])
    toward=sm(-.5,.95,az)
    hw=h+.018*noise(NA,d*1.3)
    front=ramp(hw,[(-1,(120,100,200)),(-.12,(255,160,150)),(0,(255,214,120)),(.045,(255,180,88)),(.10,(255,122,108)),(.17,(255,84,152)),(.245,(214,92,198)),(.33,(128,134,232)),(.43,(44,186,214)),(.56,(18,140,188)),(.72,(20,88,156)),(.86,(27,52,124)),(1,(30,30,96))])
    back =ramp(hw,[(-1,(110,100,190)),(-.12,(196,150,206)),(0,(255,182,168)),(.06,(247,148,184)),(.15,(196,138,222)),(.27,(108,150,232)),(.43,(34,166,208)),(.56,(16,130,184)),(.72,(20,86,154)),(.86,(27,52,124)),(1,(30,30,96))])
    col=mix(back,front,toward)
    # a low fire of gold where the sun is about to come up
    low=np.exp(-((h-.015)/.075)**2)*np.clip(az,0,1)**10
    col=screen(col,C(255,205,105),low*.85)
    a=np.arccos(np.clip(d@card,-1,1))
    col=screen(col,C(255,190,196),.40*np.exp(-(a/.36)**2)); col=screen(col,C(255,236,212),.45*np.exp(-(a/.15)**2))
    return col,toward,a
def cirrus(d,col):
    h=d[...,1]; q=d/(np.abs(h)[...,None]+.22)   # a flat high layer
    u=q[...,0]*.82+q[...,2]*.57; v=-q[...,0]*.57+q[...,2]*.82
    w=noise(NA,np.stack([u*.11,v*.11,u*0+.3],-1))
    n=noise(NB,np.stack([u*.055+w*.008,v*.42+w*.03,u*0+.7],-1)); n2=noise(NB,np.stack([u*.12,v*1.1+w*.07,u*0+.2],-1))
    patch=sm(-.1,1.3,noise(NA,np.stack([u*.13+.5,v*.17,u*0+.8],-1)))
    s=sm(.15,2.2,n+.45*n2)*patch*sm(.10,.30,h)*(1-sm(.8,.97,h))
    s=s*sm(.20,.45,np.arccos(np.clip(d@card,-1,1)))
    tint=ramp(h,[(0,(255,205,150)),(.2,(255,160,185)),(.34,(255,170,215)),(.48,(150,238,232)),(.7,(80,220,205)),(1,(120,130,240))])
    return mix(col,tint,s*.72)
def stars(d,col):
    a=1.6/1024
    fade=sm(.45,.75,d[...,1])
    if fade.max()<=0: return col
    acc=np.zeros(d.shape[:2],np.float32)
    for s,m in zip(SD,SM):
        c=d@s.astype(np.float32); sel=c>0.9999
        if not sel.any(): continue
        t2=2*(1-c[sel]); acc[sel]+=m*np.exp(-t2/(a*a))+m*m*.25*np.exp(-t2/(a*a*14))
    return screen(col,C(225,240,255),acc*fade)
u=(np.arange(M)+.5)/M*2-1; X,Y=np.meshgrid(u,-u); I=np.ones_like(X)
S=[('Ft',X,Y,-I),('Bk',-X,Y,I),('Rt',I,Y,X),('Lf',-I,Y,-X),('Up',X,I,Y),('Dn',X,-I,-Y)]
t0=time.time(); view={}; faces={}
for i,(s,x,y,z) in enumerate(S):
    subprocess.check_call([W+'clouds',str(M),str(i),W+'va.bin',W+'vb.bin',W+f'c{M}.raw'])
    r=np.fromfile(W+f'c{M}.raw',np.float32).reshape(M,M,6); d=np.stack([x,y,z],-1).astype(np.float32); d/=np.linalg.norm(d,axis=-1,keepdims=True)
    sky,toward,ac=skycol(d); h=d[...,1]; sky=stars(d,cirrus(d,sky))
    L,al,hh,hz,rim=[r[...,k] for k in range(5)]
    L=np.clip(L*(.97+.09*toward)+.05*noise(NA,d*2.1)*sm(0,.3,L),0,1)
    # light and shade as a painted ramp, so no tone turns grey
    warm=ramp(L,[(0,(66,60,164)),(.16,(94,80,188)),(.32,(150,98,204)),(.46,(230,112,176)),(.60,(255,146,140)),(.74,(255,188,150)),(.88,(255,224,188)),(1,(255,247,226))])
    cool=ramp(L,[(0,(60,66,160)),(.16,(80,88,184)),(.32,(118,108,208)),(.46,(174,124,208)),(.60,(232,146,186)),(.74,(255,180,170)),(.88,(255,214,196)),(1,(255,243,230))])
    cc=mix(cool,warm,toward)
    # tops pick up the blue of the sky in their shade, bellies the pink of the horizon
    cc=screen(cc,C(70,150,215),(1-sm(.1,.55,L))*sm(.45,1,hh)*.34)
    cc=screen(cc,C(255,110,150),(1-sm(.1,.6,L))*(1-sm(0,.5,hh))*toward*.22)
    # air: far cloud melts into the colour of the sky at the horizon
    hsky,_,_=skycol(np.stack([d[...,0],np.maximum(d[...,1],.0)*.6+.012,d[...,2]],-1)/np.linalg.norm(np.stack([d[...,0],np.maximum(d[...,1],.0)*.6+.012,d[...,2]],-1),axis=-1,keepdims=True).astype(np.float32))
    cc=mix(cc,hsky,np.clip(hz,0,1)*.88)
    near=np.exp(-(ac/.75)**2)
    cc=screen(cc,C(255,214,130),np.clip(rim*1.35,0,1)*(1-hz*.5))
    cc=screen(cc,C(255,190,185),near*.22)
    col=mix(sky,cc,al)
    # a thin bright mist where the cloud sea meets the sky, so the horizon is not a ruled line
    mist,_,_=skycol((d*C(255,0,255)+np.array([0,.02,0],np.float32))/np.linalg.norm(d*C(255,0,255)+np.array([0,.02,0],np.float32),axis=-1,keepdims=True))
    col=mix(col,screen(mist,C(255,220,200),mist[...,0]*0+.18),np.exp(-((h+.008+.006*noise(NA,d*3.1))/.017)**2)*.62)
    col=cv2.resize(col.astype(np.float32),(N,N),interpolation=cv2.INTER_AREA); col=col+(g.random((N,N,1))-.5)/255
    o=np.clip(col*255,0,255).round().astype(np.uint8); view[s]=o
    P={'Lf':('Rt',0),'Rt':('Lf',0),'Up':('Up',1),'Dn':('Dn',-1)}.get(s,(s,0)); cv2.imwrite(f'{OUT}{name}-{P[0]}.png',np.rot90(o,P[1])[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,9])
    print(s,round(time.time()-t0,1),flush=True)
print('painted in',round(time.time()-t0,1))
Zr=np.zeros_like(view['Ft']); w=np.vstack([np.hstack([Zr,view['Up'],Zr,Zr]),np.hstack([view[k] for k in ['Lf','Ft','Rt','Bk']]),np.hstack([Zr,view['Dn'],Zr,Zr])]); w=cv2.resize(w,(1920,1440),interpolation=cv2.INTER_AREA if N>=480 else cv2.INTER_CUBIC); cv2.imwrite(W+'sheet.jpg',w[...,::-1],[1,90])
# a normal view, looked up in the cube the same way the sides were made
def look(fwd,fov,wd,ht):
    f=nz(fwd); r=nz(np.cross(f,[0,1,0])); up=np.cross(r,f); t=np.tan(np.radians(fov)/2)
    xs=((np.arange(wd)+.5)/wd*2-1)*t*wd/ht; ys=(1-(np.arange(ht)+.5)/ht*2)*t
    d=f+xs[None,:,None]*r+ys[:,None,None]*up; x,y,z=d[...,0],d[...,1],d[...,2]; ax,ay,az=abs(x),abs(y),abs(z)
    out=np.zeros((ht,wd,3),np.uint8)
    def put(m,s,sx,sy,den):
        den=np.where(m,den,1); mx=((sx/den+1)/2*N-.5).astype(np.float32); my=((1-sy/den)/2*N-.5).astype(np.float32)
        s_=cv2.remap(view[s],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); out[m]=s_[m]
    fz=(az>=ax)&(az>=ay); fx=(~fz)&(ax>=ay); fy=~fz&~fx
    put(fz&(z<0),'Ft',x,y,az); put(fz&(z>0),'Bk',-x,y,az); put(fx&(x>0),'Rt',z,y,ax); put(fx&(x<0),'Lf',-z,y,ax)
    put(fy&(y>0),'Up',x,z,ay); put(fy&(y<0),'Dn',x,-z,ay)
    return out
cv2.imwrite(W+'front.jpg',look([0,.15,-1],70,1920,1080)[...,::-1],[1,92])
cv2.imwrite(W+'back.jpg',look([0,.15,1],70,960,540)[...,::-1],[1,90])
