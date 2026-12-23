# Soft white pictures that the game colors: a glow, a lens flare, a streak, a ring and four wisps of gas.
import numpy as np,cv2
out='/tmp/w/paint/out'
g=np.random.default_rng(3)
def save(name,a,rgb=None):
    h,w=a.shape; a=np.clip(a,0,1)*255+g.random((h,w))-.5; c=np.full((h,w,3),255,np.uint8) if rgb is None else np.clip(rgb*255,0,255).astype(np.uint8)
    cv2.imwrite(f'{out}/{name}.png',np.dstack([c,np.clip(a,0,255).round().astype(np.uint8)]))
def grid(w,h): return np.meshgrid((np.arange(w)+.5)/w*2-1,(np.arange(h)+.5)/h*2-1)
def edge(r): return np.clip((1-r)/.35,0,1)**2*(3-2*np.clip((1-r)/.35,0,1))
def n2(h,w,p,seed,ax=1,ay=1):
    q=np.random.default_rng(seed); k=np.fft.rfft2(q.standard_normal((h,w))); r=np.sqrt((np.fft.fftfreq(h)[:,None]*h*ay)**2+(np.fft.rfftfreq(w)[None]*w*ax)**2); r[0,0]=1; k*=r**-p; k[0,0]=0; n=np.fft.irfft2(k,(h,w)); return n/n.std()
X,Y=grid(512,512); R=np.hypot(X,Y)
save('glow',(.72*np.exp(-(R/.16)**1.25)+.28*np.exp(-(R/.42)**2))*edge(R))
# A lens flare: a small hot core, a long thin line, and short rays.
X,Y=grid(1024,512); y=Y*.5; r=np.hypot(X,y)
a=np.exp(-(r/.022)**1.1)+.55*np.exp(-(r/.10)**1.4)+.95*np.exp(-np.abs(y)/.0045)*np.exp(-(np.abs(X)/.34)**1.2)+.30*np.exp(-np.abs(y)/.02)*np.exp(-(np.abs(X)/.42)**1.6)
th=np.arctan2(y,X); rays=np.clip(np.abs(np.cos(th*2.5+.5))*np.abs(np.cos(th*4+1.1)),0,1)**9+.6*np.abs(np.cos(th*3+2))**40; a+=.38*rays*np.exp(-(r/.13)**1.1)
save('flare',a*np.clip((1-np.abs(X))/.25,0,1)*np.clip((1-np.abs(Y))/.4,0,1))
# A streak: bright head on the right, fine lines behind it. It works on beams.
X,Y=grid(512,128); f=n2(128,512,1.3,4,ax=9,ay=1.0); u=(X+1)/2
a=(np.exp(-(Y/(.10+.5*u))**2*3)*(.55+.32*f)+1.0*np.exp(-(Y/(.05+.10*u))**2))*u**1.8*np.clip((1-u)/.05,0,1)*np.clip((1-np.abs(Y))/.3,0,1); save('streak',a)
# A ring of pressure: a sharp outer edge, threads inside.
X,Y=grid(1024,1024); R=np.hypot(X,Y); T=np.arctan2(Y,X); k=n2(512,2048,1.6,6,ax=.6,ay=3.0)
s=cv2.remap(k.astype(np.float32),(((T/np.pi+1)/2)*2047).astype(np.float32),(np.clip(R,0,1)*511).astype(np.float32),cv2.INTER_LINEAR)
r0=.86+.012*cv2.remap(n2(4,2048,1.4,9).astype(np.float32),(((T/np.pi+1)/2)*2047).astype(np.float32),np.zeros_like(R,np.float32),cv2.INTER_LINEAR)
d=R-r0; a=np.where(d>0,np.exp(-(d/.010)**2),np.exp(d/.012)*.55+np.exp(d/.16)*np.clip(.30+.36*s,0,1)*.75); save('ring',a*np.clip((1-R)/.05,0,1))
# Four wisps of gas on one sheet.
S=np.zeros((1024,1024)); X,Y=grid(512,512); R=np.hypot(X,Y)
for i in range(4):
    a1,b1=n2(512,512,2.4,20+i),n2(512,512,2.4,40+i); mx,my=np.meshgrid(np.arange(512),np.arange(512)); base=n2(512,512,2.0,60+i).astype(np.float32)
    w=cv2.remap(base,((mx+a1*34)%511).astype(np.float32),((my+b1*34)%511).astype(np.float32),cv2.INTER_LINEAR); big=n2(512,512,3.2,80+i)
    a=np.clip(.42+.27*w+.32*big-.55*R**1.6,0,1)**1.35*np.clip((1-R)/.45,0,1)**1.2; S[(i//2)*512:(i//2)*512+512,(i%2)*512:(i%2)*512+512]=a
save('wisps',S)
