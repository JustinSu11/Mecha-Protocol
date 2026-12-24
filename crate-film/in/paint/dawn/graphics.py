import numpy as np,cv2
from scipy.ndimage import gaussian_filter
O='/tmp/w/paint/out/'
def save(n,a):
    a=np.clip(a*255+.5,0,255).astype(np.uint8)
    cv2.imwrite(O+n+'.png',np.dstack([np.full(a.shape+(3,),255,np.uint8),a]),[cv2.IMWRITE_PNG_COMPRESSION,9])
SS=4
def canvas(w,h): return np.zeros((h*SS,w*SS),np.uint8)
def poly(c,p,v=255): cv2.fillPoly(c,[np.round(np.array(p)*SS*16).astype(np.int32)],int(v),cv2.LINE_AA,4)
def down(c): return cv2.resize(c,(c.shape[1]//SS,c.shape[0]//SS),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def radial(N):
    y,x=np.mgrid[0:N,0:N]+.5-N/2; return np.hypot(x,y),np.arctan2(y,x)
def pnoise(n,sig,seed):
    g=np.random.default_rng(seed).standard_normal(n); g=gaussian_filter(g,sig,mode='wrap'); return (g-g.mean())/g.std()
# speed lines
def speed():
    g=np.random.default_rng(3); c=canvas(1024,1024); C=np.array([512,512.])
    def wedge(a,r0,w,v=255):
        d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); R=790
        poly(c,[C+d*r0, C+d*R+n*w/2, C+d*R-n*w/2],v)
    # clumps of lines, so the rhythm is uneven
    for a0 in np.linspace(0,2*np.pi,34,endpoint=False)+g.uniform(-.07,.07,34):
        r0=g.uniform(250,370); wedge(a0,r0,g.uniform(20,52))
        for k in range(g.integers(2,7)):
            wedge(a0+g.normal(0,.055),r0+g.uniform(10,190),g.uniform(4,16))
    for a in g.uniform(0,2*np.pi,150): wedge(a,g.uniform(300,520),g.uniform(2,7),g.integers(150,256))
    r,_=radial(1024); save('speed',down(c)*np.clip((r-236)/12,0,1))
# impact burst
def burst():
    g=np.random.default_rng(11); c=canvas(1024,1024); C=np.array([512,512.])
    P=lambda a,r: C+r*np.array([np.cos(a),np.sin(a)])
    n=46; A=np.linspace(0,2*np.pi,n,endpoint=False)+g.uniform(-.045,.045,n)
    L=g.uniform(215,300,n)
    mid=g.choice(n,16,replace=False); L[mid]=g.uniform(320,420,len(mid))
    for k,i in enumerate([1,6,12,17,23,27,33,39,43]): L[i]=[505,470,496,445,508,460,500,452,488][k]
    pts=[]
    for i in range(n):
        a=A[i]; b=A[(i+1)%n]+(2*np.pi if i==n-1 else 0); pts.append(P(a,L[i])); pts.append(P((a+b)/2+g.uniform(-.01,.01),g.uniform(150,196)))
    poly(c,pts)
    # flying splinters between the spikes
    for i in g.choice(n,26,replace=False):
        a=(A[i]+A[(i+1)%n])/2 if i<n-1 else A[i]+.06; r0=g.uniform(265,390); r1=r0+g.uniform(50,150); w=g.uniform(.008,.02)
        poly(c,[P(a,r0),P(a-w,r0+(r1-r0)*.3),P(a,min(r1,510)),P(a+w,r0+(r1-r0)*.3)])
    save('burst',down(c))
# title slash
def slash():
    g=np.random.default_rng(5); c=canvas(2048,512); S=.95; T=.075  # slant of the ends, rise of the whole stroke
    X=lambda x,y: (x+(256-y)*S, y-(x-1024)*T)
    y0,y1=150,362
    ys=np.linspace(y0,y1,19)
    def end(x,sgn):
        out=[]
        for i,y in enumerate(ys):
            j=g.uniform(2,16) if i%2 else -g.uniform(0,22)
            if i in(0,len(ys)-1): j=0
            out.append((x+sgn*j,y))
        return out
    R=end(1720,1); L=end(330,-1)
    poly(c,[X(x,y) for x,y in R]+[X(x,y) for x,y in L[::-1]])
    # long torn blades leaving each end, and razor cuts into it
    for sgn,x in((1,1720),(-1,330)):
        for k in range(9):
            y=g.uniform(y0+4,y1-16); h=g.uniform(5,17); l=g.uniform(60,210)
            poly(c,[X(x-sgn*30,y),X(x+sgn*l,y+h*.25),X(x-sgn*30,y+h)])
        for k in range(5):
            y=y0+18+k*(y1-y0-36)/4+g.uniform(-14,14); h=g.uniform(2.5,7); l=g.uniform(90,280)
            poly(c,[X(x+sgn*40,y),X(x-sgn*l,y+h*.4),X(x+sgn*40,y+h)],0)
    def sliver(x0,x1,y,h):
        poly(c,[X(x0,y+h*.6),X(x0+h*5,y),X(x1,y),X(x1-h*7,y+h*.55),X(x1-h*9,y+h),X(x0-h*1,y+h)])
    for a in [(390,1630,118,16),(760,1800,92,8),(1200,1700,70,4),(300,800,103,5),
              (290,1570,377,18),(230,1170,407,9),(560,1050,429,4),(1330,1760,386,6)]: sliver(*a)
    save('slash',down(c))
def shock():
    r,a=radial(1024); n=2048; i=((a+np.pi)/(2*np.pi)*n).astype(int)%n
    R=478+pnoise(n,40,1)[i]*4+pnoise(n,8,2)[i]*1.2
    d=R-r  # positive inside
    edge=np.exp(-((d-7)/6.0)**2)
    edge=np.maximum(edge,np.clip(1-np.abs(d-7)/7,0,1)*1.0)
    w=1+.45*pnoise(n,60,3)[i]
    st=np.clip(.55+.33*pnoise(n,2.2,4)[i]+.25*pnoise(n,9,5)[i],0,1.4)
    st2=np.clip(pnoise(n,1.3,6)[i]-.6,0,2)/1.6
    fall=np.where(d>6,np.exp(-np.clip(d-6,0,None)/(38*np.clip(w,.35,2.2))),0)
    long_=np.where(d>6,np.exp(-np.clip(d-6,0,None)/80),0)*np.clip(1-(d-6)/180,0,1)
    A=fall*st*.85+long_*st2*.3
    A=np.maximum(A,edge*(.82+.18*np.clip(pnoise(n,25,7)[i],-1,1)))
    A*=np.clip((d+1.5)/2.5,0,1)
    save('shock',np.clip(A,0,1))
def beam():
    W,H=256,1024; x=(np.arange(W)+.5)/W*2-1; t=np.arange(H)/H*2*np.pi
    X=x[None,:]; T=t[:,None]; g=np.random.default_rng(9)
    def noise(sx,sy,seed):
        k=gaussian_filter(np.random.default_rng(seed).standard_normal((H,W)),(sy,sx),mode='wrap'); return k/k.std()
    warp=.035*np.sin(3*T+1)+.022*np.sin(7*T+4)
    core=np.exp(-((X-warp*.5)/(.11+.022*np.sin(5*T)+.010*np.sin(11*T+2)))**2)
    body=np.exp(-((X-warp*.5)/.40)**2)
    streak=np.clip(.5+.28*noise(2.2,40,1)+.20*noise(1.0,18,2),0,1)
    A=body*(.34+.62*streak**1.5)
    fil=np.zeros((H,W))
    for k in range(22):
        off=g.normal(0,.22); f1,f2=g.integers(1,4),g.integers(4,9)
        p=off+g.uniform(.04,.13)*np.sin(f1*T+g.uniform(0,6))+g.uniform(.01,.04)*np.sin(f2*T+g.uniform(0,6))
        wid=g.uniform(.006,.016); m=int(g.integers(1,4))
        fade=np.clip(.45+.75*np.sin(m*T+g.uniform(0,6)),0,1)
        fil=np.maximum(fil,(np.exp(-((X-p)/wid)**2)+.22*np.exp(-((X-p)/(wid*4))**2))*fade*g.uniform(.6,1)*np.exp(-(off/.55)**2))
    A=1-(1-A)*(1-fil*.95)
    A=1-(1-A)*(1-core)
    env=np.clip((1-np.abs(X))/.45,0,1); env=env*env*(3-2*env)
    A=A*env; A[:,0]=0; A[:,-1]=0
    save('beam',np.clip(A,0,1))
def stars4():
    N=512; y,x=np.mgrid[0:N,0:N]+.5-N/2
    def ray(u,v,L,w):
        t=np.clip(1-np.abs(u)/L,0,1); hw=w*t**2.2+.35
        return np.clip(1-(np.abs(v)/hw)**1.3,0,1)*t**.55 + .28*np.exp(-(v/(hw*3))**2)*t**2
    r=np.hypot(x,y)
    A=np.zeros((N,N))
    s=lambda a,b:1-(1-a)*(1-np.clip(b,0,1))
    A=s(A,ray(y,x,253,15)); A=s(A,ray(x,y,215,13))
    u=(x+y)/np.sqrt(2); v=(x-y)/np.sqrt(2)
    A=s(A,ray(u,v,72,4)*.55); A=s(A,ray(v,u,72,4)*.55)
    A=s(A,np.exp(-(r/22)**2)); A=s(A,.45*np.exp(-r/24)); A=s(A,.12*np.exp(-r/65))
    A*=np.clip((255-r)/30,0,1)
    save('stars4',A)
for f in (speed,burst,slash,shock,beam,stars4): f()
def preview():
    W,H=1920,1280; bg=np.zeros((H,W,3),np.float32); bg[:]=(70,22,40)
    def put(n,x,y,w,h,tile=1):
        im=cv2.imread(O+n+'.png',-1)
        if tile>1: im=np.vstack([im]*tile)
        im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)
        a=im[...,3:]/255; bg[y:y+h,x:x+w]=bg[y:y+h,x:x+w]*(1-a)+im[...,:3]*a
    put('speed',0,0,640,640); put('burst',640,0,640,640); put('shock',1280,0,640,640)
    put('slash',0,720,1400,350); put('beam',1430,660,153,612,1); put('beam',1590,660,77,620,2); put('stars4',1690,800,220,220)
    cv2.imwrite('/tmp/w/act/sky/graphics.jpg',bg.astype(np.uint8),[1,92])
preview()
