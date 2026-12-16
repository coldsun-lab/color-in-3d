import json, io, math, cairosvg, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/usr/share/fonts/truetype/sand-box/custom/Open Sauce Sans/OpenSauceSans-%s.ttf'
SHAPES={s['id']:s for s in json.load(open('/workspace/coldsun-instagram/app/shapes_data.json'))}
W,H=1080,1350
def h2r(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
def mix(a,b,t): return a*(1-t)+b*t
def font(sz,w='Bold'): return ImageFont.truetype(FD%w,sz)

def shape_svg(sid,scale,face_fill,line='#1F2B3A',lw=1.3,show_faces=True,show_lines=True,defs='',extra=''):
    s=SHAPES[sid]; vb=s['vb']; w,h=vb[2]*scale,vb[3]*scale
    o=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.1f}" height="{h:.1f}" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}"><defs>{defs}</defs>'
    if show_faces:
        for i,f in enumerate(s['faces']):
            fl=face_fill(i,f)
            if fl is None: continue
            o+=f'<path d="{f["d"]}" fill="{fl}" stroke="{fl}" stroke-width="0.6" stroke-linejoin="round"/>'
    o+=extra
    if show_lines:
        o+=f'<path d="{s["lines"]}" fill="none" stroke="{line}" stroke-width="{lw}" stroke-linecap="round" stroke-linejoin="round"/>'
    return o+'</svg>', (w,h)

def svg_png(svg,scale=1):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),scale=scale))).convert('RGBA')

def grain(img,amount=5,seed=1):
    a=np.asarray(img.convert('RGB')).astype(np.float32)
    rng=np.random.default_rng(seed)
    n=rng.normal(0,amount,a.shape[:2])[...,None]
    return Image.fromarray(np.clip(a+n,0,255).astype('uint8'))

def brand(img,color,y=None,size=22,sp=9,alpha=0.85):
    d=ImageDraw.Draw(img,'RGBA'); f=font(size,'Bold'); t='COLD SUN'
    ws=[d.textlength(c,font=f) for c in t]; tot=sum(ws)+sp*(len(t)-1)
    x=(W-tot)/2; y=y if y is not None else H-72
    c=tuple(int(v) for v in h2r(color))+(int(255*alpha),)
    for ch,wc in zip(t,ws):
        d.text((x,y),ch,font=f,fill=c); x+=wc+sp
