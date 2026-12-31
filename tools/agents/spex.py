"""Spex: all her moves. The game does not use them yet."""
from rig import *
NAVY=("#24397f","#4a66bd","#14245c"); ND=("#1b2c68","#304a96","#101b47")
PINK=("#ff2e74","#ff7aa6","#b91a50"); BLACK=("#2b2b33","#474754","#17171c"); BD=("#212128","#33333d","#121216")
SKIN=("#e0a878","#f6c79c","#b07a50"); SKD=("#b07a50",)
HAIR=("#1e1c28","#3b3a52","#100f17"); GOLD="#e0ae3e"; GD="#c9962f"; BELT=("#7a4a2c","#9c6640","#5a3320"); INK="#0a0a12"; HOT=("#ff2e74","#ffb3cc","#ffffff")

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
FRAME=(".KKKKKKKKKK.","KK...K.K..K.","..KKK...KK..")   # seen from above, low on her nose
def glasses(a,at,tilt,mood,slip):
    skin="#f0c094"; tone={"K":"#0c0c12","l":skin,"g":"#ffffff","w":"#ffffff","e":"#5a3018","s":"#c98f63"}
    if mood in ("blink","ouch"): tone["w"]=tone["e"]=skin
    if mood=="ouch": tone["g"]=tone["e"]="#5a3018"
    if slip: del tone["l"]
    f=around(at,tilt); a.stamp(FRAME if slip else GLASSES,tone,f(0,slip),tilt,5.5,2.5 if slip else 3.5)

def draw(p):
    a=Art(p.get("turn")); b=Body(p)
    if p.get("under"): p["under"](a)
    T=b.torso; n=b.neck; tilt=p.get("tilt",0)
    head=(n[0]+1.4+b.up[0]*8,n[1]-9.4); f=around(head,tilt)
    tail(a,head,tilt,p.get("sway",0))
    s=T(2.8,.92); e,h=joint(s,p["far"],12.5,12.5,p.get("fb",1))
    if not p.get("far_front"): sleeve(a,s,e,h,ND,PINK); glove(a,h,e,PINK)
    for foot,off,tr,far in ((p["foot_far"],3,BD,True),(p["foot"],-2.4,BLACK,False)):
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
    if not p.get("bare"): glasses(a,head,tilt,p.get("mood","calm"),p.get("slip",0))
    for u,v in ((-4,3),(-5,4),(-5,5),(-4,6),(-3,5),(-3,4)): a.dot(*f(u,v),GOLD if v<5 else GD)
    if p.get("far_front"): sleeve(a,s,e,h,ND,PINK); glove(a,h,e,PINK)
    s=T(-3.6,.9); e,h=joint(s,p["near"],12.5,12.5,p.get("nb",1)); sleeve(a,s,e,h,NAVY,PINK); glove(a,h,e,BLACK)
    if p.get("over"): p["over"](a)
    a.turn=(0,(0,0),(0,0))
    if p.get("props"): p["props"](a)
    a.outline(INK)
    if p.get("fx"): p["fx"](a)
    return a.im

def idle(n=8):
    """Feet wide, weight on the back leg, hips and shoulders tilted against each other, the pink fist ready."""
    o=[]
    for i in range(n):
        w=math.sin(i/n*math.tau); q=w*.8
        o.append(draw(dict(hip=(-3,-42),neck=(-1.4,-65-q),bow=2,hips=.32,shoulders=-.26,foot=(-9,0),foot_far=(15,0,-3),
            near=(-9,-47-q*.4),nb=1,far=(16,-61-q),fb=1,far_front=True,sway=1+w*1.2,tilt=0,mood="blink" if i==5 else "calm")))
    return o

