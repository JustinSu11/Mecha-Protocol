"""The textures players can put on any part, see docs/DESIGN.md#textures. One seamless picture covers 60 studs and is laid
over the whole mech, so a shape runs on from block to block.

Run `python models/kit/textures.py <folder> [names]` with numpy, scipy and Pillow. Each texture gets `_color`, its own
colors, and `_paint`, a see-through one that lies over the paint. The two that glow also get `_glow`."""
import sys,numpy as np
from scipy.ndimage import gaussian_filter as GF, map_coordinates as MC
from scipy.spatial import cKDTree as KD, Delaunay
from PIL import Image
N=1024; yy,xx=np.mgrid[0:N,0:N]; S=N/60  # pixels in a stud
G=lambda a,s:GF(a,s,mode='wrap')
def noise(seed,s): f=G(np.random.default_rng(seed).standard_normal((N,N)),s); return f/f.std()
def fbm(seed,s,o=4):
    f=sum(noise(seed+i,(np.array(s)/2**i)) /1.8**i for i in range(o)); return f/f.std()
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
flat=lambda h:np.ones((N,N,3))*hx(h)
def ramp(t,stops):
    t=np.clip(t,0,1); p=[a for a,_ in stops]; cs=np.array([hx(c) for _,c in stops]); return np.stack([np.interp(t,p,cs[:,k]) for k in range(3)],-1)
mix=lambda a,b,m:a*(1-m[...,None])+b*m[...,None]
def around(p): return np.concatenate([p+[a*N,b*N] for a in(-1,0,1) for b in(-1,0,1)])
def spread(seed,n,gap):
    r=np.random.default_rng(seed); q=[]
    while len(q)<n:
        p=r.uniform(0,N,2)
        if all(np.hypot(*((p-x+N/2)%N-N/2))>gap for x in q): q.append(p)
    return np.array(q)
def at(f,p): return f[p[:,1].astype(int)%N,p[:,0].astype(int)%N]
PX=np.stack([xx.ravel()+.5,yy.ravel()+.5],-1)
def tri(seed,n,gap):
    "The middle of the triangle each pixel is in, for areas with straight edges."
    p=around(spread(seed,n,gap)); d=Delaunay(p); c=p[d.simplices].mean(1); return c[d.find_simplex(PX)]%N
def cells(seed,n,gap,warp=0):
    p=spread(seed,n,gap); q=PX.copy()
    if warp: q=q+np.stack([fbm(seed+5,26,4).ravel(),fbm(seed+15,26,4).ravel()],-1)*warp
    d,i=KD(around(p)).query(q,k=2); P=around(p); a,b=P[i[:,0]],P[i[:,1]]
    e=((q-(a+b)/2)*(a-b)).sum(1)/np.linalg.norm(a-b,axis=1)  # distance to the border
    return (i[:,0]%n).reshape(N,N),e.reshape(N,N)
def tones(idx,cols): return sum(G((idx==i).astype(float),.7)[...,None]*hx(c) for i,c in enumerate(cols))
def over(*layers):
    "Lays (color, strength) pictures on top of each other and keeps what is see-through."
    rgb,al=np.zeros((N,N,3)),np.zeros((N,N))
    for c,a in layers:
        a=np.clip(a,0,1); n=a+al*(1-a); rgb=np.where(n[...,None]>1e-4,(flat(c)*a[...,None] if isinstance(c,str) else c*a[...,None])+rgb*(al*(1-a))[...,None],0)/np.maximum(n,1e-4)[...,None]; al=n
    return rgb,al
def chips(seed,amount,size=5): return ss(fbm(seed,size,3)+1.1*fbm(seed+9,60,2),3.1-amount,3.2-amount)
soft=lambda s:fbm(s,90,3)
area=lambda i,k:G((i==k).astype(float),.7)

