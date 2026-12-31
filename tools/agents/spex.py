"""Draft of Spex: idle and one punch. The game does not use it yet."""
from rig import *
NAVY=("#24397f","#4a66bd","#14245c"); ND=("#1b2c68","#304a96","#101b47")
PINK=("#ff2e74","#ff7aa6","#b91a50"); BLACK=("#2b2b33","#474754","#17171c"); BD=("#212128","#33333d","#121216")
SKIN=("#e0a878","#f6c79c","#b07a50"); SKD=("#b07a50",)
HAIR=("#1e1c28","#3b3a52","#100f17"); GOLD="#e0ae3e"; GD="#c9962f"; BELT=("#7a4a2c","#9c6640","#5a3320"); INK="#0a0a12"

def boot(a,ankle,ang,far=False):
    f=around(ankle,ang)
    a.poly([f(-2.9,-4),f(2.6,-4),f(2.9,-1),f(7.8,2),f(8.1,4),f(2,4),f(1,2.4),f(-.4,2.4),f(-.4,4),f(-3.2,4)],BD if far else BLACK)
    a.line(f(-2.6,-1),f(2.6,-1),"#0e0e12"); a.dot(*f(1.6,-1),GOLD); a.dot(*f(2.6,-1),GD)

def glove(a,h,e,tones,open_=False):
    an=math.atan2(h[1]-e[1],h[0]-e[0]); c,q=math.cos(an),math.sin(an)
    at=lambda u:(h[0]+c*u,h[1]+q*u)
    a.tube([at(3.6),at(4.2)],[3.8,3.4],SKIN,dark=1)
    a.tube([at(-.6),at(2.2)],[4.8,5],tones,dark=1)
    a.dot(*at(1.2),GOLD); a.dot(at(1.2)[0],at(1.2)[1]+1,GD)

def sleeve(a,s,e,h,tones,pt):
    """Pushed up: the sleeve ends below the elbow, with a stripe along it and a pink cuff."""
    c=(e[0]+(h[0]-e[0])*.34,e[1]+(h[1]-e[1])*.34)
    a.tube([c,h],[4.4,3.6],SKIN if tones is NAVY else SKD)
    m=a.tube([s,e,c],[7.6,7,6],tones,dark=2)
    a.line((s[0]-.4,s[1]),(e[0]-.4,e[1]),pt[0],1,m)
    d=(e[0]+(h[0]-e[0])*.46,e[1]+(h[1]-e[1])*.46); a.tube([c,d],[6,5.6],pt,dark=1)

def tail(a,h,tilt,sway):
    f=around(h,tilt); r=f(-6.2,-7); x,y=r
    pts=[(x+1,y-3),(x-5-sway*.2,y-3.4),(x-10-sway*.55,y+3),(x-10-sway*.8,y+11),(x-14-sway*1.1,y+19),(x-12-sway*1.3,y+29),(x-9-sway*1.35,y+34),(x-7.5-sway*1.1,y+26),(x-4-sway*.75,y+18),(x-4.5-sway*.45,y+9),(x+1,y+3)]
    m=a.poly(pts,HAIR,smooth=True,dark=2)
    for u,c in ((0,"#4c4c70"),(3,HAIR[1])):
        q=curve([(x-3-u,y-1),(x-7-u*.5-sway*.6,y+5),(x-7-u*.6-sway*.8,y+13),(x-10-u*.5-sway*1.1,y+21),(x-9.4-sway*1.3,y+30)],False,6)
        for s,t in zip(q,q[1:]): a.line(s,t,c,1,m)

# Thin cat-eye spectacles: K is the frame, the bridge and the arm to the ear, l clear glass over skin, g its glint.
GLASSES=("K.........K.",
         ".KKKKK.KKKK.",
         "KKgllKKKglK.",
         ".KlweKsKweK.",
         ".KlllKsKllK.",
         "..KKK...KK..")
