import numpy as np
from scipy.spatial import cKDTree

RNG = np.random.default_rng(11)
_P = np.random.default_rng(5).permutation(256); PERM = np.concatenate([_P,_P,_P]).astype(np.int32)
VAL = np.random.default_rng(6).random(256).astype(np.float32)*2-1

def vnoise(p):
    i = np.floor(p).astype(np.int32); f = (p - i).astype(np.float32); i &= 255
    f = f*f*f*(f*(f*6-15)+10)
    x,y,z = i[:,0],i[:,1],i[:,2]; fx,fy,fz = f[:,0],f[:,1],f[:,2]
    a = PERM[x]+y; b = PERM[x+1]+y
    aa=PERM[a]+z; ab=PERM[a+1]+z; ba=PERM[b]+z; bb=PERM[b+1]+z
    def v(k): return VAL[PERM[k]]
    l0=v(aa)+(v(ba)-v(aa))*fx; l1=v(ab)+(v(bb)-v(ab))*fx
    l2=v(aa+1)+(v(ba+1)-v(aa+1))*fx; l3=v(ab+1)+(v(bb+1)-v(ab+1))*fx
    m0=l0+(l1-l0)*fy; m1=l2+(l3-l2)*fy
    return m0+(m1-m0)*fz

def fbm(p, freq, octaves, gain=0.5, seed=0):
    out = 0; a = 1.0; t = 0
    for o in range(octaves):
        out = out + a*vnoise(p*(freq*2.03**o) + (seed*7.31+o*19.17)); t += a; a *= gain
    return out/t

def ridged(p, freq, octaves, gain=0.55, seed=0):
    out = 0; a=1.0; t=0
    for o in range(octaves):
        n = 1-np.abs(vnoise(p*(freq*2.1**o) + (seed*3.7+o*11.3)))
        out = out + a*n*n; t+=a; a*=gain
    return out/t

def vec3noise(p, freq, octaves, seed):
    return np.stack([fbm(p,freq,octaves,0.5,seed+k*13) for k in range(3)],1)

