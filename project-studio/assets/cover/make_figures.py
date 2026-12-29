"""Draw the cover art: background.png and the Workman figures (industry, garden,
lab, kitchen). Only needed to change or add a figure; slides.py uses the PNGs.

    python make_figures.py        (needs numpy, scipy, pillow)

The head, helmet, arms, hands and bench are cut out of ../logo.png, so every
figure is the same Workman; only the tool and the things on the bench differ.
Keep the logo's style for a new one: chunky flat shapes, only the logo's
black, yellow, green, red and white, white gaps of one width, mostly black
tools with a red accent. Coordinates are pixels of the 616 px wide logo.
To add a figure write a tool and a props function (see k_tool, k_props) and
add it to N and allmen(), to slides.SCENES and to SKILL.md.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev
HERE=os.path.dirname(os.path.abspath(__file__))
K=4; CW,CH=780,500
INK,YE,RED,GR,WHT,GY=(20,20,20),(255,192,0),(220,0,0),(0,176,80),(255,255,255),(150,158,168)
src=Image.open(os.path.join(HERE, "..", "logo.png")).convert("RGBA").crop((0,0,616,500))
big=src.resize((616*K,500*K),Image.LANCZOS); A=np.zeros((CH*K,CW*K,4),float); A[:,:616*K]=np.asarray(big)
al=A[...,3]>128; rgb=A[...,:3]
dark=al&(rgb.max(2)<90); green=al&(rgb[...,1]>120)&(rgb[...,0]<90); red=al&(rgb[...,0]>150)&(rgb[...,1]<90)
lab,n=ndi.label(dark); C={}
for i,sl in enumerate(ndi.find_objects(lab),1):
    m=lab[sl]==i
    if m.sum()<60*K*K/4: continue
    cy,cx=ndi.center_of_mass(m); C[i]=((sl[1].start/K+cx/K),(sl[0].start/K+cy/K),sl[1].start/K,sl[0].start/K,sl[1].stop/K,sl[0].stop/K)
def comp(i): return lab==i
drill=[];hand=[];rest=[];bench=None
for i,(cx,cy,x0,y0,x1,y1) in C.items():
    if x0>215 and y1>480: bench=i
    elif (x0<100 and x1<155 and y0>220) or (130<x0<140 and 225<y0<240 and x1<172) or (x0>245 and x1<312 and y0>200): drill.append(i)
    elif x0>150 and x1<262 and y0>190: hand.append(i)
    else: rest.append(i)
M=lambda ids: np.isin(lab,ids)
class Cv:
    def __init__(s): s.im=Image.new("RGBA",(CW*K,CH*K),(0,0,0,0))
    def stamp(s,m,col,halo=6):
        if halo:
            h=ndi.distance_transform_edt(~m)<=halo*K
            s.im.paste(Image.new("RGBA",s.im.size,WHT+(255,)),(0,0),Image.fromarray((h*255).astype("uint8")))
        s.im.paste(Image.new("RGBA",s.im.size,col+(255,)),(0,0),Image.fromarray((m*255).astype("uint8")))
    def _m(s,f):
        t=Image.new("L",s.im.size,0); f(ImageDraw.Draw(t)); return np.asarray(t)>128
    def poly(s,p,col,halo=0,r=0):
        m=s._m(lambda d:d.polygon([(x*K,y*K) for x,y in p],fill=255))
        if r: m=np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(r*K)))>127
        s.stamp(m,col,halo)
    def rr(s,x0,y0,x1,y1,col,r=4,halo=0): s.stamp(s._m(lambda d:d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],r*K,fill=255)),col,halo)
    def el(s,x,y,a,b,col,halo=0): s.stamp(s._m(lambda d:d.ellipse([(x-a)*K,(y-b)*K,(x+a)*K,(y+b)*K],fill=255)),col,halo)
    def line(s,p,w,col,halo=0):
        def f(d):
            q=[(x*K,y*K) for x,y in p]; d.line(q,fill=255,width=int(w*K),joint="curve")
            for x,y in (q[0],q[-1]): d.ellipse([x-w*K/2,y-w*K/2,x+w*K/2,y+w*K/2],fill=255)
        s.stamp(ndi.binary_closing(s._m(f),iterations=3),col,halo)
    def leaf(s,x,y,L,ang,col=GR,halo=3,wd=.36):
        t=np.linspace(0,1,30); w=np.sin(np.pi*t**.8)*L*wd; a=np.radians(ang); u=np.array([np.cos(a),-np.sin(a)]); v=np.array([u[1],-u[0]])
        o=np.array([x,y]); s.poly([tuple(o+u*L*i+v*j) for i,j in zip(t,w)]+[tuple(o+u*L*i-v*j) for i,j in zip(t[::-1],w[::-1])],col,halo)
        s.line([tuple(o+u*L*.12),tuple(o+u*L*.75)],1.6,WHT)
def bez(*P,n=40):
    t=np.linspace(0,1,n)[:,None]; P=[np.array(p,float) for p in P]
    while len(P)>1: P=[(1-t)*a+t*b for a,b in zip(P,P[1:])]
    return [tuple(p) for p in P[0]]

G=6.5; O=6                                     # white gap, black outline (logo px)
def spl(P,n=80):
    t,_=splprep(np.array(P,float).T,s=0); return [tuple(p) for p in np.array(splev(np.linspace(0,1,n),t)).T]
white=al&(rgb.min(2)>128); white[:175*K,208*K:436*K]&=False
eyes=al&(rgb.min(2)>128)&(ndi.distance_transform_edt(~dark)<30*K); eyes[:141*K]=False; eyes[:,400*K:]=False; eyes[:,:270*K]=False; eyes[210*K:]=False
el,ne=ndi.label(eyes); sz=ndi.sum(eyes,el,range(1,ne+1)); cm=ndi.center_of_mass(eyes,el,range(1,ne+1))
eyes=np.isin(el,[i+1 for i in range(ne) if sz[i]>40*K*K and (cm[i][0]/K>150)])
head=[i for i in rest if C[i][2]<300<C[i][4] and C[i][3]<130 and C[i][1]>110]
rhand=[i for i in rest if C[i][2]>300 and C[i][3]>345 and C[i][4]<440]
pup=[i for i in rest if C[i][2]>280 and C[i][4]<395 and C[i][3]>145 and C[i][5]<210]
H=M(head)                                      # chin: spline through the logo's own outline
CHIN=spl([(np.flatnonzero(H[int(y*K)]).min()/K,y) for y in (150,160,170,178,185)]+[(x,np.flatnonzero(H[:,int(x*K)]).max()/K) for x in (316,328,342,355)])
def outl(c,p,fill,r=1.5,w=O,halo=G):
    m=c._m(lambda d:d.polygon([(x*K,y*K) for x,y in p],fill=255)); m=np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(r*K)))>127
    c.stamp(m,INK,halo); q=ndi.distance_transform_edt(m)>w*K; c.stamp(q,fill,0); return q
def box(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def finish(c):
    """white backing under the whole figure, so the gaps are white on any background"""
    a=np.asarray(c.im)[...,3]>128; b=ndi.distance_transform_edt(~a)<=G*K
    o=Image.new("RGBA",c.im.size,(0,0,0,0)); o.paste(Image.new("RGBA",c.im.size,WHT+(255,)),(0,0),Image.fromarray((b*255).astype("uint8"))); o.alpha_composite(c.im); return o
def man2(tool,props,hold=False):
    c=Cv()
    # trousers: the logo's own shape with its peak; only the cut-out of the drill is closed
    c.poly(spl([(86,261),(62,318),(47,368),(41,415),(44,452)])+[(215,452),(216,418),(222,405),(236,400),(263,400),(263,340),(250,312)]+spl([(250,306),(190,304),(130,302),(102,290),(86,261)]),GR,r=1)
    c.poly([(222,180),(240,150),(300,200),(385,205),(388,212)]+spl([(388,212),(383,245),(365,285),(335,325),(310,357),(291,382)])+[(272,368),(258,330),(249,290),(240,225),(232,205)],INK,halo=G)
    c.stamp(M([i for i in rest if i not in head+pup]),INK,0)
    h=c._m(lambda d:d.polygon([(x*K,y*K) for x,y in CHIN+[(345,190),(300,170),(262,150)]],fill=255))
    c.stamp(M(head)|h,INK,G); c.stamp(eyes,WHT,0); c.stamp(M(pup),INK,0)
    hl=ndi.binary_fill_holes(M(pup))&~M(pup); c.stamp(hl,WHT,0)
    for x,y,a,b in [(69,108.5,12.5,11),(510.5,279.5,10.5,10.5)]: c.el(x,y,a,b,WHT)
    hel=A.copy(); k=np.zeros_like(al); k[:175*K,208*K:436*K]=True; k&=al&~dark&~eyes; hel[...,3]*=k; c.im.alpha_composite(Image.fromarray(hel.astype("uint8")))
    b=M([bench]); b[:407*K]=False; c.stamp(b,INK,0); c.rr(500,408,CW+9,434,INK,0); c.rr(240,408,299,425,INK,0)
    props(c)
    if hold: c.stamp(M(rhand),INK,G)
    tool(c); c.stamp(M(hand),INK,G)
    return finish(c)
def drillman():
    c=Cv(); c.im.alpha_composite(Image.fromarray(A.astype("uint8"))); c.rr(500,408,CW+9,434,INK,0)
    x=640                                                     # tool box and two bolts
    c.stamp(c._m(lambda d:d.arc([(x-34)*K,312*K,(x+34)*K,372*K],180,360,fill=255,width=11*K)),INK,0)
    c.rr(x-66,342,x+66,405,INK,8,G); c.rr(x-66,342,x+66,362,YE,7,0); c.rr(x-66,362,x+66,362+G,WHT,0); c.rr(x-10,352,x+10,378,RED,4,G-1)
    for x0 in (738,): c.rr(x0-8,372,x0+8,405,INK,1,0); c.rr(x0-17,358,x0+17,372,INK,4,0); [c.rr(x0-8,y,x0+8,y+3,WHT,0) for y in (380,388,396)]
    return finish(c)
def g_props(c):
    c.line(bez((262,350),(268,318),(335,345),(362,290),(352,232)),9,GR,G-1)
    for x,y,L,a in [(263,344,40,150),(300,326,40,290),(356,250,36,68),(355,258,50,20)]: c.leaf(x,y,L,a,halo=4,wd=.42)
    c.poly([(238,360),(288,360),(281,405),(245,405)],RED,G,1.5); c.rr(231,344,295,360,RED,4,G); c.rr(231,360,295,364,WHT,0)
    x=640
    for a,L in [(90,104),(60,98),(120,98),(30,86),(150,86)]: c.leaf(x,322,L,a,halo=5,wd=.34)
    c.poly([(x-40,362),(x+40,362),(x+31,405),(x-31,405)],INK,G,1.5); c.rr(x-50,340,x+50,360,YE,5,G)
def g_tool(c):
    c.line(bez((112,252),(190,252),(280,276)),17,RED,G); c.line(bez((112,294),(195,300),(280,266)),17,RED,G)
    outl(c,bez((268,268),(300,214),(366,246))+bez((366,246),(322,252),(288,286)),WHT,w=5,r=1); outl(c,bez((266,274),(296,330),(362,306))+bez((362,306),(316,290),(290,256)),WHT,w=5,r=1)
    c.el(279,271,10,10,INK,4); c.el(279,271,4.5,4.5,WHT)
def tube(c,x,y0,y1,col,lv,w=14):
    m=c._m(lambda d:d.rounded_rectangle([(x-w)*K,y0*K,(x+w)*K,y1*K],w*K,fill=255)); c.stamp(m,INK,G)
    q=ndi.distance_transform_edt(m)>5*K; q[:(y0+6)*K]=False; c.stamp(q,WHT,0); q[:lv*K]=False; c.stamp(q,col,0); c.rr(x-w-4,y0-2,x+w+4,y0+7,INK,3)
def b_props(c):
    q=outl(c,box(232,374,302,408),WHT,w=6,r=1); q[:388*K]=False; c.stamp(q,GR,0); c.rr(226,370,308,377,INK,3)
    x=606; q=outl(c,[(x-17,268),(x+17,268),(x+17,312),(x+57,394),(x+46,408),(x-46,408),(x-57,394),(x-17,312)],WHT,r=2,w=7); q[:350*K]=False; c.stamp(q,GR,0); c.rr(x-25,260,x+25,273,INK,5,0)
    for a,b,r in ((x-14,384,6),(x+14,370,5)): c.el(a,b,r,r,WHT)
    for x,col in ((697,RED),(737,YE)): tube(c,x,322,404,col,358)
    c.rr(672,380,762,392,INK,4,0); c.rr(672,399,762,410,INK,2,0)
def b_tool(c):
    c.rr(118,244,175,294,INK,15,G)                            # pistol-grip pipette controller
    c.poly([(262,203),(292,203),(306,220),(307,262),(300,303),(250,303),(254,262),(252,222)],INK,G,3); c.rr(271,220,291,258,RED,9)
    c.poly([(254,311),(299,311),(290,334),(263,334)],INK,G,1.5)
    q=outl(c,[(266,341),(288,341),(288,372),(281,390),(273,390),(266,372)],WHT,r=.8,w=4.5,halo=G-1); q[:356*K]=False; c.stamp(q,GR,0)
def k_props(c):
    c.rr(224,394,440,410,YE,4,G-1)
    c.rr(284,343,424,394,GR,24,G-1); c.el(297,368.5,13,25.5,GR,0); c.el(296,368.5,7,16,WHT); c.el(296,368.5,2.6,7,GR)
    for x in (238,260): c.el(x,370,15,24,GR,G-2); c.el(x,370,8.5,16,WHT); c.el(x,370,3,7,GR)
    x=640; c.rr(x-96,394,x+96,410,YE,4,G-1)
    c.poly([(x+42,368),(x+90,336),(x+78,368),(x+90,398)],INK,G-1,2); c.poly([(x-34,345),(x-2,308),(x+26,346)],INK,G-1,2)
    c.poly(bez((x-84,370),(x-45,310),(x+28,332),(x+58,368))+bez((x+58,368),(x+28,404),(x-45,418),(x-84,370)),INK,G-1,1)
    c.line(bez((x-38,342),(x-22,368),(x-38,394)),G-1,WHT); c.el(x-56,362,7.5,7.5,WHT); c.el(x-55,362.5,3.5,3.5,INK)
    for a in (0,22): c.line(bez((x+a-4,354),(x+a+7,368),(x+a-4,382)),5,WHT)
def k_tool(c):
    c.rr(100,250,268,291,INK,12,G); c.el(122,270.5,6.5,6.5,RED)
    outl(c,[(258,246),(346,246),(354,254),(354,332),(266,332),(258,320)],WHT,w=6,r=2); c.line([(265,314),(348,314)],4.5,INK); c.el(337,264,6,6,INK)
N=("industry","garden","lab","kitchen")
def allmen(): return [drillman(),man2(g_tool,g_props),man2(b_tool,b_props),man2(k_tool,k_props,True)]


def background(W=1334, H=750, band=56):
    """Drawing-paper grid with a hazard stripe along the bottom edge (4x for smooth edges)."""
    S=4; im=Image.new("RGB",(W*S,H*S),"white"); d=ImageDraw.Draw(im)
    for x in range(0,W,25): d.line([(x*S,0),(x*S,H*S)],fill=(232,236,241),width=S)
    for y in range(0,H,25): d.line([(0,y*S),(W*S,y*S)],fill=(232,236,241),width=S)
    d.rectangle([0,(H-band)*S,W*S,H*S],fill=YE)
    for x in range(-2*band,W+band,70): d.polygon([(x*S,H*S),((x+35)*S,H*S),((x+35+band)*S,(H-band)*S),((x+band)*S,(H-band)*S)],fill=INK)
    return im.resize((W*2,H*2),Image.LANCZOS)


if __name__ == "__main__":
    background().quantize(64).save(os.path.join(HERE, "background.png"), optimize=True)
    for name, im in zip(N, allmen()):
        im.crop((0,0,CW*K,496*K)).resize((CW*5//2,496*5//2),Image.LANCZOS).save(os.path.join(HERE, f"{name}.png"), optimize=True)
