"""Shelly: all her moves. The game gets them from draw_agents.py."""
from rig import *
GREEN=("#1f9560","#4cc78a","#126142"); GDARK=("#146b48","#2a9868","#0c4630")
WHITE=("#eef3ee","#ffffff","#b4c6c0"); WDARK=("#bccbc6","#d6e0dc","#8fa39f")
SKIN=("#efb891","#ffd3b0","#c98563"); SKD=("#c98563",)
HAIR=("#8a4326","#b9663a","#5a2718"); HL="#d98a52"
BOOT=("#124a35","#2a8a61","#0b2f23")
MINT=("#ffffff","#a9ecca","#3fae7c"); INK="#10211c"; CANVAS=("#f3e7cb","#fffaea","#cdb890")

def boot(a,ankle,ang,tones):
    f=around(ankle,ang)
    a.poly([f(-2.7,-4),f(2.6,-4),f(2.8,-.6),f(8,2.6),f(8.2,4),f(2.4,4),f(-.2,1.2),f(-1,4),f(-3,4)],tones)

def tote(a,grip,ang,full=True):
    f=around(grip,ang)
    for x,c in ((1.2,"#8d7750"),(0,"#5b6a66")) if full else ():
        a.line(f(0,0),f(-5+x,12),c); a.line(f(0,0),f(5+x,12),c)
    if full: a.tube([f(-3,14),f(-4,9)],[3,3],("#fbfdfa","#ffffff","#c9d2ce"))          # a till receipt
    if full: a.tube([f(3,13),f(3.4,10)],[4.4,4.4],("#ffd24a","#ffe99a","#c98f1c"))      # a rubber duck
    if full: a.dot(*f(4.4,9.6),"#1c1424"); a.dot(*f(6.2,10.6),"#ff8a3c")
    m=a.poly([f(-9,12),f(9,12),f(8,30),f(-8,30)],CANVAS,dark=3)
    a.line(f(-9,14),f(9,14),"#cdb890",1,m)
    face_=("rrrrrrr","rwrrrwr","rwrrrwr","rrrrrrr","rwrrrwr","rrwwwrr","rrrrrrr")  # the smiling patch
    a.stamp(face_,{"r":"#f0705a","w":"#fff4e0"},f(-3,21),ang,3.5,3.5)
    a.line(f(2.2,27),f(6.4,24.6),"#aeb8bd",2)                                   # and tape

def hair_back(a,h,b,tilt,sway):
    f=around(h,tilt); x,y=h
    end=[f(-5,-7),f(-9.4,-1),(x-10.5-sway*.25,y+6),(x-10-sway*.6,y+12),(x-13-sway,y+19),(x-9.5-sway,y+26),(x-6-sway*.8,y+22),(x-4-sway*.5,y+17),(x-1,y+11),f(3,4),f(4,-5)]
    m=a.poly(end,HAIR,smooth=True,dark=2)
    for i,(u,c) in enumerate(((-7,HL),(-4,HAIR[2]),(-5.6,HAIR[1]))):
        pts=curve([(x+u,y+1+i),(x+u-2-sway*.2,y+8),(x+u-1-sway*.55,y+14),(x+u-3-sway*.85,y+21)],False,5)
        for p,q in zip(pts,pts[1:]): a.line(p,q,c,1,m)

def hair_front(a,h,tilt):
    f=around(h,tilt)
    a.poly([f(-7,1),f(-7.6,-4),f(-4,-8.6),f(1,-9.4),f(5.5,-7.4),f(6.6,-3.2),f(4.4,-4.8),f(1.4,-5.2),f(-2.4,-4),f(-4.4,-.6),f(-4.6,6),f(-6.6,10)],HAIR,smooth=True,dark=2)
    a.line(f(-3.6,-6.6),f(1.6,-7.8),HL); a.line(f(-5,-3),f(-5.4,3),HAIR[1])
    for u in range(5):                                                          # barcode clip
        for v in range(2): a.dot(*f(-7+u,-4+v),"#ffffff" if u%2==0 else INK)
    a.dot(*f(-4,2),"#ffffff"); a.dot(*f(-4,4),"#ffd24a"); a.dot(*f(-4,5),"#ffd24a")  # earpiece, price tag

