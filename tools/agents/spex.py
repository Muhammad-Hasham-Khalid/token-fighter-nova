"""Spex: all her moves. The game gets them from draw_agents.py."""
from rig import *
SIZE=.655                                                  # as tall as Loona on the screen
NAVY=("#3154a6","#213a78"); ND=("#26428a","#1b2f64"); NLIGHT="#4f7ccb"
PINK=("#dc3a70","#9c234e"); PINKD=("#b92c5c","#861d43")
LEG=("#4b4d66","#33354a"); LDARK=("#3a3c52","#2a2b3d"); LLIGHT="#62657f"
BLACK=("#2b2c3a","#1f202b"); BOOT=("#2a2735","#1b1924"); BOOTD=("#211f2b","#16151d")
SKIN=("#dba273","#a8714a"); HAIR=("#3a3252","#262036"); HLIGHT="#574c78"
BELT=("#8a5530","#5c361d"); GOLD="#e0ae3e"; TIE=("#3a9fd8",); FRAME="#17151f"; HOT=("#ff2e74","#ffb3cc","#ffffff")

def tail(a,f,sway,lift,flat):
    """A high ponytail in one mass. sway sends it back, lift raises the end, flat lays it on the floor."""
    x,y=f(-7,-7); bend=math.radians(174 if flat else sway*2.6+lift*1.6+8); line=[(x-2,y,0)]
    for i in range(34): g=bend*min(1,(i+1)/(4 if flat else 12)); q=line[-1]; line.append((q[0]-math.sin(g),q[1]+math.cos(g),g))
    def at(u,v): px,py,g=line[v]; return px+u*math.cos(g),py+u*math.sin(g)
    m=a.poly([at(5,0),at(-2,0),at(-6,3),at(-5.6,11),at(-8,18),at(-6,25),at(-6.6,34),at(-.6,27),at(2.6,20),at(1.4,11),at(4,5)],HAIR,dark=2)
    a.patch([at(-3,2),at(0,2),at(0,10),at(-1.4,20),at(-4.4,20),at(-2.6,10)],HLIGHT,m)

FACE=("..SSSS..",".SSSSSS.",".SSSSSS.",".SSSSSS.",".FWFFWF.",".sSSSSS.","..sSLL..","...sS...")
def face(a,at,tilt,mood,slip,bare):
    """Her glasses are one dark line with two clear lenses. slip lowers them under her eyes, bare takes them off."""
    rows=list(FACE); shut=mood in ("blink","ouch")
    if bare or slip: rows[4]=".sSSSSS." if shut else ".sFSSFS."
    elif shut: rows[4]=".FsFFsF."
    if slip and not bare: rows[5]=".FWFFWF."
    if mood=="ouch": rows[6]="..sSOO.."
    a.stamp(rows,{"S":SKIN[0],"s":SKIN[1],"F":FRAME,"W":"#ffffff","L":"#d0283f","O":"#6e1626"},at,tilt,4.5,4)

def arm(a,s,hand,bend,tones,gloves,light=False):
    e,h=joint(s,hand,12.5,12.5,bend); z=lambda k:(e[0]+(h[0]-e[0])*k,e[1]+(h[1]-e[1])*k); c=((s[0]+e[0])/2,(s[1]+e[1])/2)
    m=a.tube([s,e,z(.56)],[6.4,5.3,5],tones)
    if light: a.patch([(s[0],s[1]-3),(s[0]+3,s[1]-2),(c[0]+3,c[1]),(c[0]-.4,c[1])],NLIGHT,m)
    a.tube([z(.7),z(1.12)],[5,5.3],gloves)

