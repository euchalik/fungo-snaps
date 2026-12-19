# Polaroid journal cards: front = photo in a polaroid with a Tanglewood caption; back = Fungo's journal note.
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT='/home/claude/main/art/models/tanglewood.ttf'; D='/home/claude/shots/snap/'
INK=(52,38,46); PAPER=(250,247,240); MAG=(196,30,90)
def F(s): return ImageFont.truetype(FONT,s)
def wrap(d,text,f,w):
    out=[];line=''
    for word in text.split():
        t=(line+' '+word).strip()
        if d.textlength(t,font=f)<=w: line=t
        else: out.append(line); line=word
    out.append(line); return out
def front(src,cap,out,W=900,H=1060,cx=.5,cy=.5,z=1.3):
    im=Image.open(D+src+'.png').convert('RGB'); iw,ih=im.size; s=ih/z; x0=max(0,min(iw-s,cx*iw-s/2)); y0=max(0,min(ih-s,cy*ih-s/2))
    ph=im.crop((int(x0),int(y0),int(x0+s),int(y0+s))).resize((W-100,W-100),Image.LANCZOS)
    C=Image.new('RGB',(W,H),PAPER); C.paste(ph,(50,50)); d=ImageDraw.Draw(C)
    f=F(64); ls=wrap(d,cap,f,W-120); y=W-50+ (H-(W-50)-len(ls)*72)//2 -6
    for l in ls: d.text((W/2,y),l,font=f,fill=INK,anchor='ma'); y+=72
    C.save(out,quality=90)
def back(note,place,day,out,W=900,H=1060):
    C=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(C)
    for y in range(184,H-60,96): d.line((70,y,W-70,y),fill=(226,218,206),width=3)
    f=F(76); y=96
    for l in wrap(d,note,f,W-140): d.text((70,y),l,font=f,fill=INK); y+=96
    C.save(out,quality=90)
for c in json.load(open(sys.argv[1])):
    front(c['src'],c['cap'],c['id']+'_f.jpg',cy=c.get('cy',.5),z=c.get('z',1.3)); back(c['note'],c['place'],c['day'],c['id']+'_b.jpg')
