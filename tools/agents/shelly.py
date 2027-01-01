"""Shelly: all her moves. The game gets them from draw_agents.py."""
from rig import *
SIZE=.53                                                   # as tall as Queen Q on the screen
JACKET=("#23a063","#15693f"); JDARK=("#187549","#115535"); JLIGHT="#48c184"
TEE=("#eef2f4","#b4c0c8")
LEG=("#485069","#31374a"); LDARK=("#363c50","#262b3a"); LLIGHT="#626b88"
BOOT=("#96592f","#64381c"); BOOTD=("#71411f","#4c2a14")
SKIN=("#f5d3c0","#cf9f8a"); SKD=("#d6a892",)
HAIR=("#7038b4","#482180"); HAIRD=("#54298c","#3a1a66"); TIE=("#23a063",)
CANVAS=("#2a7350","#1a4c34"); STRAP="#e8d8b0"; PATCH=("#ec7059",)
GUM=("#ff8fc0",); MINT=("#ffffff","#a9ecca","#3fae7c")

def tote(a,grip,ang,full=True):
    """A green canvas tote with long cream straps and a plain patch. No letter on it. It lands on her without its straps."""
    f=around(grip,ang)
    if full: a.line(f(0,0),f(-5,13),STRAP); a.line(f(0,0),f(5,13),STRAP)
    a.poly([f(-8.4,12),f(8.4,12),f(9,26),f(7.4,30),f(-7.4,30),f(-9,26)],CANVAS,False)
    a.line(f(-7.4,14.5),f(7.4,14.5),STRAP)
    a.poly([f(-2.6,19),f(2.6,19),f(2.6,24.4),f(-2.6,24.4)],PATCH,False)

def phone(a,h): a.poly([(h[0]-2.6,h[1]-8),(h[0]+2.6,h[1]-8),(h[0]+2.6,h[1]+1),(h[0]-2.6,h[1]+1)],("#8fd0e4","#3a4658"),False)

def pigtail(a,root,sway,out,long,tones):
    """A high tail of hair. out is -1 to the back and 1 to the front."""
    x,y=root; w=-sway*.6
    a.poly([(x-out*1.2,y+2),(x+out,y-3),(x+out*6+w*.4,y-3),(x+out*8+w*.8,y+long*.4),(x+out*6+w*1.1,y+long),(x+out*3+w*.6,y+long*.5)],tones)
    a.tube([(x+out*.6,y-1)]*2,[3.4,3.4],TIE)

FACE=("..SSSS..",".SSSSSS.",".MMMMMM.",".MWMMWM.",".sSSSSS.",".ssSLL..","..sSS...")
def masked_face(a,at,tilt,mood):
    rows=list(FACE)
    if mood in ("blink","ouch"): rows[3]=".MMMMMM."
    if mood=="ouch": rows[5]=".ssSOO.."
    if mood=="grin": rows[5]=".ssLWW.."
    a.stamp(rows,{"S":SKIN[0],"s":SKIN[1],"M":"#16131e","W":"#ffffff","L":"#cf4a68","O":"#7a2038"},at,tilt,4.5,3.5)