def draw(p):
    a=Art(SIZE,p.get("turn")); b=Body(p)
    if p.get("under"): p["under"](a)
    T=b.torso; n=b.neck; tilt=p.get("tilt",0); fl=p.get("flare",0)*.5
    head=(n[0]+1.6+b.up[0]*7,n[1]-8.4); f=around(head,tilt)
    tail(a,f,p.get("sway",0),p.get("lift",0),p.get("flat"))
    def far(): arm(a,T(2.4,.9),p["far"],p.get("fb",1),ND,PINKD)
    if not p.get("far_front"): far()
    for foot,off,tr,bt in ((p["foot_far"],3.4,LDARK,BOOTD),(p["foot"],-2.4,LEG,BOOT)):
        hp=T(off,.03); k,an=joint(hp,(foot[0],foot[1]-4),20,20,-1); way=lambda u,v,t:(u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t)
        m=a.tube([hp,way(hp,k,.45),k,way(k,an,.55)],[8.8,8.5,5.7,5.8],tr,2 if tr is LEG else 1)
        if tr is LEG: u,v=way(hp,k,.2),way(hp,k,.8); a.patch([way(hp,k,.1),(u[0]+4,u[1]),(v[0]+3.4,v[1]),way(hp,k,.75)],LLIGHT,m)
        g=around(an,foot[2] if len(foot)>2 else 0)
        a.tube([way(k,an,.5),an],[6,5],bt); a.poly([g(-2.6,-2),g(2.5,-2.4),g(6.8,2),g(7,4.4),g(-2.8,4.4)],bt,False)
    # a bomber, open over a black top, and a belt
    a.poly([T(-4,.8),T(5.8,.76),T(2.8,.38),T(4.9,-.04),T(-5,-.06),T(-3,.32)],BLACK); a.tube([T(.6,.9),T(1.8,1.2)],[4.4,4.2],SKIN[1:])
    a.poly([T(-3.8,.17),T(3.8,.18),T(4.8,.03),T(-4.8,.01)],BELT,False); a.poly([T(1.2,.17),T(3.4,.17),T(3.4,.03),T(1.2,.03)],(GOLD,),False)
    a.poly([T(3,1.02),T(5.4,.9),T(6.8+fl*.6,.66),T(5.6+fl,.46),T(3.8+fl*.4,.46)],ND,dark=0)
    m=a.poly([T(-5.4,.9),T(-2,1.03),T(1.4,1.02),T(1.8,.74),T(0,.44),T(-3.8,.42),T(-5,.64)],NAVY,dark=2)
    a.patch([T(-2,.98),T(2.4,1.0),T(2.2,.7),T(.6,.56),T(-1.4,.72)],NLIGHT,m)
    face(a,head,tilt,p.get("mood","calm"),p.get("slip",0),p.get("bare"))
    m=a.poly([f(-6.6,5),f(-7.8,-1),f(-6.6,-7),f(-2,-9.6),f(3.4,-9),f(6.4,-6),f(5,-4),f(.6,-4.6),f(-3.4,-2),f(-4.4,5)],HAIR)
    a.patch([f(-3,-9),f(2,-9),f(1,-6.6),f(-4,-5.6)],HLIGHT,m); a.tube([f(-7,-7)]*2,[5.4,5.4],TIE)
    if p.get("far_front"): far()
    arm(a,T(-2.8,.88),p["near"],p.get("nb",1),NAVY,PINK,True)
    if p.get("over"): p["over"](a)
    a.turn=(0,(0,0),(0,0))
    if p.get("props"): p["props"](a)
    if p.get("fx"): p["fx"](a)
    return a.im

def idle(n=8):
    """Upright, one fist ready in front and the other one at her belt."""
    o=[]
    for i in range(n):
        w=math.sin(i/n*math.tau); q=w*.8
        o.append(draw(dict(hip=(-.6,-42.6-q*.3),neck=(1.4,-63.4-q),bow=2.4,hips=.1,shoulders=-.08,foot=(-9,0),foot_far=(12,0),
            near=(-8,-44-q*.5),nb=1,far=(18,-58-q),fb=1,sway=3+w*1.2,mood="blink" if i==5 else "calm")))
    return o

def attack(rows=False):
    """The sheet's punch: feet wide, weight and head back over the rear leg, one straight arm, the black fist at her chin."""
    P=[
     dict(hip=(-2,-39),neck=(-4,-61),bow=2,hips=.2,foot=(-13,0),foot_far=(12,0),near=(7,-61),nb=1,far=(14,-62),fb=1,far_front=True,sway=0),
     dict(hip=(-4,-36),neck=(-9,-57),bow=2.6,hips=.3,shoulders=.2,foot=(-17,0),foot_far=(14,0),near=(3,-59),nb=1,far=(2,-49),fb=1,sway=-4),
     dict(hip=(5,-35),neck=(0,-57),bow=3,hips=.1,shoulders=0,foot=(-20,0),foot_far=(27,0),near=(11,-59),nb=1,far=(20,-59),fb=1,sway=7,far_front=True,flare=4),
     dict(hip=(11,-33),neck=(4,-54.5),bow=3,hips=.16,shoulders=-.2,foot=(-20,0),foot_far=(39,0,-4),near=(15,-57),nb=1,far=(32,-57),fb=1,sway=14,lift=9,far_front=True,flare=11,fx=burst((42,-57),17,HOT)),
     dict(hip=(11,-33),neck=(4.6,-54.5),bow=3,hips=.16,shoulders=-.2,foot=(-20,0),foot_far=(39,0,-4),near=(15.6,-57),nb=1,far=(32,-56),fb=1,sway=8,lift=3,far_front=True,flare=7),
     dict(hip=(0,-39),neck=(-1,-61),bow=2,hips=.2,shoulders=-.1,foot=(-12,0),foot_far=(17,0),near=(-8,-45),nb=1,far=(17,-60),fb=1,far_front=True,sway=2,flare=2),
    ]
    return P if rows else [draw(p) for p in P]