def attack():
    P=[
     dict(hip=(-3,-39),neck=(-3,-61),bow=2,hips=.2,shoulders=0,foot=(-13,0),foot_far=(13,0),near=(10,-60),nb=1,far=(16,-65),fb=1,far_front=True,sway=0),
     dict(hip=(-9,-35),neck=(-13,-56),bow=2.6,hips=.3,shoulders=.35,foot=(-18,0),foot_far=(13,0,-8),near=(2,-59),nb=1,far=(-7,-50),fb=1,sway=-5,tilt=0),
     dict(hip=(4,-34),neck=(8,-55),bow=3,hips=-.1,shoulders=.1,foot=(-20,-1.2,8),foot_far=(21,0),near=(21,-58),nb=1,far=(28,-56),fb=1,sway=10,far_front=True,tilt=0),
     dict(hip=(11,-30),neck=(20,-50),bow=1.4,hips=-.2,shoulders=.3,foot=(-24,-1.8,12),foot_far=(29,0),near=(33,-54),nb=1,far=(50,-50),fb=1,sway=16,far_front=True,tilt=0,fx=burst((59,-50),17,HOT)),
     dict(hip=(10,-31),neck=(17,-51),bow=1.4,hips=-.2,shoulders=.25,foot=(-22,-1.5,10),foot_far=(28,0),near=(30,-55),nb=1,far=(46,-51),fb=1,sway=10,far_front=True,tilt=0),
     dict(hip=(0,-39),neck=(2,-61),bow=2,hips=.2,shoulders=-.1,foot=(-12,0),foot_far=(15,0),near=(-6,-46),nb=1,far=(20,-60),fb=1,far_front=True,sway=2),
    ]
    return [draw(p) for p in P]

def ftrail(c,r,a0,a1): return swoosh(c,r,a0,a1,("#ffffff","#ff9dbd","#ff2e74"),9)
def cable(hand,anchor):
    def paint(a):
        h=a.tf(hand); t=a.turn; a.turn=(0,(0,0),(0,0))
        for x,c in ((0,"#0a0a12"),(1,"#4a4a5c")): a.line((h[0]+x,h[1]),(anchor[0]+x,anchor[1]),c)
        for u in (.25,.5,.75): a.dot(h[0]+(anchor[0]-h[0])*u,h[1]+(anchor[1]-h[1])*u,GOLD)
        a.turn=t
    return paint
def crate(a):
    a.poly([(-22,-22),(8,-22),(8,0),(-22,0)],("#a9743f","#c99257","#7a4f28"),dark=2)
    a.line((-22,-15),(8,-15),"#7a4f28"); a.line((-22,-8),(8,-8),"#7a4f28"); a.line((-19,-20),(-19,-2),"#6a4322",2); a.line((4,-20),(4,-2),"#6a4322",2)
    a.poly([(-13,-13),(-4,-13),(-4,-5),(-13,-5)],("#f3ead2",)); a.line((-11,-11),(-6,-11),"#8c7a5c"); a.line((-11,-8),(-8,-8),"#8c7a5c")
def specs_on_floor(x,y,g=0): return lambda a: a.stamp(("KKKK.KKKK","K..KKK..K","K..K.K..K",".KK...KK."),{"K":"#0c0c12"},(x,y),g,4.5,2)

def walk():
    o=[]
    for i in range(8):
        t=i/8; w=math.sin(t*math.tau); bob=abs(math.cos(t*math.tau))*1.4
        o.append(draw(dict(hip=(0,-42+bob),neck=(2,-65+bob),bow=1.8,hips=.16*w,shoulders=-.16*w,foot=stride(t,14),foot_far=stride(t+.5,14),
            near=(3-11*w,-46+bob),nb=1 if w>0 else -1,far=(7+11*w,-47+bob),fb=-1,sway=5+1.5*w)))
    return o

