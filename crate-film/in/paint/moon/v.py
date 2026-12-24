exec(open('/tmp/w/act/moon/over.py').read())
P='/tmp/w/paint/out/'
bg=sky(2048,1024)
bg=over(bg,P+'moon.png',0,0,1024); bg=over(bg,P+'moon-cracks.png',0,0,1024)
bg=over(bg,P+'moon-core.png',1024,0,1024)
Image.fromarray(bg.astype(np.uint8)).resize((1600,800),Image.LANCZOS).save('v.jpg',quality=93)