def specs_on_floor(x,y,g=0): return lambda a: a.stamp(("FWFFWF",),{"F":FRAME,"W":"#ffffff"},(x,y),g,3,.5)

def walk():
    o=[]
    for i in range(8):
        t=i/8; w=math.cos(t*math.tau); bob=abs(w)*1.6-.4
        o.append(draw(dict(hip=(0,-42.4+bob),neck=(1,-65.4+bob),bow=1.8,hips=.2*math.sin(t*math.tau),shoulders=-.16*math.sin(t*math.tau),foot=stride(t,12),foot_far=stride(t+.5,12),
            near=(-2-9*w,-41.6+bob+abs(w)),nb=1,far=(6+9*w,-41.6+bob+abs(w)),fb=1,sway=4+math.sin(t*2*math.tau),flare=1.5)))
    return o

def look():
    """The sheet's glasses-down: the black glove lowers the frame, and she looks over it."""
    o=[]
    for i,s in enumerate((0,0,1,2,2,2,2,0)):
        o.append(draw(dict(hip=(-3,-42),neck=(-1.4,-65),bow=2,hips=.32,shoulders=-.2,foot=(-9,0),foot_far=(15,0,-3),near=(-9,-47) if i==0 else (8.6,-67+s),nb=1,far=(10,-42),fb=1,sway=1,slip=s,flare=1)))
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
    lie=dict(hip=(0,-42),neck=(0,-65),bow=1,foot=(-3,0),foot_far=(3,-8,10),near=(3,-46),nb=-1,far=(12,-80),fb=1,flat=True,mood="ouch",bare=True)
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
GREY=("#8b93a3","#646c7c"); GREYD=("#6f7787","#525a69")
CABLE=("#7d7da0","#62627f")
def dummy(x,g=0,dy=0,lean=0,bound=0,arms=0):
    """A plain practice partner for previews, on a layer of its own. bound is how many turns of cable hold it."""
    a=Art(SIZE,(g,(0,-44),(x,dy))); t=lambda u,v:(u-lean*v,-42-24*v)
    a.tube([t(1.5,0),(0,-22),(-6,-3)],[9,7,5],GREYD); a.tube([t(-1.5,0),(5,-22),(6,-3)],[10,7.6,5.4],GREY)
    a.tube([(-7,-2),(-12,-1.4)],[4.4,3.6],GREYD); a.tube([(5,-2),(0,-1.4)],[4.6,3.8],GREY)
    if bound: a.tube([t(-5,.85),t(-6.6,.4),t(-3,.05)],[6,5,4],GREY)
    else: a.tube([t(4,.85),(t(4,.85)[0]-8-arms,-50-arms),(t(4,.85)[0]-15-arms*.6,-60-arms*1.6)],[6,5,4.4],GREYD)
    a.tube([t(0,.05),t(0,.5),t(0,.9)],[12,12.6,14],GREY,dark=2)
    if not bound: a.tube([t(1,.88),(t(1,.88)[0]-4-arms,-48-arms),(t(1,.88)[0]-11-arms,-57-arms*1.6)],[6.4,5.4,4.6],GREY)
    h=t(0,1.46); a.tube([h,h],[13,13],GREY,dark=2)
    a.line((h[0]-3,h[1]-2),(h[0]-3,h[1]+1),"#3f4654"); a.line((h[0]+1,h[1]-2),(h[0]+1,h[1]+1),"#3f4654")
    wind(a,t,bound); return a.im
