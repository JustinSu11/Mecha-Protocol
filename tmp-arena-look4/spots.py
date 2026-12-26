"""Finds a free place for the mech and the pilot in the pictures from inside a place, and writes critic.luau anew."""
import json,re,sys,math
import numpy as np
sys.path[:0]=['/tmp/look3','/tmp/every/models/map']
from glb import every
w=json.load(open('/tmp/w33.json')); M={m['name']:m for m in w['models']}
G=every('/tmp/out33')
size={}
for m in w['models']:
    pts=[G[x['name']][0] for x in m['meshes'] if x['name'] in G]
    lo=np.min([p.min(0) for p in pts],0); hi=np.max([p.max(0) for p in pts],0); size[m['name']]=(lo,hi)
src=open('/tmp/lookwt/tmp-arena-look/play/critic.luau').read()
Map=open('/tmp/map16/Map.luau').read()
sites=[tuple(map(float,x)) for x in re.findall(r'Vector3\.new\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)',Map[Map.index('sites'):])[:10]]
rolls={k:re.findall(r'\{ "(\w+)", ([\d.]+) \}',src[src.index(f'\t\t{k} = {{'):].split('\t\t},\n\t\t')[0] if k=='a' else src[src.index(f'\t\t{k} = {{'):src.index('views =')]) for k in 'ac'}
rolls={k:v[:10] for k,v in rolls.items()}
import arena_export as land
_h=land.grown(dict(np.load('/tmp/land16.npz'))['h'].astype(float))
def H(p): return _h[int(np.clip(round((-p[1]/2.5+3200)/4),0,1600)),int(np.clip(round((p[0]/2.5+3200)/4),0,1600))]
def level(p): return max(abs(H((p[0]+a,p[1]+c))-H(p)) for a in(-45,0,45) for c in (-45,0,45))<9
def boxes(name,low=None):
    m=M[name]; r=[]
    for s in m['solid']:
        a=s['at']; R=np.array(a[3:12]).reshape(3,3); half=np.abs(R)@(np.array(s['size'])/2)
        r.append((a[0]-half[0],a[0]+half[0],a[2]-half[2],a[2]+half[2],a[1]+half[1]))
    for kind in ('small','rocks'):
        for t in m.get(kind) or []:
            a=t['at']; sc=np.array(t.get('scale') or [1,1,1]); lo,hi=size[t['piece']]
            if len(a)<12: continue
            R=np.array(a[3:12]).reshape(3,3); c=R@((lo+hi)/2*sc)+np.array(a[:3]); half=np.abs(R)@((hi-lo)/2*sc)
            if c[1]+half[1]>(low or (55 if kind=='small' else 22)): r.append((c[0]-half[0],c[0]+half[0],c[2]-half[2],c[2]+half[2],c[1]+half[1]))
    return np.array(r)
def free(view):
    b=re.search(r'\t\t%s = \{\n(.*?)\n\t\t\},'%view,src,re.S).group(1)
    f=np.array([float(x) for x in re.search(r'from = Vector3\.new\((.*?)\)',b).group(1).split(',')]); at=np.array([float(x) for x in re.search(r'at = Vector3\.new\((.*?)\)',b).group(1).split(',')]); wide=float(re.search(r'wide = ([\d.]+)',b).group(1)); roll=re.search(r'roll = "(\w)"',b).group(1)
    k=min(range(10),key=lambda i: math.hypot(sites[i][0]-at[0],sites[i][2]-at[2])); name,turn=rolls[roll][k]; turn=float(turn)
    B=boxes(name); site=np.array(sites[k]); c,s=math.cos(turn),math.sin(turn)
    def local(p): d=p-site[[0,2]]; return np.array([c*d[0]-s*d[1], s*d[0]+c*d[1]])
    view_=(at-f)[[0,2]]; view_/=np.hypot(*view_); side=np.array([-view_[1],view_[0]])
    best=[]
    for d in range(260,900,20):
        for u in np.linspace(-0.62,0.62,25):
            p=f[[0,2]]+view_*d+side*u*d*math.tan(math.radians(wide/2)); q=local(p)
            gap=np.hypot(np.maximum(np.maximum(B[:,0]-q[0],q[0]-B[:,1]),0),np.maximum(np.maximum(B[:,2]-q[1],q[1]-B[:,3]),0)).min()
            # nothing tall in the way
            hid=0
            for t in np.linspace(.15,.9,16):
                r=local(f[[0,2]]+(p-f[[0,2]])*t); h=f[1]-site[1]+(60-(f[1]-site[1]))*t
                hid+=bool(((B[:,0]-6<r[0])&(r[0]<B[:,1]+6)&(B[:,2]-6<r[1])&(r[1]<B[:,3]+6)&(B[:,4]>h-25)).any())
            if gap>30 and hid==0 and level(p): best.append((abs(d-380)/200+abs(abs(u)-.38)+max(0,52-gap)/12,p,d,u,gap))
    if not best: return name,None
    b=min(best,key=lambda x:x[0]); p,u=b[1],b[3]; L=boxes(name,3)
    spots=[]
    for a in np.linspace(0,2*math.pi,48,endpoint=False):
        for r in (62,72,85,100):
            o=p+r*np.array([math.cos(a),math.sin(a)]); q=local(o); gap=np.hypot(np.maximum(np.maximum(L[:,0]-q[0],q[0]-L[:,1]),0),np.maximum(np.maximum(L[:,2]-q[1],q[1]-L[:,3]),0)).min()
            toward=-(o-p)@view_/r
            if gap>5: spots.append((r/60-toward*1.5,o))
    pil=min(spots,key=lambda x:x[0])[1] if spots else p-view_*70
    # The mech looks past the camera, the pilot toward it.
    look=-view_*0.9+side*(-0.45 if u>0 else 0.45); look/=np.hypot(*look)
    return name,b,pil,look