def draw(p):
    a=Art(p.get("turn")); b=Body(p)
    if p.get("under"): p["under"](a)
    T=b.torso; n=b.neck; tilt=p.get("tilt",0)
    head=(n[0]+1.2+b.up[0]*8+p.get("nod",0), n[1]-9.4)
    hair_back(a,head,b,tilt,p.get("sway",0))
    if p.get("tote") and p.get("tote_back"): tote(a,*p["tote"])
    # far arm
    s=T(2.5,.93); e,h=joint(s,p["far"],12,12,p.get("fb",1))
    a.tube([s,e,h],[6.4,5.2,4.4],GDARK); f=((h[0]-e[0])/12,(h[1]-e[1])/12)
    a.tube([h,(h[0]+f[0]*.8,h[1]+f[1]*.8)],[4.2,3.8],WDARK,dark=0); a.tube([(h[0]+f[0]*2.4,h[1]+f[1]*2.4)]*2,[4,4],SKD)
    # legs
    for foot,off,tr,bt,bend in ((p["foot_far"],2.8,WDARK,("#0e3a2a","#1c6a4a","#0b2f23"),-1),(p["foot"],-2.4,WHITE,BOOT,-1)):
        ank=(foot[0],foot[1]-4); hp=T(off,.03); k,an=joint(hp,ank,19.5,19.5,bend)
        a.tube([hp,(k[0]*.35+hp[0]*.65,k[1]*.35+hp[1]*.65),k,((k[0]+an[0])/2-.4,(k[1]+an[1])/2),an],[11,9.4,6.4,6,4],tr)
        boot(a,an,foot[2] if len(foot)>2 else 0,bt)
    # blazer over shirt
    a.tube([T(.6,.92),T(1.6,1.2)],[5,4.4],SKD)
    m=a.poly([T(-6.6,.9),T(-2,1.03),T(4,1.02),T(6.4,.9),T(7.6,.66),T(4.6,.42),T(4.6,.32),T(7.8,-.1),T(1,-.18),T(-7.8,-.12),T(-4.8,.32),T(-4.8,.44),T(-6.8,.68)],GREEN,smooth=True,dark=3)
    a.poly([T(.4,1.05),T(5.2,1.0),T(5.8,.8),T(4.2,.48)],WHITE,dark=0)
    a.poly([T(3.1,.98),T(4.3,.96),T(4.9,.74),T(4.2,.54),T(3.3,.74)],("#126142",))
    a.line(T(.2,1.0),T(4,.46),GREEN[1]); a.line(T(-.8,1.0),T(3.2,.46),GREEN[2]); a.line(T(4.2,.42),T(5,-.12),GREEN[2],1,m)
    a.dot(*T(3.4,.36),"#ffd24a"); a.line(T(-3,.12),T(1,.08),GREEN[2],1,m); a.line(T(-4.6,.66),T(-1.4,.66),"#ffffff",1,m)
    face(a,head,tilt,SKIN[0],SKIN[2],"#5a2718","#17402f","#d23f4c","#a02c3c",p.get("mood","calm"))
    hair_front(a,head,tilt)
    if p.get("tote") and not p.get("tote_back"): tote(a,*p["tote"])
    s=T(-3.6,.92); e,h=joint(s,p["near"],12,12,p.get("nb",1))
    a.tube([s,e,h],[7,5.6,4.6],GREEN); a.tube([h,(h[0]+(h[0]-e[0])*.06,h[1]+(h[1]-e[1])*.06)],[4.4,4],WHITE,dark=0)
    g=(h[0]+(h[0]-e[0])*.16,h[1]+(h[1]-e[1])*.16); a.tube([g,g],[4,4],SKIN,dark=1)
    if p.get("over"): p["over"](a)
    a.turn=(0,(0,0),(0,0))
    if p.get("props"): p["props"](a)
    a.outline(INK)
    if p.get("fx"): p["fx"](a)
    return a.im

def idle(n=8):
    """Weight on the back leg, that hip up and out, the front leg loose, the shoulders tilted the other way."""
    o=[]
    for i in range(n):
        w=math.sin(i/n*math.tau); q=w*.8
        o.append(draw(dict(hip=(-2.4,-42.4),neck=(-1,-65-q),bow=1.6,hips=.3,shoulders=-.24,foot=(-3,0),foot_far=(12,0,-3),
            near=(-8,-47-q*.3),nb=1,far=(12,-45-q*.5),fb=1,tote=((13+round(w*.6),-43-q*.5),0),tote_back=True,
            sway=1.5+w,tilt=0,mood="blink" if i==5 else "grin")))
    return o