def wind(a,t,bound):
    for i in range(bound):
        p,q=t(-7.6,.34+i*.2),t(7.4,.42+i*.2); a.line(p,q,CABLE[i%2]); a.dot(p[0]+3,p[1],GOLD)
def wraps(x,g=0,dy=0,lean=0,bound=0,arms=0):
    """Only the turns of cable, which the game draws over whoever is held."""
    a=Art(SIZE,(g,(0,-44),(x,dy))); wind(a,lambda u,v:(u-lean*v,-42-24*v),bound); return a.im

def whip(*pts,tip=True):
    """The cable in the air, with a gold plug at its end."""
    def paint(a):
        q=curve(list(pts),False,8)
        for k,(u,v) in enumerate(zip(q,q[1:])): a.line(u,v,CABLE[k%4==3])
        if tip: a.stamp(("gg","gg"),{"g":GOLD},q[-1],0,1,1)
    return paint
def hold(x,g=0,dy=0):
    """Where the cable meets the wraps on the partner, and a point just before it."""
    f=around((0,-44),g); p=f(-5,-12); return p[0]+x,p[1]+dy
def ftrail(c,r,a0,a1): return swoosh(c,r,a0,a1,("#ffffff","#ff9dbd","#ff2e74"),9)
def crack(x,y,r=17): return burst((x,y),r,HOT,False)
def shown(rows):
    """Splits (pose, partner) rows. The game takes the poses, the preview also shows the partner."""
    return [draw(p) for p,_ in rows],[dummy(*d[0],**d[1]) for _,d in rows]
def P(x=78,g=0,dy=0,**k): return ((x,g,dy),k)
DRAW=dict(hip=(-3,-39),neck=(-2,-61),bow=2,hips=.2,foot=(-12,0),foot_far=(13,0),near=(-9,-44),nb=1,far=(13,-44),fb=1,far_front=True,sway=0)
WIND=dict(hip=(-7,-37),neck=(-12,-58),bow=3,hips=.3,shoulders=.3,foot=(-17,0),foot_far=(12,0,-8),near=(8,-60),nb=1,far=(-19,-80),fb=-1,sway=-3,flare=2)
OVER=dict(hip=(0,-38),neck=(-1,-60),bow=3,foot=(-18,-1.5,10),foot_far=(18,0),near=(-14,-46),nb=1,far=(7,-85),fb=1,sway=6,flare=5)
LASH=dict(hip=(9,-34),neck=(14,-55),bow=2,hips=-.1,shoulders=.15,foot=(-19,-1.5,10),foot_far=(27,0),near=(-10,-50),nb=1,far=(40,-60),fb=1,far_front=True,sway=15,lift=6,flare=8)
def with_(d,**k): return dict(d,**k)

def strike_rows():
    return [
     (with_(DRAW,props=whip((13,-45),(20,-34),(12,-26),(5,-36),(14,-42),tip=False)),P()),
     (with_(WIND,under=whip((-19,-81),(-36,-96),(-56,-88),(-66,-64))),P()),
     (with_(OVER,under=whip((7,-87),(-8,-112),(-38,-120),(-62,-100))),P()),
     (with_(LASH,far=(35,-70),sway=11,props=whip((36,-72),(44,-96),(60,-112),(80,-104))),P(arms=1)),
     (with_(LASH,props=whip((41,-60.5),(54,-63),(66,-59),(76,-61)),fx=crack(77,-62)),P(77,8,0,lean=-5,arms=5)),
     (with_(LASH,sway=9,lift=2,far=(38,-57),props=whip((39,-57),(54,-42),(68,-46),(66,-60),(56,-62))),P(77,11,0,lean=-4,arms=3)),
     (with_(DRAW,hip=(2,-38),neck=(3,-60),foot_far=(17,0),far=(20,-52),sway=3,props=whip((21,-52),(32,-34),(24,-20),(12,-28),(18,-42))),P(78,4,0)),
     (with_(DRAW,props=whip((13,-45),(20,-34),(12,-26),(5,-36),(14,-42),tip=False)),P(78)),
    ]
