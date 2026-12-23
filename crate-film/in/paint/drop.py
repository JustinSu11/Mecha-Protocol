# White pictures for the fall: burning air, a shield of hexagons, a broken shield, billows of dust and a cone of light.
import numpy as np,cv2
from scipy.ndimage import map_coordinates
O='/tmp/w/paint/out/'; g=np.random.default_rng(12)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def save(n,a,c=None):
    h,w=a.shape; c=np.ones((h,w,3)) if c is None else c; cv2.imwrite(O+n+'.png',np.dstack([np.clip(c*255,0,255),np.clip(np.clip(a,0,1)*255+g.random((h,w))-.5,0,255)]).round().astype(np.uint8))
def n2(h,w,p,seed,ax=1.,ay=1.):
    q=np.random.default_rng(seed); k=np.fft.rfft2(q.standard_normal((h,w))); r=np.sqrt((np.fft.fftfreq(h)[:,None]*h*ay)**2+(np.fft.rfftfreq(w)[None]*w*ax)**2); r[0,0]=1; k*=r**-p; k[0,0]=0; n=np.fft.irfft2(k,(h,w)); return (n/n.std()).astype(np.float32)
def pick(n,y,x): return cv2.remap(n,(x%1*n.shape[1]).astype(np.float32),(y%1*n.shape[0]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def grid(w,h): return np.meshgrid((np.arange(w)+.5)/w*2-1,(np.arange(h)+.5)/h*2-1)
# 1. The burning air around something that falls: it falls to the right.
W,H=2048,1024; X,Y=grid(W,H); X=X*2; x=X-1.35; y=Y*1.35
rho=np.hypot(x,y); sg=np.sqrt(np.maximum(rho+x,1e-6)); ta=np.sqrt(np.maximum(rho-x,1e-6))*np.sign(y) # flow lines are parabolas
R0=.62 # the shell stands this far ahead (in parabola units)
A=n2(512,2048,1.7,1,ax=1.6,ay=1.0); B=n2(512,2048,1.35,2,ax=3.,ay=1.); D=n2(512,1024,2.2,3)
v=ta*.23; w=pick(D,v+.3,sg*.0+np.log1p(np.abs(ta))*.35)*.035*np.clip(np.abs(ta),0,2)
flow=pick(A,sg*.55+w,v*.55)*.6+pick(B,sg*1.3+w*2,v*.9)*.4
shell=np.exp(-((sg-R0)/.085)**2)*.0+np.where(sg>R0,np.exp(-((sg-R0)/.030)**2),np.exp((sg-R0)/.20))
back=np.clip(np.abs(ta)/3.6,0,1.4)
a=shell*np.clip(.62+.42*flow-.42*back,0,1.6)*np.exp(-back*.9)*2.0
thr=np.clip(.5+.5*pick(B,sg*2.6+w*3,v*1.4),0,1)**4; a+=shell*thr*np.exp(-back*.6)*1.1
nose=np.exp(-((x-R0*R0/2)/.10)**2-(y/.26)**2)*.75; a+=nose
fade=sm(-2.0,-1.35,X)*sm(1.0,.80,np.abs(Y))*sm(2.0,1.9,X); save('burn',a*fade)
# 2. Long tongues of fire that run along a beam without a seam.
W,H=1024,256; U,V=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H*2-1)
A=n2(256,1024,1.6,7,ax=1.0,ay=1.1); B=n2(256,1024,1.25,8,ax=1.8,ay=1.0); w=n2(256,1024,2.4,9)*.05
f=pick(A,(V*.5+.5)*.8+w,U)*.62+pick(B,(V*.5+.5)+w*2,U)*.38; a=sm(-.15,1.55,f+1.15*(1-np.abs(V)**1.5)-.75)*sm(1,.55,np.abs(V)); save('fire',a**1.2)
# 3. The dome's shield where it is hit: hexagons that light up around the hit.
N=1024; X,Y=grid(N,N); R=np.hypot(X,Y); s=.085
qx=X/s; qy=Y/s; q=(np.sqrt(3)/3*qx-qy/3); r=2/3*qy; cx,cz=q,r; cy=-cx-cz; rx,ry,rz=np.round(cx),np.round(cy),np.round(cz); dx,dy,dz=abs(rx-cx),abs(ry-cy),abs(rz-cz)
m=(dx>dy)&(dx>dz); rx=np.where(m,-ry-rz,rx); m2=~m&(dy>dz); rz=np.where(~m&~m2,-rx-ry,rz)
hx=(np.sqrt(3)*rx+np.sqrt(3)/2*rz)*s; hy=1.5*rz*s; ex,ey=(X-hx)/s,(Y-hy)/s
d=np.maximum(np.abs(ex),np.maximum(np.abs(.5*ex+np.sqrt(3)/2*ey),np.abs(.5*ex-np.sqrt(3)/2*ey)))/(np.sqrt(3)/2)
hr=np.hypot(hx,hy); h=np.random.default_rng(4).random(4096); id_=((rx*73+rz*179).astype(int))%4096; k=h[id_]
line=sm(.86,.965,d)+.35*np.exp(-(1-d)/.10); on=np.exp(-(hr/.42)**2)+.8*np.exp(-((hr-.62)/.10)**2); fill=on*(.10+.38*k**2)*(.55+.45*d**3)
a=(line*(.18+.9*on)+fill)*sm(1,.62,R); save('shield',a)
# 4. The same place after the hit: a hole with glowing edges, and cracks that run outward.
gone=hr<(.27+.10*(k-.5)*2); R2=.27
from scipy.ndimage import distance_transform_edt as edt
out=edt(~gone)/N*2; ins=edt(gone)/N*2; D=np.where(gone,-ins,out); a=np.where(D>0,np.exp(-D/.009)+.55*np.exp(-D/.055),np.exp(D/.005)); fall=(hr<.46)&~gone; a+=fall*(line*.9+.30*k**2)
gc=np.random.default_rng(8); img=np.zeros((N,N),np.uint8)
def crack(x,y,th,L,wd,dep):
    pts=[(x,y)]
    while L>0:
        st=gc.uniform(.03,.09); th+=gc.normal(0,.33); x+=np.cos(th)*st; y+=np.sin(th)*st; pts.append((x,y)); L-=st
        if dep<3 and gc.random()<.42: crack(x,y,th+gc.choice([-1,1])*gc.uniform(.5,1.1),L*gc.uniform(.35,.7),max(wd-1,1),dep+1)
    P=((np.array(pts)+1)/2*N*8).astype(np.int32); cv2.polylines(img,[P],False,255,int(wd),cv2.LINE_AA,3)
for i in range(17):
    th=i/17*2*np.pi+gc.uniform(-.12,.12); crack(np.cos(th)*.27,np.sin(th)*.27,th,gc.uniform(.3,.62),3,0)
c=img/255.; c=c+cv2.GaussianBlur(c,(0,0),5)*1.6; a=np.maximum(a,c*(D>0)*sm(.98,.5,R)*1.0); hexs=line*.34*(D>0)*np.exp(-((R-.3)/.34)**2); save('broken',(a+hexs)*sm(1,.85,R))
# 5. Four billows of dust, lit from above and behind.
def fbm3(p,seed,V=96):
    q=np.random.default_rng(seed); k=np.fft.rfftn(q.standard_normal((V,V,V)),axes=(0,1,2)); f=np.fft.fftfreq(V)*V; r=np.sqrt(f[:,None,None]**2+f[None,:,None]**2+(np.fft.rfftfreq(V)*V)[None,None]**2); r[0,0,0]=1; k*=r**-p; k[0,0,0]=0; n=np.fft.irfftn(k,(V,V,V),axes=(0,1,2)); return (n/n.std()).astype(np.float32)
S=np.zeros((1024,1024)); C=np.zeros((1024,1024,3)); M=112
for i in range(4):
    n=fbm3(2.1,30+i,M)*.7+fbm3(1.6,40+i,M)*.3; u=(np.arange(M)+.5)/M*2-1; zz,yy,xx=np.meshgrid(u,u,u,indexing='ij'); r=np.sqrt(xx**2*1.05+yy**2*1.3+zz**2)
    den=np.clip(1.0-r*1.55+n*.30,0,1)*sm(.98,.75,r)*7.
    od=np.zeros_like(den); acc=np.zeros((M,M),np.float32) # light comes from the top (y = -1)
    for j in range(M): od[:,j,:]=acc; acc=acc*.985+den[:,j,:]*2/M; acc=cv2.GaussianBlur(acc,(0,0),.9)
    li=np.exp(-od*1.6)*.8+np.exp(-od*.35)*.2; Tt=np.ones((M,M)); L=np.zeros((M,M))
    for z in range(M): al=1-np.exp(-den[z]*2/M*2.4); L+=Tt*al*li[z]; Tt*=1-al
    a=cv2.resize((1-Tt).astype(np.float32),(512,512),interpolation=cv2.INTER_CUBIC); l=cv2.resize((L/np.maximum(1-Tt,1e-3)).astype(np.float32),(512,512),interpolation=cv2.INTER_CUBIC)
    yq,xq=(i//2)*512,(i%2)*512; S[yq:yq+512,xq:xq+512]=a; C[yq:yq+512,xq:xq+512]=np.clip(.22+.85*l,0,1)[...,None]
save('dust',S,C)
# 6. A cone of light for a lamp: it starts on the left.
W,H=512,256; U,V=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H*2-1); wd=.10+.80*U; f=n2(256,512,1.8,55,ax=6,ay=1); a=np.exp(-(V/wd*1.7)**2)*(1-U)**1.3*(.85+.14*f)*sm(0,.03,U)*sm(1,.8,np.abs(V)); save('cone',a)
def over(n,w,h,c,bg=(40,24,16)):
    i=cv2.resize(cv2.imread(O+n+'.png',-1),(w,h),interpolation=cv2.INTER_AREA).astype(float); a=i[...,3:]/255; return i[...,:3]*np.array(c)/255*a+np.array(bg)*(1-a)
r1=np.hstack([over('burn',1200,600,(90,120,255)),over('shield',600,600,(255,220,160))]); r2=np.hstack([over('broken',600,600,(90,90,255)),over('dust',600,600,(255,235,220)),np.vstack([over('fire',600,300,(80,150,255)),over('cone',600,300,(220,240,255))])])
cv2.imwrite('/tmp/w/view.jpg',np.vstack([r1,r2]),[1,90])
