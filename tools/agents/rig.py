"""A body rig for the two agents. Shapes are drawn large, then cut to hard pixels, with light from the front."""
import math
from PIL import Image, ImageChops, ImageDraw

W, H, MX, FY, K = 264, 196, 124, 188, 6

def hexed(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)

def moved(im, dx, dy):
    """Shifts a mask. What leaves one side does not come back at the other."""
    o = Image.new("L", im.size); o.paste(im, (dx, dy)); return o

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
    def __init__(s, turn=None):
        """turn is (degrees, pivot, shift): it moves the whole figure, for flips and falls. size makes places larger."""
        s.im = Image.new("RGBA", (W, H)); s.turn = turn or (0, (0, 0), (0, 0)); s.size = 1
    def tf(s, p):
        p = p[0]*s.size, p[1]*s.size
        g, o, m = s.turn
        if not g: return p[0]+m[0], p[1]+m[1]
        x, y = around(o, g)(p[0]-o[0], p[1]-o[1]); return x+m[0], y+m[1]
    def stamp(s, rows, tones, at, angle, ox, oy):
        """A small picture at any angle. It asks each target pixel for its color, so no holes appear."""
        x0, y0 = s.tf(at); x0, y0 = math.floor(MX+x0+.5), math.floor(FY+y0+.5); g = -math.radians(angle+s.turn[0]); c, q = math.cos(g), math.sin(g)
        r = len(rows)+len(rows[0])
        for py in range(-r, r+1):
            for px in range(-r, r+1):
                u, v = math.floor(px*c-py*q+ox+1e-6), math.floor(px*q+py*c+oy+1e-6)
                if 0 <= v < len(rows) and 0 <= u < len(rows[v]) and rows[v][u] in tones and 0 <= x0+px < W and 0 <= y0+py < H:
                    s.im.putpixel((x0+px, y0+py), hexed(tones[rows[v][u]]))
    def mask(s, paint):
        big = Image.new("L", (W*K, H*K)); d = ImageDraw.Draw(big)
        paint(d, lambda p: tuple((o + v)*K for o, v in zip((MX, FY), s.tf(p))))
        return big.resize((W, H), Image.BOX).point(lambda v: 255 if v >= 118 else 0)
    def lay(s, m, tones, light=1, dark=2):
        """tones: base, light, dark. The back edge is dark, the front edge is lit."""
        base, li, da = (tones + (None, None))[:3]
        s.im.paste(hexed(base), (0, 0), m)
        def edge(dx, dy): return ImageChops.subtract(m, moved(m, dx, dy))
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
        x, y = s.tf((x, y))
        x, y = math.floor(MX+x+.5), math.floor(FY+y+.5)
        if 0 <= x < W and 0 <= y < H: s.im.putpixel((x, y), hexed(c))
    def line(s, a, b, c, w=1, inside=None):
        a, b = s.tf(a), s.tf(b); t = Image.new("L", (W, H)); ImageDraw.Draw(t).line((round(MX+a[0]), round(FY+a[1]), round(MX+b[0]), round(FY+b[1])), 255, w)
        if inside: t = ImageChops.multiply(t, inside)
        s.im.paste(hexed(c), (0, 0), t)
    def outline(s, color):
        a = s.im.getchannel("A"); g = a
        for d in ((1,0),(-1,0),(0,1),(0,-1)): g = ImageChops.lighter(g, moved(a, *d))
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
    tones = {"S": skin, "s": dark, "B": brow, "W": "#ffffff", "E": eye, "L": lip, "l": liplow}
    rows = FACE.split()
    if mood == "ouch":
        rows[4], rows[8], rows[9] = ".sSEESSSEES.", "..ssSSlllS..", "...ssSlLlS.."
    if mood == "blink": rows[4] = ".sSBBSSSBBS."
    if mood == "grin": rows[8] = "..ssSLWWLS.."
    art.stamp(rows, tones, at, tilt, 6.5, 5.5)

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

def burst(c, r, tones, lines=True):
    def paint(a):
        old = a.im; a.im = Image.new("RGBA", (W, H))
        for k, col in zip((1, .68, .4), tones):
            a.poly([(c[0]+(r if i % 2 == 0 else r*.42)*k*math.cos(i*math.pi/8+.2), c[1]+(r if i % 2 == 0 else r*.42)*k*math.sin(i*math.pi/8+.2)) for i in range(16)], (col,))
        if lines:
            for y, l in ((-8, 20), (-2, 28), (5, 16)): a.line((c[0]-14-l, c[1]+y), (c[0]-14, c[1]+y), tones[1])
        a.im.alpha_composite(old)
    return paint

def stars(c, phase, tone="#ffd24a", n=3):
    """Small stars that circle over a dizzy head."""
    def paint(a):
        for i in range(n):
            g = phase + i*math.tau/n; x, y = c[0]+12*math.cos(g), c[1]+3.4*math.sin(g)
            for dx, dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): a.dot(x+dx, y+dy, "#fff6c8" if dx == dy == 0 else tone)
    return paint

def both(*paints):
    def paint(a):
        for p in paints: p(a)
    return paint

def stride(t, reach=13, lift=7):
    """One foot of a walk: back along the floor, then lifted to the front."""
    t %= 1
    if t < .5: x, y, g = reach-4*reach*t, 0, max(0, (t-.34)/.16)*26 - max(0, (.08-t)/.08)*12
    else:
        s = (t-.5)*2; x, y, g = -reach+2*reach*s, -lift*math.sin(math.pi*s), 26*(1-s)-12*s
    return x, y-8.5*math.sin(math.radians(max(g, 0))), g