def attack():
    P=[
     dict(hip=(-3,-39),neck=(-5,-61),bow=2,hips=.2,shoulders=.3,foot=(-11,0),foot_far=(11,0),near=(-21,-43),nb=1,far=(12,-62),fb=1,tote=((-22.5,-41.5),14),sway=0,mood="calm"),
     dict(hip=(-8,-36),neck=(-14,-56),bow=3,hips=.3,shoulders=.45,foot=(-15,0),foot_far=(12,0,-8),near=(-34,-62),nb=1,far=(6,-66),fb=1,tote=((-36,-63),100),sway=-4,mood="calm",tilt=-6),
     dict(hip=(1,-38),neck=(0,-61),bow=4,hips=-.1,shoulders=-.3,foot=(-17,-1.2,8),foot_far=(15,0),near=(-5,-84),nb=1,far=(14,-56),fb=1,tote=((-5.5,-87),200),tote_back=True,sway=6,mood="grin",tilt=0,fx=swoosh((-3,-66),50,175,258,MINT)),
     dict(hip=(10,-31),neck=(19,-51),bow=2,hips=-.2,shoulders=.25,foot=(-21,-1.5,10),foot_far=(27,0),near=(41,-56),nb=1,far=(-3,-50),fb=1,tote=((43.5,-56),283),sway=14,mood="grin",tilt=0,fx=swoosh((14,-52),58,235,351,MINT)),
     dict(hip=(11,-30),neck=(24,-47),bow=1,hips=-.2,shoulders=.4,foot=(-20,-1.5,10),foot_far=(28,0),near=(41,-34),nb=-1,far=(2,-47),fb=1,tote=((42,-33),328),sway=10,mood="grin",tilt=10),
     dict(hip=(2,-39),neck=(5,-61),bow=1.6,hips=.2,shoulders=0,foot=(-10,0),foot_far=(14,0),near=(18,-44),nb=-1,far=(-4,-46),fb=1,tote=((19,-42),6),sway=3,mood="calm"),
    ]
    return [draw(p) for p in P]

GOLDY=("#ffd24a","#fff1b0","#ffffff")
def duck(x,y,g=0):
    rows=(".yyy..",".ykyo.","yyyy..","yyyyy.",".yyy..")
    return lambda a: a.stamp(rows,{"y":"#ffd24a","k":"#1c1424","o":"#ff8a3c"},(x,y),g,3,2.5)
def slip(x,y,g=0):
    return lambda a: a.stamp(("wwww","wggw","wwww","wgww","wwww"),{"w":"#ffffff","g":"#9fb0aa"},(x,y),g,2,2.5)
def bag(grip,ang,full=True): return lambda a: tote(a,grip,ang,full)
def sold_out(x,y):
    """The price tag that ends the match for her."""
    S=("rrrrrrrrrrrrrrrrrrr","rwwwrwwwrwrrrwwrrr","rwrrrwrwrwrrrwrwrr","rwwwrwrwrwrrrwrwrr","rrrwrwrwrwrrrwrwrr","rwwwrwwwrwwwrwwrrr","rrrrrrrrrrrrrrrrrrr",
       "rrrwwwrwrwrwwwrrrrr","rrrwrwrwrwrrwrrrrrr","rrrwrwrwrwrrwrrrrrr","rrrwrwrwrwrrwrrrrrr","rrrwwwrwwwrrwrrrrrr","rrrrrrrrrrrrrrrrrrr")
    def paint(a):
        a.line((x,y-7),(x+3,y-13),"#ffe9b0"); a.stamp(S,{"r":"#d8343f","w":"#ffffff"},(x,y),0,9.5,6.5)
    return paint

def walk():
    o=[]
    for i in range(8):
        t=i/8; w=math.sin(t*math.tau); bob=abs(math.cos(t*math.tau))*1.4
        o.append(draw(dict(hip=(0,-41.6+bob),neck=(2.5,-64+bob),bow=1.4,hips=.12*w,shoulders=-.12*w,foot=stride(t),foot_far=stride(t+.5),
            near=(2+10*w*-1,-44+bob),nb=1 if w<0 else 1,far=(10+5*w,-43.5+bob),fb=1,tote=((11+5*w,-41.5+bob),-7*w),tote_back=True,sway=4+w,mood="grin")))
    return o