def splinter():
    c=tri(3,74,62); a,b=at(noise(5,62),c),at(noise(6,54),c)
    i=np.where(a>.62,2,np.where(a<-.55,0,np.where(b>.95,3,1))).reshape(N,N); w=chips(300,.2); d=1+.03*soft(1)[...,None]
    return mix(tones(i,['30382b','59663f','8b8f60','b9ad82'])*d,flat('20211f'),w),over(('000000',area(i,0)*.62),('000000',area(i,1)*.3),('ffffff',area(i,3)*.34),('1c1c1c',w)),-w*1.4,None
def scratches(seed,n):
    r=np.random.default_rng(seed); s=np.zeros((N,N)); t=np.linspace(-.5,.5,900)
    for _ in range(n):
        x,y=r.uniform(0,N,2); a=r.normal(.45,.22); L=r.uniform(2,11)*S; s[((y+t*L*np.sin(a))%N).astype(int),((x+t*L*np.cos(a))%N).astype(int)]=1
    return np.clip(G(s,.75)*2.4,0,1)
def worn():
    b=fbm(41,85,3); w=ss(fbm(47,17,5)+.95*b,2.15,2.25); w=np.maximum(w,chips(320,.65,5)); rim=np.clip(np.clip(G(w,2.6)*2,0,1)-w,0,1); s=scratches(4,75)*(1-w)
    fade=ss(fbm(44,110,3),-1.6,1.6); m=ramp(ss(fbm(48,14,3),-1.5,1.5),[(0,'35322f'),(1,'5d5853')])
    own=ramp(fade,[(0,'48657f'),(1,'6785a0')]); own=mix(mix(own,flat('aebac2'),rim*.75),flat('aebac2'),s*.6)
    return mix(own,m,w),over(('000000',(1-fade)*.2),('ffffff',rim*.45),('ffffff',s*.4),(m,w)),-w*2-s*.5,None
def rust():
    b=fbm(61,75,3); f=fbm(66,14,4); e=b+.3*f; m=ss(e,.12,.34); halo=ss(e,-.55,.2)*(1-m); deep=ss(e,1.0,1.9)
    ru=ramp(ss(f+.4*b,-1.8,2),[(0,'5e301b'),(.5,'86451f'),(1,'a9602c')]); ru=mix(ru,flat('46291d'),deep*.7)
    st=ramp(ss(soft(68),-2,2),[(0,'6b7375'),(1,'868e8f')])
    return mix(mix(st,flat('8a5a3a'),halo*.5),ru,m),over(('6b3a1e',halo*.45),(ru,m)),m*f*.5-ss(1-abs(e-.2)/.12,0,1)*1.2,None
def segments(lines):
    "How far each pixel is from the nearest line, in studs. The picture repeats, so lines wrap around."
    X,Y=(xx+.5)/S,(yy+.5)/S; d=np.full((N,N),1e3)
    for l in lines:
        for (ax,ay),(bx,by) in zip(l,l[1:]):
            for ox in(-60,0,60):
                for oy in(-60,0,60):
                    px,py=X-ax-ox,Y-ay-oy; vx,vy=bx-ax,by-ay; t=np.clip((px*vx+py*vy)/(vx*vx+vy*vy),0,1); d=np.minimum(d,np.hypot(px-t*vx,py-t*vy))
    return d
