import numpy as np,cv2,subprocess,sys,time
# Noise that runs around the disc in long thin streaks. It has no seam, because it comes out of an FFT.
def noise(R,T,fr,ft,p,seed):
    g=np.random.default_rng(seed); k=np.fft.rfft2(g.standard_normal((R,T)).astype(np.float32))
    a=np.fft.fftfreq(R)[:,None]*R/fr; b=np.fft.rfftfreq(T)[None]*T/ft
    k*=1/(1+a*a+b*b)**(p/2); k[0,0]=0; n=np.fft.irfft2(k,(R,T)); n=(n-n.mean())/n.std(); return n
R,T=1024,4096
n=noise(R,T,30,3.0,2.5,3)*.62+noise(R,T,120,16,2.1,5)*.50+noise(R,T,9,2.2,3,8)*.50+noise(R,T,60,40,1.8,12)*.22
n=np.clip(.5+n*.27,0,1).astype(np.float32); n.tofile('/tmp/w/paint/tex.bin')
W,H,tilt,D,fov,roll,phase,out=sys.argv[1:9]
t=time.time(); subprocess.check_call(['/tmp/w/paint/hole',W,H,tilt,D,fov,roll,phase,'/tmp/w/paint/tex.bin','/tmp/w/paint/hole.raw']); print('drawn in',time.time()-t)
W,H=int(W),int(H); im=np.fromfile('/tmp/w/paint/hole.raw',np.float32).reshape(H,W,4)
c,a=im[...,:3],im[...,3]
# Film curve, so that the hot side stays colored.
c=1-np.exp(-c*1.15); 
s=np.where(a[...,None]>1e-3,c/np.maximum(a[...,None],1e-3),0); s=np.clip(s,0,1)
rgba=np.dstack([s[...,::-1],a]); 
# No hard border.
yy,xx=np.mgrid[0:H,0:W]; e=np.minimum(np.minimum(xx,W-1-xx)/ (W*.06),np.minimum(yy,H-1-yy)/(H*.06)); rgba[...,3]*=np.clip(e,0,1)
srgb=np.where(rgba[...,:3]<.0031308,rgba[...,:3]*12.92,1.055*rgba[...,:3]**(1/2.4)-.055)
g=np.random.default_rng(1).random((H,W,1))-.5
o=np.dstack([np.clip(srgb*255+g,0,255),np.clip(rgba[...,3:]*255+g,0,255)]).round().astype(np.uint8); cv2.imwrite(out,o)
v=(o[...,:3].astype(np.float32)*(o[...,3:]/255.)); v=v+np.array([30,12,14])*(1-o[...,3:]/255.); cv2.imwrite(out.replace('.png','-view.jpg'),v.astype(np.uint8),[1,90])