def glasses(a,f,mood):
    tone={"K":"#0c0c12","l":"#f0c094","g":"#ffffff","w":"#ffffff","e":"#5a3018","s":"#c98f63"}
    for v,row in enumerate(GLASSES):
        for u,c in enumerate(row):
            if c in tone: a.dot(*f(-5+u,-3+v),tone["l"] if mood=="blink" and c in "we" else tone[c])

def draw(p):
    a=Art(); b=Body(p); T=b.torso; n=b.neck; tilt=p.get("tilt",0)
    head=(n[0]+1.4+b.up[0]*8,n[1]-9.4); f=around(head,tilt)
    tail(a,head,tilt,p.get("sway",0))
    s=T(2.8,.92); e,h=joint(s,p["far"],12.5,12.5,p.get("fb",1))
    if not p.get("far_front"): sleeve(a,s,e,h,ND,PINK); glove(a,h,e,PINK)
    for foot,off,tr,far in ((p["foot_far"],1.8,BD,True),(p["foot"],-1.2,BLACK,False)):
        ank=(foot[0],foot[1]-4); hp=T(off,.03); k,an=joint(hp,ank,20,20,-1); mid=((k[0]+an[0])/2-.4,(k[1]+an[1])/2)
        m=a.tube([hp,(k[0]*.4+hp[0]*.6,k[1]*.4+hp[1]*.6),k,mid,(an[0],an[1]-1.5)],[11.4,10.4,8,7.6,6],tr)
        if not far:
            a.line((hp[0]-1,hp[1]+2),(k[0]-1,k[1]),PINK[0],1,m); a.line((k[0]-1,k[1]),(an[0]-1,an[1]-3),PINK[0],1,m)
            c=(k[0]*.62+hp[0]*.38,k[1]*.62+hp[1]*.38); a.poly([(c[0]-4,c[1]-3),(c[0]+1,c[1]-3),(c[0]+1,c[1]+3),(c[0]-4,c[1]+3)],("#363641","#474754","#17171c"),dark=0)
        boot(a,an,foot[2] if len(foot)>2 else 0,far)
    # high-neck top, belt and what hangs on it
    a.poly([T(-5,.8),T(5.6,.8),T(5.2,.4),T(6.6,-.04),T(-6.8,-.06),T(-4.6,.36)],BLACK,smooth=True)
    a.tube([T(.6,.92),T(1.6,1.2)],[5.4,4.8],BLACK)
    a.poly([T(-5.6,.14),T(5.9,.16),T(6.4,.02),T(-6.4,0)],BELT,dark=1); a.dot(*T(3,.09),GOLD); a.dot(*T(4,.09),GOLD); a.dot(*T(3,.05),GD)
    for r,c in ((3.2,"#17171c"),(2,"#3a3a46")): a.tube([T(6.4,-.06)]*2,[r*2,r*2],(c,),dark=0)
    a.dot(*T(6.4,-.2),GOLD); a.dot(*T(8.4,-.12),GOLD)
    # cropped bomber
    m=a.poly([T(-7,.88),T(-2.4,1.02),T(3.4,1.02),T(6.4,.9),T(8.2,.66),T(6.8,.42),T(-6.2,.38),T(-7.6,.62)],NAVY,smooth=True,dark=3)
    a.poly([T(2.6,1.02),T(5.6,.96),T(6.4,.66),T(5.4,.44),T(3.4,.44)],BLACK,dark=0)
    a.line(T(2.4,.98),T(3.6,.46),NAVY[1],1,m)
    a.poly([T(-6.4,.46),T(4,.48),T(3.9,.38),T(-6,.35)],PINK,dark=2)
    a.poly([T(-3.4,1.1),T(2.2,1.08),T(3.2,.94),T(-3.8,.98)],PINK,dark=1)
    # receipt printer on the near hip
    a.poly([T(-6.4,.04),T(-.8,.05),T(-.8,-.2),T(-6.4,-.21)],("#4a4a58","#6a6a7c","#30303a"),dark=1)
    a.poly([T(-5.4,-.1),T(-1.8,-.09),T(-1.9,-.42),T(-5.2,-.44)],("#f6f4ec",),dark=0)
    a.line(T(-4.4,-.24),T(-2.8,-.24),"#8c8c98"); a.line(T(-4.4,-.33),T(-3.4,-.33),"#8c8c98")
    face(a,head,tilt,SKIN[0],SKIN[2],"#1e1c28","#1e1c28","#d8203c","#9c1430",p.get("mood","calm"))
    # hair pulled up and back
    a.poly([f(-6.4,4),f(-7.4,-1),f(-6.6,-6.4),f(-2,-9.2),f(2.6,-8.8),f(6,-6),f(6,-3.8),f(2.6,-5.6),f(-1.4,-4.6),f(-3.6,-1.4),f(-4,3)],HAIR,smooth=True,dark=1)
    a.line(f(-4.6,-5),f(1,-7.4),HAIR[1]); a.line(f(-5.4,-2),f(-1.6,-6),"#4c4c70")
    a.tube([f(-5.6,-7.4),f(-7.4,-6.2)],[4,4],("#2f8fd0","#7cc6f2","#1f659a"),dark=1)
    glasses(a,f,p.get("mood","calm"))
    for u,v in ((-4,3),(-5,4),(-5,5),(-4,6),(-3,5),(-3,4)): a.dot(*f(u,v),GOLD if v<5 else GD)
    if p.get("far_front"): sleeve(a,s,e,h,ND,PINK); glove(a,h,e,PINK)
    s=T(-3.6,.9); e,h=joint(s,p["near"],12.5,12.5,p.get("nb",1)); sleeve(a,s,e,h,NAVY,PINK); glove(a,h,e,BLACK)
    a.outline(INK)
    if p.get("fx"): p["fx"](a)
    return a.im

