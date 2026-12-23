import numpy as np,cv2,sys
ids=[int(x) for x in sys.argv[1:]]
r=[]
for i in ids:
    a=np.fromfile(f'blast{i}.raw',np.float32).reshape(3,512,512); L=np.clip(a[0],0,1.2)[...,None]; A=a[1][...,None]; H=np.clip(a[2],0,1)[...,None]
    tint=np.array([90,70,255.])*.85+38; bg=np.array([70,40,25.]); c=bg*(1-A)+np.clip(L*tint,0,255)*A; c=c*(1-H*.9)+np.array([210,240,255.])*H*.9; r.append(np.clip(c,0,255))
rows=[np.hstack(r[k:k+4]) for k in range(0,len(r),4)]; cv2.imwrite('/tmp/w/blast.jpg',np.vstack(rows),[1,90])
