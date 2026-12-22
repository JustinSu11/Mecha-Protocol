"""Makes the patterns of the four kinds of body block: one tile for each cell, as a color and a normal picture.

Run: python3 models/kit/surfaces.py <folder>. It needs numpy and Pillow. The pictures are solid and light, because the
color of the block tints them. In Studio each pair becomes a MaterialVariant on Metal in MaterialService, 10 studs a tile,
with the name in src/shared/Chassis.luau. Justin approved the look on 2026-12-22.
"""
import sys
from pathlib import Path


import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N=512; S=2
SOFT,LIFT={'Medium':.5,'Light':.7,'Compact':.5},{'Light':1.17}
def canvas(v): return Image.new('L',(N*S,N*S),v)
def P(*a): return [x*S for x in a]
def blur(im,r): return im.filter(ImageFilter.GaussianBlur(r*S))
def plate(gap,bevel,base=200):
    im=canvas(40); d=ImageDraw.Draw(im)
    d.rectangle(P(gap,gap,N-gap,N-gap),fill=base); return blur(im,bevel)
def medium(): return plate(5,3),{}
def heavy():
    h=plate(4,4,120); d2=canvas(0); d=ImageDraw.Draw(d2)
    c=78; a,b=46,N-46
    d.polygon(P(a+c,a,b-c,a,b,a+c,b,b-c,b-c,b,a+c,b,a,b-c,a,a+c),fill=130)
    h=Image.fromarray(np.clip(np.asarray(h,int)+np.asarray(blur(d2,4),int),0,255).astype('uint8'))
    b2=canvas(0); d=ImageDraw.Draw(b2)
    for x in (48,N-48):
        for y in (48,N-48):
            d.regular_polygon((x*S,y*S,25*S),6,fill=110)
    h=Image.fromarray(np.clip(np.asarray(h,int)+np.asarray(blur(b2,2),int),0,255).astype('uint8'))
    g=canvas(0); d=ImageDraw.Draw(g)
    for y in (206,256,306): d.rounded_rectangle(P(150,y-9,N-150,y+9),radius=9*S,fill=90)
    h=Image.fromarray(np.clip(np.asarray(h,int)-np.asarray(blur(g,2.5),int),0,255).astype('uint8'))
    return h,{}
def light():
    # An X of ribs with four hollows between them, like the milled panels of aircraft.
    h=plate(5,3); p=canvas(0); d=ImageDraw.Draw(p); e,m,c=40,256,26
    for k in range(4):
        def f(x,y):
            for _ in range(k): x,y=N-y,x
            return x,y
        d.polygon(P(*[v for q in (f(e+c+14,e),f(N-e-c-14,e),f(m+16,m-c-14),f(m-16,m-c-14)) for v in q]),fill=255)
    r=canvas(0); d=ImageDraw.Draw(r); d.ellipse(P(m-46,m-46,m+46,m+46),fill=30); d.ellipse(P(m-20,m-20,m+20,m+20),fill=0)
    d2=ImageDraw.Draw(p); d2.ellipse(P(m-20,m-20,m+20,m+20),fill=255)
    a=np.asarray(h,int)+np.asarray(blur(r,3),int)-np.asarray(blur(p,3),int)*75//255
    return Image.fromarray(np.clip(a,0,255).astype('uint8')),{'hole':p}
def compact():
    h=plate(5,3); t=canvas(0); d=ImageDraw.Draw(t); W=7
    def line(*p):
        d.line(P(*p),fill=255,width=W*S,joint='curve')
        for i in (0,len(p)-2):
            x,y=p[i],p[i+1]
            if 20<x<N-20 and 20<y<N-20: d.ellipse(P(x-12,y-12,x+12,y+12),fill=255)
    d.rounded_rectangle(P(178,178,334,334),radius=18*S,outline=255,width=W*S)
    # Every run leaves the tile where the same one comes back in on the other side.
    for k in (210,256,302):
        line(k,178,k,110 if k!=256 else 0); line(k,334,k,402 if k!=256 else N)
        line(178,k,110 if k!=256 else 0,k); line(334,k,402 if k!=256 else N,k)
    for sx in (0,1):
        for sy in (0,1):
            f=lambda x,y:(N-x if sx else x,N-y if sy else y)
            p=[f(0,96),f(60,96),f(96,60),f(96,0)]; d.line(P(*[v for q in p for v in q]),fill=255,width=W*S,joint='curve')
            x,y=f(130,130); d.ellipse(P(x-11,y-11,x+11,y+11),fill=255)
    a=np.clip(np.asarray(h,int)-np.asarray(blur(t,1.6),int)*45//255,0,255)
    return Image.fromarray(a.astype('uint8')),{'trace':t}
def save(name,h,m,strength):
    h=h.resize((N,N),Image.LANCZOS); a=np.asarray(h,float)/255
    gx=(np.roll(a,-1,1)-np.roll(a,1,1))*strength; gy=(np.roll(a,-1,0)-np.roll(a,1,0))*strength
    n=np.dstack([-gx,gy,np.ones_like(a)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(f'{name}_normal.png')
    wide=np.asarray(h.filter(ImageFilter.GaussianBlur(14)),float)/255
    ao=np.clip(1-(wide-a)*1.5,0,1.08)
    rng=np.random.default_rng(3); g=np.asarray(Image.fromarray((rng.random((N,N))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)),float)/255
    col=np.repeat((np.clip(.86*ao+(g-.5)*.12,0,1))[:,:,None],3,2)
    def noise(n,seed):
        q=np.random.default_rng(seed).random((n,n)); q=np.pad(q,2,mode='wrap')
        im=Image.fromarray((q*255).astype('uint8')).resize((N*(n+4)//n,)*2,Image.BICUBIC); o=2*N//n
        return np.asarray(im.crop((o,o,o+N,o+N)),float)/255
    cloud=noise(4,1)*.5+noise(9,2)*.3+noise(24,5)*.2; col*=(1-.42*np.clip(cloud-.42,0,.4))[:,:,None]
    edge=np.clip((a-wide)*5,0,1)*(noise(40,7)>.58); col=np.clip(col+(edge*.16)[:,:,None],0,1)
    if 'hole' in m:
        k=1-np.asarray(m['hole'].resize((N,N),Image.LANCZOS),float)/255; col*=(1-.30*k)[:,:,None]
    if 'trace' in m:
        k=np.asarray(m['trace'].resize((N,N),Image.LANCZOS),float)/255; col=col*(1-.34*k)[:,:,None]
    # Studio shows about twice the contrast of the picture that Justin approved, so the lines are drawn lighter here.
    if name.name in SOFT:
        mid=np.median(col); col=mid*LIFT.get(name.name,1)*(np.clip(col,.01,1)/mid)**SOFT[name.name]
    Image.fromarray((np.clip(col,0,1)*255).astype('uint8')).save(f'{name}_color.png')
OUT=Path(sys.argv[1]); OUT.mkdir(parents=True,exist_ok=True)
for name,f,strength in (('Medium',medium,3),('Heavy',heavy,5),('Light',light,3),('Compact',compact,3)):
    save(OUT/name,*f(),strength)
    # Meshes of one cell need the pattern moved by half a tile. See HALF in src/shared/PartBlock.luau.
    for kind in ('color','normal'):
        im=np.asarray(Image.open(OUT/f'{name}_{kind}.png'))
        Image.fromarray(np.roll(im,(N//2,N//2),(0,1))).save(OUT/f'{name}Half_{kind}.png')