def swing():
    hang=dict(hip=(0,-42),neck=(0,-65),bow=2,near=(-14,-50),nb=1,far=(10,-88),fb=1)
    top=(26,-154)
    def fly(g,dx,dy,**k): return dict(hang,turn=(g,(10,-88),(dx,dy)),under=cable((10,-88),top),**k)
    P=[
     dict(hip=(-3,-40),neck=(-1,-62),bow=2,hips=.2,foot=(-11,0),foot_far=(13,0),near=(-8,-44),nb=1,far=(11,-42),fb=-1,sway=0,over=lambda a:a.line((11,-41),(16,-30),"#4a4a5c")),
     dict(hip=(-4,-40),neck=(-5,-63),bow=3,foot=(-13,0),foot_far=(11,0),near=(-10,-46),nb=1,far=(10,-85),fb=1,sway=-2,under=cable((10,-86),top)),
     fly(26,-34,-14,foot=(-8,-8,30),foot_far=(2,-14,20),sway=-6),
     fly(8,-14,-4,foot=(2,-16,10),foot_far=(12,-22,0),sway=6),
     fly(-22,10,-6,foot=(10,-24,-10),foot_far=(30,-26,-60),sway=13,fx=ftrail((26,-140),92,110,72)),
     fly(-38,22,-12,foot=(14,-26,-20),foot_far=(35,-36,-84),sway=17,fx=both(ftrail((26,-140),88,100,38),burst((76,-73),17,HOT,False))),
     dict(hip=(10,-52),neck=(14,-74),bow=2,foot=(2,-14,20),foot_far=(20,-18),near=(-4,-66),nb=1,far=(32,-82),fb=1,sway=8),
     dict(hip=(8,-29),neck=(16,-49),bow=1,foot=(-5,0),foot_far=(21,0),near=(0,-40),nb=1,far=(34,-56),fb=1,far_front=True,sway=-3),
    ]
    return [draw(p) for p in P]

def keyboard():
    o=[]
    for i in range(6):
        k=i%2
        def board(a):
            a.poly([(13,-28),(37,-30),(38,-27),(14,-25)],("#30303e","#5a5a70","#17171c"))
            for u in range(8): a.dot(15+u*2.7,-27.2-u*.22,("#ff2e74","#7cc6f2","#ffffff")[(u+i)%3])
        def screen(a):
            for n,(w,c) in enumerate(((15,"#7cc6f2"),(10,"#ff7aa6"),(17,"#7cc6f2"),(12,"#ffffff"),(8,"#7cc6f2"))):
                if n<=i: a.line((40,-62+n*5),(40+w,-62+n*5),c)
            a.line((36,-66),(62,-66),"#2f8fd0"); a.line((36,-36),(62,-36),"#2f8fd0"); a.line((36,-66),(36,-36),"#2f8fd0"); a.line((62,-66),(62,-36),"#2f8fd0")
            if i>4: a.line((50,-40),(53,-38),"#6fe39a",2); a.line((53,-38),(58,-44),"#6fe39a",2)
        o.append(draw(dict(hip=(-5,-25),neck=(2,-47),bow=-.6,foot=(-22,-4,55),foot_far=(17,0),near=(20,-31-k*1.6),nb=-1,far=(28,-32.4+k*1.6),fb=-1,far_front=True,sway=-1,over=board,fx=screen)))
    return o

def sit():
    o=[]
    for i in range(8):
        b=math.sin(i/8*math.tau)*.8
        def paper(a):
            a.poly([(13,-55),(20,-56),(20,-41),(14,-40)],("#f6f4ec",),dark=0)
            for y in (-52,-49,-46): a.line((15,y),(18,y),"#8c8c98")
        o.append(draw(dict(hip=(-6,-25),neck=(-5,-48-b),bow=1.4,foot=(23,-13+b,-14),foot_far=(12,0),near=(10,-39-b*.5),nb=-1,far=(13,-38),fb=1,sway=1+b,under=crate,over=paper,mood="blink" if i==5 else "calm")))
    return o

def look():
    o=[]
    for i,(s,t) in enumerate(((0,0),(0,0),(1,0),(2,0),(2,0),(2,0),(2,0),(0,0))):
        up=i not in (0,)
        o.append(draw(dict(hip=(-3,-42),neck=(-1.4,-65),bow=2,hips=.32,shoulders=-.26,foot=(-9,0),foot_far=(15,0,-3),near=(-9,-47),nb=1,far=(11.5,-67+s) if up else (16,-61),fb=1,far_front=True,sway=1,slip=s,mood="grin" if i in (4,5,6) else "calm")))
    return o