def backflip():
    air=dict(hip=(0,-42),neck=(2,-65),bow=1,near=(0,-90),nb=1,far=(12,-52),fb=1,tote=((0,-93),180),sway=2,mood="grin")
    def fly(g,dx,dy,foot,far,**k): return dict(air,foot=foot,foot_far=far,turn=(g,(0,-52),(dx,dy)),**k)
    P=[
     dict(hip=(-6,-28),neck=(3,-49),bow=1,foot=(-7,0),foot_far=(8,0),near=(-20,-36),nb=1,far=(16,-46),fb=1,tote=((-21.5,-34),24),sway=0,mood="calm"),
     dict(hip=(-1,-45),neck=(-5,-67),bow=3,foot=(-3,-6,34),foot_far=(4,-6,34),near=(-9,-90),nb=1,far=(9,-82),fb=1,tote=((-10,-93),172),tote_back=True,sway=-3,mood="grin"),
     fly(-62,-6,-22,(10,-20,10),(17,-24,10)),
     fly(-122,-6,-30,(12,-26,10),(18,-30,10)),
     fly(-185,-2,-32,(10,-24,10),(17,-28,10),fx=swoosh((-2,-84),46,185,70,MINT)),
     fly(-235,6,-28,(4,-14,20),(12,-20,10),fx=swoosh((6,-80),56,140,45,MINT)),
     fly(-280,12,-20,(-6,-4,30),(3,-6,20),fx=both(swoosh((12,-72),54,110,-6,MINT),burst((74,-83),17,GOLDY,False))),
     fly(-325,12,-10,(-4,-8,20),(8,-10,10)),
     dict(hip=(4,-29),neck=(14,-49),bow=1,foot=(-4,0),foot_far=(17,0),near=(32,-40),nb=-1,far=(-6,-44),fb=1,tote=((33.5,-38),-8),sway=-3,mood="grin"),
     dict(hip=(-1,-42),neck=(1,-64),bow=1.6,hips=.2,foot=(-6,0),foot_far=(12,0),near=(-7,-46),nb=1,far=(13,-45),fb=1,tote=((14,-43),0),tote_back=True,sway=1,mood="grin"),
    ]
    return [draw(p) for p in P]

def own_goal():
    P=[
     dict(hip=(-8,-36),neck=(-14,-56),bow=3,hips=.3,shoulders=.45,foot=(-15,0),foot_far=(12,0,-8),near=(-34,-62),nb=1,far=(6,-66),fb=1,tote=((-36,-63),100),sway=-4,mood="grin"),
     dict(hip=(9,-33),neck=(17,-53),bow=2,hips=-.2,shoulders=.25,foot=(-19,-1.5,10),foot_far=(25,0),near=(39,-52),nb=1,far=(-5,-52),fb=1,tote=((41,-52),290),sway=14,mood="grin",fx=swoosh((12,-54),56,225,345,MINT)),
     dict(hip=(6,-37),neck=(12,-59),bow=1,foot=(-13,-1.5,10),foot_far=(20,0),near=(30,-72),nb=1,far=(-6,-50),fb=1,tote=((31,-74),215),sway=6,mood="calm",fx=swoosh((14,-66),44,80,-52,MINT)),
     dict(hip=(1,-40),neck=(3,-62),bow=1,foot=(-9,0),foot_far=(14,0),near=(22,-73),nb=1,far=(9,-43),fb=1,tote=((24,-79),128),sway=0,mood="ouch",fx=swoosh((8,-76),34,-10,-95,MINT)),
     dict(hip=(-3,-39),neck=(-4,-61),bow=2,hips=.2,foot=(-10,0),foot_far=(12,0),near=(18,-70),nb=1,far=(12,-60),fb=1,tote=((22,-73),84),sway=-5,mood="ouch",fx=both(burst((4,-74),19,GOLDY,False)),props=both(bag((22,-73),84),duck(20,-96,20))),
     dict(hip=(-6,-37),neck=(-13,-57),bow=3,hips=.3,foot=(-14,0),foot_far=(12,-3,-18),near=(6,-46),nb=-1,far=(6,-70),fb=1,tote=((7,-44),-24),sway=-7,mood="ouch",tilt=-14,props=both(duck(31,-84,60),slip(20,-92,30))),
     dict(hip=(-4,-38),neck=(-7,-60),bow=2,hips=.2,foot=(-11,0),foot_far=(10,0),near=(5,-47),nb=-1,far=(2,-76),fb=1,tote=((6,-45),0),sway=-2,mood="ouch",tilt=-8,fx=stars((-7,-82),0),props=duck(34,-3,0)),
     dict(hip=(-3,-39),neck=(-4,-61),bow=2,hips=.2,foot=(-10,0),foot_far=(11,0),near=(6,-46),nb=-1,far=(16,-68),fb=1,tote=((7,-44),0),sway=0,mood="grin",fx=stars((-4,-84),1.1),props=duck(34,-3,0)),
    ]
    return [draw(p) for p in P]

