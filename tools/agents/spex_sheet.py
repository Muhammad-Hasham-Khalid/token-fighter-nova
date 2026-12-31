# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Makes the sprites of Spex from her character sheet.

The sheet is private, so it is not in this repository. Give its path:
    uv run tools/agents/spex_sheet.py path/to/spex-character-sheet.jpg art/fighters/spex/redraw
So far it makes the standing pose and the power punch. The game does not use them yet.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SHEET=sys.argv[1]; OUT=Path(sys.argv[2]); OUT.mkdir(exist_ok=True,parents=True)
S=Image.open(SHEET).convert('RGB'); GREEN=np.array([62.,192,92])
def cut(c,r):
    a=np.asarray(S.crop((c*380,r*588+16,c*380+380,r*588+588))).astype(float)
    ex=a[...,1]-np.maximum(a[...,0],a[...,2]); al=1-np.clip((ex-8)/80,0,1)
    o=(a-(1-al)[...,None]*GREEN)/np.maximum(al,.05)[...,None]
    o[...,1]=np.minimum(o[...,1],np.maximum(np.maximum(o[...,0],o[...,2]),0)+4)
    return np.dstack([np.clip(o,0,255),al*255])
def area(shape,poly,soft=.6):
    m=Image.new('L',(shape[1],shape[0])); ImageDraw.Draw(m).polygon(poly,fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(soft))).astype(float)/255
def over(a,b):
    """b on top of a"""
    k=b[...,3:]/255; o=a.copy(); al=k+a[...,3:]/255*(1-k)
    o[...,:3]=(b[...,:3]*k+a[...,:3]*a[...,3:]/255*(1-k))/np.maximum(al,1e-3); o[...,3:]=al*255; return o
def masked(a,m): o=a.copy(); o[...,3]*=m; return o
def sample(a,X,Y):
    """a at the places X, Y, between pixels"""
    h,w=a.shape[:2]; p=a.copy(); p[...,:3]*=p[...,3:]/255
    x0=np.floor(X).astype(int); y0=np.floor(Y).astype(int); fx=(X-x0)[...,None]; fy=(Y-y0)[...,None]; o=0
    for dx,dy,k in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        x,y=x0+dx,y0+dy; ok=(x>=0)&(x<w)&(y>=0)&(y<h); o=o+p[np.clip(y,0,h-1),np.clip(x,0,w-1)]*(k*ok[...,None])
    o[...,:3]/=np.maximum(o[...,3:]/255,1e-3); return o
def canvas(a,w,h,x,y):
    o=np.zeros((h,w,4)); o[y:y+a.shape[0],x:x+a.shape[1]]=a; return o
def affine(a,pivot,angle=0,sx=1,sy=1,axis=0,move=(0,0)):
    """scales along `axis` degrees, turns and moves around the pivot"""
    h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(float); X-=pivot[0]+move[0]; Y-=pivot[1]+move[1]
    t=np.radians(angle); X,Y=X*np.cos(t)+Y*np.sin(t),-X*np.sin(t)+Y*np.cos(t)
    q=np.radians(axis); u,v=(X*np.cos(q)+Y*np.sin(q))/sx,(-X*np.sin(q)+Y*np.cos(q))/sy
    return sample(a,u*np.cos(q)-v*np.sin(q)+pivot[0],u*np.sin(q)+v*np.cos(q)+pivot[1])
def smooth(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)

# ---- to pixels: few colours, chosen by hand so that navy, pink and blue stay clear
PAL=[tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in '''0b0b12 17171f 24242e 3a3a48 5c5c6e 0c1230 142460 1f3a94 3456bc
8f1248 d01c60 ff2e74 ff6a9c 1f6aa6 2f8fd0 62bdf0 7a4630 b87450 e0a078 f6c49c 8c1c2a c8303c 3c2216 6b4024 7a5a1c c9962f f4d264 9a9aa8 f2f2f4'''.split()]
def lin(c): c=np.asarray(c,float)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def lab(c):
    m=lin(c)@np.array([[.4122,.2119,.0883],[.5363,.6807,.2817],[.0514,.1074,.6300]]); m=np.cbrt(m)
    return m@np.array([[.2105,1.9780,.0259],[.7936,-2.4286,.7828],[-.0041,.4506,-.8087]])
