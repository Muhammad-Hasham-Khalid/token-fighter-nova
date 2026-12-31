"""A body rig for the two agents. Shapes are drawn large, then cut to hard pixels, with light from the front."""
import math
from PIL import Image, ImageChops, ImageDraw

W, H, MX, FY, K = 176, 140, 80, 132, 6

def hexed(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)

def curve(points, closed=True, n=7):
    out, m = [], len(points)
    for i in range(m if closed else m - 1):
        p = [points[(i + d) % m] if closed else points[min(max(i + d, 0), m - 1)] for d in (-1, 0, 1, 2)]
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * (2*p[1][k] + (p[2][k]-p[0][k])*t + (2*p[0][k]-5*p[1][k]+4*p[2][k]-p[3][k])*t*t + (3*p[1][k]-p[0][k]-3*p[2][k]+p[3][k])*t**3) for k in (0, 1)))
    if not closed: out.append(points[-1])
    return out

class Art:
    def __init__(s): s.im = Image.new("RGBA", (W, H))
    def mask(s, paint):
        big = Image.new("L", (W*K, H*K)); d = ImageDraw.Draw(big)
        paint(d, lambda p: ((MX + p[0])*K, (FY + p[1])*K))
        return big.resize((W, H), Image.BOX).point(lambda v: 255 if v >= 118 else 0)
    def lay(s, m, tones, light=1, dark=2):
        """tones: base, light, dark. The back edge is dark, the front edge is lit."""
        base, li, da = (tones + (None, None))[:3]
        s.im.paste(hexed(base), (0, 0), m)
        def edge(dx, dy): return ImageChops.subtract(m, ImageChops.offset(m, dx, dy))
        if da and dark: s.im.paste(hexed(da), (0, 0), edge(dark, 0))
        if li and light: s.im.paste(hexed(li), (0, 0), edge(-light, 1 if light else 0))
        return m
    def poly(s, pts, tones, smooth=False, **k):
        pts = curve(pts) if smooth else pts
        return s.lay(s.mask(lambda d, f: d.polygon([f(p) for p in pts], 255)), tones, **k)
    def tube(s, pts, widths, tones, **k):
        def paint(d, f):
            for (a, wa), (b, wb) in zip(zip(pts, widths), zip(pts[1:], widths[1:])):
                an = math.atan2(b[1]-a[1], b[0]-a[0]) + math.pi/2; c, q = math.cos(an)/2, math.sin(an)/2
                d.polygon([f((a[0]+c*wa, a[1]+q*wa)), f((b[0]+c*wb, b[1]+q*wb)), f((b[0]-c*wb, b[1]-q*wb)), f((a[0]-c*wa, a[1]-q*wa))], 255)
            for p, w in zip(pts, widths):
                x, y = f(p); d.ellipse((x-w*K/2, y-w*K/2, x+w*K/2, y+w*K/2), 255)
        return s.lay(s.mask(paint), tones, **k)
    def dot(s, x, y, c):
        x, y = math.floor(MX+x+.5), math.floor(FY+y+.5)
        if 0 <= x < W and 0 <= y < H: s.im.putpixel((x, y), hexed(c))
    def line(s, a, b, c, w=1, inside=None):
        t = Image.new("L", (W, H)); ImageDraw.Draw(t).line((round(MX+a[0]), round(FY+a[1]), round(MX+b[0]), round(FY+b[1])), 255, w)
        if inside: t = ImageChops.multiply(t, inside)
        s.im.paste(hexed(c), (0, 0), t)
    def outline(s, color):
        a = s.im.getchannel("A"); g = a
        for d in ((1,0),(-1,0),(0,1),(0,-1)): g = ImageChops.lighter(g, ImageChops.offset(a, *d))
        o = Image.new("RGBA", (W, H)); o.paste(hexed(color), (0, 0), ImageChops.subtract(g, a)); o.alpha_composite(s.im); s.im = o

