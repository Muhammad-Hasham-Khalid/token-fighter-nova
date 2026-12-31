# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Makes the sprites of Spex from her character sheet.

The sheet is private, so it is not in this repository. Give its path:
    uv run tools/agents/spex_sheet.py path/to/spex-character-sheet.jpg art/fighters/spex/redraw
The parts of her come from the sheet. The movement is our own: a jointed figure on smooth curves.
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
    k=(al**4)[...,None]; o=np.clip(o,0,255)*k+np.array([9,9,14.])*(1-k)      # the edge of the drawing is ink, without a green rim
    lum=o.max(-1); grey=(lum-o.min(-1)<60)&(lum>55); near=np.asarray(Image.fromarray(((al<.5)*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0
    y=np.arange(o.shape[0])[:,None]; o=np.where((grey&near&(y<170))[...,None],np.array([14,14,20.]),o)
    return np.dstack([o,al*255])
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
    # the sheet is painted, so all its colours stay. A little sharper, for what the small size takes away.
    solid=al>.5; im=Image.fromarray(np.clip(c,0,255).astype('uint8')); c=np.asarray(im.filter(ImageFilter.UnsharpMask(.8,60,0))).astype(float); c=255*np.power(np.clip(c,0,255)/255,.9)
    out=np.zeros((h,w,4),'uint8'); out[solid,:3]=c[solid].round(); out[solid,3]=255; return Image.fromarray(out,'RGBA')

def box(m,f): return np.asarray(Image.fromarray(m.astype('uint8')).filter(f)).astype(float)
def ink(a,*but):
    """The thin ink lines of the sheet get thicker, or they are gone at the size of the game. Not in the face."""
    v=a[...,:3].max(-1); v=np.where(a[...,3]>128,v,255); full=box(box(v,ImageFilter.MaxFilter(7)),ImageFilter.MinFilter(7)); line=(full-v>62)&(v<62)&(a[...,3]>128)
    m=box(line*255,ImageFilter.MaxFilter(3))/255*(a[...,3]>128)
    m=np.where((a[...,0]-a[...,1]>80)&(a[...,2]>a[...,1]),m*.25,m)      # the pink stripes stay
    for p in but: m=m*(1-area(a.shape,p))
    b=a.copy(); b[...,:3]=b[...,:3]*(1-m[...,None])+np.array([9,9,15.])*m[...,None]; return b
SKIN=[tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in '0b0b12 17171f 2a1a1c 4c2c24 7a4a34 a86c4c c98a62 e2a478 f4bc90 fcd0a8 8c1c2a c8303c e2584e fff2e4 24242e'.split()]
FACE_NEAR=[(152,52),(158,42),(178,41),(184,48),(190,56),(191,70),(188,80),(176,91),(168,91),(158,80),(153,68)]
FACE_WIDE=[(182,76),(190,63),(204,59),(217,62),(221,78),(225,82),(222,92),(218,98),(212,111),(203,115),(190,108),(181,98),(178,86)]
JAW_NEAR=[(193,71),(190,79),(185,85),(178,89.5),(169,92),(161,88),(154,81)]
JAW_WIDE=[(175,97),(178,103),(183,109),(192,114),(202,117),(209,115.5),(214,108),(218,98),(220,92)]
INK_OF=dict(zip('#+dm5bcghirRo/',SKIN)); INK_OF['y']=(201,150,47); INK_OF['Y']=(244,210,100)
# The features by hand, traced from the sheet: brows, glasses, eyes, nose, lips. A dot keeps the pixel of the sheet.
FEATURES={'near':(7,7,(
"...mhhhhhhhhh..",
"..5ghhhhhhhhhh.",
".mgd##5hhhhhhh.",
".ghhg###ghhhm##",
"5hhhhhg##hh##mh",
"#########h#####",
"g#h/#5/h#m#/#5#",
"g#h/d5gh#h#gdg#",
"gmhhhhhh#hmhhhm",
"ghmddddmhhhmddg",
"hhhhhhhhhghhhg.",
"hhhhhhhgchbhhg.",
".hhhhhhhhhhhhc.",
"..hhhhcrrRrrhg.",
"...hhhhRooRRh..",
"....hhhhRRRg...")),
'wide':(4,8,(
"...mg5iiiiiiiiii...",
"..mgd##5iiiiiiiic..",
"..giig###giiiim##..",
".5iiiiig##ii###gi..",
".########m#########",
"ci#i/#5/i#m#/#5/#..",
"ii#i/d5gi#i#/d5i#..",
"gi#iiiiii#i#iiiim..",
"giimiiiimmiimiimg..",
"giiimdddmiiigmddg..",
"iiiiiiiiiigiigiig..",
".iiiiiiiiicibcii...",
"..iiiigiiiiiiiig...",
"...iiicrrrRrrrc....",
"....iiiiRooRRi.....",
".....iiiiRRRi......"))}
HOOP={'near':((3,16,'y'),(3,17,'Y'),(4,18,'y'),(5,17,'y')),'wide':((1,19,'y'),(1,20,'Y'),(2,21,'y'),(3,20,'y'))}
STRAND={'near':(),'wide':((22,6),(23,7),(23,8),(22,9),(21,19),(22,20),(22,21))}
KIND={}
TRACE=.25; TRACED='#d5m/rRo+' # how much the traced features lie over the paint
def eyes(f,kind):
    left,top,rows=FEATURES[kind]
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            if c in TRACED:
                p=(x+left+6,y+top+6); q=f.getpixel(p); t=TRACE; f.putpixel(p,tuple(round(q[i]*(1-t)+INK_OF[c][i]*t) for i in range(3))+(255,))
    for x,y,c in HOOP[kind]: f.putpixel((x+6,y+6),INK_OF[c]+(255,))
    KIND[id(f)]=STRAND[kind]; return f
def neck(a,poly):
    """The neck is in the shadow of the chin."""
    k=((a[...,0]>120)&(a[...,0]-a[...,2]>40)&(a[...,1]>70)*area(a.shape,poly,.1).astype(bool))[...,None]; b=a.copy(); b[...,:3]=np.where(k,b[...,:3]*np.array([.66,.58,.56]),b[...,:3]); return b
BIG=1.2      # her head against her body, so that the face has room for its details
FW=3/BIG
def face(a,poly,eye,jaw,thick):
    """Her face from the sheet, at the size of the game, made once. eye: the place that later goes to the eyes. Returns the picture and where the eyes are in it."""
    v=a[...,:3].max(-1); m=box((v<70)*255,ImageFilter.MaxFilter(3))/255*area(a.shape,poly,.1)      # frames and brows a little stronger
    b=a.copy(); b[...,:3]=b[...,:3]*(1-.4*m[...,None])+np.array([16,10,14.])*.4*m[...,None]
    n=6; w,h=40,44; best=None
    for ox in(0,1/3,2/3):
        for oy in(0,1/3,2/3):
            Y,X=np.mgrid[0:h*n,0:w*n].astype(float); X=((X+.5)/n-20-ox)*FW+eye[0]-.5; Y=((Y+.5)/n-20-oy)*FW+eye[1]-.5
            o=sample(b,X,Y)[...,:3].reshape(h,n,w,n,3).mean((1,3)); k=sample(np.dstack([np.zeros(a.shape[:2]+(3,)),area(a.shape,poly,.1)*255]),X,Y)[...,3].reshape(h,n,w,n).mean((1,3))/255
            z=o[14:24,10:30].max(-1).std()
            if best is None or z>best[0]: best=(z,o,k,(ox,oy))
    _,o,k,off=best; P=lab(np.array(SKIN)); i=((lab(o)[:,:,None]-P)**2).sum(-1).argmin(-1)
    out=np.zeros((h,w,4),'uint8'); o=np.asarray(Image.fromarray(np.clip(o,0,255).astype('uint8')).filter(ImageFilter.UnsharpMask(.8,70,0))); out[k>.5,:3]=(255*np.power(o/255,.92))[k>.5]; out[k>.5,3]=255; out=Image.fromarray(out,'RGBA'); d=ImageDraw.Draw(out)
    # the ink line around the jaw, without a gap, and thicker under the chin
    q=[(round((x-eye[0])/FW+20-off[0]),round((y-eye[1])/FW+20-off[1])) for x,y in jaw]; d.line(q,fill=(9,9,15,255))
    p=q[thick[0]:thick[1]]; d.line([(x,y+1) for x,y in p],fill=(9,9,15,255)); return out
def wear(im,at,f):
    im.alpha_composite(f,(round(at[0])-20,round(at[1])-20)); im=outline(im)
    for x,y in KIND[id(f)]:                 # loose hair, one pixel thin, over the outline
        p=(round(at[0])-14+x,round(at[1])-14+y)
        if im.getpixel(p)[3]==0: im.putpixel(p,(9,9,15,255))
    return im
def outline(im):
    a=np.asarray(im).copy(); s=a[...,3]>0; p=np.pad(s,1); near=(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&~s; a[near]=(9,9,15,255); return Image.fromarray(a,'RGBA')
def clothes(a,top):
    """Black cloth a little lighter, because the street of the game is dark."""
    v=a[...,:3].max(-1); grey=(v-a[...,:3].min(-1)<22)&(v<100)&(v>16); y=np.arange(a.shape[0])[:,None]
    b=a.copy(); k=(grey*smooth(top,top+20,y))[...,None]; b[...,:3]=b[...,:3]*(1-k)+(b[...,:3]*1.15+np.array([4,4,9.]))*k; return b

gr0=cut(1,1); gr0[82:92,219:225,:3]=(250,205,165)
# ---- standing: the three-quarter pose, turned to her opponent, with each glove on its own hand
def recolour(a,m,to):
    v=a[...,:3].max(-1); mn=a[...,:3].min(-1); hue_gold=(a[...,0]>a[...,2]+25)&(a[...,1]>a[...,2]+12); pink=(a[...,0]-a[...,1]>70)&(a[...,2]>a[...,1]+15); dark=(v<95)
    o=a.copy()
    if to=='pink': k=m*dark*~hue_gold; t=np.clip(v/70,0,1)[...,None]; c=np.where(v[...,None]<14,np.array([30,6,20.]),np.array([150,16,76.])*(1-t)+np.array([255,70,132.])*t)
    else: k=m*pink; t=np.clip((v-90)/165,0,1)[...,None]; c=np.array([12,12,18.])*(1-t)+np.array([58,58,72.])*t
    o[...,:3]=a[...,:3]*(1-k[...,None])+c*k[...,None]; return o
tq=ink(clothes(cut(1,0),108),FACE_NEAR,[(212,222),(250,222),(252,282),(212,282)]); sh=tq.shape
tq=masked(tq,1-area(sh,[(136,50),(149,50),(152,60),(153,70),(156,80),(160,90),(158,98),(136,98)]))
tq=neck(tq,[(164,92),(178,90),(190,80),(196,96),(196,108),(160,108)])
tq=recolour(tq,area(sh,[(116,196),(150,186),(176,190),(176,212),(150,224),(116,222)]),'pink')
tq=recolour(tq,area(sh,[(244,248),(280,248),(280,312),(244,312)]),'black')
NEAR=eyes(face(cut(1,0)[:,::-1],[(379-x,y) for x,y in FACE_NEAR],(379-172,64),[(379-x,y) for x,y in JAW_NEAR],(1,6)),'near')
WIDE=eyes(face(gr0,FACE_WIDE,(203,85),JAW_WIDE,(1,6)),'wide')
tq=tq[:,::-1]                       # x -> 379-x
def bighead(a,cx,top=84,end=150):
    """the head larger, without a seam: the growth fades out along the neck and the hair"""
    h,w=a.shape[:2]; y=np.arange(-40,h,dtype=float); k=BIG-(BIG-1)*smooth(top,end,y); src=np.zeros_like(y); src[-1]=y[-1]
    for i in range(len(y)-2,-1,-1): src[i]=src[i+1]-1/(BIG-(BIG-1)*smooth(top,end,src[i+1]))
    q=src[40:][:,None]*np.ones((1,w)); k=BIG-(BIG-1)*smooth(top,end,q); X=np.arange(w)[None,:]
    pad=40; a2=canvas(a,w,h+pad,0,pad); q2=np.vstack([src[:40][:,None]*np.ones((1,w)),q])+pad; k2=BIG-(BIG-1)*smooth(top,end,q2-pad)
    return sample(a2,cx+(X-cx)/k2,q2),src
# ---- the power punch, with the head of the pose that looks to the right
pu=ink(clothes(neck(cut(0,1),[(120,102),(158,84),(162,116),(130,118)]),112),[(208,218),(270,218),(270,290),(208,290)]); gr=neck(cut(1,1),[(172,100),(183,110),(192,115),(204,118),(208,126),(172,126)]); gr[104:114,172:177,:3]=12; gr[82:92,219:225,3]=0; sp=pu.shape
hair=area(sp,[(90,0),(245,0),(245,99),(236,98),(224,93),(212,90),(195,87),(182,92),(172,99),(160,97),(158,112),(150,113),(140,113),(133,110),(128,101),(116,102),(90,100)])
body=masked(pu,1-hair); wisp=area(sp,[(221,139),(246,139),(246,168),(228,160)]); body=masked(body,1-wisp)
head=masked(gr,area(gr.shape,[(50,10),(250,10),(250,96),(231,100),(212,110),(206,116),(203,124),(182,124),(175,112),(167,117),(150,125),(130,131),(112,142),(100,149),(50,150)]))
head=affine(head,(195,118),move=(-50,-8))
fist=masked(pu,area(sp,[(98,104),(116,102),(130,104),(131,126),(120,126),(110,146),(96,148),(92,138),(98,124)]))
arm_m=area(sp,[(205,99),(222,98),(236,99),(262,96),(300,110),(300,155),(236,153),(222,141),(208,140),(203,120)])
arm=masked(pu,arm_m)
# ---- a jointed figure from the punch pose. All places are in pixels of the sheet's cell.
def rot(p,c,deg):
    t=np.radians(deg); x,y=p[0]-c[0],p[1]-c[1]; return c[0]+x*np.cos(t)-y*np.sin(t),c[1]+x*np.sin(t)+y*np.cos(t)
class Bone:
    """turns around a, then moves a to b"""
    def __init__(s,a,b,deg,k=1): s.a,s.b,s.t,s.k=a,b,np.radians(deg),k
    def __call__(s,p): x,y=(p[0]-s.a[0])*s.k,(p[1]-s.a[1])*s.k; return s.b[0]+x*np.cos(s.t)-y*np.sin(s.t),s.b[1]+x*np.sin(s.t)+y*np.cos(s.t)
def points(a,n=3):
    """a layer as many small dots"""
    h,w=a.shape[:2]; Y,X=np.mgrid[0:h*n,0:w*n]; X,Y=((X+.5)/n-.5).ravel(),((Y+.5)/n-.5).ravel(); c=sample(a,X[None],Y[None])[0]; k=c[:,3]>3; return X[k],Y[k],c[k]
SUB=4
def draw(layers,w,h,feet,at,scale):
    """layers of dots, the last one on top, to one picture four times as fine as the sprite"""
    W,H=w*SUB,h*SUB; o=np.zeros((H,W,4))
    for X,Y,c in layers:
        x=np.floor(((X-at[0])*scale+feet[0])*SUB).astype(int); y=np.floor(((Y-at[1])*scale+feet[1])*SUB).astype(int); k=(x>=0)&(x<W)&(y>=0)&(y<H); i=y[k]*W+x[k]; c=c[k]
        n=np.bincount(i,minlength=W*H); al=np.bincount(i,c[:,3],W*H); l=np.zeros((W*H,4)); l[:,3]=al/np.maximum(n,1)
        for q in range(3): l[:,q]=np.bincount(i,c[:,q]*c[:,3],W*H)/np.maximum(al,1e-6)
        o=over(o,l.reshape(H,W,4))
    return o
HIP={'l':(150,258),'r':(213,258)}; KNEE={'l':(112,350),'r':(280,355)}; ANKLE={'l':(74,462),'r':(329,452)}; TOE={'l':(28,548),'r':(352,512)}
PELVIS=(182,250); WAIST=(165,215); NECK=(145,112); SHOULDER=(196,122)
body2=masked(body,1-arm_m); BODY=points(body2); HEAD=points(head); FIST=points(fist); ARM=points(arm)
FLAP=smooth(205,250,BODY[0])*smooth(140,165,BODY[1])*(BODY[1]<215)
t0=cut(1,0); th=t0.shape
SLEEVE=points(clothes(masked(t0,area(th,[(219,100),(232,104),(244,124),(252,160),(262,205),(258,218),(233,222),(229,200),(226,160),(219,130)])),108)); 
FORE=points(masked(t0,area(th,[(231,206),(258,206),(264,240),(270,262),(250,268),(243,250)])))
HAND=points(masked(pu,area(sp,[(236,99),(262,96),(300,110),(300,155),(236,153)])))
def angle(a,b): return np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0]))
def leg(s,hip,ankle):
    """the knee that joins hip and ankle, bent outwards"""
    a=np.hypot(HIP[s][0]-KNEE[s][0],HIP[s][1]-KNEE[s][1]); b=np.hypot(KNEE[s][0]-ANKLE[s][0],KNEE[s][1]-ANKLE[s][1]); d=np.hypot(ankle[0]-hip[0],ankle[1]-hip[1]); D=min(d,a+b-.01)
    q=np.degrees(np.arccos(np.clip((a*a+D*D-b*b)/(2*a*D),-1,1)))*(1 if s=='l' else -1); u=np.radians(angle(hip,ankle)+q); return hip[0]+a*np.cos(u),hip[1]+a*np.sin(u)
def pose(px=0,py=0,pelvis=0,chest=0,head=0,hair=0,flap=0,lx=0,ly=0,lheel=0,rx=0,ry=0,rheel=0,mode=0,up=60,fore=-20,reach=1,aim=0,guard=0,**_):
    P=Bone(PELVIS,(PELVIS[0]+px,PELVIS[1]+py),pelvis); C=Bone(WAIST,P(WAIST),pelvis+chest)
    X,Y,c=BODY; W=1-smooth(170,240,Y)      # how much a dot goes with the chest
    pts=[]; low=smooth(248,292,Y); 
    out=[np.zeros_like(X),np.zeros_like(X)]
    def add(b,w,p=None): x,y=b((X,Y) if p is None else p); out[0]+=x*w; out[1]+=y*w
    fx,fy=rot((X,Y),(203,165),flap); fx=X+(fx-X)*FLAP; fy=Y+(fy-Y)*FLAP
    add(C,W,(fx,fy)); add(P,(1-W)*(1-low),(fx,fy))
    side=np.where(Y>276,(X>187)*1.,smooth(172,202,X))
    for s,w in(('l',1-side),('r',side)):
        hip=P(HIP[s]); toe=(TOE[s][0]+(lx if s=='l' else rx),TOE[s][1]+(ly if s=='l' else ry)); heel=lheel if s=='l' else rheel
        F=Bone(TOE[s],toe,heel); ank=F(ANKLE[s]); kn=leg(s,hip,ank)
        T=Bone(HIP[s],hip,angle(hip,kn)-angle(HIP[s],KNEE[s])); S_=Bone(KNEE[s],T(KNEE[s]),angle(kn,ank)-angle(KNEE[s],ANKLE[s]))
        k=smooth(KNEE[s][1]-26,KNEE[s][1]+26,Y); f=smooth(ANKLE[s][1]-14,ANKLE[s][1]+10,Y)
        add(T,w*low*(1-k)); add(S_,w*low*k*(1-f)); add(F,w*low*k*f)
    N=C(NECK); Hd=Bone(NECK,N,pelvis+chest*.35+head,BIG)
    hx,hy,hc=HEAD; far=1-smooth(40,128,hx); q=np.radians(hair*far); ax,ay=128,34; dx,dy=hx-ax,hy-ay
    hx2=ax+dx*np.cos(q)-dy*np.sin(q); hy2=ay+dx*np.sin(q)+dy*np.cos(q)
    B=(out[0],out[1],c); H_=(*Hd((hx2,hy2)),hc); g=Bone((112,140),C((112,140)),pelvis+chest+guard); G=(*g((FIST[0],FIST[1])),FIST[2])
    sh=C(SHOULDER)
    if mode>=.5:
        A=ARM[0]-SHOULDER[0],ARM[1]-SHOULDER[1]; r=np.radians(aim); x,y=A[0]*reach,A[1]*(1+.22*(reach-1)); L=[(sh[0]+x*np.cos(r)-y*np.sin(r),sh[1]+x*np.sin(r)+y*np.cos(r),ARM[2])]
    else:
        a0,e0,w0=(231,112),(246,206),(258,258); k=.92
        U=Bone(a0,(sh[0]+4,sh[1]-2),up-angle(a0,e0),k); e=U(e0); V=Bone(e0,e,fore-angle(e0,w0),k); w=V(w0)
        M=Bone((240,122),w,fore,.74)
        L=[(*V(FORE[:2]),FORE[2]),(*M(HAND[:2]),HAND[2]),(*U(SLEEVE[:2]),SLEEVE[2])]
    return [H_,B]+L+[G],Hd((153,77)),pelvis+chest*.35+head
def shrink(o):
    """from the fine picture to the sprite's own pixels and colours"""
    h,w=o.shape[0]//SUB,o.shape[1]//SUB; return pixels(o,1/SUB,w,h,(0,0),(0,0))
def frame(p,w=240,h=210,feet=(110,204),at=(182,556),scale=1/3):
    L,eye,tilt=pose(**p); im=shrink(draw(L,w,h,feet,at,scale)); return wear(im,((eye[0]-at[0])*scale+feet[0],(eye[1]-at[1])*scale+feet[1]),WIDE)
BODY1=points(masked(body2,1-area(sp,[(200,84),(250,84),(250,108),(212,112),(203,106)])))
BODY0,FL0=BODY,FLAP
FL1=smooth(205,250,BODY1[0])*smooth(140,165,BODY1[1])*(BODY1[1]<215)
def fr(p):
    global BODY,FLAP
    BODY,FLAP=(BODY0,FL0) if p.get('mode',0)>=.5 else (BODY1,FL1); return frame(p)
def curve(keys,t):
    """a smooth line through the keys that never swings past them by itself"""
    T=np.array([k[0] for k in keys],float); o={}
    for n in {n for _,d in keys for n in d}:
        V=[]; last=0
        for _,d in keys: last=d.get(n,last); V.append(last)
        V=np.array(V,float); d=np.diff(V)/np.diff(T); m=np.zeros(len(V))
        for i in range(1,len(V)-1):
            if d[i-1]*d[i]>0: m[i]=2*d[i-1]*d[i]/(d[i-1]+d[i])
        i=int(np.clip(np.searchsorted(T,t,'right')-1,0,len(T)-2)); h=T[i+1]-T[i]; s=(t-T[i])/h
        o[n]=(2*s**3-3*s*s+1)*V[i]+(s**3-2*s*s+s)*h*m[i]+(-2*s**3+3*s*s)*V[i+1]+(s**3-s*s)*h*m[i+1]
    return o
G=dict(px=-8,py=-4,lx=48,rx=-66,ry=26,up=74,fore=-58,chest=-3,pelvis=0,hair=-12,flap=20,guard=0,head=0,mode=0,reach=.8,aim=0,lheel=0,rheel=0)
KEYS=[(0,G),
 (2,dict(px=-22,py=10,chest=-10,pelvis=-3,up=104,fore=-24,hair=-4,flap=27,head=5)),           # the weight goes back
 (4,dict(px=-31,py=20,lx=48,chest=-15,pelvis=-5,up=132,fore=0,hair=2,flap=33,head=8,rx=-60,guard=-5)),  # wound up
 (5,dict(px=-14,py=18,chest=-7,pelvis=0,up=112,fore=-8,hair=-10,flap=26,lheel=6,rx=-34,ry=8,guard=0)),       # hips first, the front foot steps
 (6,dict(px=12,py=12,chest=4,pelvis=4,hair=-22,flap=14,lheel=15,rx=10,ry=20,head=2,reach=.86,aim=2,guard=6)), # then the chest and the arm
 (7,dict(px=30,py=24,chest=11,pelvis=5,hair=-4,flap=22,lheel=24,rx=22,ry=26,head=-4,reach=1.3,aim=-4,guard=10)),    # the hit
 (8,dict(px=34,py=27,chest=13,hair=14,flap=26,lheel=26,reach=1.2,aim=-2)),
 (10,dict(px=28,py=23,chest=9,pelvis=4,hair=20,flap=16,lheel=20,reach=1.1,aim=2,head=-2,guard=4)),
 (11,dict(px=17,py=14,chest=4,pelvis=2,hair=10,flap=10,lheel=12,reach=.86,aim=5,up=100,fore=-20,rx=-12,ry=18)),
 (13,dict(px=-4,py=2,chest=-4,pelvis=0,hair=-14,flap=16,lheel=0,up=84,fore=-52,rx=-58,ry=22,head=1,guard=-2)),
 (15,G)]
def punch_at(t):
    p=curve(KEYS,t); p['mode']=1 if 5.7<=t<=11.2 else 0; return p
PT=[0,.7,1.4,2.2,3,3.8,4.4,5,5.6,6.3,7,7.5,8,8.7,9.4,10.1,10.8,11.5,12.2,13,14,15]   # the 11th hits
att=[fr(punch_at(t)) for t in PT]
# ---- standing: one still sprite from the sheet, moved by whole pixels, so that nothing flickers
def place(p,feet,at): return (p[0]-at[0])/3+feet[0],(p[1]-at[1])/3+feet[1]
W,H,F=240,210,(110,204); at=(379-215,552)
tall,src=bighead(tq,201)
eye_y=np.interp(64,src,np.arange(-40,len(src)-40)); eye_x=201+(379-172-201)*BIG
still=np.asarray(wear(pixels(tall,1/3,W,H,F,(at[0],at[1]+40)),place((eye_x,eye_y),F,at),NEAR))
def standing(t):
    Y,X=np.mgrid[0:H,0:W].astype(float); w=2*np.pi*t
    hipy,shy,neck=F[1]-118,F[1]-150,F[1]-158
    hips=1-smooth(hipy,F[1]-18,Y)
    chest=1-smooth(shy,hipy,Y); head_=1-smooth(neck-4,neck+6,Y)
    b=(1-np.cos(w))/2                                              # breath, up slowly and down
    dx=np.sin(w)*1.7*hips-np.sin(w-.5)*2.0*chest-np.sin(w-1.1)*.5*head_
    dy=hips*.6*(1-np.cos(2*w))/2 - chest*1.7*b - head_*.4*(1-np.cos(w-.6))/2
    hx,hy=place((379-240,60),F,at)
    tail=(1-smooth(hx+3,hx+11,X))*smooth(F[1]-172,F[1]-138,Y)*(1-smooth(F[1]-134,F[1]-126,Y))
    dx+=tail*np.sin(w-1.9)*2.6
    arm_=(1-smooth(F[0]-19,F[0]-13,X))*smooth(F[1]-125,F[1]-92,Y)*(1-smooth(F[1]-84,F[1]-76,Y)); dx+=arm_*np.sin(w-1.4)*1.0
    x=np.clip(np.rint(X-dx),0,W-1).astype(int); y=np.clip(np.rint(Y-dy),0,H-1).astype(int); return Image.fromarray(still[y,x],'RGBA')
idle=[standing(i/16) for i in range(16)]
for n,f in(('idle',idle),('punch',att)):
    o=Image.new('RGBA',(W*len(f),H)); [o.paste(x,(i*W,0)) for i,x in enumerate(f)]; o.save(OUT/f'{n}.png')