def plated():
    # Panels as on an aircraft: a few long seams that step aside at an angle, short ones between them, and small hatches.
    long=[[(0,8),(14,8),(18,12),(37,12),(41,8),(60,8)],[(0,30),(22,30),(27,35),(44,35),(49,30),(60,30)],[(0,50),(9,50),(12,47),(31,47),(34,50),(60,50)]]
    short=[[(26,12),(26,20),(31,25),(31,35)],[(53,8),(53,16),(50,19),(50,30)],[(6,8),(6,30)],[(16,30),(16,38),(19,41),(19,47)],[(43,35),(43,50)],[(24,47),(24,55),(28,59),(28,72)],[(47,50),(47,58),(51,62),(51,68)]]
    box=lambda x,y,w,h,c=.9:[(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c),(x+c,y)]
    hatch=[box(35,17,9,5),box(9.5,14,5,9),box(53,37,4.5,8),box(33,55,8,4)]
    d=segments(long+short); e=segments(hatch); from scipy.ndimage import label
    k,n=label(d>.12)
    for a,b in list(zip(k[0],k[-1]))+list(zip(k[:,0],k[:,-1])):
        if a and b and a!=b: k[k==b]=a
    ids=[a for a in np.unique(k) if a]; r=np.random.default_rng(6); tone=np.zeros((N,N))
    for q,a in enumerate(ids): tone[k==a]=[0,.55,-.45,.2,-.8,.8,-.15][q%7]
    tone=G(tone,1); hk,_=label(e>.1); inside=G((hk!=hk[0,0]).astype(float)*(e>.1),.8)
    seam=np.maximum(1-ss(d,.13,.24),(1-ss(e,.07,.16))*.85); near=(ss(d,.24,.5)*(1-ss(d,.5,4)))
    X,Y=(xx+.5)/S,(yy+.5)/S; bolt=np.zeros((N,N))
    for x,y,w,h in((35,17,9,5),(9.5,14,5,9),(53,37,4.5,8),(33,55,8,4)):
        for a in(x+1.1,x+w-1.1):
            for b in(y+1.1,y+h-1.1): bolt=np.maximum(bolt,1-ss(np.hypot(X-a,Y-b),.22,.36))
    w=chips(330,.15)*(1-seam); base=ramp(.5+.42*tone,[(0,'5c646a'),(1,'8b9398')])*(1+.03*soft(3)[...,None])
    own=mix(base,flat('a05a34'),inside*.0+(hk==hk[int(19*S),int(39*S)])*.9); own=mix(own,own*.78,near*.6); own=mix(mix(own,flat('17191b'),np.maximum(seam,bolt*.8)),flat('26282a'),w)
    return own,over(('000000',np.clip(-tone,0,1)*.26),('ffffff',np.clip(tone,0,1)*.17),('000000',(hk==hk[int(19*S),int(39*S)])*.5),('000000',near*.13),('0c0c0c',np.maximum(seam,bolt*.8)*.92),('1c1c1c',w)),-seam*3.5-bolt*2+inside*1.2,None
def folded():
    # Pattern-welded steel: many thin, level layers, bent around a few knots.
    f=1.15*fbm(101,(55,200),1)+.42*fbm(107,(26,46),2); lay=np.sin(2*np.pi*(6*(yy/N)+f*1.5)); fine=np.sin(2*np.pi*(18*(yy/N)+f*4.5+.12*noise(109,5))); m=ss(soft(110),-1.6,1.2)
    t=.5+.27*lay*m+.2*fine; own=ramp(t,[(0,'50565f'),(.5,'6d747c'),(1,'99a0a6')])
    return own,over(('000000',np.clip(.85-t,0,1)*.5),('ffffff',np.clip(t-.6,0,1)*.5)),fine*.7,None
def ember():
    k,e=cells(23,24,125,11); k2,e2=cells(31,70,62,9); live=ss(fbm(141,95,2),-.75,.7)
    wid=.25+4.2*live; core=1-ss(e,wid*.5,wid*.5+2.2); fine=(1-ss(e2,.6,2.2))*ss(live,.55,1)*ss(26-e,0,14); hot=np.clip(core*(.12+.88*live)+fine*.75,0,1); halo=np.exp(-e/13)*live
    crack=1-ss(e,1.5,5); t=ss(fbm(145,26,4),-2.2,2.2); own=ramp(t,[(0,'292527'),(1,'433d3e')]); own=mix(own,flat('110d0d'),crack*.8); own=mix(own,flat('ff6a14'),np.clip(halo*.3+hot,0,1))
    return own,over(('000000',.62-.2*t),('000000',crack*.6),('ff6a14',np.clip(halo*.3+hot,0,1))),-crack*3+t,np.clip(hot+halo*.12,0,1)
