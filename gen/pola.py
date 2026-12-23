# Polaroid cards on a dark ground, tilted, with soft shadow and rounded corners. Front: photo + caption. Back: note.
import sys, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os; FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tanglewood.ttf'); F=lambda s: ImageFont.truetype(FONT,s)
INK=(48,36,44); PAPER=(251,249,244); BG=(38,24,48)
def wrap(d,t,f,w):
    out=[];l=''
    for wd in t.split():
        x=(l+' '+wd).strip()
        if d.textlength(x,font=f)<=w: l=x
        else: out.append(l); l=wd
    out.append(l); return out
def card_front(src, cap, cx=.5, cy=.5, z=1.0):
    W,H=880,1040; m=46; ps=W-2*m
    im=Image.open(src).convert('RGB'); iw,ih=im.size; s=min(iw,ih)/z; x0=max(0,min(iw-s,cx*iw-s/2)); y0=max(0,min(ih-s,cy*ih-s/2))
    ph=im.crop((int(x0),int(y0),int(x0+s),int(y0+s))).resize((ps,ps),Image.LANCZOS)
    # vignette: soft darkening toward the photo's corners
    import numpy as np
    yy,xx=np.mgrid[0:ps,0:ps]/(ps-1)-0.5; r=np.sqrt(xx**2+yy**2)/0.707; v=np.clip(1-0.55*np.clip((r-0.45)/0.55,0,1)**1.6,0,1)
    ph=Image.fromarray((np.asarray(ph).astype(np.float32)*v[...,None]).astype(np.uint8))
    # slight inner shade on the photo edge, like the print sits under the frame
    sh=Image.new('L',(ps,ps),0); ImageDraw.Draw(sh).rectangle((0,0,ps-1,ps-1),outline=90,width=6); sh=sh.filter(ImageFilter.GaussianBlur(6))
    ph=Image.composite(Image.new('RGB',(ps,ps),(0,0,0)),ph,sh.point(lambda v:int(v*0.5)))
    C=Image.new('RGB',(W,H),PAPER); C.paste(ph,(m,m)); d=ImageDraw.Draw(C)
    f=F(68); ls=wrap(d,cap,f,W-120); y=m+ps+(H-m-ps-len(ls)*76)//2-8
    for l in ls: d.text((W/2,y),l,font=f,fill=INK,anchor='ma'); y+=76
    return C
def card_back(note):
    W,H=880,1040; C=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(C); f=F(74)
    w=W-150; ls=wrap(d,note,f,w)
    n=len(ls)
    while w>W*0.45:   # balance the lines: no single word left alone on the last line
        t=wrap(d,note,f,w-10)
        if len(t)>n: break
        w-=10; ls=t
    y=(H-len(ls)*96)//2
    for l in ls: d.text((W/2,y),l,font=f,fill=INK,anchor='ma'); y+=96
    return C
def mount(card, ang, out, size=1200):
    W,H=card.size; r=14
    mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,W-1,H-1),radius=r,fill=255)
    rgba=card.convert('RGBA'); rgba.putalpha(mask)
    rot=rgba.rotate(ang,resample=Image.BICUBIC,expand=True)
    G=Image.new('RGBA',(size,size),BG+(255,))
    sc=min(size*0.86/rot.size[0], size*0.9/rot.size[1]); rot=rot.resize((int(rot.size[0]*sc),int(rot.size[1]*sc)),Image.LANCZOS)
    x=(size-rot.size[0])//2; y=(size-rot.size[1])//2
    shadow=Image.new('RGBA',(size,size),(0,0,0,0)); a=rot.split()[3].point(lambda v:int(v*0.55)); shadow.paste((0,0,0,255),(x+10,y+22),a)
    shadow=shadow.filter(ImageFilter.GaussianBlur(22)); G=Image.alpha_composite(G,shadow); G.alpha_composite(rot,(x,y))
    G.convert("RGB").resize((900,900),Image.LANCZOS).save(out,quality=90)
for c in json.load(open(sys.argv[1])):
    a=c.get('ang',-2.0)
    mount(card_front(c['src'],c['cap'],c.get('cx',.5),c.get('cy',.5),c.get('z',1.0)),a,c['id']+'_f.jpg')
    mount(card_back(c['note']),-a*0.6,c['id']+'_b.jpg')
