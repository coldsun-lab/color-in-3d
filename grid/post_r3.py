"""Row 3 'Clay & Sage': warm earth, matte ceramic. No sun/disc, no shadows."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gridlib import *

P=dict(sand='#E9DCC8', bone='#F1E9DA', oat='#DCCFB8', line='#3A2E26')

def fiber_bg(color,seed):
    a=np.ones((H,W,3),np.float32)*h2r(color)
    rng=np.random.default_rng(seed)
    n=rng.normal(0,1,(H//6+2,W//6+2)).astype(np.float32)
    low=np.asarray(Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(np.float32)
    a+=(low[...,None]-127)*0.035
    a+=rng.normal(0,2.6,(H,W,1)).astype(np.float32)
    img=Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGB').convert('RGBA')
    fib=Image.new('L',(W,H),0); d=ImageDraw.Draw(fib)
    for _ in range(260):
        x,y=rng.uniform(0,W),rng.uniform(0,H); L=rng.uniform(8,40); ang=rng.uniform(0,np.pi)
        d.line((x,y,x+L*np.cos(ang),y+L*np.sin(ang)),fill=int(rng.uniform(18,40)),width=1)
    fib=fib.filter(ImageFilter.GaussianBlur(0.6))
    dark=Image.new('RGBA',(W,H),(90,70,50,255)); dark.putalpha(fib)
    img.alpha_composite(dark)
    return img

def render(sid,out,bgc,cols,scale,pos=(0.5,0.485),over=None,stripe=None,seed=1):
    img=fiber_bg(bgc,seed)
    s=SHAPES[sid]
    topidx=sorted([i for i,f in enumerate(s['faces']) if f['dir']=='t'],key=lambda i:s['faces'][i]['cy'])
    tcol={i:cols['t'][k%len(cols['t'])] for k,i in enumerate(topidx)}
    def ff(i,f):
        if over and i in over: return over[i]
        return tcol[i] if f['dir']=='t' else cols[f['dir']]
    SS=2
    fsvg,(w,h)=shape_svg(sid,scale*SS,ff,show_lines=False)
    lsvg,_=shape_svg(sid,scale*SS,ff,show_faces=False,line=P['line'],lw=1.25)
    fl=svg_png(fsvg); fl=fl.resize((round(fl.width/SS),round(fl.height/SS)),Image.LANCZOS)
    ll=svg_png(lsvg).resize(fl.size,Image.LANCZOS)
    if stripe:
        ids,scol=stripe
        msvg,_=shape_svg(sid,scale*SS,lambda i,f:'#fff' if i in ids else None,show_lines=False)
        mk=svg_png(msvg); mk=mk.resize(fl.size,Image.LANCZOS).split()[3]
        tw,th=fl.size; S4=4; tex=Image.new('L',(tw*S4,th*S4),0); td=ImageDraw.Draw(tex)
        step=11
        for k in range(-th,tw+th,step):
            td.line((k*S4,0,(k+th*0.58)*S4,th*S4),fill=255,width=int(2.6*S4))
        tex=tex.resize((tw,th),Image.LANCZOS)
        tex=Image.fromarray((np.asarray(tex).astype(np.float32)*np.asarray(mk).astype(np.float32)/255).astype('uint8'))
        sl=Image.new('RGBA',fl.size,tuple(int(v) for v in h2r(scol))+(255,)); sl.putalpha(tex)
        fl.alpha_composite(sl)
    rng=np.random.default_rng(seed+50)
    fa=np.asarray(fl).astype(np.float32)
    sp=rng.normal(0,3.0,fa.shape[:2])[...,None]
    fa[...,:3]=np.clip(fa[...,:3]+sp,0,255)
    fl=Image.fromarray(fa.astype('uint8'),'RGBA')
    x0=int(W*pos[0]-fl.width/2); y0=int(H*pos[1]-fl.height/2)
    img.alpha_composite(fl,(x0,y0)); img.alpha_composite(ll,(x0,y0))
    rgb=img.convert('RGB')
    brand(rgb,P['line'],y=H-84,size=20,sp=9,alpha=0.85)
    rgb.save(out)
    print(sid,fl.size)

render('p43s2','post_r3_1.png',P['sand'],dict(t=['#E08A5A','#EAA078'],l='#C8643F',r='#9C4A2E'),scale=3.3,seed=21,stripe=([9],'#7E3A24'))
render('p29s4','post_r3_2.png',P['bone'],dict(t=['#B4C3AC','#9DB09A'],l='#7F9678',r='#4F5B45'),scale=3.6,seed=22,stripe=([5],'#3E4A37'))
render('p55s1','post_r3_3.png',P['oat'],dict(t=['#E3B04B','#EBC06A'],l='#C9973A',r='#4F5B45'),scale=3.3,seed=23,stripe=([7],'#3B4633'),over={8:'#9DB09A'})
