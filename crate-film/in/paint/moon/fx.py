import sys; sys.path.insert(0,'/tmp/w/act/moon')
from lib import *
from render import heat, save, W, hm
from PIL import Image
import time

def grid(res):
    t = (np.arange(res)+0.5)/res*2-1
    X,Y = np.meshgrid(t/0.92, -t/0.92)
    return X,Y

def down(rgba):
    """2x supersampled float rgba (straight) -> half size"""
    p = rgba.copy(); p[...,:3]*=p[...,3:]
    s = p.shape[0]//2
    p = p.reshape(s,2,s,2,4).mean((1,3))
    p[...,:3] /= np.maximum(p[...,3:],1e-6)
    return (np.clip(p,0,1)*255+0.5).astype(np.uint8)

def cracks():
    res=2048; X,Y=grid(res); r2=X*X+Y*Y
    m = r2 < 1.0
    x,y = X[m],Y[m]
    d = np.stack([x,y,np.sqrt(1-x*x-y*y)],1)
    for _ in range(3):
        R = 1+hm(d)
        d = norm(np.stack([x,y,np.sqrt(np.clip(R*R-x*x-y*y,0,None))],1))
    lab,dist = cells(d)
    th = np.arccos(np.clip(d@IMPACT,-1,1))
    n1 = fbm(d,11,3,0.6,81)
    w = (0.0048 + 0.017*np.exp(-th/0.46))*(1+0.9*n1)
    fade = (1-smooth(0.95,1.55,th))*smooth(1.0,0.93,np.sqrt(x*x+y*y))
    power = (0.68+0.40*np.exp(-th/0.7))
    line = np.clip(1.45-dist/np.maximum(w,1e-5),0,1)
    v = np.maximum(line*power, 0.52*np.exp(-dist/(w*3.2))*power)*fade
    v = np.maximum(v, 0.27*np.exp(-dist/(w*11))*fade)

    # branches
    rng = np.random.default_rng(4)
    pts=[]; wid=[]; pw=[]
    def walk(p, heading, length, width, strength, depth):
        step=0.009; n=max(2,int(length/step)); h=heading
        for i in range(n):
            t=i/n
            h = heading + np.clip(h-heading + rng.normal(0,0.55),-0.9,0.9)
            h = h - p*(h@p); h/=np.linalg.norm(h)
            q = norm(p + h*step)
            for s in np.linspace(0,1,7)[:-1]:
                pts.append(norm(p*(1-s)+q*s)); wid.append(width*(1-t)**0.8+0.0006); pw.append(strength*(1-0.35*t))
            p=q
            if depth>0 and rng.random()<0.11:
                side = np.cross(p,h)*rng.choice([-1,1])
                walk(p, norm(h*0.5+side), length*(1-t)*0.6, width*(1-t)*0.65, strength*0.85, depth-1)
    for k in range(13):
        a = k/13*2*np.pi + rng.uniform(-.2,.2)
        h = _tan(a); p = norm(IMPACT + h*0.055)
        walk(p, h, rng.uniform(0.16,0.55), rng.uniform(0.010,0.016), 1.0, 2)
    border = np.where((dist<0.003)&(th<1.15)&(th>0.2))[0]
    for i in rng.choice(border,70,replace=False):
        p=d[i]; h=norm(rng.normal(size=3)); h=norm(h-p*(h@p))
        walk(p,h,rng.uniform(0.04,0.14),0.0042*np.exp(-th[i]/1.2),0.8,1)
    pts=np.array(pts); wid=np.array(wid); pw=np.array(pw)
    tree=cKDTree(pts)
    dd,ii = tree.query(d,k=10,distance_upper_bound=0.06,workers=3)
    ok = ii<len(pts); ii=np.where(ok,ii,0)
    ww = wid[ii]; s=pw[ii]*ok
    bl = (np.clip(1.3-dd/ww,0,1)*s).max(1)
    bg = (0.45*np.exp(-np.where(ok,dd,9)/(ww*3+0.002))*s).max(1)
    v = np.maximum(v, np.maximum(bl,bg)*fade)

    # the hole
    ang = np.arctan2(d@_tan(np.pi/2), d@_tan(0))
    ring = np.stack([np.cos(ang),np.sin(ang),np.zeros_like(ang)],1)
    edge = 0.078*(1 + 0.45*fbm(ring,3.5,3,0.65,91) + 0.5*np.clip(fbm(ring,7,2,0.6,92),0,1))
    t = th/edge
    hole = np.where(t<1, 1.0, np.clip(1-(t-1)*1.7,0,1)*0.95)
    v = np.maximum(v, hole)
    v = np.maximum(v, 0.66*np.exp(-np.clip(th-edge,0,None)/0.085))
    v = np.maximum(v, 0.30*np.exp(-th/0.34)*fade)
    img = np.zeros((res,res,4))
    rgb = heat(v*0.99 + 0.02*n1*(v<0.9))
    rgb = np.where((v<0.55)[:,None], np.maximum(rgb, np.array([0.95,0.24,0.04])), rgb)
    img[m,:3]=rgb; img[m,3]=smooth(0.01,0.56,v)
    save(down(img),'moon-cracks.png')

def _tan(a): return np.cos(a)*np.cross(np.cross(IMPACT,[1,0,0]),IMPACT)/np.linalg.norm(np.cross(IMPACT,[1,0,0])) + np.sin(a)*norm(np.cross(IMPACT,[1,0,0]))

def core():
    res=2048; X,Y=grid(res)
    r = np.sqrt(X*X+Y*Y); m = r<1.07
    x,y,rr = X[m],Y[m],r[m]
    R=0.86
    z = np.sqrt(np.clip(R*R-rr*rr,0,None))
    p = np.stack([x,y,z],1)
    wp = p + vec3noise(p,2.4,4,101)*0.55
    fil = ridged(wp,3.6,5,0.6,7)
    fil2 = ridged(wp + vec3noise(p,6,2,111)*0.15, 9, 4, 0.6, 8)
    cell = fbm(wp,5,4,0.6,12)
    ang=np.arctan2(y,x); ring=np.stack([np.cos(ang),np.sin(ang),rr*0.35],1)
    plume = fbm(ring,4.5,4,0.65,13)
    base = np.interp(rr,[0,0.10,0.24,0.42,0.58,0.72,0.86,1.07],[1.1,1.03,0.88,0.74,0.60,0.46,0.34,0.26])
    v = base + 0.04 + (smooth(0.52,0.92,fil)*0.34 + smooth(0.6,0.93,fil2)*0.17 - 0.19 + cell*0.20)*smooth(0.07,0.3,rr)
    v += plume*0.22*smooth(0.45,0.8,rr)
    edge = 0.82 + plume*0.30 + (fil-0.6)*0.16
    a = smooth(0.17,-0.12,rr-edge)
    a = np.maximum(a, 0.55*np.exp(-np.clip(rr-0.7,0,None)/0.12)*smooth(1.07,0.82,rr))
    img=np.zeros((res,res,4))
    img[m,:3]=heat(np.clip(v,0.27,1)); img[m,3]=a*smooth(1.07,0.98,rr)
    save(down(img),'moon-core.png')

t=time.time(); cracks(); print('cracks',time.time()-t); core(); print('core',time.time()-t)