def double_rows():
    low=with_(LASH,hip=(11,-31),neck=(19,-51),far=(43,-44),shoulders=.35,sway=12,lift=4)
    return [
     (with_(WIND,under=whip((-19,-81),(-36,-96),(-56,-88),(-66,-64))),P()),
     (with_(OVER,under=whip((7,-87),(-8,-112),(-38,-120),(-62,-100))),P()),
     (with_(LASH,far=(38,-65),props=whip((39,-66),(52,-71),(64,-71),(75,-70)),fx=crack(76,-71,15)),P(75,9,0,lean=-6,arms=5)),
     (with_(LASH,hip=(7,-35),neck=(9,-56),far=(28,-78),sway=8,props=whip((28,-80),(20,-106),(-6,-116),(-30,-98))),P(76,9,0,arms=3)),
     (with_(WIND,hip=(0,-36),neck=(-2,-57),foot=(-18,0),foot_far=(20,0),far=(-22,-46),fb=-1,sway=2,under=whip((-23,-46),(-42,-40),(-60,-24),(-78,-30))),P(76,4,0)),
     (with_(OVER,hip=(6,-34),neck=(8,-55),foot_far=(24,0),far=(19,-32),fb=1,sway=8,props=whip((20,-31),(4,-16),(-18,-8),(-40,-14))),P(76)),
     (with_(low,props=whip((44,-44),(56,-30),(66,-34),(74,-46)),fx=crack(74,-48,20)),P(74,15,-7,lean=-5,arms=6)),
     (with_(low,far=(40,-62),sway=6,props=whip((41,-63),(52,-88),(66,-104),(84,-98))),P(74,17,-3,lean=-4,arms=5)),
     (with_(DRAW,hip=(3,-38),neck=(4,-60),foot_far=(18,0),far=(20,-52),sway=3,props=whip((21,-52),(32,-34),(24,-20),(12,-28),(18,-42))),P(76,7,0,arms=2)),
     (with_(DRAW,props=whip((13,-45),(20,-34),(12,-26),(5,-36),(14,-42),tip=False)),P(77,3,0)),
    ]
def flip_rows():
    pull=dict(hip=(-7,-34),neck=(-15,-54),bow=2,hips=.2,foot=(-20,0),foot_far=(16,0,-8),near=(6,-50),nb=1,far=(9,-53),fb=1,far_front=True,sway=-2,flare=3)
    heave=dict(hip=(-3,-38),neck=(-6,-60),bow=4,foot=(-17,0),foot_far=(13,0),near=(5,-80),nb=1,far=(9,-81),fb=1,sway=-1,flare=5)
    slam=dict(hip=(6,-30),neck=(17,-48),bow=0,foot=(-15,-1.5,10),foot_far=(24,0),near=(31,-34),nb=1,far=(35,-33),fb=1,far_front=True,sway=6,lift=8,flare=4)
    return [
     (with_(WIND,under=whip((-19,-81),(-36,-96),(-56,-88),(-66,-64))),P()),
     (with_(LASH,far=(36,-68),sway=11,props=whip((37,-69),(50,-90),(70,-98),(88,-84),(88,-66))),P(arms=1)),
     (with_(LASH,sway=8,far=(38,-58),props=whip((39,-58),(56,-53),hold(78),tip=False)),P(78,0,0,bound=2)),
     (with_(pull,props=whip((10,-53),(40,-51),hold(72,-9),tip=False)),P(72,-9,0,bound=3)),
     (with_(pull,hip=(-9,-32),neck=(-18,-51),far=(5,-50),near=(2,-47),props=whip((6,-50),(36,-51),hold(67,-16,-3),tip=False)),P(67,-16,-3,bound=3)),
     (with_(heave,props=whip((9,-83),(20,-90),hold(58,-62,-40),tip=False)),P(58,-62,-40,bound=3)),
     (with_(heave,neck=(-8,-60),near=(1,-83),far=(5,-84),props=whip((5,-86),(24,-92),hold(56,-150,-52),tip=False)),P(56,-150,-52,bound=3)),
     (with_(heave,hip=(2,-37),neck=(5,-58),near=(21,-74),far=(25,-74),sway=4,props=whip((26,-75),(46,-72),hold(66,-225,-32),tip=False)),P(66,-225,-32,bound=3)),
     (with_(slam,props=whip((36,-33),(56,-30),hold(70,-270,34),tip=False),fx=both(crack(58,-9,18),crack(96,-7,11))),P(70,-270,34,bound=3)),
     (with_(slam,sway=2,lift=0,props=whip((36,-33),(56,-28),hold(70,-270,36),tip=False)),P(70,-270,36,bound=3)),
     (with_(DRAW,hip=(1,-38),neck=(1,-60),foot_far=(17,0),far=(16,-62),sway=2,props=whip((17,-63),(34,-74),(48,-56),(40,-36),(26,-40))),P(70,-270,36)),
     (with_(DRAW,props=whip((13,-45),(20,-34),(12,-26),(5,-36),(14,-42),tip=False)),P(70,-270,36)),
    ]