def guard():
    o=[]
    for i in range(6):
        d=(0,1,2,2,1,0)[i]
        o.append(draw(dict(hip=(-6,-36+d),neck=(-3,-57+d),bow=1,hips=.1,foot=(-15,0),foot_far=(12,0),near=(13-d*.5,-66+d),nb=1,far=(18-d*.5,-68+d),fb=1,far_front=True,sway=-1,mood="blink" if d==2 else "calm")))
    return o

def hit():
    P=[
     dict(hip=(-4,-39),neck=(-9,-60),bow=4,foot=(-12,0),foot_far=(12,0),near=(4,-46),nb=-1,far=(12,-64),fb=1,sway=-8,mood="ouch",tilt=-14),
     dict(hip=(-7,-37),neck=(-15,-56),bow=4,foot=(-17,0),foot_far=(10,-3,-20),near=(2,-42),nb=-1,far=(6,-68),fb=1,sway=-12,mood="ouch",tilt=-20),
     dict(hip=(-6,-36),neck=(-8,-57),bow=1,foot=(-15,0),foot_far=(9,0),near=(2,-40),nb=-1,far=(12,-54),fb=1,sway=4,mood="ouch",slip=2),
     dict(hip=(-3,-39),neck=(-3,-61),bow=2,hips=.2,foot=(-12,0),foot_far=(13,0),near=(8,-60),nb=1,far=(15,-63),fb=1,far_front=True,sway=1),
    ]
    return [draw(p) for p in P]

def knockout():
    lie=dict(hip=(0,-42),neck=(0,-65),bow=1,foot=(-3,0),foot_far=(3,-8,10),near=(3,-46),nb=-1,far=(12,-80),fb=1,sway=-11,mood="ouch",bare=True)
    def fall(g,dx,dy,**k): return dict(lie,turn=(g,(0,0),(dx,dy)),**k)
    P=[
     dict(hip=(-7,-37),neck=(-15,-56),bow=4,foot=(-17,0),foot_far=(10,-3,-20),near=(2,-42),nb=-1,far=(6,-68),fb=1,sway=-12,mood="ouch",tilt=-20),
     dict(hip=(-6,-30),neck=(0,-51),bow=-1,foot=(-14,0),foot_far=(12,0),near=(4,-28),nb=-1,far=(14,-32),fb=-1,sway=0,mood="ouch",slip=2),
     dict(hip=(-5,-25),neck=(3,-46),bow=-2,foot=(-22,-4,55),foot_far=(17,0),near=(14,-26),nb=-1,far=(20,-26),fb=-1,sway=-3,mood="ouch",bare=True,fx=specs_on_floor(26,-34,20)),
     dict(hip=(-8,-25),neck=(-8,-48),bow=3,foot=(-22,-4,55),foot_far=(15,0),near=(-4,-30),nb=-1,far=(14,-40),fb=-1,sway=-4,mood="ouch",tilt=-14,bare=True,fx=specs_on_floor(38,-10,60)),
     fall(-60,16,-7,fx=specs_on_floor(50,-4,0)),
     fall(-90,34,-11,fx=specs_on_floor(52,-2,0)),
     fall(-85,34,-14,fx=specs_on_floor(52,-2,0)),
     fall(-90,34,-11,fx=specs_on_floor(52,-2,0)),
     fall(-90,34,-11,fx=both(specs_on_floor(52,-2,0),stars((-40,-28),0))),
     fall(-90,34,-11,fx=both(specs_on_floor(52,-2,0),stars((-40,-28),1.1))),
    ]
    return [draw(p) for p in P]
MOVES=(("Walk",walk,95),("Pink-glove punch",attack,120),("Cable swing kick",swing,120),("Folding keyboard",keyboard,190),("Sit on a crate",sit,140),("Look over her glasses",look,240),("Guard",guard,120),("Getting hit",hit,130),("Knockout",knockout,150))