def burst(c,r):
    def paint(a):
        old=a.im; a.im=Image.new("RGBA",(W,H))
        for k,col in ((1,"#ff2e74"),(.68,"#ffb3cc"),(.4,"#ffffff")):
            a.poly([(c[0]+(r if i%2==0 else r*.42)*k*math.cos(i*math.pi/8+.2),c[1]+(r if i%2==0 else r*.42)*k*math.sin(i*math.pi/8+.2)) for i in range(16)],(col,))
        for y,l in ((-8,20),(-2,28),(5,16)): a.line((c[0]-14-l,c[1]+y),(c[0]-14,c[1]+y),"#ff7aa6")
        a.im.alpha_composite(old)
    return paint

def idle(n=8):
    o=[]
    for i in range(n):
        w=math.sin(i/n*math.tau); q=w*.9
        o.append(draw(dict(hip=(0,-43),neck=(1,-66-q),foot=(-7,0),foot_far=(8,0),near=(-5,-46-q*.4),nb=1,far=(16,-63-q),fb=1,far_front=True,sway=w*1.2,mood="calm")))
    return o

def attack():
    P=[
     dict(hip=(-2,-41),neck=(-2,-63),foot=(-10,0),foot_far=(10,0),near=(9,-56),nb=-1,far=(17,-64),fb=1,far_front=True,sway=0),
     dict(hip=(-6,-38),neck=(-10,-60),foot=(-15,0),foot_far=(9,0),near=(5,-60),nb=-1,far=(-4,-54),fb=1,sway=-4,far_front=True),
     dict(hip=(5,-38),neck=(9,-60),foot=(-14,0),foot_far=(20,0),near=(8,-52),nb=1,far=(26,-60),fb=1,sway=9,far_front=True,tilt=2),
     dict(hip=(10,-36),neck=(17,-57),foot=(-14,0),foot_far=(26,0),near=(4,-50),nb=1,far=(45,-55),fb=1,sway=14,far_front=True,tilt=4,fx=burst((54,-55),17)),
     dict(hip=(9,-37),neck=(15,-58),foot=(-13,0),foot_far=(25,0),near=(4,-49),nb=1,far=(42,-55),fb=1,sway=9,far_front=True,tilt=2),
     dict(hip=(2,-41),neck=(4,-64),foot=(-9,0),foot_far=(12,0),near=(0,-46),nb=1,far=(20,-62),fb=1,far_front=True,sway=2),
    ]
    return [draw(p) for p in P]