def cable_strike(): return shown(strike_rows())[0]
def double_strike(): return shown(double_rows())[0]
def cable_flip(): return shown(flip_rows())[0]

def punch_rows(): return list(zip(attack(True),(P(57),P(57),P(57),P(59,11,0,lean=-6,arms=5),P(62,13,0,lean=-4,arms=3),P(62,4,0))))
def jab_rows():
    jab=dict(hip=(8,-29),neck=(16,-48),bow=0,hips=-.1,shoulders=.1,foot=(-19,-1.5,10),foot_far=(24,0),near=(24,-54),nb=1,far=(41,-44),fb=1,far_front=True,sway=11,lift=2,flare=5)
    return [
     (dict(hip=(-2,-39),neck=(-3,-61),bow=2,hips=.2,foot=(-13,0),foot_far=(13,0),near=(8,-61),nb=1,far=(15,-62),fb=1,far_front=True,sway=0),P(58)),
     (dict(hip=(-5,-30),neck=(-3,-51),bow=2,foot=(-17,0),foot_far=(14,0),near=(9,-52),nb=1,far=(2,-36),fb=1,sway=-3),P(58)),
     (dict(jab,fx=crack(47,-44,16)),P(60,-9,0,lean=10,arms=-3)),
     (dict(jab,far=(38,-44),sway=6),P(63,-12,0,lean=10,arms=-3)),
     (dict(hip=(1,-38),neck=(2,-60),bow=2,foot=(-12,0),foot_far=(16,0),near=(12,-59),nb=1,far=(19,-61),fb=1,far_front=True,sway=2),P(63,-4,0,lean=4)),
    ]
def uppercut_rows():
    rise=dict(hip=(10,-47),neck=(10,-70),bow=4,hips=-.1,shoulders=-.3,foot=(-2,-5,36),foot_far=(15,-9,24),near=(1,-60),nb=1,far=(23,-93),fb=1,far_front=True,sway=-3,flare=6)
    return [
     (dict(hip=(-2,-39),neck=(-3,-61),bow=2,hips=.2,foot=(-13,0),foot_far=(13,0),near=(8,-61),nb=1,far=(15,-62),fb=1,far_front=True,sway=0),P(48)),
     (dict(hip=(-3,-26),neck=(5,-46),bow=-1,foot=(-15,0),foot_far=(14,0),near=(16,-50),nb=1,far=(1,-24),fb=-1,far_front=True,sway=5,lift=8),P(48)),
     (dict(hip=(4,-34),neck=(9,-56),bow=1,foot=(-13,-1.5,10),foot_far=(17,0),near=(17,-60),nb=1,far=(26,-42),fb=1,far_front=True,sway=4,flare=4),P(46)),
     (dict(rise,fx=both(ftrail((8,-58),42,70,-52),crack(29,-90,17))),P(46,16,-9,lean=-6,arms=4)),
     (dict(rise,hip=(11,-51),neck=(10,-74),far=(20,-98),foot=(0,-9,40),foot_far=(17,-15,24),sway=-6),P(52,38,-20,lean=-4,arms=5)),
     (dict(hip=(8,-31),neck=(12,-52),bow=1,foot=(-6,0),foot_far=(20,0),near=(3,-42),nb=1,far=(27,-58),fb=1,far_front=True,sway=9,lift=12,flare=3),P(58,74,6)),
     (dict(hip=(1,-39),neck=(1,-61),bow=2,hips=.2,foot=(-11,0),foot_far=(16,0),near=(-8,-45),nb=1,far=(18,-60),fb=1,far_front=True,sway=2),P(68,90,36)),
    ]