def draw(p):
    """One frame. The hand closer to the bag holds it, and the other one holds her phone."""
    a=Art(SIZE,p.get("turn")); b=Body(p)
    if p.get("under"): p["under"](a)
    T=b.torso; n=b.neck; tilt=p.get("tilt",0); held=p.get("bag"); sway=p.get("sway",0)
    head=(n[0]+1.2+b.up[0]*8,n[1]-9.4); f=around(head,tilt)
    pigtail(a,f(4.4,-8),sway,1,8,HAIRD)
    a.poly([f(-5,-7),f(-8,-2),f(-7.4,3),f(-4,5),f(0,3),f(4,-5)],HAIR)
    if held and p.get("bag_back"): tote(a,*held)
    is_near=held and math.dist(p["near"],held[0])<=math.dist(p["far"],held[0])
    # far arm
    s=T(2.4,.93); e,h=joint(s,p["far"],12,12,p.get("fb",1))
    if is_near or not held: phone(a,h)
    a.tube([s,e,h],[6.4,5.4,4.6],JDARK); a.tube([h,h],[4.6,4.6],SKD)
    for foot,off,tr,bt in ((p["foot_far"],2.2,LDARK,BOOTD),(p["foot"],-1.6,LEG,BOOT)):
        hp=T(off,.03); k,an=joint(hp,(foot[0],foot[1]-4),19.5,19.5,-1); way=lambda u,v,t:(u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t)
        m=a.tube([hp,way(hp,k,.4),k,(way(k,an,.36)[0]-.9,way(k,an,.36)[1]),an],[9,8.6,6,6,4.6],tr)
        if tr is LEG: a.patch([(hp[0],hp[1]+2),(hp[0]+3,hp[1]+3),(way(hp,k,.75)[0]+2.6,way(hp,k,.75)[1]),(way(hp,k,.75)[0]-.4,way(hp,k,.75)[1])],LLIGHT,m)
        g=around(an,foot[2] if len(foot)>2 else 0)
        a.poly([g(-3.4,-7),g(3.2,-7),g(3.2,-.6),g(8,1.4),g(8.2,4.4),g(-3.6,4.4)],bt,False)
    # an open jacket over a tee
    a.tube([T(.6,.92),T(1.6,1.2)],[5,4.6],SKD)
    a.poly([T(-5,.9),T(5,1),T(7,.7),T(4,.34),T(5,-.02),T(-5,-.04),T(-3.6,.32)],TEE)
    m=a.poly([T(-7.4,.92),T(-2,1.05),T(1.6,1.03),T(3,.7),T(1.6,.24),T(-4.8,.22),T(-4.4,.46),T(-7.2,.7)],JACKET,dark=2)
    a.poly([T(5,1.0),T(7.4,.9),T(7.9,.66),T(5,.28),T(4.4,.34),T(5.6,.68)],JDARK,dark=0)
    a.patch([T(-4,.94),T(0,1.0),T(.6,.72),T(-2.6,.6)],JLIGHT,m)
    masked_face(a,head,tilt,p.get("mood","calm"))
    a.poly([f(-6.6,2),f(-7.6,-4),f(-4.4,-9),f(1,-10),f(6,-7.6),f(7,-3.6),f(4,-5.2),f(-2.4,-4.6),f(-4.8,-1.4),f(-5,3.4)],HAIR)
    pigtail(a,f(-5,-8),sway,-1,14,HAIR)
    gum=p.get("gum",0)
    if gum: m=f(6+gum*.45,4.4); a.tube([m,m],[gum+1.4]*2,GUM)
    if held and not p.get("bag_back"): tote(a,*held)
    s=T(-3.6,.92); e,h=joint(s,p["near"],12,12,p.get("nb",1))
    if held and not is_near: phone(a,h)
    a.tube([s,e,h],[7.4,6,5],JACKET); a.tube([h,h],[4.8,4.8],SKIN[:1])
    if p.get("over"): p["over"](a)
    a.turn=(0,(0,0),(0,0))
    if p.get("props"): p["props"](a)
    if p.get("fx"): p["fx"](a)
    return a.im

# The size of her bubble in the last frames of the idle loop. Then it pops.
BUBBLE=(2,2,3,3,4,4,5,5,6,6,6,0)
def pop(at):
    def paint(a):
        for x,y in ((0,-4),(3,-3),(4,0),(3,3),(0,4),(-3,3),(-3,-3)): a.dot(at[0]+x,at[1]+y,GUM[0])
    return paint
def idle(n=48):
    """On the balls of her feet, chest up, with an eye on her phone. One loop of 48 frames takes about five seconds, and has one bubble in it."""
    o=[]
    for i in range(n):
        w=math.sin(i/8*math.tau); q=w*.8; gum=BUBBLE[i-n+len(BUBBLE)] if i>=n-len(BUBBLE) else 0
        o.append(draw(dict(hip=(.6,-41.6-q*.3),neck=(2,-65-q),bow=2,hips=0,shoulders=-.06,foot=(-8,0),foot_far=(11,0),
            near=(14,-58-q),nb=1,far=(18,-47-q*.5),fb=1,bag=((19,-45-q*.5),0),bag_back=True,
            sway=1+w*1.4,mood="blink" if i%24==13 else "calm",gum=gum,fx=pop((13,-70.6)) if i==n-1 else None)))
    return o

