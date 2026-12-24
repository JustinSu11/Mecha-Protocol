import json, numpy as np
exec(open('/tmp/w/act/moon/over.py').read())
P='/tmp/w/paint/out/'; W='/tmp/w/act/moon/'
S=4   # panels
pw,ph=960,960
atlas=Image.open(P+'moon-chunks.png'); meta=json.load(open(W+'chunks.json'))
def chunks(mult):
    # canvas in moon units: +-1.9 at x1.5
    C=2048; unit=C*0.46*(1.0 if mult==1.0 else 0.64)
    cv=Image.new('RGBA',(C,C))
    core=Image.open(P+'moon-core.png').convert('RGBA')
    cs=int(unit/0.46); cv.alpha_composite(core.resize((cs,cs),Image.LANCZOS),((C-cs)//2,(C-cs)//2))
    for i,m in enumerate(meta):
        cell=atlas.crop((i%4*512,i//4*512,i%4*512+512,i//4*512+512))
        s=int(round(m['size']*unit)); cell=cell.resize((s,s),Image.LANCZOS)
        x=int(C/2+m['x']*mult*unit-s/2); y=int(C/2-m['y']*mult*unit-s/2)
        layer=Image.new('RGBA',(C,C)); layer.paste(cell,(x,y)); cv=Image.alpha_composite(cv,layer)
    return cv
bg=sky(1920,1080)
M=380; D=int(M/0.64); P1=P+'moon.png'
def at(cx,cy,s): return cx-s//2, cy-s//2, s
bg=over(bg,P1,*at(480,270,M))
bg=over(bg,P1,*at(1440,270,M)); bg=over(bg,P+'moon-cracks.png',*at(1440,270,M))
bg=over(bg,chunks(1.0),*at(480,805,M))
bg=over(bg,chunks(1.5),*at(1440,805,D))
Image.fromarray(bg.astype(np.uint8)).save(W+'sheet.jpg',quality=93)
