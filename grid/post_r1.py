"""Row 1 'Riso Sunrise': pastel risograph on grainy paper. No sun/disc, no shadow."""
import numpy as np
from PIL import Image, ImageDraw
from gridlib import *

P=dict(paper='#F4EEE2', blush='#F3E4DD', sagebg='#E6EDEA', coral='#F28F7A', lcoral='#F8C6B4',
       butter='#F7DA8E', pink='#F5B5C6', mint='#A6DCC9', peri='#A8B8F0', peridot='#6C7FD0', line='#27305C')

def paper_bg(color,seed):
    a=np.ones((H,W,3),np.float32)*h2r(color)
    rng=np.random.default_rng(seed)
    n=rng.normal(0,1,(H//4+2,W//4+2)).astype(np.float32)
    low=np.asarray(Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(np.float32)
    a+=(low[...,None]-127)*0.03
    a+=rng.normal(0,4.0,(H,W,1)).astype(np.float32)
    return Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGB').convert('RGBA')

def face_mask(sid,scale,size,ids):
    SS=2
    msvg,_=shape_svg(sid,scale*SS,lambda i,f:'#fff' if i in ids else None,show_lines=False)
    return np.asarray(svg_png(msvg).resize(size,Image.LANCZOS).split()[3]).astype(np.float32)/255

def pattern(kind,size,step,lw):
    tw,th=size; S=4; tex=Image.new('L',(tw*S,th*S),0); td=ImageDraw.Draw(tex)
    if kind=='stripes':
        for k in range(-th,tw+th,step):
            td.line((k*S,0,(k+th*0.58)*S,th*S),fill=255,width=int(lw*S))
    elif kind=='dots':
        r=lw
        for j,y in enumerate(range(0,th+step,step)):
            off=(step/2) if j%2 else 0
            for x in np.arange(-step,tw+step,step):
                cx=(x+off)*S; cy=y*S
                td.ellipse((cx-r*S,cy-r*S,cx+r*S,cy+r*S),fill=255)
    return np.asarray(tex.resize((tw,th),Image.LANCZOS)).astype(np.float32)/255

def render(sid,out,bgc,face_col,patterns,scale,pos=(0.5,0.485),seed=1,mis=(5,-4),pat_step=14):
    """face_col: dict i->hex (defaults by dir via '_dir'); patterns: dict i->(kind, pattern_color) or '_right':(...)"""
    img=paper_bg(bgc,seed)
    s=SHAPES[sid]
    def col(i,f): return face_col.get(i, face_col['_dir'][f['dir']])
    SS=2
    fsvg,_=shape_svg(sid,scale*SS,col,show_lines=False)
    fl=svg_png(fsvg); fl=fl.resize((round(fl.width/SS),round(fl.height/SS)),Image.LANCZOS)
    lsvg,_=shape_svg(sid,scale*SS,None,show_faces=False,line=P['line'],lw=1.3)
    ll=svg_png(lsvg).resize(fl.size,Image.LANCZOS)
    groups={}
    for i,f in enumerate(s['faces']):
        p=patterns.get(i, patterns.get('_right') if f['dir']=='r' else None)
        if p: groups.setdefault(p,[]).append(i)
    for (k,pc),ids in groups.items():
        mk=face_mask(sid,scale,fl.size,ids)
        tex=pattern(k,fl.size,pat_step,3.0 if k=='dots' else 3.2)*mk
        lay=Image.new('RGBA',fl.size,tuple(int(v) for v in h2r(pc))+(255,))
        lay.putalpha(Image.fromarray((tex*255).astype('uint8')))
        fl.alpha_composite(lay)
    # riso grain on fills
    rng=np.random.default_rng(seed+7)
    fa=np.asarray(fl).astype(np.float32)
    fa[...,:3]=np.clip(fa[...,:3]+rng.normal(0,6,fa.shape[:2])[...,None],0,255)
    fl=Image.fromarray(fa.astype('uint8'),'RGBA')
    x0=int(W*pos[0]-fl.width/2); y0=int(H*pos[1]-fl.height/2)
    img.alpha_composite(fl,(x0+mis[0],y0+mis[1])); img.alpha_composite(ll,(x0,y0))
    rgb=img.convert('RGB')
    d=ImageDraw.Draw(rgb,'RGBA')
    lc=tuple(int(v) for v in h2r(P['line']))+(170,)
    def cross(cx,cy,r=14):
        d.line((cx-r,cy,cx+r,cy),fill=lc,width=2); d.line((cx,cy-r,cx,cy+r),fill=lc,width=2)
        d.ellipse((cx-7,cy-7,cx+7,cy+7),outline=lc,width=2)
    cross(72,72); cross(W-72,72); cross(72,H-72); cross(W-72,H-72)
    # colour-bar swatch above the brand mark
    cols=[P['coral'],P['butter'],P['pink'],P['mint'],P['peri']]
    bw,bh,gap=26,10,6; tot=len(cols)*bw+(len(cols)-1)*gap
    x=(W-tot)/2; y=H-118
    for c in cols:
        d.rectangle((x,y,x+bw,y+bh),fill=tuple(int(v) for v in h2r(c))+(235,)); x+=bw+gap
    brand(rgb,P['line'],y=H-84,size=20,sp=9,alpha=0.85)
    rgb.save(out); print(sid,fl.size)

# R1-1 stair pyramid p51s1, cream paper, dotted periwinkle right faces
render('p51s1','post_r1_1.png',P['paper'],
       {'_dir':{'t':P['butter'],'l':P['pink'],'r':P['peri']}, 3:P['pink'], 4:P['mint'], 7:P['mint'], 9:P['lcoral']},
       {'_right':('dots',P['peridot'])}, scale=3.45, seed=11)
# R1-2 slab + block p55s2, blush paper, striped mint right faces
render('p55s2','post_r1_2.png',P['blush'],
       {'_dir':{'t':P['butter'],'l':P['pink'],'r':P['mint']}, 4:P['peri'], 0:P['butter']},
       {'_right':('stripes',P['coral'])}, scale=3.4, seed=12)
# R1-3 open frame with bar p23s2, sage paper, dotted mint
render('p23s2','post_r1_3.png',P['sagebg'],
       {'_dir':{'t':P['butter'],'l':P['mint'],'r':P['mint']}, 0:P['pink'], 5:P['peri']},
       {'_right':('dots',P['coral'])}, scale=3.35, seed=13)
