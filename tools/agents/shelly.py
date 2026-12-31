"""Draft of the new Shelly: idle and one tote swing. The game does not use it yet."""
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

def tote(a,grip,ang,front=True):
    f=around(grip,ang)
    for x,c in ((1.2,"#8d7750"),(0,"#5b6a66")):
        a.line(f(0,0),f(-5+x,12),c); a.line(f(0,0),f(5+x,12),c)
    a.tube([f(-3,14),f(-4,9)],[3,3],("#fbfdfa","#ffffff","#c9d2ce"))          # a till receipt
    a.tube([f(3,13),f(3.4,10)],[4.4,4.4],("#ffd24a","#ffe99a","#c98f1c"))      # a rubber duck
    a.dot(*f(4.4,9.6),"#1c1424"); a.dot(*f(6.2,10.6),"#ff8a3c")
    m=a.poly([f(-9,12),f(9,12),f(8,30),f(-8,30)],CANVAS,dark=3)
    a.line(f(-9,14),f(9,14),"#cdb890",1,m)
    face_=("rrrrrrr","rwrrrwr","rwrrrwr","rrrrrrr","rwrrrwr","rrwwwrr","rrrrrrr")  # the smiling patch
    for v,row in enumerate(face_):
        for u,c in enumerate(row): a.dot(*f(-6+u,18+v),"#f0705a" if c=="r" else "#fff4e0")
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
    a=Art(); b=Body(p); T=b.torso; n=b.neck; tilt=p.get("tilt",0)
    head=(n[0]+1.2+b.up[0]*8+p.get("nod",0), n[1]-9.4)
    hair_back(a,head,b,tilt,p.get("sway",0))
    if p.get("tote") and p.get("tote_back"): tote(a,*p["tote"])
    # far arm
    s=T(2.5,.93); e,h=joint(s,p["far"],12,12,p.get("fb",1))
    a.tube([s,e,h],[6,5,4.2],GDARK); a.tube([h,(h[0]+.6,h[1]+1)],[3.6,3.4],SKD)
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
    a.outline(INK)
    if p.get("fx"): p["fx"](a)
    return a.im

def idle(n=8):
    """Weight on the back leg, that hip up and out, the front leg loose, the shoulders tilted the other way."""
    o=[]
    for i in range(n):
        w=math.sin(i/n*math.tau); q=w*.8
        o.append(draw(dict(hip=(-2.4,-42.4),neck=(-1,-65-q),bow=1.6,hips=.3,shoulders=-.24,foot=(-3,0),foot_far=(12,0,-3),
            near=(-8,-47-q*.3),nb=1,far=(17,-49-q*.5),fb=-1,tote=((18+round(w*.6),-47.5-q*.5),0),tote_back=True,
            sway=1.5+w,tilt=0,mood="blink" if i==5 else "grin")))
    return o

def attack():
    P=[
     dict(hip=(-3,-39),neck=(-5,-61),bow=2,hips=.2,shoulders=.3,foot=(-11,0),foot_far=(11,0),near=(-20,-49),nb=1,far=(12,-62),fb=1,tote=((-21.5,-48),14),sway=0,mood="calm"),
     dict(hip=(-8,-36),neck=(-14,-56),bow=3,hips=.3,shoulders=.45,foot=(-15,0),foot_far=(12,0,-8),near=(-34,-62),nb=1,far=(6,-66),fb=1,tote=((-36,-63),100),sway=-4,mood="calm",tilt=-6),
     dict(hip=(1,-38),neck=(0,-61),bow=4,hips=-.1,shoulders=-.3,foot=(-17,-1.2,8),foot_far=(15,0),near=(-5,-84),nb=1,far=(14,-56),fb=1,tote=((-5.5,-87),200),tote_back=True,sway=6,mood="grin",tilt=0,fx=swoosh((-3,-66),50,175,258,MINT)),
     dict(hip=(10,-31),neck=(19,-51),bow=2,hips=-.2,shoulders=.25,foot=(-21,-1.5,10),foot_far=(27,0),near=(41,-56),nb=1,far=(-3,-50),fb=1,tote=((43.5,-56),283),sway=14,mood="grin",tilt=0,fx=swoosh((14,-52),58,235,351,MINT)),
     dict(hip=(11,-30),neck=(24,-47),bow=1,hips=-.2,shoulders=.4,foot=(-20,-1.5,10),foot_far=(28,0),near=(41,-34),nb=-1,far=(2,-47),fb=1,tote=((42,-33),328),sway=10,mood="grin",tilt=10),
     dict(hip=(2,-39),neck=(5,-61),bow=1.6,hips=.2,shoulders=0,foot=(-10,0),foot_far=(14,0),near=(18,-44),nb=-1,far=(-4,-46),fb=1,tote=((19,-42),6),sway=3,mood="calm"),
    ]
    return [draw(p) for p in P]
