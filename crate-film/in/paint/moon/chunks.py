import sys; sys.path.insert(0,'/tmp/w/act/moon')
from lib import *
from render import *

pts = np.random.default_rng(8).uniform(-1.15,1.15,(34000,3))
rr = np.linalg.norm(pts,axis=1); vein = cKDTree(pts[(rr>0.35)&(rr<1.12)])

def molten(p, depth):
    """colour of broken rock; depth 0 at the outer skin, 1 deep inside"""
    q = p + vec3noise(p,13,3,131)*0.045
    d,_ = vein.query(q,k=2,workers=3); edge = d[:,1]-d[:,0]
    big = fbm(p,5,3,0.6,133)
    wide = 0.0035 + 0.013*np.clip(big+0.3+0.5*(depth-0.5),0,1)
    line = np.exp(-(edge/wide)**2); glow = np.exp(-edge/(wide*2.6))
    hot = smooth(0.30,0.62,fbm(q,7,4,0.6,134)+0.22*(depth-0.45))
    v = np.maximum(line*(0.66+0.30*depth), glow*(0.27+0.27*depth))
    v = np.maximum(v, hot*0.98)*(0.80+0.30*np.clip(depth,0,1))
    grain = fbm(p,45,4,0.65,135); g2 = ridged(p,16,4,0.6,136)
    rock = np.array([0.17,0.085,0.12]) * (0.55+1.6*np.clip(g2-0.45,0,1)+0.7*grain)[:,None]
    rock += np.array([0.30,0.05,0.02])*(0.25+0.75*depth)[:,None]*smooth(-0.3,0.4,big)[:,None]
    c = heat(np.clip(v+0.05*grain,0,1))
    a = smooth(0.14,0.52,v)[:,None]
    return rock*(1-a)+c*a, a[:,0]

def subdivide(Vd, F):
    E = np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]])
    U,inv = np.unique(np.sort(E,1),axis=0,return_inverse=True)
    n=len(Vd); m=len(F); inv=inv.ravel()
    mid = norm(Vd[U[:,0]]+Vd[U[:,1]]); cen = norm(Vd[F].sum(1))
    e = (n+inv).reshape(4,m).T; c = n+len(U)+np.arange(m)
    newF = np.concatenate([np.stack([F[:,k],e[:,k],c,e[:,(k-1)%4]],1) for k in range(4)])
    parents = (U,F)
    return np.concatenate([Vd,mid,cen]), newF, parents

def interp(x, parents):
    U,F = parents
    return np.concatenate([x, (x[U[:,0]]+x[U[:,1]])/2, x[F].mean(1)])

def rot(axis, ang):
    a=norm(np.array(axis,float)); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3)+np.sin(ang)*K+(1-np.cos(ang))*K@K

def plates(p):
    d,_ = vein.query(p + vec3noise(p,13,3,131)*0.045,k=2,workers=3)
    return smooth(0.0,0.032,d[:,1]-d[:,0]), np.clip(1-d[:,0]/0.07,0,1)

def disp(p, amp):
    t = vec3noise(p,9,3,141)*1.0 + vec3noise(p,27,3,142)*0.45
    r = (ridged(p,14,3,0.6,143)-0.55)*0.8
    pl,dome = plates(p)
    side = vec3noise(p,6,2,144)
    return (t + norm(p)*r[:,None]*0.6)*amp*0.85 + norm(side)*((pl*0.6+dome*0.8-0.6)*amp*0.36)[:,None]

def build(k):
    # a face belongs to the label of its middle
    cl = FACE_LAB
    F = Q[cl==k]
    used = np.unique(F); m=np.full(len(V),-1); m[used]=np.arange(len(used))
    F = m[F]; d = V[used]; hh=h[used]; al=alb[used]; cv=cav[used]; ds=dist[used]
    # round off the one-quad steps along the outline
    E = np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]])
    code = E.min(1).astype(np.int64)*len(d)+E.max(1)
    _,inv,cnt = np.unique(code,return_inverse=True,return_counts=True)
    Be = E[cnt[inv.ravel()]==1]
    for it in range(4):
        acc = np.zeros_like(d); num=np.zeros(len(d))
        np.add.at(acc,Be[:,0],d[Be[:,1]]); np.add.at(acc,Be[:,1],d[Be[:,0]])
        np.add.at(num,Be[:,0],1); np.add.at(num,Be[:,1],1)
        b = num>0
        d[b] = norm(0.5*d[b]+0.5*acc[b]/num[b][:,None])
    levels = 2 if len(F)<30000 else (1 if len(F)<120000 else 0)
    for l in range(levels):
        d,F,par = subdivide(d,F)
        hh,cv,ds = interp(hh,par),interp(cv,par),interp(ds,par); al=interp(al,par)
        fine = fbm(d,120*(l+1),3,0.6,151+l)
        hh = hh + fine*0.0009/(l+1); al = al*(1+0.05*fine)[:,None]; cv = cv + fine*0.2
    return d,F,hh,al,cv,ds

