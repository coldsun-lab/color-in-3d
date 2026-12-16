"""Row 4 'Ink & Vermilion': mono ink patterns + one vermilion face, on light paper. No sun/disc, no shadows."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gridlib import *

P=dict(paper='#F7F4EE', ink='#14161A', g1='#D9D9D6', g2='#A9ABAE', g3='#6A6D72', red='#E8452C')

def paper_bg(color,seed):
    a=np.ones((H,W,3),np.float32)*h2r(color)
    rng=np.random.default_rng(seed)
    n=rng.normal(0,1,(H//8+2,W//8+2)).astype(np.float32)
    low=np.asarray(Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(np.float32)
    a+=(low[...,None]-127)*0.025
    a+=rng.normal(0,2.0,(H,W,1)).astype(np.float32)
    img=Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGB').convert('RGBA')
    fib=Image.new('L',(W,H),0); d=ImageDraw.Draw(fib)
    for _ in range(200):
        x,y=rng.uniform(0,W),rng.uniform(0,H); L=rng.uniform(6,30); ang=rng.uniform(0,np.pi)
        d.line((x,y,x+L*np.cos(ang),y+L*np.sin(ang)),fill=int(rng.uniform(12,30)),width=1)
    fib=fib.filter(ImageFilter.GaussianBlur(0.6))
    dark=Image.new('RGBA',(W,H),(70,65,58,255)); dark.putalpha(fib)
    img.alpha_composite(dark)
    return img

def face_mask(sid,scale,size,ids):
    SS=2
    msvg,_=shape_svg(sid,scale*SS,lambda i,f:'#fff' if i in ids else None,show_lines=False)
    mk=svg_png(msvg).resize(size,Image.LANCZOS).split()[3]
    return np.asarray(mk).astype(np.float32)/255

def pattern(kind,size):
    tw,th=size; S=4; tex=Image.new('L',(tw*S,th*S),0); td=ImageDraw.Draw(tex)
    if kind=='stripes':
        step=13
        for k in range(-th,tw+th,step):
            td.line((k*S,0,(k+th*0.58)*S,th*S),fill=255,width=int(2.4*S))
    elif kind=='vstripes':
        step=13
        for k in range(0,tw+step,step):
            td.line((k*S,0,k*S,th*S),fill=255,width=int(2.4*S))
    elif kind=='dots':
        step=14; r=3.0
        for j,y in enumerate(range(0,th+step,step)):
            off=(step/2) if j%2 else 0
            for x in np.arange(-step,tw+step,step):
                cx=(x+off)*S; cy=y*S
                td.ellipse((cx-r*S,cy-r*S,cx+r*S,cy+r*S),fill=255)
    elif kind=='cross':
        step=15
        for k in range(-th,tw+th,step):
            td.line((k*S,0,(k+th*0.58)*S,th*S),fill=255,width=int(1.8*S))
            td.line((k*S,0,(k-th*0.58)*S,th*S),fill=255,width=int(1.8*S))
    return tex.resize((tw,th),Image.LANCZOS)

def render(sid,out,bgc,style,scale,red,pos=(0.5,0.485),seed=1,ink=()):
    """style: dict face_index -> ('paper'|'solid'|'stripes'|'dots'|'cross'|'vstripes', color)
       faces not listed: by dir default in style['_dir']"""
    img=paper_bg(bgc,seed)
    s=SHAPES[sid]
    def st(i,f):
        if i==red: return ('solid',P['red'])
        if i in ink: return ('solid',P['ink'])
        if i in style: return style[i]
        return style['_dir'][f['dir']]
    SS=2
    fsvg,(w,h)=shape_svg(sid,scale*SS,lambda i,f: st(i,f)[1] if st(i,f)[0] in ('paper','solid') else P['paper'],show_lines=False)
    lsvg,_=shape_svg(sid,scale*SS,None,show_faces=False,line=P['ink'],lw=1.35)
    fl=svg_png(fsvg); fl=fl.resize((round(fl.width/SS),round(fl.height/SS)),Image.LANCZOS)
    ll=svg_png(lsvg).resize(fl.size,Image.LANCZOS)
    groups={}
    for i,f in enumerate(s['faces']):
        k,c=st(i,f)
        if k not in ('paper','solid'): groups.setdefault((k,c),[]).append(i)
    for (k,c),ids in groups.items():
        mk=face_mask(sid,scale,fl.size,ids)
        tex=np.asarray(pattern(k,fl.size)).astype(np.float32)/255*mk
        lay=Image.new('RGBA',fl.size,tuple(int(v) for v in h2r(c))+(255,))
        lay.putalpha(Image.fromarray((tex*255).astype('uint8')))
        fl.alpha_composite(lay)
    x0=int(W*pos[0]-fl.width/2); y0=int(H*pos[1]-fl.height/2)
    img.alpha_composite(fl,(x0,y0)); img.alpha_composite(ll,(x0,y0))
    rgb=img.convert('RGB')
    brand(rgb,P['ink'],y=H-84,size=20,sp=9,alpha=0.85)
    rgb.save(out)
    print(sid,fl.size)

if __name__=='__main__':
    T=P['paper']
    # R4-1 single big block p77s1: tops paper, left stripes, right dots, top-right slab top vermilion
    render('p77s1','post_r4_1.png','#F7F4EE',
           {'_dir':{'t':('paper',T),'l':('stripes',P['ink']),'r':('dots',P['ink'])}},
           scale=1.95,red=4,seed=41)
    # R4-2 angular cluster p67s2: tops paper, big left face dots, right faces vertical stripes, step top vermilion
    render('p67s2','post_r4_2.png','#F2EEE6',
           {'_dir':{'t':('paper',T),'l':('dots',P['ink']),'r':('vstripes',P['ink'])}},
           scale=3.25,red=7,seed=42)
    # R4-3 frame-like cluster p69s1: tops paper, left cross-hatch, right dots, one left face vermilion
    render('p69s1','post_r4_3.png','#F6F3EC',
           {'_dir':{'t':('paper',T),'l':('cross',P['ink']),'r':('dots',P['ink'])}},
           scale=3.05,red=10,seed=43)