def flying(g,dx,dy,**k): return dict(dict(hip=(0,-42),neck=(3,-64),bow=1,near=(12,-46),nb=1,far=(15,-48),fb=1,flare=3,turn=(g,(0,-52),(dx,dy))),**k)
TUCK=dict(foot=(9,-20,10),foot_far=(16,-24,10))
def backflip_rows():
    low=dict(hip=(-6,-27),neck=(2,-48),bow=0,foot=(-9,0),foot_far=(9,0),near=(-16,-34),nb=1,far=(-6,-34),fb=1,sway=1)
    kick=dict(foot=(8,-9,0),foot_far=(5,0,-30),near=(-17,-54),far=(9,-88))
    return [
     (low,P(60)),
     (flying(-14,-1,-9,foot=(-4,-3,30),foot_far=(3,-3,30),near=(-7,-88),far=(10,-87),sway=-3),P(60)),
     (flying(-58,-2,-15,foot=(4,-16,0),foot_far=(9,-3,-20),near=(-14,-60),far=(9,-88),sway=6),P(60)),
     (flying(-101,4,-13,**kick,sway=10,fx=both(ftrail((2,-65),56,84,-14),crack(57,-80,18))),P(61,16,-6,lean=-7,arms=5)),
     (flying(-150,-4,-22,**TUCK,sway=12),P(64,26,-8,lean=-5,arms=5)),
     (flying(-212,-10,-26,**TUCK,sway=12),P(64,54,0,arms=4)),
     (flying(-275,-13,-20,**TUCK,sway=10),P(67,84,26)),
     (flying(-328,-13,-9,foot=(-3,-7,10),foot_far=(7,-9,10),sway=8),P(68,90,36)),
     (dict(low,hip=(-13,-27),neck=(-4,-48),foot=(-17,0),foot_far=(2,0),near=(-22,-40),far=(9,-44),far_front=True,sway=-4,flare=3),P(68,90,36)),
     (with_(DRAW,hip=(-9,-39),neck=(-8,-61),foot=(-18,0),foot_far=(8,0),near=(-15,-45),far=(9,-61),sway=1),P(68,90,36)),
    ]
def frontflip_rows():
    axe=dict(foot=(6,-12,0),foot_far=(4,0,-40),near=(-14,-50),far=(14,-52))
    return [
     (dict(hip=(-6,-30),neck=(3,-51),bow=0,foot=(-16,0),foot_far=(9,0),near=(-17,-42),nb=1,far=(12,-44),fb=1,sway=3),P(66)),
     (flying(16,-2,-14,foot=(-10,-4,40),foot_far=(12,-24,0),near=(-4,-88),far=(12,-86),sway=4),P(66)),
     (flying(75,2,-32,**TUCK,sway=8),P(66)),
     (flying(145,6,-38,**TUCK,sway=10),P(66)),
     (flying(207,10,-28,**axe,sway=12,fx=ftrail((10,-80),54,-150,-62)),P(66)),
     (flying(254,14,-11,**axe,sway=12,fx=both(ftrail((13,-64),56,-120,-14),crack(63,-82,19))),P(70,-14,0,lean=12,arms=-2)),
     (flying(308,8,-9,foot=(8,-14,0),foot_far=(8,-3,-10),sway=10),P(70,-40,8,lean=8)),
     (dict(hip=(20,-27),neck=(28,-48),bow=0,foot=(8,0),foot_far=(35,0),near=(10,-40),nb=1,far=(43,-46),fb=1,far_front=True,sway=-3,lift=6,flare=3,turn=(0,(0,0),(-28,0))),P(63,-90,36)),
     (with_(DRAW,hip=(10,-39),neck=(11,-61),foot=(0,0),foot_far=(27,0),near=(4,-45),far=(29,-61),sway=1,turn=(0,(0,0),(-26,0))),P(63,-90,36)),
    ]