def digital():
    # Digital camouflage: large areas whose borders break up into square pixels of two sizes.
    q=lambda f,n:np.repeat(np.repeat(f[N//n//2::N//n,N//n//2::N//n],N//n,0),N//n,1); f=fbm(201,62,2)+.42*q(noise(205,7),64)+.18*q(noise(206,4),128); f=q(f,64)*.75+q(f,128)*.25; g=fbm(211,50,2)+.45*q(noise(215,7),64); g=q(g,64)
    i=np.where(g>1.05,3,np.where(f>.62,2,np.where(f<-.6,0,1))); w=chips(340,.2); d=1+.03*soft(7)[...,None]
    return mix(tones(i,['2b3036','56616a','87919a','b7bcbd'])*d,flat('20211f'),w),over(('000000',area(i,0)*.62),('000000',area(i,1)*.3),('ffffff',area(i,3)*.32),('1c1c1c',w)),-w*1.4,None
def woodland():
    # Broad brush marks with soft, uneven borders, as sprayed on vehicles.
    a,b,c=[fbm(k,(34,66),3)+.13*fbm(k+7,5,2) for k in(221,231,241)]; e=lambda f,t:ss(f,t,t+.13)
    A,B,K=e(a,.45),e(b,.6),e(c,1.0); w=chips(350,.2); d=1+.03*soft(8)[...,None]
    own=mix(mix(mix(flat('8f8763'),flat('4c5a3c'),A),flat('6a4b35'),B),flat('23262a'),K)
    return mix(own*d,flat('1c1c1a'),w),over(('000000',A*.42),('000000',B*(1-A)*.22),('ffffff',B*A*.0),('000000',K*.55),('141414',w)),-w*1.4,None
def frost():
    # Ice that grows over metal in flat, sharp-edged crystals, with clear metal between.
    k,e=cells(261,95,68,1.2); p=spread(261,95,68); a=at(fbm(265,72,3),p)[k]; r=np.random.default_rng(4); t=r.uniform(-1,1,95)[k]; ang=r.uniform(0,np.pi,95)[k]
    c=p[k.ravel()].reshape(N,N,2); dx,dy=(xx-c[...,0]+N/2)%N-N/2,(yy-c[...,1]+N/2)%N-N/2; slope=np.clip((dx*np.cos(ang)+dy*np.sin(ang))/50,-1,1)
    on=(a>.05).astype(float); m=G(on,.8); thick=(a>.75).astype(float); line=(1-ss(e,.8,2.6))*m; rime=np.clip(G(on,14)*1.7,0,1)*(1-m)*ss(fbm(268,5,3)+1.2*np.clip(G(on,14)*2,0,1),.4,1.6)
    ice=ramp(.5+.2*t+.26*slope+.16*thick,[(0,'6f9db3'),(.5,'a9cbd9'),(1,'eaf5f9')]); st=ramp(ss(soft(12),-2,2),[(0,'3c4c58'),(1,'526470')]); q=m*(.8+.14*thick); rgb=mix(ice,flat('ffffff'),line*.75)
    return mix(mix(st,flat('c9dde6'),rime*.55),rgb,q),over(('d3e6ee',rime*.5),(rgb,q)),m*2.2+slope*m*1.5+line,None
def verdigris():
    # Old bronze: brown metal, green where water stood and ran down.
    b=fbm(271,60,3); run=fbm(275,(90,9),2); f=b+.62*run*ss(b,-1.2,.4)+.14*fbm(278,6,3); m=ss(f,.25,.75); pale=ss(f,1.0,1.9)
    br=ramp(ss(soft(13)+.35*fbm(279,14,3),-2,2),[(0,'5a4128'),(.6,'7f5d36'),(1,'a5804d')]); g=ramp(ss(fbm(277,12,3)+pale,-1.6,2),[(0,'2f6a5f'),(.5,'4f9484'),(1,'8cc4b1')])
    edge=ss(f,-.1,.25)*(1-m); return mix(mix(br,flat('38291c'),edge*.5),g,m*.94),over(('1d1510',edge*.4),(g,m*.94)),m*fbm(277,12,3)*.35,None
def conduit():
    # A calm dark shell with a few long glowing lines that turn at an angle, as in the seams of the top parts.
    L=[[(0,14),(12,14),(17,19),(33,19),(38,14),(60,14)],[(33,19),(33,30),(39,36),(39,46)],[(12,14),(12,6),(7,1),(7,-10),(7,-14)],[(0,46),(16,46),(20,50),(30,50),(34,46),(60,46)],[(20,50),(20,60),(20,67)],[(49,46),(49,34),(54,29),(54,14)]]
    d=segments(L); r=np.random.default_rng(3); X,Y=(xx+.5)/S,(yy+.5)/S; node=np.full((N,N),1e3)
    for x,y in((33,19),(12,14),(39,46),(20,50),(49,46),(54,14)): node=np.minimum(node,np.maximum(np.maximum(abs((X-x+30)%60-30),abs((Y-y+30)%60-30)),(abs((X-x+30)%60-30)+abs((Y-y+30)%60-30))*.72))
    core=np.maximum(1-ss(d,.2,.36),1-ss(node,.62,.8)); rail=np.maximum(ss(d,.36,.5)*(1-ss(d,.95,1.1)),ss(node,.8,.92)*(1-ss(node,1.3,1.45)))*(1-core); halo=np.exp(-np.minimum(d,node)/1.3)*(1-rail)
    pw=.72+.28*ss(fbm(281,70,2),-1,1); w=chips(360,.12)*(1-rail); hot=core*pw
    own=ramp(ss(soft(14),-2,2),[(0,'333a42'),(1,'444c55')]); own=mix(mix(own,flat('14171a'),rail),flat('1b1d1f'),w); own=mix(own,flat('35d6ff'),np.clip(hot+halo*.22,0,1))
    return own,over(('000000',ss(-soft(14),-2,2)*.18),('0c0e10',rail*.92),('1c1c1c',w),('35d6ff',np.clip(hot+halo*.22,0,1))),-rail*2.5-core*1.5,np.clip(hot+halo*.1,0,1)
def carbon():
    # Forged carbon: short, flat strips of carbon pressed together at random, each catching the light in its own way.
    r=np.random.default_rng(13); t=np.full((N,N),.35); lip=np.zeros((N,N))
    for _ in range(620):
        x,y=r.uniform(0,N,2); a=r.uniform(0,np.pi); w,h=r.uniform(3.2,7.5)*S/2,r.uniform(1.3,2.8)*S/2; R=int(np.hypot(w,h)+3); X=np.arange(int(x)-R,int(x)+R)%N; Y=np.arange(int(y)-R,int(y)+R)%N
        dy,dx=np.mgrid[-R:R,-R:R]; u,v=dx*np.cos(a)+dy*np.sin(a),dy*np.cos(a)-dx*np.sin(a); d=np.minimum(w-abs(u)+.25*v,h-abs(v)); m=np.clip(d,0,1); g=np.ix_(Y,X); tone=.5+.42*np.cos(2*a)+r.uniform(-.1,.1)+.07*np.sin(v*1.5)
        t[g]=t[g]*(1-m)+tone*m; lip[g]=lip[g]*(1-m)+(d<1.6)*m
    t=np.clip(t-.12*lip,0,1); own=ramp(t,[(0,'1d2023'),(.5,'32373b'),(1,'5d656b')])
    return own,over(('000000',.62-.5*t),('ffffff',ss(t,.7,1)*.12)),-lip*.8,None
def gilded():
    # Kintsugi: a pale glaze that broke into large pieces and was joined again with gold.
    k,e=cells(311,17,150,9); w=2.1+1.5*ss(fbm(315,30,2),-1,1.6); gold=1-ss(e,w,w+1.6); near=np.exp(-e/7)*(1-gold); g=ramp(ss(fbm(317,9,3),-2,2),[(0,'a87420'),(.5,'dba63a'),(1,'ffe08a')]); r=np.random.default_rng(2); t=r.uniform(-1,1,17)[k]
    own=ramp(ss(soft(19)+.6*t,-2.2,2.2),[(0,'cfcabd'),(1,'ebe7dc')]); return mix(mix(own,flat('6f6656'),near*.45),g,gold),over(('000000',np.clip(-t,0,1)*.14),('ffffff',np.clip(t,0,1)*.1),('1a140c',near*.4),(g,gold)),gold*3.2,None
def scrapyard():
    # Plates cut from other wrecks, welded on over each other: every one its own color, with a bead of weld around it.
    r=np.random.default_rng(8); X,Y=(xx+.5)/S,(yy+.5)/S; k=np.zeros((N,N),int); bead=np.zeros((N,N)); shade=np.zeros((N,N)); P=[(6,8,26,18),(34,5,18,22),(50,20,24,17),(14,27,20,24),(35,36,22,16),(56,44,17,20),(8,49,22,14),(27,57,19,13),(23,16,11,14),(47,55,12,11)]
    for q,(x,y,w,h) in enumerate(P):
        a=np.radians(r.uniform(-7,7)); u,v=(X-x-w/2+30)%60-30,(Y-y-h/2+30)%60-30; u,v=u*np.cos(a)+v*np.sin(a),v*np.cos(a)-u*np.sin(a); c=np.where(r.random(4)<.4,r.uniform(2.5,5,4),.25); d=np.minimum(w/2-abs(u),h/2-abs(v)); cut=np.where(u>0,np.where(v>0,c[0],c[1]),np.where(v>0,c[2],c[3])); d=np.minimum(d,(w/2+h/2-abs(u)-abs(v)-cut)*.707)
        run=np.where(w/2-abs(u)<h/2-abs(v),v,u); rip=.12*np.sin(run*2*np.pi/.85+3*np.abs(d)); inn=d>-.1; k=np.where(inn,q%5+1,k); b=1-ss(np.abs(d)+rip*.6,.3,.5); bead=np.where(inn,0,bead); shade=np.where(inn,0,shade); bead=np.maximum(bead,b*(.75+2*rip)); shade=np.maximum(shade,ss(-d,-.9,-.1)*0+np.exp(-np.maximum(np.abs(d)-.4,0)/.9))
    wear=chips(370,.3)*(1-bead); f=1+.05*soft(21)[...,None]+.03*fbm(325,8,2)[...,None]; ov=ss(fbm(328,20,4),1.1,1.35)*.8
    own=tones(k,['6e7274','7d4a34','8b8a80','55685f','9a7b3d','5a646e'])*f; own=mix(mix(mix(own,flat('6b3d22'),ov),flat('1f1b19'),shade*(1-bead)*.6),flat('25221f'),wear); own=mix(own,flat('8f8d88'),bead)
    return own,over(('000000',area(k,1)*.42),('ffffff',area(k,2)*.2),('000000',area(k,3)*.24),('4a4640',area(k,4)*.62),('000000',area(k,5)*.12),('6b3d22',ov),('171412',shade*(1-bead)*.55),('201d1b',wear),('8f8d88',bead)),bead*3+(k>0)*0,None
ALL=dict(splinter=splinter,worn=worn,rust=rust,plated=plated,folded=folded,ember=ember,digital=digital,woodland=woodland,frost=frost,verdigris=verdigris,conduit=conduit,carbon=carbon,gilded=gilded,scrapyard=scrapyard)
def picture(a): return (np.clip(a,0,1)*255+.5).astype('uint8')
if __name__=='__main__':
    folder=sys.argv[1]
    for n in sys.argv[2:] or ALL:
        own,(rgb,al),_,glow=ALL[n]()
        Image.fromarray(picture(own)).save(f'{folder}/{n}_color.png')
        Image.fromarray(np.dstack([picture(rgb),picture(al)])).save(f'{folder}/{n}_paint.png')
        if glow is not None:
            Image.fromarray(picture(glow)).save(f'{folder}/{n}_glow.png')