def joint(a, b, l1, l2, bend):
    dx, dy = b[0]-a[0], b[1]-a[1]; d = min(max(math.hypot(dx, dy), .1), l1+l2-.05); an = math.atan2(dy, dx)
    t = math.acos(max(-1, min(1, (l1*l1+d*d-l2*l2)/(2*l1*d)))) * bend
    return (a[0]+l1*math.cos(an+t), a[1]+l1*math.sin(an+t)), (a[0]+d*math.cos(an), a[1]+d*math.sin(an))

def around(origin, angle):
    c, q = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return lambda x, y: (origin[0]+x*c-y*q, origin[1]+x*q+y*c)

class Body:
    """hip and neck give the spine; torso(u, v) is u pixels to the front at the share v up the spine."""
    def __init__(s, p):
        s.p = p; s.hip, s.neck = p["hip"], p["neck"]
        dx, dy = s.neck[0]-s.hip[0], s.neck[1]-s.hip[1]; l = math.hypot(dx, dy); s.up = (dx/l, dy/l); s.l = l
        s.bow, s.hips, s.shoulders = p.get("bow", 0), p.get("hips", 0), p.get("shoulders", 0)
    def torso(s, u, v):
        """bow curves the spine to the front. hips and shoulders tilt their line, above 0 is lower at the front."""
        w = min(max(v, 0), 1); u += s.bow*math.sin(w*math.pi); drop = (u - s.bow*math.sin(w*math.pi))*(s.hips*(1-w) + s.shoulders*w)
        return (s.hip[0]+s.up[0]*v*s.l - s.up[1]*u, s.hip[1]+s.up[1]*v*s.l + s.up[0]*u + drop)

FACE = """
...SSSSSS...
..SSSSSSSS..
..SSSSSSSSS.
.sSBBSSSBBS.
.sSWESSSWES.
.sSSSSSSsSSS
.ssSSSSSsSS.
..sSSSSSSSS.
..ssSSLLLS..
...ssSSlSS..
.....sSSS...
"""

def face(art, at, tilt, skin, dark, brow, eye, lip, liplow, mood="calm"):
    """The front of the head, hung at its middle."""
    f = around(at, tilt); tones = {"S": skin, "s": dark, "B": brow, "W": "#ffffff", "E": eye, "L": lip, "l": liplow}
    rows = FACE.split()
    if mood == "ouch":
        rows[4], rows[8], rows[9] = ".sSEESSSEES.", "..ssSSlllS..", "...ssSlLlS.."
    if mood == "blink": rows[4] = ".sSBBSSSBBS."
    if mood == "grin": rows[8] = "..ssSLWWLS.."
    cells = {(x, y): m for y, r in enumerate(rows) for x, m in enumerate(r) if m != "."}
    # Walk over target pixels, so a tilted face has no holes.
    c, q = math.cos(math.radians(-tilt)), math.sin(math.radians(-tilt))
    for py in range(-10, 11):
        for px in range(-10, 11):
            sx, sy = px*c - py*q, px*q + py*c
            m = cells.get((math.floor(sx + 5.5 + .5), math.floor(sy + 5.0 + .5)))
            if m: art.dot(at[0]+px, at[1]+py, tones[m])

def swoosh(c, r, a0, a1, tones, wide=11):
    """A crescent that is thin where the swing began and wide where it is now."""
    def paint(a):
        def at(t, rr):
            an = math.radians(a0 + (a1-a0)*t); return c[0]+rr*math.cos(an), c[1]+rr*math.sin(an)
        old = a.im; a.im = Image.new("RGBA", (W, H))
        for share, col in ((1, tones[2]), (.62, tones[1]), (.3, tones[0])):
            a.poly([at(i/24, r) for i in range(25)] + [at(i/24, r - wide*share*(i/24)**1.3) for i in range(24, -1, -1)], (col,))
        a.im.alpha_composite(old)
    return paint