def norm(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def smooth(a,b,x):
    t = np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

def xy_dir(x,y): return np.array([x,y,np.sqrt(max(0,1-x*x-y*y))])

# ---------- fracture cells: 6 small round the hit, 6 middle, 4 big ----------
IMPACT = xy_dir((0.42-0.5)/0.46, (0.5-0.46)/0.46)
_e1 = norm(np.cross([0,1,0], IMPACT)); _e2 = np.cross(IMPACT,_e1)
def polar(theta, phi):
    ph = np.radians(phi)
    return np.cos(theta)*IMPACT + np.sin(theta)*(np.cos(ph)*_e1 + np.sin(ph)*_e2)

SEEDS=[]; WEIGHT=[]
for k,(t,ph) in enumerate([(.21,15),(.25,72),(.20,134),(.24,196),(.21,252),(.26,318)]):
    SEEDS.append(polar(t,ph)); WEIGHT.append(0.0)
for k,(t,ph) in enumerate([(.62,44),(.66,101),(.58,165),(.68,224),(.60,286),(.66,348)]):
    SEEDS.append(polar(t,ph)); WEIGHT.append(0.0)
for k,(t,ph) in enumerate([(1.22,30),(1.20,122),(1.18,208),(1.20,305)]):
    SEEDS.append(polar(t,ph)); WEIGHT.append(0.0)
SEEDS = np.array(SEEDS); WEIGHT=np.array(WEIGHT)

def warp(d):
    w = (vec3noise(d,2.6,3,40)*0.11 + vec3noise(d,9.0,3,50)*0.045 + vec3noise(d,34.0,2,60)*0.012)
    return norm(d + w.astype(np.float64))

def cells(d):
    """label, angular distance to the nearest cell border"""
    q = warp(d)
    s = q@SEEDS.T + WEIGHT
    lab = np.argmax(s,1)
    top = s[np.arange(len(q)),lab]
    dist = np.full(len(q), 9.0)
    for k in range(len(SEEDS)):
        sep = np.linalg.norm(SEEDS[lab]-SEEDS[k],axis=1)
        dk = np.where(lab==k, 9.0, (top - s[:,k])/np.maximum(sep,1e-6))
        dist = np.minimum(dist, dk)
    return lab, dist

# ---------- terrain ----------
def craters():
    out=[]
    # hero craters placed by hand (x, y, radius)
    for x,y,r,age in [(-0.20,-0.50,0.15,1.0),(-0.50,0.46,0.20,0.6),(0.36,-0.34,0.15,0.6),(0.50,0.36,0.12,1.0),
                      (0.02,0.64,0.095,0.5),(0.72,-0.08,0.14,0.5),(-0.62,-0.22,0.11,0.8),(-0.80,0.06,0.09,0.7),
                      (0.12,-0.12,0.075,0.9),(0.30,0.74,0.07,0.8),(-0.28,-0.08,0.05,0.9)]:
        out.append((xy_dir(x,y),r,age))
    rng = np.random.default_rng(3)
    for n,lo,hi in [(26,.055,.10),(130,.028,.055),(600,.013,.028),(2400,.006,.013)]:
        d = norm(rng.normal(size=(n*2,3))); d = d[d[:,2]>-0.45][:n]
        for c in d: out.append((c, rng.uniform(lo,hi), rng.uniform(.15,1.0)**1.3))
    return out
CRATERS = craters()
RAYS = [(xy_dir(-0.20,-0.50),0.15,1.55,1.35),(xy_dir(0.50,0.36),0.12,0.9,1.1),(xy_dir(-0.62,-0.22),0.11,0.5,0.6)]

def terrain(d):
    """height (moon radius 1) and albedo (rgb) for unit directions"""
    n = len(d); tree = cKDTree(d)
    dw = d + vec3noise(d,7,3,5)*0.05
    maria_n = fbm(dw,1.7,5,0.55,2)
    maria = smooth(-0.02,0.10,maria_n)
    h = (fbm(d,2.2,5,0.55,1)*0.014 + (ridged(dw,5.5,5,0.55,3)-0.5)*0.012*(1-0.7*maria)
         + fbm(d,38,4,0.6,4)*0.0028).astype(np.float64)
    h -= maria*0.006
    light = np.zeros(n); dark=np.zeros(n)
    wob = vec3noise(d,14,3,70)
    for c,r,age in sorted(CRATERS,key=lambda k:-k[1]):
        idx = np.array(tree.query_ball_point(c, r*2.4),dtype=np.int64)
        if len(idx)==0: continue
        v = d[idx]-c
        t = np.linalg.norm(v + wob[idx]*r*0.22,axis=1)/r
        depth = min(0.23*r, 0.034)*(0.55+0.45*age)
        bowl = np.where(t<1, (t*t-1)*1.0, 0)
        if r>0.09: bowl = np.maximum(bowl, -0.72)     # flat floor
        rim = 0.55*np.exp(-((t-1.0)/np.where(t<1,0.16,0.34))**2)
        hh = bowl + rim
        if r>0.085: hh = hh + 0.55*np.exp(-(t/0.17)**2)
        if r>0.11: hh = hh + np.where((t>0.55)&(t<0.98), 0.05*np.sin(t*22),0)   # terraces
        h[idx] += depth*hh
        light[idx] += age*age*(0.55*np.exp(-((t-1.02)/0.13)**2) + 0.18*np.exp(-((t-1.25)/0.4)**2))*min(1,r*18)
        dark[idx] += (t<0.8)*0.10*(1-age)
    # ray systems
    for c,r,length,power in RAYS:
        e1 = norm(np.cross([0.01,1,0],c)); e2=np.cross(c,e1)
        ang = np.arccos(np.clip(d@c,-1,1)); phi = np.arctan2(d@e2,d@e1)
        ring = np.stack([np.cos(phi),np.sin(phi),np.zeros(n)],1)
        s1 = fbm(ring + d*0.05,4.6,2,0.7,int(r*100)); s2 = fbm(ring + d*0.12, 17,2,0.6,int(r*200))
        streak = smooth(0.05,0.5,s1)*0.9 + smooth(0.15,0.6,s2)*0.6
        reach = length*(0.55+0.9*smooth(-0.2,0.5,fbm(ring,3,2,0.5,9)))
        fall = smooth(1.0,0.0,(ang-r)/reach)*smooth(r*0.95,r*1.3,ang)
        light += power*1.6*streak*fall*(0.75+0.5*fbm(d,26,3,0.6,8))
        light += power*0.45*np.exp(-((ang-r*1.15)/(r*0.45))**2)
    base = np.array([0.73,0.70,0.69]); sea=np.array([0.36,0.355,0.49]); tan=np.array([0.74,0.62,0.57])
    alb = base + (tan-base)*smooth(-0.05,0.3,fbm(dw,2.8,4,0.5,21))[:,None]
    alb = alb + (sea-alb)*(maria*(0.85+0.3*fbm(d,9,4,0.6,22)))[:,None]
    alb = alb*(1 + 0.20*fbm(d,11,5,0.65,23) + 0.07*fbm(d,60,2,0.5,24) - dark)[:,None]
    alb = alb + (np.array([1.18,1.13,1.06])-alb)*np.clip(light,0,1.0)[:,None]
    return h, np.clip(alb,0,1.1)

# ---------- cube sphere ----------
N = 620
def facedirs(f, a, b):
    o = np.ones_like(a)
    return [np.stack(v,-1) for v in [(o,a,b),(-o,a,b),(a,o,b),(a,-o,b),(a,b,o),(a,b,-o)]][f]

def cube_sphere():
    t = np.tan(np.linspace(-np.pi/4,np.pi/4,N+1))
    A,B = np.meshgrid(t,t,indexing='ij')
    dirs = np.concatenate([norm(facedirs(f,A,B)).reshape(-1,3) for f in range(5)])
    I = np.arange((N+1)**2).reshape(N+1,N+1)
    q = np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    quads = np.concatenate([q+f*(N+1)**2 for f in range(5)])
    key = np.round(dirs*1e6).astype(np.int64)
    _,first,inv = np.unique(key,axis=0,return_index=True,return_inverse=True)
    V = dirs[first]; Q = inv.ravel()[quads]
    c = V[Q].mean(1)
    Q = Q[c[:,2]>-0.32]
    # outward winding
    c = V[Q]; nrm = np.cross(c[:,2]-c[:,0], c[:,3]-c[:,1])
    flip = np.einsum('ij,ij->i', nrm, c.mean(1))<0
    Q[flip] = Q[flip,::-1]
    used = np.unique(Q); m = np.full(len(V),-1); m[used]=np.arange(len(used))
    global GRID
    GRID = m[inv.ravel()].reshape(5,N+1,N+1)
    return V[used], m[Q]

class HeightMap:
    def __init__(self, H): self.H=H; self.M=H.shape[1]-1
    def __call__(self, d):
        a = np.abs(d); ax = np.argmax(a,1); r=np.arange(len(d))
        maj = a[r,ax]
        f = ax*2 + (d[r,ax]<0)
        u = d[r,np.where(ax==0,1,0)]/maj; v = d[r,np.where(ax==2,1,2)]/maj
        u = (np.arctan(u)*4/np.pi+1)*0.5*self.M; v=(np.arctan(v)*4/np.pi+1)*0.5*self.M
        i = np.clip(u.astype(np.int64),0,self.M-1); j=np.clip(v.astype(np.int64),0,self.M-1)
        fu=u-i; fv=v-j; H=self.H
        return (H[f,i,j]*(1-fu)*(1-fv)+H[f,i+1,j]*fu*(1-fv)+H[f,i,j+1]*(1-fu)*fv+H[f,i+1,j+1]*fu*fv)