def guard():
    o=[]
    for i,(d,m) in enumerate(((0,"calm"),(1,"calm"),(1,"blink"),(2,"blink"),(1,"calm"),(0,"calm"))):
        x=(0,0,1,-1,1,0)[i]
        o.append(draw(dict(hip=(-6,-35+d),neck=(-3,-56+d),bow=1,hips=.1,foot=(-13,0),foot_far=(10,0),near=(13+x,-70+d),nb=1,far=(16+x,-71+d),fb=1,tote=((15+x,-72+d),0),sway=-1,mood=m)))
    return o

def rest():
    o=[]
    for i in range(8):
        b=math.sin(i/8*math.tau)*1.3
        o.append(draw(dict(hip=(-9,-38),neck=(3,-56-b),bow=-2-b*.4,hips=.1,foot=(-9,0),foot_far=(9,0),near=(2,-27),nb=-1,far=(12,-28),fb=-1,tote=((27,-30),0),sway=-7,mood="blink" if i in (2,3,4) else "calm",
            fx=(lambda a,k=i:[a.dot(14+k%4,-72-k%4+u,"#9fe0ff") for u in (0,1,2)]))))
    return o

def hit():
    P=[
     dict(hip=(-4,-39),neck=(-9,-60),bow=4,foot=(-11,0),foot_far=(11,0),near=(8,-48),nb=-1,far=(10,-66),fb=1,tote=((9.5,-46),-30),sway=-6,mood="ouch",tilt=-14,props=slip(26,-66,20)),
     dict(hip=(-7,-37),neck=(-15,-56),bow=4,foot=(-15,0),foot_far=(10,-3,-20),near=(6,-40),nb=-1,far=(6,-70),fb=1,tote=((8,-39),-42),sway=-9,mood="ouch",tilt=-20,props=both(slip(34,-78,60),duck(28,-52,20))),
     dict(hip=(-6,-37),neck=(-10,-58),bow=2,foot=(-14,0),foot_far=(9,0),near=(5,-42),nb=-1,far=(10,-56),fb=1,tote=((6,-40),-16),sway=-3,mood="ouch",tilt=-8,props=both(slip(38,-40,100),duck(36,-20,70))),
     dict(hip=(-3,-40),neck=(-3,-62),bow=1.6,hips=.2,foot=(-9,0),foot_far=(11,0),near=(-8,-46),nb=1,far=(11,-44),fb=1,tote=((12,-42),4),tote_back=True,sway=2,mood="calm"),
    ]
    return [draw(p) for p in P]

def knockout():
    lie=dict(hip=(0,-42),neck=(0,-65),bow=1,foot=(-2,0),foot_far=(3,-3,10),near=(4,-44),nb=-1,far=(13,-74),fb=1,sway=-10,mood="ouch")
    def fall(g,dx,dy,**k): return dict(lie,turn=(g,(0,0),(dx,dy)),**k)
    P=[
     dict(hip=(-7,-37),neck=(-15,-56),bow=4,foot=(-15,0),foot_far=(10,-3,-20),near=(6,-62),nb=-1,far=(6,-70),fb=1,sway=-9,mood="ouch",tilt=-20,props=bag((20,-84),150)),
     dict(hip=(-4,-38),neck=(-6,-60),bow=2,foot=(-12,0),foot_far=(8,0),near=(2,-46),nb=-1,far=(14,-58),fb=1,sway=0,mood="ouch",tilt=8,fx=stars((-3,-84),0),props=bag((26,-112),200)),
     dict(hip=(2,-39),neck=(5,-60),bow=0,foot=(-4,0),foot_far=(14,0),near=(-9,-39),nb=1,far=(18,-41),fb=1,sway=5,mood="ouch",tilt=-8,fx=stars((8,-84),1),props=bag((20,-128),240)),
     fall(-24,4,-3,props=bag((8,-134),280)),
     fall(-58,18,-6,props=bag((-8,-130),320)),
     fall(-90,36,-11),
     fall(-84,36,-14),
     fall(-90,36,-11,props=bag((-44,-100),350)),
     fall(-90,36,-11,props=bag((-39,-24),180)),
     fall(-90,36,-11,props=bag((-39,13),180,False)),
     fall(-90,36,-11,props=both(bag((-39,12),177,False),sold_out(-20,-62))),
     fall(-90,36,-11,props=both(bag((-39,13),180,False),sold_out(-22,-22))),
    ]
    return [draw(p) for p in P]
MOVES=(("Walk",walk,95),("Tote swing",attack,130),("Backflip hit",backflip,95),("Misses and hits herself",own_goal,150),("Guard",guard,120),("Rest",rest,140),("Getting hit",hit,130),("Knockout",knockout,150))