def attack():
    P=[
     dict(hip=(-3,-39),neck=(-5,-61),bow=2,hips=.2,shoulders=.3,foot=(-11,0),foot_far=(11,0),near=(-21,-43),nb=1,far=(12,-62),fb=1,bag=((-22.5,-41.5),14),sway=0,mood="calm"),
     dict(hip=(-8,-36),neck=(-14,-56),bow=3,hips=.3,shoulders=.45,foot=(-15,0),foot_far=(12,0,-8),near=(-34,-62),nb=1,far=(6,-66),fb=1,bag=((-36,-63),100),sway=-4,mood="calm",tilt=-6),
     dict(hip=(1,-38),neck=(0,-61),bow=4,hips=-.1,shoulders=-.3,foot=(-17,-1.2,8),foot_far=(15,0),near=(-5,-84),nb=1,far=(14,-56),fb=1,bag=((-5.5,-87),200),bag_back=True,sway=6,mood="grin",tilt=0,fx=swoosh((-3,-66),50,175,258,MINT)),
     dict(hip=(10,-31),neck=(19,-51),bow=2,hips=-.2,shoulders=.25,foot=(-21,-1.5,10),foot_far=(27,0),near=(41,-56),nb=1,far=(-3,-50),fb=1,bag=((43.5,-56),283),sway=14,mood="grin",tilt=0,fx=swoosh((14,-52),58,235,351,MINT)),
     dict(hip=(11,-30),neck=(24,-47),bow=1,hips=-.2,shoulders=.4,foot=(-20,-1.5,10),foot_far=(28,0),near=(41,-34),nb=-1,far=(2,-47),fb=1,bag=((42,-33),328),sway=10,mood="grin",tilt=10),
     dict(hip=(2,-39),neck=(5,-61),bow=1.6,hips=.2,shoulders=0,foot=(-10,0),foot_far=(14,0),near=(18,-44),nb=-1,far=(-4,-46),fb=1,bag=((19,-42),6),sway=3,mood="calm"),
    ]
    return [draw(p) for p in P]

GOLDY=("#ffd24a","#fff1b0","#ffffff")
def duck(x,y,g=0):
    return lambda a: a.stamp((".yy.",".yyo","yyy."),{"y":"#ffd24a","o":"#ff8a3c"},(x,y),g,2,1.5)
def slip(x,y,g=0):
    return lambda a: a.stamp(("www","wgw","www"),{"w":"#ffffff","g":"#9fb0aa"},(x,y),g,1.5,1.5)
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
        o.append(draw(dict(hip=(0,-41+bob),neck=(4.5,-63.4+bob),bow=2.2,hips=.12*w,shoulders=-.12*w,foot=stride(t),foot_far=stride(t+.5),
            near=(15+w,-56+bob),nb=1,far=(13+5*w,-45+bob),fb=1,bag=((14+5*w,-43+bob),-7*w),bag_back=True,sway=4+w,mood="grin")))
    return o

def backflip():
    air=dict(hip=(0,-42),neck=(2,-65),bow=1,near=(0,-90),nb=1,far=(12,-52),fb=1,bag=((0,-93),180),sway=2,mood="grin")
    def fly(g,dx,dy,foot,far,**k): return dict(air,foot=foot,foot_far=far,turn=(g,(0,-52),(dx,dy)),**k)
    P=[
     dict(hip=(-6,-28),neck=(3,-49),bow=1,foot=(-7,0),foot_far=(8,0),near=(-20,-36),nb=1,far=(16,-46),fb=1,bag=((-21.5,-34),24),sway=0,mood="calm"),
     dict(hip=(-1,-45),neck=(-5,-67),bow=3,foot=(-3,-6,34),foot_far=(4,-6,34),near=(-9,-90),nb=1,far=(9,-82),fb=1,bag=((-10,-93),172),bag_back=True,sway=-3,mood="grin"),
     fly(-62,-6,-22,(10,-20,10),(17,-24,10)),
     fly(-122,-6,-30,(12,-26,10),(18,-30,10)),
     fly(-185,-2,-32,(10,-24,10),(17,-28,10),fx=swoosh((-2,-84),46,185,70,MINT)),
     fly(-235,6,-28,(4,-14,20),(12,-20,10),fx=swoosh((6,-80),56,140,45,MINT)),
     fly(-280,12,-20,(-6,-4,30),(3,-6,20),fx=both(swoosh((12,-72),54,110,-6,MINT),burst((74,-83),17,GOLDY,False))),
     fly(-325,12,-10,(-4,-8,20),(8,-10,10)),
     dict(hip=(4,-29),neck=(14,-49),bow=1,foot=(-4,0),foot_far=(17,0),near=(32,-40),nb=-1,far=(-6,-44),fb=1,bag=((33.5,-38),-8),sway=-3,mood="grin"),
     dict(hip=(-1,-42),neck=(1,-64),bow=1.6,hips=.2,foot=(-6,0),foot_far=(12,0),near=(-7,-46),nb=1,far=(13,-45),fb=1,bag=((14,-43),0),bag_back=True,sway=1,mood="grin"),
    ]
    return [draw(p) for p in P]