def chunk(k, group):
    d,F,hh,al,cv,ds = build(k)
    P = d*(1+hh)[:,None]
    cen = norm(P.mean(0))
    rng = np.random.default_rng(200+k)
    front = d[:,2]>0.05
    lo, hi = P[front,:2].min(0), P[front,:2].max(0)
    mid = (lo+hi)/2
    # turn outward so that the walls facing the hit come into view
    xy = cen[:2]; s = np.linalg.norm(xy)
    out = xy/s if s>0.08 else norm(rng.normal(size=2))
    ang = np.radians({0:32,1:25,2:-17}[group]+rng.uniform(-2,3))
    R = rot([-out[1],out[0],0], ang)
    R = rot([0,0,1], np.radians(rng.uniform(-6,6)))@R
    pivot = P.mean(0)

    depth = {0:0.21,1:0.29,2:0.36}[group]
    r_in = 1-depth
    amp = {0:0.022,1:0.030,2:0.036}[group]
    # outline edges of the patch
    E = np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]])
    key = np.sort(E,1); code = key[:,0].astype(np.int64)*len(d)+key[:,1]
    _,inv,cnt = np.unique(code,return_inverse=True,return_counts=True)
    B_ = E[cnt[inv.ravel()]==1]
    bv = np.unique(B_); bi = np.full(len(d),-1); bi[bv]=np.arange(len(bv)); Eb=bi[B_]
    L = 70; nb=len(bv)
    u = d[bv]; top = P[bv]
    layers=[]; deps=[]
    for j in range(L+1):
        t=j/L
        rad = (1+hh[bv])*(1-t) + r_in*t
        base = u*rad[:,None]
        p = base + disp(base,amp)*smooth(0,0.09,t)
        layers.append(p); deps.append(np.full(nb,t))
    WV = np.concatenate(layers); wd = np.concatenate(deps)
    j = np.arange(L)[:,None]*nb
    a,b = Eb[:,0],Eb[:,1]
    WF = np.stack([(j+b).ravel(),(j+a).ravel(),(j+nb+a).ravel(),(j+nb+b).ravel()],1)
    # floor
    base = d*r_in
    CV = base + disp(base,amp)
    CF = F[:,::-1]

    def rock(Pm, Fm, dep):
        col,em = molten(Pm, dep)
        n = vnormals(Pm,Fm) @ R.T
        n *= np.sign(n[:,2:3]+0.25)   # seen faces point at the camera
        lit = 0.55 + 0.95*np.clip(n@KEY,0,None) 
        shade = WARM*np.clip(n@KEY,0,None)[:,None]*0.9 + COOL*(0.35+0.5*np.clip(n@FILL,0,None))[:,None] + 0.1
        return np.clip(col*(shade*(1-em[:,None]) + em[:,None]),0,1)

    wc = rock(WV, WF, wd)
    # a white-hot lip just under the skin
    lip = np.exp(-((wd-0.05)/0.045)**2)*smooth(-0.25,0.35,fbm(WV,11,3,0.6,161))
    wc = np.maximum(wc, heat(0.84*lip)*smooth(0.05,0.4,lip)[:,None])
    low = smooth(0.55,1.0,wd)*(0.5+0.5*smooth(-0.3,0.4,fbm(WV,7,3,0.6,163)))
    wc = np.clip(wc + np.array([0.55,0.17,0.02])*low[:,None],0,1)
    cc = rock(CV, CF, np.full(len(CV),0.9))

    Reff = rot_part(R,0.55)
    sc_col = surface_color(d, vnormals(P,F), hh, al, cv, Reff)
    rim = np.exp(-ds/0.0065); halo = np.exp(-ds/0.022)*(0.6+0.4*fbm(d,25,2,0.6,162))
    sc_col = sc_col + (np.array([1.0,0.36,0.05])-sc_col)*np.clip(halo*0.75,0,1)[:,None]
    sc_col = sc_col + (heat(0.62+0.3*rim)-sc_col)*np.clip(rim*1.2,0,1)[:,None]

    meshes = [(P,F,np.clip(sc_col,0,1)),(WV,WF,wc),(CV,CF,cc)]
    turned = [((p-pivot)@R.T+pivot, f, c) for p,f,c in meshes]
    allp = np.concatenate([t[0][np.unique(t[1])] for t in turned])
    mn,mx = allp[:,:2].min(0), allp[:,:2].max(0)
    size = float((mx-mn).max()/0.90); c = (mn+mx)/2
    sc = setup(512, size, c)
    for p,f,col in turned: add_mesh(sc,p,f,col)
    img = sharpen(render(sc, W+'chunk_raw.png'),0.4)
    return bleed(img), {'x':round(float(mid[0]),4),'y':round(float(mid[1]),4),'size':round(size,4)}

def rot_part(R, f):
    ang = np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    ax = np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(ang))
    return rot(ax, ang*f)

FACE_LAB = cells(norm(V[Q].mean(1)))[0]

if __name__=='__main__':
    t=time.time()
    # reading order: 4 big, 6 middle, 6 small
    order = [(k,2) for k in range(12,16)]+[(k,1) for k in range(6,12)]+[(k,0) for k in range(6)]
    atlas = np.zeros((2048,2048,4),np.uint8); meta=[]
    only = [int(a) for a in sys.argv[1:]]
    for n,(k,g) in enumerate(order):
        if only and n not in only: continue
        img,m = chunk(k,g); meta.append(m)
        atlas[n//4*512:n//4*512+512, n%4*512:n%4*512+512]=img
        print('chunk',n,k,m,time.time()-t,flush=True)
    Image.fromarray(atlas,'RGBA').save(OUT+'moon-chunks.png' if not only else W+'test.png', optimize=True)
    if not only: json.dump(meta, open(W+'chunks.json','w'), indent=1)
