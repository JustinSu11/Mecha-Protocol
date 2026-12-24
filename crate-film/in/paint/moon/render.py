import sys; sys.path.insert(0,'/tmp/w/act/moon')
from lib import *
import bpy, time, json
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
W='/tmp/w/act/moon/'; OUT='/tmp/w/paint/out/'
B = np.load(W+'base.npz'); V,Q,h,alb,cav,lab,dist = [B[k] for k in ('V','Q','h','alb','cav','lab','dist')]
hm = HeightMap(B['H'])
KEY = norm(np.array([-0.70,0.52,0.49])); WARM=np.array([1.0,0.914,0.80]); COOL=np.array([0.353,0.42,0.847])
FILL = norm(np.array([0.75,-0.45,0.48]))

def vnormals(P, F):
    n = np.zeros((len(P),3))
    fn = np.cross(P[F[:,2]]-P[F[:,0]], P[F[:,3]]-P[F[:,1]])
    for k in range(4):
        for c in range(3): n[:,c]+=np.bincount(F[:,k],fn[:,c],len(P))
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)

def heat(x):
    """molten ramp, x 0..1"""
    xs=[0,0.18,0.38,0.58,0.76,0.9,1.0]
    cs=np.array([[.10,.02,.05],[.38,.03,.04],[.82,.14,.02],[1,.42,.03],[1,.70,.14],[1,.90,.50],[1,.99,.92]])
    return np.stack([np.interp(x,xs,cs[:,i]) for i in range(3)],1)

def surface_color(d, Nm, hh, albedo, cv, Rm):
    """d object dirs, Nm object normals, Rm object->world rotation used for light"""
    L = Rm.T@KEY; F = Rm.T@FILL; Vw = Rm.T@np.array([0,0,1.0])
    # exaggerate relief for crisp shading
    Ns = norm(d + (Nm - d*np.einsum('ij,ij->i',Nm,d)[:,None])*1.25)
    ndl = Ns@L
    macro = d@L
    lit = np.where(macro>-0.25)[0]
    sh = np.ones(len(d))
    P = d[lit]*(1+hh[lit])[:,None]
    occ = np.zeros(len(lit))
    for s in (0.004,0.008,0.014,0.022,0.033,0.048,0.07,0.10,0.14):
        Qp = P + L*s; r = np.linalg.norm(Qp,axis=1)
        occ = np.maximum(occ, np.clip((hm(Qp/r[:,None]) - (r-1))/(0.0006+0.022*s),0,1))
    sh[lit] = 1-occ*0.92
    diff = np.clip(ndl,0,None)**0.85 * sh * smooth(-0.08,0.22,macro)
    key = WARM*(diff*1.22)[:,None]
    fl = np.clip(Ns@F,0,None)
    amb = COOL*(0.30 + 0.46*fl)[:,None] + np.array([0.035,0.02,0.07])
    day = smooth(-0.05,0.45,macro)[:,None]
    light = key + amb*(1-0.62*day)
    c = albedo*light*(1+0.20*cv)[:,None]
    # contrast + soft shoulder
    c = np.where(c>0.82, 0.82+0.18*np.tanh((c-0.82)/0.18), c)
    # rim: thin bright edge on the shadow side, soft violet halo inside it
    nv = np.clip(d@Vw,0,1); fres = np.sqrt(np.clip(1-nv*nv,0,1))   # 0 centre .. 1 limb
    wd = d@Rm.T
    side = smooth(-0.35,0.75, wd[:,0]*0.66 - wd[:,1]*0.75)
    rim = smooth(0.968,0.996,fres)*side
    halo = smooth(0.72,1.0,fres)**2*side
    c = c + np.array([0.22,0.12,0.36])*halo[:,None]
    c = c + (np.array([0.82,0.93,1.0])-c)*(rim*0.82)[:,None]
    edge = smooth(0.95,1.0,fres)*smooth(0.0,0.6,wd@KEY)
    c = c + (np.array([1.0,0.97,0.90])-c)*(edge*0.6)[:,None]
    return np.clip(c,0,1)

# ---------- blender ----------
def setup(res, scale, center):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'
    sc.cycles.samples=12; sc.cycles.use_adaptive_sampling=False; sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0; sc.cycles.filter_width=1.25
    sc.render.threads_mode='FIXED'; sc.render.threads=3
    sc.render.resolution_x=sc.render.resolution_y=res; sc.render.film_transparent=True
    sc.view_settings.view_transform='Raw'; sc.render.dither_intensity=0.5
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    cam = bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=scale
    o = bpy.data.objects.new('c',cam); sc.collection.objects.link(o); sc.camera=o
    o.location=(center[0],center[1],10)
    return sc

def add_mesh(sc, P, F, col):
    me = bpy.data.meshes.new('m')
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F),dtype=np.int32)*F.shape[1])
    me.update()
    a = me.color_attributes.new('c','FLOAT_COLOR','POINT')
    a.data.foreach_set('color', np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    m = bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='c'
    em = nt.nodes.new('ShaderNodeEmission'); out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(at.outputs['Color'],em.inputs['Color']); nt.links.new(em.outputs[0],out.inputs['Surface'])
    me.materials.append(m)
    ob = bpy.data.objects.new('m',me); sc.collection.objects.link(ob)

def bleed(a):
    """fill the colour of clear pixels from the nearest solid one"""
    solid = a[...,3]>8
    idx = distance_transform_edt(~solid, return_distances=False, return_indices=True)
    out = a.copy(); clear = a[...,3]==0
    out[...,:3][clear] = a[...,:3][idx[0][clear], idx[1][clear]]
    return out

def render(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return np.array(Image.open(path).convert('RGBA'))

def save(a, name):
    Image.fromarray(bleed(a),'RGBA').save(OUT+name, optimize=True)

def sharpen(a, amt=0.5):
    f = a.astype(np.float32); al=f[...,3:]/255
    num = gaussian_filter(f[...,:3]*al,(1.1,1.1,0)); den=gaussian_filter(al,(1.1,1.1,0))
    bl = num/np.maximum(den,1e-4)
    f[...,:3] = np.where(al>0.05, np.clip(f[...,:3]+amt*(f[...,:3]-bl),0,255), f[...,:3])
    return f.astype(np.uint8)

def moon():
    t=time.time()
    P = V*(1+h)[:,None]
    Nm = vnormals(P,Q)
    col = surface_color(V,Nm,h,alb,cav,np.eye(3))
    print('shade',time.time()-t)
    sc = setup(1024, 2/0.92, (0,0)); add_mesh(sc,P,Q,col)
    a = sharpen(render(sc, W+'moon_raw.png'))
    save(a,'moon.png'); print('moon',time.time()-t)
if __name__=='__main__':
    moon()