def own_goal():
    P=[
     dict(hip=(-8,-36),neck=(-14,-56),bow=3,hips=.3,shoulders=.45,foot=(-15,0),foot_far=(12,0,-8),near=(-34,-62),nb=1,far=(6,-66),fb=1,bag=((-36,-63),100),sway=-4,mood="grin"),
     dict(hip=(9,-33),neck=(17,-53),bow=2,hips=-.2,shoulders=.25,foot=(-19,-1.5,10),foot_far=(25,0),near=(39,-52),nb=1,far=(-5,-52),fb=1,bag=((41,-52),290),sway=14,mood="grin",fx=swoosh((12,-54),56,225,345,MINT)),
     dict(hip=(6,-37),neck=(12,-59),bow=1,foot=(-13,-1.5,10),foot_far=(20,0),near=(30,-72),nb=1,far=(-6,-50),fb=1,bag=((31,-74),215),sway=6,mood="calm",fx=swoosh((14,-66),44,80,-52,MINT)),
     dict(hip=(1,-40),neck=(3,-62),bow=1,foot=(-9,0),foot_far=(14,0),near=(22,-73),nb=1,far=(9,-43),fb=1,bag=((24,-79),128),sway=0,mood="ouch",fx=swoosh((8,-76),34,-10,-95,MINT)),
     dict(hip=(-3,-39),neck=(-4,-61),bow=2,hips=.2,foot=(-10,0),foot_far=(12,0),near=(18,-70),nb=1,far=(12,-60),fb=1,bag=((22,-73),84),sway=-5,mood="ouch",fx=both(burst((4,-74),19,GOLDY,False)),props=both(bag((22,-73),84),duck(20,-96,20))),
     dict(hip=(-6,-37),neck=(-13,-57),bow=3,hips=.3,foot=(-14,0),foot_far=(12,-3,-18),near=(6,-46),nb=-1,far=(6,-70),fb=1,bag=((7,-44),-24),sway=-7,mood="ouch",tilt=-14,props=both(duck(31,-84,60),slip(20,-92,30))),
     dict(hip=(-4,-38),neck=(-7,-60),bow=2,hips=.2,foot=(-11,0),foot_far=(10,0),near=(5,-47),nb=-1,far=(2,-76),fb=1,bag=((6,-45),0),sway=-2,mood="ouch",tilt=-8,fx=stars((-7,-82),0),props=duck(34,-3,0)),
     dict(hip=(-3,-39),neck=(-4,-61),bow=2,hips=.2,foot=(-10,0),foot_far=(11,0),near=(6,-46),nb=-1,far=(16,-68),fb=1,bag=((7,-44),0),sway=0,mood="grin",fx=stars((-4,-84),1.1),props=duck(34,-3,0)),
    ]
    return [draw(p) for p in P]

def guard():
    o=[]
    for i,(d,m) in enumerate(((0,"calm"),(1,"calm"),(1,"blink"),(2,"blink"),(1,"calm"),(0,"calm"))):
        x=(0,0,1,-1,1,0)[i]
        o.append(draw(dict(hip=(-6,-35+d),neck=(-3,-56+d),bow=1,hips=.1,foot=(-13,0),foot_far=(10,0),near=(13+x,-70+d),nb=1,far=(16+x,-71+d),fb=1,bag=((15+x,-72+d),0),sway=-1,mood=m)))
    return o

def rest():
    o=[]
    for i in range(8):
        b=math.sin(i/8*math.tau)*1.3
        o.append(draw(dict(hip=(-9,-38),neck=(3,-56-b),bow=-2-b*.4,hips=.1,foot=(-9,0),foot_far=(9,0),near=(2,-27),nb=-1,far=(12,-28),fb=-1,bag=((27,-30),0),sway=-7,mood="blink" if i in (2,3,4) else "calm",
            fx=(lambda a,k=i:[a.dot(14+k%4,-72-k%4+u,"#9fe0ff") for u in (0,1,2)]))))
    return o

def hit():
    P=[
     dict(hip=(-4,-39),neck=(-9,-60),bow=4,foot=(-11,0),foot_far=(11,0),near=(8,-48),nb=-1,far=(10,-66),fb=1,bag=((9.5,-46),-30),sway=-6,mood="ouch",tilt=-14,props=slip(26,-66,20)),
     dict(hip=(-7,-37),neck=(-15,-56),bow=4,foot=(-15,0),foot_far=(10,-3,-20),near=(6,-40),nb=-1,far=(6,-70),fb=1,bag=((8,-39),-42),sway=-9,mood="ouch",tilt=-20,props=both(slip(34,-78,60),duck(28,-52,20))),
     dict(hip=(-6,-37),neck=(-10,-58),bow=2,foot=(-14,0),foot_far=(9,0),near=(5,-42),nb=-1,far=(10,-56),fb=1,bag=((6,-40),-16),sway=-3,mood="ouch",tilt=-8,props=both(slip(38,-40,100),duck(36,-20,70))),
     dict(hip=(-3,-40),neck=(-3,-62),bow=1.6,hips=.2,foot=(-9,0),foot_far=(11,0),near=(-8,-46),nb=1,far=(11,-44),fb=1,bag=((12,-42),4),bag_back=True,sway=2,mood="calm"),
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
