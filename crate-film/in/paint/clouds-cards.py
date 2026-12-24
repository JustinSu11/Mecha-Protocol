import numpy as np,subprocess,sys
from PIL import Image
N=int(sys.argv[1]); W='/tmp/w/cards/'
def ramp(x,st):
    xs=[a for a,_ in st]; return np.stack([np.interp(x,xs,[c[k]/255 for _,c in st]) for k in range(3)],-1)
def scr(a,c,k): return 1-(1-a)*(1-np.array(c)/255*np.clip(k,0,1)[...,None])
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
KIND=[('cloud-1',3,3.9,3.6),('cloud-2',8,4.7,2.0),('cloud-3',14,2.9,5.2)]
for name,seed,wd,ht in KIND:
    S=np.zeros((2*N,2*N,4),np.uint8)
    for t in range(4):
        subprocess.check_call([W+'card',str(N),str(seed),str(wd),str(ht),str(t*.34),'/tmp/w/act/sky/va.bin','/tmp/w/act/sky/vb.bin',W+'o.raw'])
        r=np.fromfile(W+'o.raw',np.float32).reshape(N,N,4); L,al,hh,q=[r[...,k] for k in range(4)]
        L=np.clip(L*1.08,0,1)
        c=ramp(L,[(0,(84,74,176)),(.16,(112,92,198)),(.32,(158,110,210)),(.46,(214,128,204)),(.60,(250,158,186)),(.74,(255,194,186)),(.88,(255,226,212)),(1,(255,246,228))])
        c=scr(c,(70,150,215),(1-sm(.1,.55,L))*sm(.45,1,hh)*.3); c=scr(c,(255,120,160),(1-sm(.1,.6,L))*(1-sm(0,.5,hh))*.25); c=scr(c,(255,214,130),q*.35)
        # Nothing touches the edge of its picture.
        u=(np.arange(N)+.5)/N*2-1; e=1-np.maximum(abs(u)[None],abs(u)[:,None]); al=al*sm(.0,.08,e); v=(np.arange(N)+.5)/N; dips=.02*np.sin(np.arange(N)/N*17+seed)+.012*np.sin(np.arange(N)/N*41+seed*2+t); al=al*(1-sm(.60,.725,v[:,None]+dips[None]))
        o=np.concatenate([np.clip(c,0,1),np.clip(al,0,1)[...,None]],-1); y,x=divmod(t,2); S[y*N:(y+1)*N,x*N:(x+1)*N]=(o*255).round()
    Image.fromarray(S,'RGBA').save(W+name+f'-{N}.png')
ims=[Image.open(W+n+f'-{N}.png') for n,*_ in KIND]
B=Image.new('RGB',(sum(i.width for i in ims),ims[0].height),(60,150,200)); x=0
for i in ims: B.paste(i,(x,0),i); x+=i.width
B.save(W+'see.jpg',quality=88)
