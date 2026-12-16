"""Row 2 'Midnight Arcade': neon on deep navy, soft glow halo outside outlines. No disc, no floor, no shadow."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gridlib import *

P=dict(bg0='#0B1022', bg1='#151B38', cyan='#35E6F0', magenta='#FF4FB3', lime='#C6FF4D', violet='#7B5CFF',
       line='#DCE6FF', unlit='#111733')

def navy_bg(seed):
    t=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    a=h2r(P['bg0'])*(1-t)+h2r(P['bg1'])*t
    a=np.repeat(a,W,axis=1)
    rng=np.random.default_rng(seed)
    a+=rng.normal(0,2.0,(H,W,1)).astype(np.float32)
    return Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGB').convert('RGBA')

def render(sid,out,face_col,scale,pos=(0.5,0.485),seed=1,glow=26,gstr=0.55):
    img=navy_bg(seed)
    def col(i,f): return face_col.get(i, face_col['_dir'][f['dir']])
    SS=2
    fsvg,_=shape_svg(sid,scale*SS,col,show_lines=False)
    fl=svg_png(fsvg); fl=fl.resize((round(fl.width/SS),round(fl.height/SS)),Image.LANCZOS)
    lsvg,_=shape_svg(sid,scale*SS,None,show_faces=False,line=P['line'],lw=0.9)
    ll=svg_png(lsvg).resize(fl.size,Image.LANCZOS)
    # glow: blurred colored faces, kept only OUTSIDE the silhouette
    pad=glow*3
    big=Image.new('RGBA',(fl.width+2*pad,fl.height+2*pad),(0,0,0,0)); big.alpha_composite(fl,(pad,pad))
    bl=big.filter(ImageFilter.GaussianBlur(glow))
    ba=np.asarray(bl).astype(np.float32).copy()
    alpha=np.asarray(big.split()[3]).astype(np.float32)/255
    outside=1-alpha
    ba[...,3]=np.clip(ba[...,3]*gstr*outside*2.2,0,255)
    halo=Image.fromarray(ba.astype('uint8'),'RGBA')
    x0=int(W*pos[0]-fl.width/2); y0=int(H*pos[1]-fl.height/2)
    img.alpha_composite(halo,(x0-pad,y0-pad))
    img.alpha_composite(fl,(x0,y0)); img.alpha_composite(ll,(x0,y0))
    rgb=img.convert('RGB')
    brand(rgb,P['line'],y=H-84,size=20,sp=9,alpha=0.85)
    rgb.save(out); print(sid,fl.size)

def dk(hexc,t=0.62):
    c=mix(h2r(hexc),h2r('#0B1022'),t); return '#%02X%02X%02X'%tuple(int(v) for v in c)

if __name__=='__main__':
    # R2-1 tall slab p19s1 cyan/violet
    render('p19s1','post_r2_1.png',
           {'_dir':{'t':P['cyan'],'l':P['violet'],'r':dk(P['violet'],0.55)}, 3:'#5FEAF2'},
           scale=2.75, seed=31)
    # R2-2 tower on base p21s4 magenta/lime
    render('p21s4','post_r2_2.png',
           {'_dir':{'t':P['magenta'],'l':P['lime'],'r':'#7FBF2E'}},
           scale=3.25, seed=32)
    # R2-3 stepped long block p37s3 all-cyan ramp with one magenta face
    render('p37s3','post_r2_3.png',
           {'_dir':{'t':P['cyan'],'l':'#22B8CC','r':'#15607E'}, 0:P['magenta']},
           scale=3.35, seed=33)
