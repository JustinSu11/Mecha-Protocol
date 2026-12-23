# The shield once the crate went through: its hexagons are gone around the hit. Its hole has the shape of the one in broken.png.
import numpy as np,cv2
O='/tmp/w/paint/out/'; g=np.random.default_rng(3)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
N=1024; X,Y=np.meshgrid((np.arange(N)+.5)/N*2-1,(np.arange(N)+.5)/N*2-1); R=np.hypot(X,Y); s=.085
q=(np.sqrt(3)/3*X/s-Y/s/3); r=2/3*Y/s; cy=-q-r; rx,ry,rz=np.round(q),np.round(cy),np.round(r); dx,dy,dz=abs(rx-q),abs(ry-cy),abs(rz-r)
m=(dx>dy)&(dx>dz); rx=np.where(m,-ry-rz,rx); m2=~m&(dy>dz); rz=np.where(~m&~m2,-rx-ry,rz)
hx=(np.sqrt(3)*rx+np.sqrt(3)/2*rz)*s; hy=1.5*rz*s; ex,ey=(X-hx)/s,(Y-hy)/s
d=np.maximum(np.abs(ex),np.maximum(np.abs(.5*ex+np.sqrt(3)/2*ey),np.abs(.5*ex-np.sqrt(3)/2*ey)))/(np.sqrt(3)/2)
hr=np.hypot(hx,hy); k=np.random.default_rng(4).random(4096)[((rx*73+rz*179).astype(int))%4096]
gone=(hr<.27+.10*(k-.5)*2)|((hr<.47)&(k>.72))|((hr<.62)&(k>.93))
line=sm(.86,.965,d)+.35*np.exp(-(1-d)/.10); on=.9*np.exp(-((hr-.40)/.20)**2)+.35*np.exp(-((hr-.7)/.12)**2); fill=on*(.08+.5*k**3)*(.5+.5*d**3)
a=(line*(.14+.9*on)+fill)*sm(1,.62,R)*~gone
cv2.imwrite(O+'gap.png',np.dstack([np.full((N,N,3),255.),np.clip(np.clip(a,0,1)*255+g.random((N,N))-.5,0,255)]).round().astype(np.uint8))
v=np.clip(a,0,1)[...,None]*np.array([255,220,160])+np.array([40,24,16])*(1-np.clip(a,0,1)[...,None]); b=cv2.imread(O+'broken.png',-1)[...,3:]/255.
cv2.imwrite('/tmp/w/view.jpg',cv2.resize(v*(1-b)+b*np.array([90,90,255]),(700,700),interpolation=cv2.INTER_AREA))