FAX=(".....pppppp.....",".hhh.pggggp.....",".hhhbbbbbbbbbb..",".hhbBBBBBBBBBBb.",".hhbBLLLBkBkBBBb",".hhbBBBBBkBkBrBb",".hhhBBBBBBBBBBBb","....bbbbbbbbbbb.")
def fax(x,y,g=0): return lambda a:a.stamp(FAX,{"p":"#fbfaf4","h":"#3a3f4c","b":"#8f8a7a","B":"#ddd6c2","L":"#8fe39a","k":"#4a5060","r":"#ff2e74","g":"#9aa3ad"},(x,y),g,8,4)
def sheet(x,y,g=0): return lambda a:a.stamp(("www","wgw","www","wgw","www"),{"w":"#fbfaf4","g":"#9aa3ad"},(x,y),g,1.5,2.5)
def fax_rows(flies=True):
    """In the game the fax machine flies on its own, so there `flies` is False."""
    def step(dx,**k): return dict(DRAW,turn=(0,(0,0),(dx,0)),**k) if not k.get("hip") else dict(with_(DRAW,**k),turn=(0,(0,0),(dx,0)))
    aim=dict(hip=(-5,-36),neck=(-9,-57),bow=4,hips=.3,foot=(-17,0),foot_far=(12,0,-8),near=(-14,-82),nb=1,far=(-2,-83),fb=1,sway=-1,flare=4)
    hurl=dict(LASH,near=(34,-66),far=(39,-69))
    rows=[
     (step(-6,hip=(-2,-41),neck=(-3,-64),foot=(-14,0,0),foot_far=(9,0,-10),far=(14,-58),sway=-2),P(88)),
     (step(-22,hip=(-2,-41),neck=(-4,-64),foot=(-12,-3,10),foot_far=(12,0,-8),near=(-20,-50),far=(12,-56),sway=-5),P(88)),
     (step(-34,hip=(-6,-34),neck=(-16,-53),bow=1,foot=(-14,0),foot_far=(14,0),near=(-37,-42),nb=1,far=(2,-50),sway=-7,props=fax(-86,-36,0)),P(88)),
     (step(-28,hip=(-4,-36),neck=(-9,-57),bow=2,foot=(-15,0),foot_far=(13,0),near=(-24,-44),nb=1,far=(-6,-40),far_front=False,sway=-3,props=fax(-58,-46,-10)),P(88)),
     (dict(aim,turn=(0,(0,0),(-18,0)),props=both(fax(-28,-94,-14),sheet(-48,-90,40))),P(88)),
     (dict(aim,hip=(-7,-34),neck=(-13,-54),near=(-22,-76),far=(-10,-79),turn=(0,(0,0),(-14,0)),sway=-3,props=both(fax(-34,-88,-34),sheet(-54,-70,80))),P(88)),
     (dict(hurl,props=both(fax(52,-78,20),sheet(24,-92,20),sheet(6,-84,70))),P(88,arms=2)),
     (dict(hurl,near=(33,-58),far=(38,-60),sway=9,props=both(fax(73,-66,75),sheet(44,-86,60),sheet(24,-100,10)),fx=crack(79,-64,21)),P(84,12,0,lean=-7,arms=5)),
     (dict(with_(DRAW,hip=(4,-38),neck=(5,-60),foot_far=(19,0),far=(22,-54),sway=4),props=both(fax(62,-34,150),sheet(48,-58,100),sheet(28,-40,40),sheet(76,-92,20))),P(68,50,4,arms=4)),
     (dict(with_(DRAW,far=(15,-61),sway=1),props=both(fax(52,-7,184),sheet(40,-26,30),sheet(24,-4,90),sheet(70,-58,70))),P(68,90,36)),
     (dict(with_(DRAW,far=(15,-61),sway=1),props=both(fax(52,-6,180),sheet(36,-4,90),sheet(24,-4,90),sheet(76,-22,95))),P(68,90,36)),
    ]
    if not flies:
        for p,_ in rows[6:]: p.pop("props",None); p.pop("fx",None)
    return rows
def low_jab(): return shown(jab_rows())[0]
def uppercut(): return shown(uppercut_rows())[0]
def backflip_kick(): return shown(backflip_rows())[0]
def frontflip_kick(): return shown(frontflip_rows())[0]
def fax_throw(): return shown(fax_rows())[0]
PARTNER={"attack":punch_rows,"low_jab":jab_rows,"uppercut":uppercut_rows,"backflip_kick":backflip_rows,"frontflip_kick":frontflip_rows,"cable_strike":strike_rows,"double_strike":double_rows,"cable_flip":flip_rows,"fax_throw":fax_rows}
MOVES=(("Walk",walk,95),("Power punch",attack,120),("Low jab",low_jab,120),("Uppercut",uppercut,115),("Backflip kick",backflip_kick,95),("Front flip kick",frontflip_kick,95),("Cable strike",cable_strike,100),("Double cable strike",double_strike,95),("Cable hold and flip",cable_flip,120),("Fax machine throw",fax_throw,140),("Glasses down",look,240),("Guard",guard,120),("Getting hit",hit,130),("Knockout",knockout,150))