PL=lab(np.array(PAL))*np.array([1,1.7,1.7])
def pixels(a,scale,w,h,feet,at):
    """a scaled down so that the point `at` of it is at `feet`"""
    n=4; Y,X=np.mgrid[0:h*n,0:w*n].astype(float); X=((X+.5)/n-feet[0])/scale+at[0]-.5; Y=((Y+.5)/n-feet[1])/scale+at[1]-.5
    o=sample(a,X,Y); o[...,:3]*=o[...,3:]/255; o=o.reshape(h,n,w,n,4).mean((1,3)); al=o[...,3]/255; c=o[...,:3]/np.maximum(al,1e-3)[...,None]
    im=Image.fromarray(np.clip(c,0,255).astype('uint8')); c=np.asarray(im.filter(ImageFilter.UnsharpMask(1.2,90,0))).astype(float); c=np.clip(c,np.asarray(im.filter(ImageFilter.MinFilter(3))),np.asarray(im.filter(ImageFilter.MaxFilter(3))))
    c=255*np.power(np.clip(c,0,255)/255,.88)
    d=((lab(c)*np.array([1,1.7,1.7]))[:,:,None]-PL)**2; i=d.sum(-1).argmin(-1); solid=al>.5
    # a pixel that is alone among others takes their colour, so that cloth stays calm
    for _ in range(2):
        j=i.copy()
        for y in range(1,h-1):
            for x in range(1,w-1):
                if solid[y,x]:
                    around=[i[y+p,x+q] for p in(-1,0,1) for q in(-1,0,1) if (p or q) and solid[y+p,x+q]]
                    if around and around.count(i[y,x])==0: j[y,x]=max(set(around),key=around.count)
        i=j
    out=np.zeros((h,w,4),'uint8'); out[solid,:3]=np.array(PAL)[i[solid]]; out[solid,3]=255; return Image.fromarray(out,'RGBA')

def bare(a,face,skin):
    """Clears the glasses and the brows. They come back as single pixels, because scaling makes a dark bar of them."""
    b=a.copy(); m=area(a.shape,face,1.2)[...,None]; b[...,:3]=b[...,:3]*(1-m)+np.array(skin)*m; return b
GLASSES={'near':("..bbb...bb..","............","kkkkkkkkkkkk","..kseskkesk.","..ksssk.ksk.","...kkk...k.."),
         'wide':("...bbb...bbb..","..............","kkkkkkkkkkkkkk","..kseskkksesk.","..ksssk.ksssk.","...kkk...kkk..")}
INK={'b':(36,36,46),'k':(11,11,18),'s':(246,196,156),'e':(60,34,22)}
def wear(im,at,kind,turn=0):
    """at: the middle of the near lens"""
    for y,row in enumerate(GLASSES[kind]):
        for x,c in enumerate(row):
            if c in INK: im.putpixel((round(at[0])+x-4,round(at[1]+turn*(x-4))+y-3),INK[c]+(255,))
    return im
def spot(a): 
    y,x=np.unravel_index(a[...,3].argmax(),a.shape[:2]); return x,y
def dot(shape,x,y):
    Y,X=np.mgrid[0:shape[0],0:shape[1]]; m=np.zeros(shape); m[...,3]=255*np.exp(-((X-x)**2+(Y-y)**2)/18); return m
def clothes(a,top):
    """Black cloth a little lighter, because the street of the game is dark."""
    v=a[...,:3].max(-1); grey=(v-a[...,:3].min(-1)<22)&(v<100)&(v>16); y=np.arange(a.shape[0])[:,None]
    b=a.copy(); k=(grey*smooth(top,top+20,y))[...,None]; b[...,:3]=b[...,:3]*(1-k)+(b[...,:3]*1.12+np.array([5,5,13.]))*k; return b

# ---- standing: the three-quarter pose, turned to her opponent, with each glove on its own hand
def recolour(a,m,to):
    v=a[...,:3].max(-1); mn=a[...,:3].min(-1); hue_gold=(a[...,0]>a[...,2]+25)&(a[...,1]>a[...,2]+12); pink=(a[...,0]-a[...,1]>70)&(a[...,2]>a[...,1]+15); dark=(v<95)
    o=a.copy()
    if to=='pink': k=m*dark*~hue_gold; t=np.clip(v/70,0,1)[...,None]; c=np.where(v[...,None]<14,np.array([30,6,20.]),np.array([150,16,76.])*(1-t)+np.array([255,70,132.])*t)
    else: k=m*pink; t=np.clip((v-90)/165,0,1)[...,None]; c=np.array([12,12,18.])*(1-t)+np.array([58,58,72.])*t
    o[...,:3]=a[...,:3]*(1-k[...,None])+c*k[...,None]; return o