def open_(f,at,wide,want):
    f=np.array(f,float); at=np.array(at,float); v=(at-f)[[0,2]]; v/=np.hypot(*v); side=np.array([-v[1],v[0]]); best=[]
    tip=math.degrees(math.atan2(at[1]-f[1],np.hypot(*(at-f)[[0,2]])))
    for d in range(300,1900,20):
        for u in np.linspace(-.7,.7,29):
            p=f[[0,2]]+v*d+side*u*d*math.tan(math.radians(wide/2)); z=H(p)
            a=math.degrees(math.atan2(z-f[1],d))-tip
            if not level(p) or a<-0.42*wide*9/16*1.1 or a>5: continue
            if any(H(f[[0,2]]+(p-f[[0,2]])*t)>f[1]+(z+40-f[1])*t for t in np.linspace(.05,.95,40)): continue
            best.append((abs(d-want)/300+abs(abs(u)-.42),p,d,u))
    if not best: return None
    b=min(best,key=lambda x:x[0]); p,u=b[1],b[3]; look=-v*.9+side*(-.45 if u>0 else .45); pil=p-v*62+side*(-34 if u>0 else 34)
    return b,pil,look
HERO=((-2700,420,1900),(-300,330,100),66)

def main(out):
    global src
    new=src
    def put(v,mech,look,pil,way):
        global src
        nonlocal new
        i=new.index(f'\t\t{v} = {{\n'); j=new.index('\n\t\t},',i); b=new[i:j]
        b=re.sub(r'mechs = \{.*\},',lambda _:'mechs = { { %.1f, %.1f, %.3f, %.3f } },'%(*mech,*look),b)
        b=re.sub(r'pilots = \{.*\},',lambda _:'pilots = { { %.1f, %.1f, %.3f, %.3f } },'%(*pil,*way),b); new=new[:i]+b+new[j:]
    for v in re.findall(r'\t\t(\w+_in|tank_farm|\w+_up) = \{',src):
        r=free(v)
        if r[1] is None: print(v,'stays'); continue
        n,b,pil,look=r; print(v,np.round(b[1]),b[2],round(float(b[3]),2)); put(v,b[1],look,pil,look)
    for v in ('edge','air','air2','heap','near','back','robot_wreck'):
        b=re.search(r'\t\t%s = \{\n(.*?)\n\t\t\},'%v,src,re.S).group(1); g=lambda k:[float(x) for x in re.search(k+r' = Vector3\.new\((.*?)\)',b).group(1).split(',')]
        m=[float(x) for x in re.search(r'mechs = \{ \{ (.*?) \}',b).group(1).split(',')]
        if level(m[:2]): continue
        r=open_(g('from'),g('at'),float(re.search(r'wide = ([\d.]+)',b).group(1)),700)
        print(v,None if r is None else (r[0][1:],H(r[0][1])))
        if r: put(v,r[0][1],r[2],r[1],r[2])
    r=open_(*HERO,650); print('hero',H((HERO[0][0],HERO[0][2])),r and r[0][1:])
    new=new.replace('\tviews = {\n','\tviews = {\n\t\thero = {\n\t\t\troll = "a",\n\t\t\tfrom = Vector3.new(-2700.0, 420.0, 1900.0),\n\t\t\tat = Vector3.new(-300.0, 330.0, 100.0),\n\t\t\twide = 66.0,\n\t\t\tmechs = { { %.1f, %.1f, %.3f, %.3f } },\n\t\t\tpilots = { { %.1f, %.1f, %.3f, %.3f } },\n\t\t},\n'%(*r[0][1],*r[2],*r[1],*r[2]),1)
    open(out,'w').write(new)
if __name__=='__main__': main(sys.argv[1])
