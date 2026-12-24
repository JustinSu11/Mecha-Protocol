import sys,numpy as np
from PIL import Image
def sky(w,h):
    y=np.linspace(0,1,h)[:,None]; x=np.linspace(0,1,w)[None,:]
    t=np.clip(y*0.75+x*0.25,0,1)
    stops=[0,0.5,1]; cols=[(255,112,104),(126,82,190),(40,170,176)]
    return np.stack([np.interp(t,stops,[c[i] for c in cols]) for i in range(3)],-1)
def over(bg,fg,x,y,size):
    im=Image.open(fg).convert('RGBA') if isinstance(fg,str) else fg
    im=im.resize((size,size),Image.LANCZOS)
    base=Image.fromarray(bg.astype(np.uint8)).convert('RGBA')
    layer=Image.new('RGBA',base.size); layer.paste(im,(x,y))  # offsets may be negative
    return np.array(Image.alpha_composite(base,layer).convert('RGB')).astype(float)
