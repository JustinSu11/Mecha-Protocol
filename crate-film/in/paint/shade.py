# grade.py, plus round smoke: each puff gets a lit and a dark side, and fire lights the smoke next to it
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
S='/tmp/w/fire/out/'; O='/tmp/w/paint/out/'
def cell(a):
    c=a[...,:3]; al=a[...,3]; r,g,b=c[...,0],c[...,1],c[...,2]; mx=c.max(2)+1e-4; sat=(mx-c.min(2))/mx
    hot=np.clip((sat-0.55)/0.2,0,1); hot=hot*hot*(3-2*hot); hot=np.maximum(hot,np.clip((mx-0.86)/0.1,0,1))
    w=(1-hot)*al; l=0.3*r+0.5*g+0.2*b
    s=np.clip((l-0.12)/0.4,0,1)**1.35
    shade=0
    for sig,k in ((2.2,.5),(5,.9),(11,1.1)):
        h=G(w,sig)*sig*k; gy,gx=np.gradient(h); shade=shade+(gx*0.55+gy*0.83)   # light from the upper left
    shade=np.tanh(shade*1.5)
    s=np.clip(s*(0.72+0.5*shade)+0.10*shade,0,1)
    smoke=np.stack([0.075+0.46*s,0.05+0.35*s,0.075+0.36*s],2)
    near=np.clip(G(hot*al*np.clip(mx,0,1),7)*1.5-0.12,0,1)[...,None]
    smoke=smoke+near*np.array([0.34,0.10,0.02])*(0.65-0.35*shade)[...,None]
    o=a.copy(); o[...,:3]=c*hot[...,None]+smoke*(1-hot[...,None]); return o
for n in ('fireball-1','fireball-2','fireball-3','fireball-4','puff'):
    a=np.asarray(Image.open(S+n+'.png').convert('RGBA')).astype(np.float32)/255
    k=a.shape[0]//(4 if n!='puff' else 8); o=a.copy()
    for y in range(0,a.shape[0],k):
        for x in range(0,a.shape[1],k): o[y:y+k,x:x+k]=cell(a[y:y+k,x:x+k])
    Image.fromarray((np.clip(o,0,1)*255).astype('uint8'),'RGBA').save((O if n!='puff' else '/tmp/w/f21/')+n+'.png')
ims=[Image.open(O+f'fireball-{i}.png') for i in (1,2,3,4)]
W=Image.new('RGB',(4*512,2*512),(90,170,200))
for j,f in enumerate((12,18,23,28,34,40,46,52)):
    q,c=divmod(f,16); im=ims[q].crop((c%4*256,c//4*256,c%4*256+256,c//4*256+256)).resize((512,512)); W.paste(im,(j%4*512,j//4*512),im)
W.save('/tmp/w/f21/shade.jpg',quality=88)