tq=clothes(bare(cut(1,0),[(153,57),(166,54),(176,52),(187,53),(188,60),(188,70),(172,73),(157,73),(154,66)],(236,176,136)),108); sh=tq.shape
tq=masked(tq,1-area(sh,[(136,50),(149,50),(152,60),(153,70),(156,80),(160,90),(158,98),(136,98)]))
tq=recolour(tq,area(sh,[(116,196),(150,186),(176,190),(176,212),(150,224),(116,222)]),'pink')
tq=recolour(tq,area(sh,[(244,248),(280,248),(280,312),(244,312)]),'black')
tq=tq[:,::-1]                       # x -> 379-x
def stand(t,a=None):
    """t from 0 to 1: she breathes, and her ponytail moves"""
    a=tq if a is None else a; h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(float); b=np.sin(2*np.pi*t); s=np.sin(2*np.pi*t-1.1)
    up=(1-smooth(110,235,Y))*2.2*(b+1)/1.0
    hair=smooth(40,150,Y)*(1-smooth(150,175,Y))*(1-smooth(176,196,X))*smooth(126,134,X)
    return sample(a,X+hair*s*4.5,Y+up)
# ---- the power punch, with the head of the pose that looks to the right
pu=clothes(cut(0,1),112); gr=bare(cut(1,1),[(182,76),(194,70),(206,70),(218,73),(219,80),(219,92),(213,95),(190,95),(183,92)],(246,190,146)); gr[104:114,172:177,:3]=12; sp=pu.shape
hair=area(sp,[(90,0),(245,0),(245,99),(236,98),(224,93),(212,90),(195,87),(182,92),(172,99),(160,97),(158,112),(150,113),(140,113),(133,110),(128,101),(116,102),(90,100)])
body=masked(pu,1-hair); wisp=area(sp,[(221,139),(246,139),(246,168),(228,160)]); body=masked(body,1-wisp)
head=masked(gr,area(gr.shape,[(50,10),(250,10),(250,96),(231,100),(212,110),(206,116),(203,124),(182,124),(175,112),(167,117),(150,125),(130,131),(112,142),(100,149),(50,150)]))
head=affine(head,(195,118),move=(-50,-8))
fist=masked(pu,area(sp,[(98,104),(116,102),(130,104),(131,126),(120,126),(110,146),(96,148),(92,138),(98,124)]))
arm_m=area(sp,[(205,99),(222,98),(236,99),(262,96),(300,110),(300,155),(236,153),(222,141),(208,140),(203,120)])
arm=masked(pu,arm_m)
def punch(reach,lean=0,turn=0,wide=1,head_turn=0,drop=0,mark=False):
    """reach: how far the pink fist is out, 1 as on the sheet. lean: the upper body, in pixels at the shoulder."""
    if mark: top=affine(dot(sp,194-50,86-8),(145,112),head_turn)
    b=masked(body,1-np.where(reach<.98,arm_m,0)) if reach<.98 else body
    if mark: pass
    elif reach<.98:
        top=over(affine(head,(145,112),head_turn),b); top=over(top,affine(arm,(196,122),turn,reach,1.0+.05*(1-reach)))
    else: top=over(over(affine(head,(145,112),head_turn),b),affine(arm,(196,122),turn,reach,1+.35*(reach-1)))
    if not mark: top=over(top,fist)
    h,w=top.shape[:2]; big=canvas(top,w+160,h+20,80,10)
    Y,X=np.mgrid[0:h+20,0:w+160].astype(float); up=1-smooth(150,290,Y); down=smooth(230,420,Y)
    mid=80+155; X2=np.where(down>0,mid+(X-mid)/(1+(wide-1)*down),X)
    return sample(big,X2-lean*up,Y-drop*(1-down))

# ---- the frames
W,H,F=220,200,(100,194); K=1/3
def place(p,feet,at): return (p[0]-at[0])*K+feet[0],(p[1]-at[1])*K+feet[1]
G=dot(sh,379-177,63)
idle=[wear(pixels(stand(i/8),K,W,H,F,(379-215,552)),place(spot(stand(i/8,G)),F,(379-215,552)),'near') for i in range(8)]
at=(80+155,10+556)
P=[(.62,-12,8,.80,2,6),(.45,-22,14,.80,4,10),(.45,-22,14,.82,4,10),(1.12,10,0,1,0,0),(1.05,8,0,1,0,0),(.75,-2,4,.9,0,2)]
att=[wear(pixels(punch(*p),K,W,H,F,at),place(spot(punch(*p,mark=True)),F,at),'wide',.04) for p in P]
for n,f in(('idle',idle),('punch',att)):
    o=Image.new('RGBA',(W*len(f),H)); [o.paste(x,(i*W,0)) for i,x in enumerate(f)]; o.save(OUT/f'{n}.png')
