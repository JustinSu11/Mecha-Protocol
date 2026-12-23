# Paints a night sky with clouds of gas on the six sides of a box.
import numpy as np,cv2,sys,time
from scipy.ndimage import map_coordinates
N=int(sys.argv[1]); out=sys.argv[2]; V=160
g=np.random.default_rng(11)
def vol(p):
    k=np.fft.rfftn(g.standard_normal((V,V,V)).astype(np.float32)); f=np.fft.fftfreq(V)*V; r=np.sqrt(f[:,None,None]**2+f[None,:,None]**2+(np.fft.rfftfreq(V)*V)[None,None]**2); r[0,0,0]=1
    k*=r**-p*(r<V*.45); k[0,0,0]=0; n=np.fft.irfftn(k,(V,V,V)).astype(np.float32); return n/n.std()
A,B,C=vol(2.5),vol(2.3),vol(1.9)
def at(v,d,s,o=(0,0,0)):
    c=np.stack([d[...,i]*s*V+o[i] for i in range(3)]); return map_coordinates(v,c.reshape(3,-1),order=1,mode='wrap').reshape(d.shape[:-1])
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
u=(np.arange(N)+.5)/N*2-1; X,Y=np.meshgrid(u,-u); O=np.ones_like(X)
# Each side as seen from the middle: right on the picture, up on the picture, and the way it looks.
sides={'Ft':(X,Y,-O),'Bk':(-X,Y,O),'Rt':(O,Y,X),'Lf':(-O,Y,-X),'Up':(X,O,Y),'Dn':(X,-O,-Y)}
band=np.array([.42,.86,.28]); band/=np.linalg.norm(band)
warm=np.array([.10,.02,-1.]); warm/=np.linalg.norm(warm)
for name,(x,y,z) in sides.items():
    d=np.stack([x,y,z],-1).astype(np.float32); d/=np.linalg.norm(d,axis=-1,keepdims=True)
    w=np.stack([at(A,d,.16,(i*31.,7.,3.)) for i in range(3)],-1)
    e=d+w*.10
    big=at(A,e,.20); mid=at(B,e,.42,(9,40,2)); fine=at(C,e,.95,(50,3,77)); dust=at(B,d+w*.16,.36,(71,12,33))
    off=np.abs(d@band); near=np.exp(-(off/.42)**2); focus=np.clip(d@warm,0,1)
    gas=np.clip(.5+.30*big+.20*mid+.09*fine,0,2)*(.25+.95*near)
    lane=sm(.25,1.5,dust*.75+fine*.22+near*.45)
    q=sm(.32,1.25,gas)
    col=np.zeros(d.shape,np.float32)
    deep,blue,violet,rose,gold=[np.array(c,np.float32) for c in([.006,.008,.030],[.030,.075,.24],[.17,.045,.36],[.62,.12,.38],[1.,.50,.20])]
    col+=deep; col+=blue*(sm(-.5,1.4,big+.3*mid)[...,None]*.55)
    col+=violet*(q[...,None]*.85)
    h=sm(.75,1.45,gas+.22*focus**3); col+=rose*(h[...,None]*.85)
    k=sm(1.02,1.7,gas+.45*focus**6); col+=gold*(k[...,None]*.9)
    col*=(1-.86*lane*(.35+.65*near))[...,None]
    # Thin bright edges where the gas is lit from inside.
    ridge=np.exp(-np.abs(mid*.8+fine*.35)*5.5)*q*(1-lane); col+=np.array([.55,.32,.75],np.float32)*(ridge[...,None]*.22)
    st=np.random.default_rng(abs(hash(name))%999+5); px=np.zeros((N,N,3),np.float32)
    n=int(5200*(N/1024)**2); xs=st.integers(2,N-2,n); ys=st.integers(2,N-2,n); m=st.pareto(1.9,n)*.05+.03; keep=st.random(n)<(.25+.75*near[ys,xs])*(1-.8*lane[ys,xs]); hue=st.random(n)
    for X0,Y0,M,H in zip(xs[keep],ys[keep],m[keep],hue[keep]):
        c=np.array([1,.82,.62]) if H<.2 else np.array([.70,.82,1.]) if H<.7 else np.array([1,1,1]); px[Y0,X0]+=c*min(M,2.2)
    glow=cv2.GaussianBlur(px,(0,0),.75*N/1024)*2.0+cv2.GaussianBlur(np.clip(px-.35,0,3),(0,0),3.2*N/1024)*9; col+=glow
    col=1-np.exp(-np.maximum(col*.95-.010,0)**1.42*1.15); s=np.where(col<.0031308,col*12.92,1.055*np.maximum(col,1e-6)**(1/2.4)-.055)
    s=s**1.35*.80+np.clip(s-.75,0,1)*.6; o=np.clip(s*255+st.random((N,N,1))-.5,0,255).round().astype(np.uint8); PLACE={'Lf':('Rt',0),'Rt':('Lf',0),'Up':('Up',1),'Dn':('Dn',-1)}.get(name,(name,0)); cv2.imwrite(f'{out}/sky-{PLACE[0]}.png',np.rot90(o,PLACE[1])[...,::-1])
