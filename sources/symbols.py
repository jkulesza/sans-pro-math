"""Operators, relations, arrows and geometric symbols.

Everything is drawn with y = 0 on the math axis; `build` shifts it up.
D(code, fn, n): n is the number of horizontal strokes stacked vertically. Heavy
weights thin their strokes when n is large so that counters stay open.
"""
import math
from geom import *


class Sym:
    def __init__(s, t, R, E, HL, src, A=330):
        s.t0 = s.t = t          # stroke, measured from the minus sign
        s.R = R                 # half width of plus
        s.E = E                 # distance between the bars of =
        s.HL = HL               # height of <
        s.A = A
        s.src = src             # src(char) -> P with y=0 on the baseline
        s.defs = {}
        s.table()

    def D(s, code, fn, n=2, sb=34, y=None):
        s.defs[code] = (fn, n, sb, s.A if y is None else y)

    def build(s, code):
        fn, n, sb, y = s.defs[code]
        s.t = min(s.t0, 340 / n)
        p = fn()
        s.t = s.t0
        b = p.box
        if 0x2580 <= code <= 0x2593:        # block elements fill a fixed cell
            return p, 600
        return p.sh(sb - b[0], y), b[2] - b[0] + 2 * sb

    # ---- components -------------------------------------------------------
    @property
    def rd(s): return s.t * .5 + 22

    @property
    def gap(s): return max(42, (s.E - s.t0) * .55)

    def bar(s, w=None, y=0):
        w = w or 2 * s.R
        return rect(-w / 2, y - s.t / 2, w / 2, y + s.t / 2)

    def vb(s, h=None, x=0, y=0):
        h = h or 2 * s.R + 24
        return rect(x - s.t / 2, y - h / 2, x + s.t / 2, y + h / 2)

    def dot(s, x=0, y=0, r=None): return ellipse(x, y, r or s.rd)

    def eq(s, w=None, g=None):
        g = g or max(s.E * .8 if s.t < s.t0 else s.E, s.t + 48)
        return s.bar(w, g / 2) | s.bar(w, -g / 2)

    def eqv(s, w=None, g=None):
        g = g or max(s.E * .8, s.t + 50)
        return s.bar(w, g) | s.bar(w) | s.bar(w, -g)

    def plus(s, r=None):
        r = r or s.R
        return s.bar(2 * r) | s.vb(2 * r)

    def times(s, r=None):
        r = (r or s.R) * .84
        return line([(-r, -r), (r, r)], s.t) | line([(-r, r), (r, -r)], s.t)

    def lt(s, w=None, h=None):
        w = w or 2 * s.R
        h = h or s.HL
        tv = s.t * 1.16
        m = (h / 2 - .45 * tv) / w * .95
        xi = w / 2 - (h / 2 - tv - 2) / m
        return poly((w/2, h/2), (-w/2, .45*tv), (-w/2, -.45*tv), (w/2, -h/2),
                    (w/2, tv - h/2), (xi, -2), (xi, 2), (w/2, h/2 - tv))

    def gt(s, w=None, h=None): return s.lt(w, h).fx()
    def wedge(s, w=None, h=None): return s.lt(h or 2*s.R + 100, w or 2*s.R + 60).rot(-90)
    def vee(s, w=None, h=None): return s.wedge(w, h).fy()

    def prec(s, w=None, h=None):
        w = w or 2 * s.R
        h = (h or s.HL + 40) / 2
        q = s.t / 2
        u = pen(f'M {w/2+30} {h-q*.9} C {w/2-.12*w} {h*.42} {-.05*w} {h*.1} {-w/2-20} 0', s.t)
        return (u | u.fy()) & rect(-w/2, -h - 60, w/2, h + 60)

    def succ(s, w=None, h=None): return s.prec(w, h).fx()

    def sub(s, w=None, h=None):
        w = w or 2 * s.R
        h = h or s.HL * 1.24
        r = (h - s.t) / 2
        cx = min(-w / 2 + s.t / 2 + r, w / 2 - 20)
        return ((arc(cx, 0, cx + w/2 - s.t/2, 90, 270, s.t, ry=r))) | \
            rect(cx - .5, r - s.t/2, w/2, r + s.t/2) | rect(cx - .5, -r - s.t/2, w/2, -r + s.t/2)

    def sup(s, w=None, h=None): return s.sub(w, h).fx()
    def cup(s, w=None, h=None): return s.sub(h or 2*s.R + 100, w or 2*s.R + 30).rot(90)
    def cap(s, w=None, h=None): return s.cup(w, h).fy()

    def sqsub(s, w=None, h=None):
        w = w or 2 * s.R
        h = h or s.HL
        x, y, q = w / 2, h / 2 - s.t / 2, s.t / 2
        return line([(x, y), (-x + q, y), (-x + q, -y), (x, -y)], s.t)

    def sqcup(s, w=None, h=None): return s.sqsub(h or 2*s.R + 70, w or 2*s.R + 30).rot(90)

    def inn(s, w=None, h=None):
        w = w or 2 * s.R - 10
        return s.sub(w, h) | rect(-w/2 + s.t/2, -s.t/2, w/2, s.t/2)

    def ni(s, w=None, h=None): return s.inn(w, h).fx()

    def sim(s, w=None, a=None):
        w = (w or 2 * s.R) / 2
        a = a or 46 + .12 * s.t
        x = w - s.t * .28
        return pen(f'M {-x} {-a} C {-x*.74} {a*1.55} {-x*.38} {a*1.35} 0 0 '
                   f'C {x*.38} {-a*1.35} {x*.74} {-a*1.55} {x} {a}', s.t)

    def bsim(s, w=None, a=None): return s.sim(w, a).fx()

    def approx(s, w=None, n=2, g=None):
        g = g or max(s.E * .8, s.t + 62)
        return union(*[s.sim(w).sh(0, (i - (n-1)/2) * g) for i in range(n)])

    def stack(s, *ps, gap=None):
        """Stack shapes top to bottom, centred on the axis."""
        g = s.gap if gap is None else gap
        y, out = 0, P()
        for p in ps:
            b = p.box
            q = p.sh(-(b[0] + b[2]) / 2, y - b[3])
            out = out | q
            y -= b[3] - b[1] + g
        return out.center()

    def row(s, *ps, gap=None):
        g = s.gap if gap is None else gap
        x, out = 0, P()
        for p in ps:
            b = p.box
            out = out | p.sh(x - b[0])
            x += b[2] - b[0] + g
        return out.hcenter()

    def slash(s, h, x=0, y=0, k=.594):
        w, d = s.t * .5, h / 2 * k
        return poly((x - d - w, y - h/2), (x - d + w, y - h/2), (x + d + w, y + h/2), (x + d - w, y + h/2))

    def neg(s, p, extra=60):
        b = p.box
        return p | s.slash(b[3] - b[1] + 2 * extra, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)

    def vneg(s, p):
        """Shallow stroke for vertical bars."""
        r = s.R * .62 + p.w * .25
        return p | line([(-r, -r * .55), (r, r * .55)], s.t)

    def neq(s, w=None): return s.neg(s.eq(w), 42)
    def nbar(s, w=None): return s.neg(s.bar(w), 72)
    def nsim(s, w=None): return s.neg(s.sim(w), 45)
    def napp(s, w=None): return s.neg(s.approx(w), 35)

    def slb(s, w, h, k=1):
        """Slanted bar parallel to the lower arm of lt(w, h)."""
        tv = s.t * 1.12
        d = h / 2 - tv / 2
        return poly((-w/2, tv/2), (-w/2, -tv/2), (w/2, -d - tv/2), (w/2, -d + tv/2))

    def leqs(s, w=None, h=None, m=1, up=None, inside=None):
        """<, with m slanted bars below it."""
        w = w or 2 * s.R
        h = h or s.HL * .92
        p = s.lt(w, h)
        for i in range(m):
            p = p | s.slb(w, h).sh(0, -(i + 1) * (s.t * 1.12 + s.gap * .85))
        if inside:
            p = p | s.dot(w * .3, 0, s.rd * .85)
        if up is not None:
            p = p | s.dot(up * w, h / 2 + s.rd + 14)
        return p.center()

    def eqsl(s, w=None, h=None, m=1, inside=None):
        w = w or 2 * s.R
        h = h or s.HL * .92
        p = s.lt(w, h)
        for i in range(m):
            p = p | s.slb(w, h).fy().sh(0, (i + 1) * (s.t * 1.12 + s.gap * .85))
        if inside:
            p = p | s.dot(w * .3, 0, s.rd * .85)
        return p.center()

    def hollow(s, p, t=None):
        q = Path()
        q.addPath(p.p)
        # heavy weights: never close up a shape that must read as hollow
        t = min(t or s.t, .17 * min(p.w, p.h))
        q.stroke(2 * t, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, 6)
        q.convertConicsToQuads(.1)
        q.simplify(fix_winding=True)
        return P(q) & p

    # circles, boxes, triangles
    def circ(s, r=None): return ring(0, 0, r or s.RC, s.t)

    @property
    def RC(s): return s.R + 72

    def o(s, inner=None, r=None):
        r = r or s.RC
        p = s.circ(r)
        return p if inner is None else p | (inner & ellipse(0, 0, r - s.t / 2))

    def sq(s, r=None):
        r = r or s.R + 45
        return rect(-r, -r, r, r) - rect(-r + s.t, -r + s.t, r - s.t, r - s.t)

    def bx(s, inner, r=None):
        r = r or s.R + 45
        return s.sq(r) | (inner & rect(-r, -r, r, r))

    def trip(s, w=None, h=None):
        """Solid triangle pointing up, centred."""
        w = w or 2 * s.R + 90
        h = h or w * .88
        return poly((-w/2, -h/2), (w/2, -h/2), (0, h/2))

    def tri(s, w=None, h=None): return s.hollow(s.trip(w, h))

    def rtri(s, w=None, h=None):
        """Outline triangle pointing right."""
        return s.hollow(s.trip(h or s.HL + 60, w or 2 * s.R).rot(-90))

    def regular(s, n, r, a=90, inner=None):
        pts = []
        m = n * (2 if inner else 1)
        for i in range(m):
            q = inner if inner and i % 2 else r
            u = math.radians(a + 360 * i / m)
            pts.append((q * math.cos(u), q * math.sin(u)))
        return poly(*pts)

    def star(s, r=None):
        r = r or s.R + 30
        return s.regular(5, r, 90, r * .39)

    def ast(s, r=None, n=6):
        r = r or s.R * .72
        return union(*[line([(0, 0), (0, r)], s.t).rot(360 * i / n) for i in range(n)]) | ellipse(0, 0, s.t * .45)

    def loz(s, w=None, h=None):
        w = w or s.R * 1.35
        h = h or 2 * s.R + 160
        return poly((-w/2, 0), (0, -h/2), (w/2, 0), (0, h/2))

    # ---- arrows -----------------------------------------------------------
    @property
    def HD(s): return 172 + s.t0 * .36

    def chevron(s, x=0, y=0, hd=None, t=None):
        """Open arrowhead with its tip at (x, y), pointing right."""
        hd = hd or s.HD
        t = t or s.t
        a = x - .707 * t
        q = hd * .97 - .35 * t
        return line([(a - q, y + q), (a, y), (a - q, y - q)], t)

    def tipat(s, x, y, ang, hd=None): return s.chevron(0, 0, hd).rot(ang).sh(x, y)

    def _end(s, kind, x, hd):
        """End decoration at x, seen as pointing right -> (shape, retreat, chevron?)."""
        t = s.t
        m = .72 * t
        tr = .72 * hd
        if kind == '': return P(), 0, 0
        if kind == 'c': return s.chevron(x, 0, hd), m, 1
        if kind == 'C': return s.chevron(x, 0, hd) | s.chevron(x - t - hd * .42, 0, hd), m, 1
        if kind in 'ud':
            half = rect(x - 900, -t/2, x + 9, 900)
            c = s.chevron(x + t*.2, 0, hd) & half
            return (c if kind == 'u' else c.fy()), .55 * t, 0
        if kind == 'T':
            q = s.hollow(poly((x, 0), (x - 1.65*hd, hd*.95), (x - 1.65*hd, -hd*.95)))
            return q, 1.65 * hd - t / 2, 0
        if kind == '|': return rect(x - t, -hd*.95, x, hd*.95), t / 2, 0
        if kind.endswith('|') and len(kind) > 1:
            p, r, c = s._end(kind[:-1], x - t, hd)
            return p | rect(x - t, -hd*.95, x, hd*.95), r + t, c
        if kind == '>':
            return line([(x, tr), (x - tr, 0), (x, -tr)], t), tr, 0
        if kind == '>>':
            g = t + 50
            return line([(x, tr), (x - tr, 0), (x, -tr)], t) | line([(x - g, tr), (x - g - tr, 0), (x - g, -tr)], t), tr + g, 0
        if kind == 'o':
            r = hd * .5 + t * .25
            return ring(x - r, 0, r, t), 2 * r - t / 2, 0
        if kind == 'dia':
            r = hd * .6 + t * .2
            return poly((x, 0), (x - r, r), (x - 2*r, 0), (x - r, -r)), 1.5 * r, 0
        if kind in ('hu', 'hd'):
            r = hd * .42 + t * .28
            p = arc(x - r - t/2, r, r, -90, 90, t) | rect(x - r - t/2 - hd*.3, 2*r - t/2, x - r - t/2 + .5, 2*r + t/2)
            return (p if kind == 'hu' else p.fy()), r + t / 2, 0
        if kind == 'round':
            p = pen(f'M {x-hd*1.1} {hd} C {x-hd*.2} {hd} {x-t/2} {hd*.5} {x-t/2} 0 C {x-t/2} {-hd*.5} {x-hd*.2} {-hd} {x-hd*1.1} {-hd}', t)
            return p, t / 2, 2
        raise KeyError(kind)

    def AR(s, r='c', l='', b='-', n=1, L=None, g=None, hd=None, x0=None, x1=None):
        """Horizontal arrow. r, l: end kinds, b: body, n: number of shafts."""
        L = L or s.AW
        x0 = -L / 2 if x0 is None else x0
        x1 = L / 2 if x1 is None else x1
        t = s.t
        # double shafts sit exactly where the bars of "=" sit (the "=" glyph is the
        # filler of \xLeftarrow & co in amsmath/mathtools), other n keep the old spacing
        g = g or (max(s.E, s.t0 + 48) if n == 2 else max(s.E * .70, t * 1.75))
        spread = (n - 1) / 2 * g
        hd = hd or s.HD
        if n > 1:
            hd = max(hd, spread + t * .5 + 95)
        pr, rr, cr = s._end(r, x1, hd)
        pl, rl, cl = s._end(l, -x0, hd)
        out = pr | pl.fx()
        for i in range(n):
            y = (i - (n - 1) / 2) * g
            back = lambda c, rt: rt + (abs(y) if c == 1 else abs(y) * .45 if c == 2 else 0)
            a, z = x0 + back(cl, rl), x1 - back(cr, rr)
            if b == '-':
                out = out | rect(a, y - t/2, z, y + t/2)
            elif b in ('--', '---'):
                k = len(b)
                gp = 55
                ln = (z - a - k * gp) / (k + .45)
                for j in range(k):
                    out = out | rect(a + j * (ln + gp), y - t/2, a + j * (ln + gp) + ln, y + t/2)
                out = out | rect(z - .45 * ln, y - t/2, z, y + t/2)
            elif b == '.':
                k = 5
                q = (z - a) / (2 * k - .5)
                for j in range(k):
                    out = out | rect(a + 2 * j * q, y - t/2, a + (2 * j + 1) * q, y + t/2)
            elif b in ('~', 'z'):
                k = max(2, round((z - a) / 210))
                e = 40 if cr else 0
                e2 = 40 if cl else 0
                w = (z - e - a - e2) / k
                am = 42 + t * .2
                d = f'M {a} {y} L {a+e2} {y}'
                for j in range(k):
                    u = a + e2 + j * w
                    if b == '~':
                        d += f' C {u+w*.18} {y+am*1.5} {u+w*.32} {y+am*1.5} {u+w/2} {y} C {u+w*.68} {y-am*1.5} {u+w*.82} {y-am*1.5} {u+w} {y}'
                    else:
                        d += f' L {u+w/4} {y+am} L {u+w*3/4} {y-am} L {u+w} {y}'
                d += f' L {z} {y}'
                out = out | pen(d, t)
        return out

    @property
    def AW(s): return 760
    @property
    def AH(s): return 780

    def vst(s, p, n=1, x=0):
        """Cross a horizontal arrow with n vertical strokes."""
        h = max(2 * s.HD * .82, 0)
        g = s.t + 52
        for i in range(n):
            p = p | s.vb(h, x + (i - (n-1)/2) * g)
        return p

    def two(s, a, b, g=None):
        g = g or max(a.box[3] - b.box[1], 2 * s.HD * .5 + s.t) * .5 + 40
        g = max(g, (a.h + b.h) / 4 + 22)
        return a.sh(0, g) | b.sh(0, -g)

    # ---- the table --------------------------------------------------------
    def table(s):
        D = s.D
        R = s.R
        W = 2 * R
        HL = s.HL
        hs, hm = HL * .74, HL * .88       # small / medium component heights
        ws = W * .62
        bar, eq, eqv, sim, lt, gt = s.bar, s.eq, s.eqv, s.sim, s.lt, s.gt
        st, neg, dot = s.stack, s.neg, s.dot
        L = lambda f, *a, **k: (lambda: f(*a, **k))
        rots = lambda f, d: (lambda: f().rot(d))
        fx = lambda f: (lambda: f().fx())
        fy = lambda f: (lambda: f().fy())

        # --- plus / minus family
        D(0x2213, lambda: s.src('±').center().rot(180))
        D(0x2212, bar); D(0x2B, s.plus)
        D(0x2214, lambda: s.plus() | dot(0, R + 30 + s.rd))
        D(0x2238, lambda: bar() | dot(0, 130 + s.rd))
        D(0x2A2A, lambda: bar() | dot(0, -130 - s.rd))
        D(0x2A29, lambda: bar() | s.comma().sh(0, 170))
        D(0x2A2B, lambda: bar() | dot(-R*.55, 110 + s.rd) | dot(R*.55, -110 - s.rd))
        D(0x2A2C, lambda: bar() | dot(R*.55, 110 + s.rd) | dot(-R*.55, -110 - s.rd))
        D(0x223A, lambda: bar() | union(*[dot(x*R*.6, y*(110 + s.rd)) for x in (-1, 1) for y in (-1, 1)]))
        D(0x2239, lambda: bar(W*.8, 0) | dot(R*.8 + 90, 110) | dot(R*.8 + 90, -110))
        D(0x2A22, lambda: st(ring(0, 0, 78 + s.t*.4, s.t*.8), s.plus(R*.85), gap=22), 3)
        D(0x2A23, lambda: st(s.wedge(R*1.1, 130), s.plus(R*.85), gap=26), 3)
        D(0x2A24, lambda: st(sim(R*1.3), s.plus(R*.85), gap=34), 3)
        D(0x2A25, lambda: st(s.plus(R*.9), dot(), gap=30))
        D(0x2A26, lambda: st(s.plus(R*.85), sim(R*1.3), gap=34), 3)
        D(0x2A27, lambda: s.plus(R*.9) | s.small('2', .5).sh(R*.62, -R - 110))
        D(0x2A28, lambda: s.plus(R*.9) | s.trip(150, 140).sh(R*.62, -R*.62))
        D(0x29FA, lambda: bar(W*1.5) | s.vb(x=-R*.55) | s.vb(x=R*.55))
        D(0x29FB, lambda: bar(W*1.9) | s.vb(x=-R*.95) | s.vb() | s.vb(x=R*.95), 3)
        D(0x29FE, lambda: s.plus(R*.55)); D(0x29FF, lambda: bar(R*1.1))
        D(0x2A71, lambda: st(eq(), s.plus(R*.75)), 4)
        D(0x2A72, lambda: st(s.plus(R*.75), eq()), 4)

        # --- times family
        D(0x2A2F, s.times)
        D(0x2A30, lambda: st(dot(), s.times(R*.95), gap=20))
        D(0x2A31, lambda: st(s.times(R*.95), bar()), 3)
        D(0x22C7, lambda: s.times() | dot(0, R*.8) | dot(0, -R*.8), 4)
        x_ = R * .84
        D(0x22C9, lambda: s.times() | s.vb(2*x_, -x_), 3)
        D(0x22CA, fx(lambda: s.times() | s.vb(2*x_, -x_)), 3)
        D(0x22CB, lambda: line([(-x_, x_), (x_, -x_)], s.t) | line([(-x_, -x_), (0, 0)], s.t), 3)
        D(0x22CC, fx(lambda: line([(-x_, x_), (x_, -x_)], s.t) | line([(-x_, -x_), (0, 0)], s.t)), 3)
        bow = lambda l=0, r=0: (lambda: s.bowtie(l, r))
        D(0x22C8, bow(), 3); D(0x29D1, bow(1, 0), 3); D(0x29D2, bow(0, 1), 3); D(0x29D3, bow(1, 1), 3)
        D(0x2A1D, lambda: s.bowtie(0, 0, 1.2), 3)
        D(0x29D4, lambda: s.times() | poly((-x_, x_), (0, 0), (-x_, -x_)), 3)
        D(0x29D5, fx(lambda: s.times() | poly((-x_, x_), (0, 0), (-x_, -x_))), 3)
        D(0x2A32, lambda: s.times() | bar(2*x_ + s.t, -x_), 3)
        D(0x2A33, lambda: s.times() | s.ast(R*.7), 3)
        D(0x29D6, lambda: s.bowtie().rot(90), 3); D(0x29D7, lambda: s.bowtie(1, 1).rot(90), 3)
        oj = lambda l, r: (lambda: s.outerjoin(l, r))
        D(0x27D5, oj(1, 0), 3); D(0x27D6, oj(0, 1), 3); D(0x27D7, oj(1, 1), 3)
        D(0x2217, lambda: s.ast()); D(0x22C6, lambda: s.star(R*.62))
        D(0x22C5, lambda: dot(0, 0, s.rd*1.06)); D(0x2219, lambda: dot(0, 0, s.rd*1.06))
        D(0x2218, lambda: ring(0, 0, 105 + s.t*.35, s.t*.9))
        D(0x22C4, lambda: s.hollow(s.regular(4, R*.95))); D(0x2240, lambda: s.sim(W + 60, 78 + s.t*.1).rot(90).fx())
        D(0x223E, lambda: s.sinf(1)); D(0x223F, lambda: s.sinewave())
        D(0x2216, lambda: line([(-R*.62, R*1.25), (R*.62, -R*1.25)], s.t) & rect(-R*2, -R*1.2, R*2, R*1.2))
        D(0x29F5, lambda: line([(-R*.62, R*1.25), (R*.62, -R*1.25)], s.t) & rect(-R*2, -R*1.2, R*2, R*1.2))
        D(0x2215, lambda: line([(R*.62, R*1.25), (-R*.62, -R*1.25)], s.t) & rect(-R*2, -R*1.2, R*2, R*1.2))
        D(0x29F6, lambda: st(bar(R*1.2), line([(R*.62, R*1.25), (-R*.62, -R*1.25)], s.t) & rect(-R*2, -R, R*2, R)))
        D(0x29F7, lambda: line([(-R*.62, R*1.25), (R*.62, -R*1.25)], s.t) & rect(-R*2, -R*1.2, R*2, R*1.2) | bar(R*1.1))
        D(0x2236, lambda: dot(0, 130) | dot(0, -130)); D(0x2237, lambda: union(*[dot(x, y) for x in (-95, 95) for y in (-130, 130)]))
        D(0x2982, lambda: ring(0, 150, 85 + s.t*.3, s.t*.8) | ring(0, -150, 85 + s.t*.3, s.t*.8))
        D(0x2AF6, lambda: union(*[dot(0, y) for y in (-210, 0, 210)]))
        D(0x2999, lambda: union(*[dot(0, y) for y in (-315, -105, 105, 315)]))
        h_ = R * .72
        D(0x2234, lambda: dot(0, h_*.8) | dot(-h_, -h_*.8) | dot(h_, -h_*.8))
        D(0x2235, fy(lambda: dot(0, h_*.8) | dot(-h_, -h_*.8) | dot(h_, -h_*.8)))
        D(0x22EE, lambda: union(*[dot(0, y) for y in (-280, 0, 280)])); D(0x22EF, lambda: union(*[dot(y, 0) for y in (-280, 0, 280)]))
        D(0x22F0, lambda: union(*[dot(y, y*.8) for y in (-280, 0, 280)])); D(0x22F1, lambda: union(*[dot(y, -y*.8) for y in (-280, 0, 280)]))
        D(0x2025, lambda: dot(-105, s.rd) | dot(105, s.rd), y=0)

        # --- equalities
        D(0x3D, eq); D(0x2261, eqv, 3); D(0x2263, lambda: union(*[bar(None, y*max(s.E*.72, s.t + 48)) for y in (-1.5, -.5, .5, 1.5)]), 4)
        D(0x2260, lambda: neg(eq(), 120)); D(0x2262, lambda: neg(eqv(), 95), 3)
        D(0x223C, sim); D(0x223D, s.bsim); D(0x2248, s.approx, 3); D(0x224B, L(s.approx, None, 3), 4)
        D(0x2241, lambda: neg(sim(), 150)); D(0x2249, lambda: neg(s.approx(), 100), 3)
        D(0x2242, lambda: st(bar(), sim())); D(0x2243, lambda: st(sim(), bar())); D(0x22CD, lambda: st(s.bsim(), bar()))
        D(0x2244, lambda: neg(st(sim(), bar()))); D(0x2245, lambda: st(sim(), eq()), 4); D(0x224C, lambda: st(s.bsim(), eq()), 4)
        D(0x2246, lambda: st(sim(), s.neq()), 4); D(0x2247, lambda: neg(st(sim(), eq())), 4)
        D(0x224A, lambda: st(s.approx(), bar()), 4)
        asy = lambda: st(s.bow_(1), s.bow_(-1), gap=s.gap*.8)
        D(0x224D, asy); D(0x226D, lambda: neg(asy()))
        D(0x224E, lambda: s.bump(1) | s.bump(-1)); D(0x224F, lambda: s.bump(1) | bar(None, -s.E*.5)); D(0x2AAE, lambda: st(s.bump(1), eq()), 4)
        dy = lambda: s.E/2 + s.t/2 + s.rd + 34
        D(0x2250, lambda: eq() | dot(0, dy())); D(0x2A66, lambda: eq() | dot(0, -dy())); D(0x2251, lambda: eq() | dot(0, dy()) | dot(0, -dy()))
        D(0x2252, lambda: eq() | dot(-R*.7, dy()) | dot(R*.7, -dy())); D(0x2253, lambda: eq() | dot(R*.7, dy()) | dot(-R*.7, -dy()))
        D(0x2A77, lambda: eq() | union(*[dot(x*R*.5, y*dy()) for x in (-1, 1) for y in (-1, 1)]))
        D(0x2A67, lambda: st(dot(), eqv()), 4); D(0x2A6D, lambda: st(dot(), sim(), eq()), 5)
        D(0x2A78, lambda: st(union(*[dot(x*R*.52, 0, s.rd*.8) for x in (-1.5, -.5, .5, 1.5)]), eqv()), 4)
        col = lambda x, g=None: dot(x, s.E/2, s.rd) | dot(x, -s.E/2, s.rd)
        D(0x2254, lambda: eq().sh(R + 60 + 2*s.rd) | col(s.rd)); D(0x2255, fx(lambda: eq().sh(R + 60 + 2*s.rd) | col(s.rd)))
        D(0x2A74, lambda: eq().sh(R + 120 + 4*s.rd) | col(s.rd) | col(3*s.rd + 50))
        D(0x29F4, lambda: s.AR().sh(s.AW/2 + 60 + 2*s.rd) | col(s.rd))
        D(0x2256, lambda: eq() | (ring(0, 0, s.E/2 + s.t*.1, s.t*.75)))
        D(0x2257, lambda: st(ring(0, 0, 95 + s.t*.25, s.t*.8), eq(), gap=30))
        top = lambda f, n=3: (lambda: st(f(), eq(), gap=max(34, s.gap*.6)))
        D(0x2258, top(lambda: arc(0, 0, R*.8, 25, 155, s.t, ry=R*.55)), 3)
        D(0x2259, top(lambda: s.wedge(R*1.1, 190)), 4); D(0x225A, top(lambda: s.vee(R*1.1, 190)), 4)
        D(0x225B, top(lambda: s.star(125))); D(0x225C, top(lambda: s.tri(260, 220)), 4)
        D(0x225D, top(lambda: s.small('def', .5))); D(0x225E, top(lambda: s.small('m', .55))); D(0x225F, top(lambda: s.small('?', .5)))
        D(0x2A6E, top(lambda: s.ast(110)), 4); D(0x2A6F, lambda: st(s.wedge(R*1.1, 130), s.approx(), gap=34), 4)
        D(0x2A70, lambda: st(s.approx(), eq()), 5); D(0x2A73, lambda: st(eq(), sim()), 4)
        D(0x2A6A, lambda: st(dot(), sim())); D(0x2A6B, lambda: sim() | dot(R*.6, 150) | dot(-R*.6, -150)); D(0x2A6C, lambda: st(sim(), bar(), sim(), gap=s.gap*.8), 4)
        D(0x2A75, lambda: s.row(eq(W*.85), eq(W*.85), gap=60)); D(0x2A76, lambda: s.row(eq(W*.85), eq(W*.85), eq(W*.85), gap=60))
        D(0x22D5, lambda: eq() | line([(-R*.3 - 70, -R*1.1), (R*.3 - 70, R*1.1)], s.t*.9) | line([(-R*.3 + 70, -R*1.1), (R*.3 + 70, R*1.1)], s.t*.9), 3)
        psl = lambda b: (lambda: b() | s.slash(b().h + 170, -48 - s.t*.35, k=.35) | s.slash(b().h + 170, 48 + s.t*.35, k=.35))
        D(0x29E3, psl(eq), 3); D(0x29E4, psl(lambda: st(sim(), eq())), 5); D(0x29E5, psl(eqv), 4)
        D(0x2A68, lambda: eqv() | s.vb(W*1.3, -s.t*.5 - 38) | s.vb(W*1.3, s.t*.5 + 38), 4); D(0x2A69, lambda: eqv() | s.vb(W*1.3, -s.t - 52) | s.vb(W*1.3) | s.vb(W*1.3, s.t + 52), 5)
        D(0x29E6, lambda: s.row(s.vb(W*1.1), eqv(W*.9, s.E*.72), s.vb(W*1.1), gap=-1), 5)
        D(0x29E7, lambda: bar() | bar(None, 0) | s.vb(W*1.2, -45 - s.t/2) | s.vb(W*1.2, 45 + s.t/2), 3)
        D(0x223B, lambda: sim() | dot(0, 165) | dot(0, -165)); D(0x221D, lambda: s.propto())
        D(0x2050, lambda: st(s.bow_(-1), s.bow_(1), gap=40)); D(0x2040, lambda: s.bow_(-1), y=-140)

        # --- order relations
        for f, a, b in ((lt, gt, 0), (gt, lt, 1)):
            q = lambda x, b=b: x + b
            D(q(0x3C) + b, f) if b == 0 else D(0x3E, f)
            D(q(0x2264), lambda f=f: st(f(), bar(), gap=s.gap*.55), 3)
            D(q(0x2266), lambda f=f: st(f(h=hm), eq(), gap=s.gap*.6), 4)
            D(q(0x2268), lambda f=f: st(f(h=hm), s.neq(), gap=s.gap*.3), 4)
            D(q(0x226E), lambda f=f: neg(f(), 40)); D(q(0x2270), lambda f=f: neg(st(f(), bar(), gap=s.gap*.55), 25), 3)
            D(q(0x2272), lambda f=f: st(f(h=hm), sim()), 3); D(q(0x2274), lambda f=f: neg(st(f(h=hm), sim()), 25), 3)
            D(q(0x2276), lambda f=f, a=a: st(f(h=hs), a(h=hs), gap=s.gap*.45), 4)
            D(q(0x2278), lambda f=f, a=a: neg(st(f(h=hs), a(h=hs), gap=s.gap*.45), 20), 4)
            D(q(0x22D6), lambda f=f, b=b: f() | dot((1 - 2*b) * R*.55, 0, s.rd*.9))
            D(q(0x22DA), lambda f=f, a=a: st(f(h=hs), bar(), a(h=hs), gap=s.gap*.5), 6)
            D(q(0x22DC), lambda f=f: st(bar(), f(), gap=s.gap*.55), 3)
            D(q(0x22E6), lambda f=f: st(f(h=hm), s.nsim(), gap=s.gap*.4), 3)
            D(0x2A79 + b, lambda f=f, b=b: f() | ring((1 - 2*b)*R*.5, 0, 62 + s.t*.35, s.t*.7), 3)
            D(0x2A7B + b, lambda f=f: st(s.small('?', .5), f(), gap=20))
            m = lambda p, b=b: p.fx() if b else p
            D(0x2A7D + b, lambda m=m: m(s.leqs()), 3); D(0x2A7F + b, lambda m=m: m(s.leqs(inside=1)), 3)
            D(0x2A81 + b, lambda m=m: m(s.leqs(up=0)), 4); D(0x2A83 + b, lambda m=m: m(s.leqs(up=.42)), 4)
            D(0x2AF9 + b, lambda m=m: m(s.leqs(m=2)), 4)
            D(0x2A85 + b, lambda f=f: st(f(h=hm), s.approx(), gap=s.gap*.7), 5); D(0x2A87 + b, lambda f=f: st(f(h=hm), s.nbar(), gap=s.gap*.1), 3)
            D(0x2A89 + b, lambda f=f: st(f(h=hm), s.napp(), gap=s.gap*.4), 5)
            D(0x2A8B + b, lambda f=f, a=a: st(f(h=hs), eq(), a(h=hs), gap=s.gap*.5), 7)
            D(0x2A8D + b, lambda f=f: st(f(h=hm), sim(), bar(), gap=s.gap*.7), 5)
            D(0x2A8F + b, lambda f=f, a=a: st(f(h=hs), sim(), a(h=hs), gap=s.gap*.6), 6)
            D(0x2A91 + b, lambda f=f, a=a: st(f(h=hs), a(h=hs), eq(), gap=s.gap*.5), 7)
            D(0x2A93 + b, lambda m=m: m(st(s.leqs(h=hs*.9), s.eqsl(h=hs*.9).rot(180).fy().fy(), gap=s.gap*.5)), 7)
            D(0x2A95 + b, lambda m=m: m(s.eqsl()), 3); D(0x2A97 + b, lambda m=m: m(s.eqsl(inside=1)), 3)
            D(0x2A99 + b, lambda f=f: st(eq(), f(h=hm), gap=s.gap*.6), 4); D(0x2A9B + b, lambda m=m: m(s.eqsl(m=2)), 4)
            D(0x2A9D + b, lambda f=f: st(sim(), f(h=hm), gap=s.gap*.7), 3); D(0x2A9F + b, lambda f=f: st(sim(), f(h=hm), eq(), gap=s.gap*.55), 6)
            nest = lambda f, k, g, m: (lambda: union(*[m(s.lt(W, HL).sh(g()*i)) for i in range(k)]).hcenter())
            g1 = lambda: s.t*2.1 + 105
            D(q(0x226A), nest(f, 2, g1, m)); D(q(0x22D8), nest(f, 3, g1, m)); D(0x2AA1 + b, lambda m=m: m(lt(W*1.15, HL*1.15) | s.lt(W*.62, HL*.62).sh(W*.265)), 4)
            D(0x2AF7 + b, lambda m=m: m(lt(W*1.5, HL*1.5) | lt(W*1.0, HL*1.0).sh(W*.25) | lt(W*.5, HL*.5).sh(W*.5)), 6)
            D(0x2AA6 + b, lambda m=m: m(s.ltcc()), 3); D(0x2AA8 + b, lambda m=m: m(s.ltcc(1)), 4)
            D(0x2AAA + b, lambda m=m: m(lt(W, HL*.9) & rect(-R, -HL, R*.62, HL) | rect(R*.62 - s.t, -HL*.45, R*.62, HL*.45)), 3)
            D(0x2AAC + b, lambda m=m: m(st(lt(W, HL*.9) & rect(-R, -HL, R*.62, HL) | rect(R*.62 - s.t, -HL*.45, R*.62, HL*.45), bar(R*1.62))), 4)
            # curly
            c, e = (s.prec, s.succ) if b == 0 else (s.succ, s.prec)
            hc = HL * .9
            D(q(0x227A), c); D(q(0x227C), lambda m=m: m(s.precceq()), 3); D(q(0x227E), lambda c=c: st(c(h=hc), sim(), gap=s.gap*.7), 3)
            D(q(0x2280), lambda c=c: neg(c(), 25)); D(q(0x22DE), lambda m=m: m(s.precceq().fy()), 3)
            D(q(0x22E0), lambda m=m: neg(m(s.precceq()), 25), 3); D(q(0x22E8), lambda c=c: st(c(h=hc), s.nsim(), gap=s.gap*.4), 3)
            D(0x2AAF + b, lambda c=c: st(c(h=hc), bar(), gap=s.gap*.7), 3); D(0x2AB1 + b, lambda c=c: st(c(h=hc), s.nbar(), gap=s.gap*.1), 3)
            D(0x2AB3 + b, lambda c=c: st(c(h=hc), eq(), gap=s.gap*.7), 4); D(0x2AB5 + b, lambda c=c: st(c(h=hc), s.neq(), gap=s.gap*.4), 4)
            D(0x2AB7 + b, lambda c=c: st(c(h=hc), s.approx(), gap=s.gap*.7), 5); D(0x2AB9 + b, lambda c=c: st(c(h=hc), s.napp(), gap=s.gap*.4), 5)
            D(0x2ABB + b, lambda c=c, b=b: (c().sh(-95) | c().sh(95)).hcenter(), 3)
            D(q(0x22B0), lambda c=c, b=b: s.stretchtri(c(h=HL), b), 3)
            # sets
            u, v = (s.sub, s.sup) if b == 0 else (s.sup, s.sub)
            D(q(0x2282), u); D(q(0x2284), lambda u=u: neg(u())); D(q(0x2286), lambda u=u: st(u(h=hm), bar()), 3)
            D(q(0x2288), lambda u=u: neg(st(u(h=hm), bar()), 35), 3); D(q(0x228A), lambda u=u: st(u(h=hm), s.nbar(), gap=s.gap*.2), 3)
            D(q(0x22D0), lambda m=m: m(s.sub(W*1.1, HL*1.15) | s.sub(W*.8, max(HL*1.15 - 2*s.t - 110, 1.6*s.t + 60)).sh(W*.15)), 4)
            D(0x2AC5 + b, lambda u=u: st(u(h=hm), eq()), 4); D(0x2ACB + b, lambda u=u: st(u(h=hm), s.neq(), gap=s.gap*.5), 4)
            D(0x2AC7 + b, lambda u=u: st(u(h=hm), sim()), 3); D(0x2AC9 + b, lambda u=u: st(u(h=hm), s.approx()), 5)
            D(0x2ABD + b, lambda u=u, b=b: u() | dot((1 - 2*b)*R*.15)); D(0x2ABF + b, lambda u=u: st(u(h=hm), s.plus(R*.55), gap=s.gap*.7), 4)
            D(0x2AC1 + b, lambda u=u: st(u(h=hm), s.times(R*.6), gap=s.gap*.7), 4); D(0x2AC3 + b, lambda u=u: st(dot(), u(h=hm), bar(), gap=s.gap*.7), 4)
            clo = lambda h, m=m: m(s.sub(W, h) | rect(R - s.t, -h/2, R, h/2))
            D(0x2ACF + b, lambda clo=clo: clo(HL)); D(0x2AD1 + b, lambda clo=clo: st(clo(hm), bar()), 3)
            D(0x2AD3 + b, lambda u=u, v=v: st(u(h=hs), v(h=hs), gap=s.gap*.7), 4); D(0x2AD5 + b, lambda u=u: st(u(h=hs), u(h=hs), gap=s.gap*.7), 4)
            D(0x27C3 + b, lambda u=u, b=b: u() | ring((1 - 2*b)*R*.2, 0, 60 + s.t*.35, s.t*.7), 3)
            sq = (lambda w=None, h=None: s.sqsub(w, h)) if b == 0 else (lambda w=None, h=None: s.sqsub(w, h).fx())
            D(q(0x228F), sq); D(q(0x2291), lambda sq=sq: st(sq(None, hm), bar()), 3); D(q(0x22E2), lambda sq=sq: neg(st(sq(None, hm), bar()), 35), 3)
            D(q(0x22E4), lambda sq=sq: st(sq(None, hm), s.nbar(), gap=s.gap*.2), 3); D(0x2ACD + b, lambda m=m: m(s.sqsub(W*1.3, HL)))
            # triangles
            tr = lambda m=m, h=None: m(s.rtri(h=h).fx())
            D(q(0x22B2), tr, 3); D(q(0x22B4), lambda tr=tr: st(tr(h=HL*.95), bar(), gap=s.gap*.7), 4)
            D(q(0x22EA), lambda tr=tr: neg(tr(), 30), 3); D(q(0x22EC), lambda tr=tr: neg(st(tr(h=HL*.95), bar(), gap=s.gap*.7), 25), 4)
        D(0x2265, lambda: st(gt(), bar(), gap=s.gap*.55), 3)
        D(0x226C, lambda: s.between(), 3); D(0x2AA3, lambda: st(lt(W, HL) | lt(W*.55, HL*.52).sh(W*.24), bar()), 5)
        D(0x2AA4, lambda: gt().sh(-R*.4) | lt().sh(R*.4)); D(0x2AA5, lambda: s.row(gt(W*.8), lt(W*.8), gap=0))
        D(0x2AD7, lambda: s.row(s.sup(W*.85), s.sub(W*.85), gap=55)); D(0x2AD8, lambda: s.sup(W*.85).sh(-W*.5) | s.sub(W*.85).sh(W*.5) | bar(W*.3))
        D(0x27C8, lambda: s.row(line([(-90, 230), (90, -230)], s.t), s.sub(W*.85), gap=25)); D(0x27C9, lambda: s.row(s.sup(W*.85), line([(90, 230), (-90, -230)], s.t), gap=25))
        # membership
        i2 = W - 10
        for b in (0, 1):
            m = lambda p, b=b: p.fx() if b else p
            D(0x2208 if b == 0 else 0x220B, lambda m=m: m(s.inn()), 3); D(0x2209 if b == 0 else 0x220C, lambda m=m: m((s.inn())) | s.slash(HL*1.24 + 130), 3)
            D(0x220A if b == 0 else 0x220D, lambda m=m: m(s.inn(W*.72, HL*.78)), 3.6)
            lng = lambda: rect(R*.5, -s.t/2, R*1.55, s.t/2)
            tick = lambda h, x: rect(x - s.t, -h/2, x, h/2)
            D(0x22F2 if b == 0 else 0x22FA, lambda m=m: m(s.inn() | lng()), 3)
            D(0x22F3 if b == 0 else 0x22FB, lambda m=m: m(s.inn() | rect(R*.5, -s.t/2, R*1.4, s.t/2) | tick(HL*.6, R*1.4)), 3)
            D(0x22F4 if b == 0 else 0x22FC, lambda m=m: m(s.inn(W*.72, HL*.78) | tick(HL*.42, R*.72)), 4)
            D(0x22F6 if b == 0 else 0x22FD, lambda m=m: st(bar(), m(s.inn())), 4); D(0x22F7 if b == 0 else 0x22FE, lambda m=m: st(bar(W*.72), m(s.inn(W*.72, HL*.78))), 5)
        D(0x22F5, lambda: st(dot(), s.inn()), 3); D(0x22F8, lambda: st(s.inn(), bar()), 4)
        D(0x22F9, lambda: s.sub(i2) | eq(i2*.92, s.E*.62).sh(i2*.04) & rect(-R, -R, R, R), 5); D(0x22FF, lambda: s.sqsub(i2) | bar(i2) | rect(-R - 90, HL/2 - s.t, 0, HL/2), 4)
        D(0x27D2, lambda: s.inn().rot(90), 3); D(0x2AD9, lambda: s.inn().rot(-90), 3)
        D(0x22D4, lambda: s.cup() | s.vb(R*2.5, y=R*.25), 3); D(0x2ADA, lambda: s.cup() | s.vb(R*2.6, y=R*.3) | bar(R*1.1, R*1.6), 3); D(0x2ADB, lambda: s.cap() | s.vb(R*3), 3)
        D(0x2ADC, lambda: s.sub(W, HL).rot(90) | s.vb(W*1.35, 0) | s.slash(W*1.5), 3); D(0x2ADD, lambda: s.sub(W, HL).rot(90) | s.vb(W*1.35, 0), 3)

        # --- and/or, cup/cap
        wd, ve, cu, ca = s.wedge, s.vee, s.cup, s.cap
        D(0x2227, wd); D(0x2228, ve); D(0x2229, ca); D(0x222A, cu)
        D(0x22BC, lambda: st(bar(), wd()), 3); D(0x22BD, lambda: st(bar(), ve()), 3); D(0x22BB, lambda: st(ve(), bar()), 3)
        D(0x2305, lambda: st(bar(), wd()), 3); D(0x2306, lambda: st(eq(), wd()), 4)
        D(0x2A5E, lambda: st(eq(), wd()), 4); D(0x2A5F, lambda: st(wd(), bar()), 3); D(0x2A60, lambda: st(wd(), eq()), 4)
        D(0x2A61, lambda: st(ve(W*.75, 320), bar(W*.75)), 3); D(0x2A62, lambda: st(eq(), ve()), 4); D(0x2A63, lambda: st(ve(), eq()), 4)
        D(0x27D1, lambda: wd() | dot(0, -R*.62)); D(0x27C7, lambda: ve() | dot(0, R*.62)); D(0x2A51, lambda: st(dot(), wd(), gap=30)); D(0x2A52, lambda: st(dot(), ve(), gap=30))
        D(0x2A53, lambda: wd(W*1.25, W*1.1) | wd(W*.62, W*.55).sh(0, -W*.275), 3); D(0x2A54, fy(lambda: wd(W*1.25, W*1.1) | wd(W*.62, W*.55).sh(0, -W*.275)), 3)
        D(0x2A55, lambda: wd().sh(-R*.45) | wd().sh(R*.45), 3); D(0x2A56, lambda: ve().sh(-R*.45) | ve().sh(R*.45), 3)
        D(0x2A57, lambda: ve(W, W*1.1).slant(16)); D(0x2A58, lambda: wd(W, W*1.1).slant(16)); D(0x2A59, lambda: wd() | ve(), 3)
        D(0x2A5A, lambda: wd() | s.vb(W*.95, y=-15), 3); D(0x2A5B, lambda: ve() | s.vb(W*.95, y=15), 3); D(0x2A5C, lambda: wd() | bar(W*1.1, -40), 3); D(0x2A5D, lambda: ve() | bar(W*1.1, 40), 3)
        D(0x22CF, lambda: s.curly()); D(0x22CE, fy(lambda: s.curly()))
        D(0x228D, lambda: cu() | dot(0, 40)); D(0x228E, lambda: cu() | s.plus(R*.5).sh(0, 45), 4); D(0x228C, lambda: cu() | s.AR(L=R*1.25, hd=R*.42).fx().sh(0, 60), 4)
        D(0x2A40, lambda: ca() | dot(0, -40)); D(0x2A41, lambda: cu() | bar(R*.9, 50), 3); D(0x2A42, lambda: st(bar(W*.95), cu()), 3); D(0x2A43, lambda: st(bar(W*.95), ca()), 3)
        D(0x2A44, lambda: ca(W*1.1, W*1.1) | wd(W*.55, W*.62).sh(0, -W*.22), 4); D(0x2A45, fy(lambda: ca(W*1.1, W*1.1) | wd(W*.55, W*.62).sh(0, -W*.22)), 4)
        cs = lambda f: f(W*.85, 270)
        D(0x2A46, lambda: st(cs(cu), cs(ca)), 3); D(0x2A47, lambda: st(cs(ca), cs(cu), gap=s.gap*1.1), 3)
        D(0x2A48, lambda: st(cs(cu), bar(), cs(ca), gap=s.gap*.7), 4); D(0x2A49, lambda: st(cs(ca), bar(), cs(cu), gap=s.gap*.7), 4)
        D(0x2A4A, lambda: cu(W*.8).sh(-W*.4 + s.t/2) | cu(W*.8).sh(W*.4 - s.t/2), 3); D(0x2A4B, lambda: ca(W*.8).sh(-W*.4 + s.t/2) | ca(W*.8).sh(W*.4 - s.t/2), 3)
        D(0x2A4C, lambda: cu() | bar(W*1.15, R + 50 - s.t/2), 3); D(0x2A4D, lambda: ca() | bar(W*1.15, -R - 50 + s.t/2), 3); D(0x2A50, lambda: cu() | bar(W*1.15, R + 50 - s.t/2) | s.ast(R*.5).sh(0, 10), 4.5)
        D(0x22D3, lambda: cu(W*1.15, W*1.1) | cu(max(W*1.15 - 2*s.t - 110, 1.6*s.t + 60), W*.85).sh(0, W*.125), 4); D(0x22D2, fy(lambda: cu(W*1.15, W*1.1) | cu(max(W*1.15 - 2*s.t - 110, 1.6*s.t + 60), W*.85).sh(0, W*.125)), 4)
        D(0x2294, s.sqcup); D(0x2293, fy(s.sqcup))
        dsq = lambda: s.sqcup(W*1.15, W*1.05) | s.sqcup(max(W*1.15 - 2*s.t - 110, 1.6*s.t + 60), W*.8).sh(0, W*.125)
        D(0x2A4F, dsq, 4); D(0x2A4E, fy(dsq), 4)
        D(0x2A3F, lambda: (s.amalg())); D(0x29E2, lambda: s.sqcup(W*1.2, W*.75) | s.vb(W*.75), 3)
        D(0x27C5, lambda: s.bag(), y=278); D(0x27C6, fx(lambda: s.bag()), y=278)

        # --- circled / boxed
        o, bx = s.o, s.bx
        far = 3 * R
        dg = lambda: line([(-far, -far), (far, far)], s.t)
        rc = lambda: s.RC
        ops = {0x2295: lambda: s.plus(far), 0x2296: lambda: bar(far*2), 0x2297: lambda: s.times(far), 0x2298: dg, 0x2299: lambda: dot(0, 0, s.rd*1.15),
               0x229A: lambda: ring(0, 0, 70 + s.t*.6, s.t*.9), 0x229B: lambda: s.ast(R*.62), 0x229C: lambda: eq(W*.95, max(s.E*.72, s.t + 55)), 0x229D: lambda: bar(W*.8),
               0x29B6: lambda: s.vb(far*2), 0x29B7: lambda: s.vb(far*2, -R*.4) | s.vb(far*2, R*.4), 0x29B8: fx(dg), 0x29B9: lambda: s.vb(far, y=far/2 - 70) | bar(W*1.0, -70),
               0x29BA: lambda: bar(far*2) | s.vb(far, y=far/2), 0x29BC: lambda: line([(-R*.62, R*.62), (R*.62, -R*.62)], s.t) | dot(R*.42, R*.42, s.rd*.8) | dot(-R*.42, -R*.42, s.rd*.8),
               0x29BE: lambda: ring(0, 0, 78 + s.t*.5, s.t), 0x29BF: lambda: dot(0, 0, R*.5), 0x2A38: lambda: bar(W*.85) | dot(0, R*.62, s.rd*.85) | dot(0, -R*.62, s.rd*.85),
               0x29C0: lambda: lt(W*.8, HL*.8).sh(-25), 0x29C1: lambda: gt(W*.8, HL*.8).sh(25)}
        for k, f in ops.items():
            D(k, lambda f=f: o(f()), 5 if k == 0x2A38 else 4 if k in (0x229C, 0x29C0, 0x29C1) else 3.4)
        D(0x29BB, lambda: s.circ() | line([(-R*1.15, -R*1.15), (R*1.15, R*1.15)], s.t) | line([(-R*1.15, R*1.15), (R*1.15, -R*1.15)], s.t), 3.4)
        D(0x29B5, lambda: s.circ() | bar(2*s.RC + 190), 3.4); D(0x2A36, lambda: st(wd(R*1.3, 130), o(s.times(far)), gap=20), 4)
        D(0x2A37, lambda: o(s.circ(s.RC - s.t - 38) | (s.times(far) & ellipse(0, 0, s.RC - s.t - 45))), 5)
        D(0x29BD, lambda: s.circ() | s.AR(L=2*s.RC + 230).rot(90), 3.4)
        half = lambda f: o(f()) & rect(-900, -900, R*.32, 900) | f() & rect(-R, -R, R*1.0, R)
        D(0x2A2D, lambda: (s.circ() & rect(-900, -900, 0, 900)) | s.plus(R*.75), 3.4); D(0x2A2E, fx(lambda: (s.circ() & rect(-900, -900, 0, 900)) | s.plus(R*.75)), 3.4)
        D(0x2A34, lambda: (s.circ() & rect(-900, -900, 0, 900)) | s.times(R*.75), 3.4); D(0x2A35, fx(lambda: (s.circ() & rect(-900, -900, 0, 900)) | s.times(R*.75)), 3.4)
        D(0x29C2, lambda: s.circ() | ring(s.RC + 70 + s.t*.1, 0, 85 + s.t*.3, s.t*.9), 3.4); D(0x29C3, lambda: s.circ() | rect(s.RC - s.t/2, s.E*.35 - s.t/2, s.RC + 220, s.E*.35 + s.t/2) | rect(s.RC - s.t/2, -s.E*.35 - s.t/2, s.RC + 220, -s.E*.35 + s.t/2), 4)
        bops = {0x229E: lambda: s.plus(far), 0x229F: lambda: bar(2*far), 0x22A0: lambda: s.times(far), 0x22A1: lambda: dot(0, 0, s.rd*1.15), 0x29C4: dg, 0x29C5: fx(dg),
                0x29C6: lambda: s.ast(R*.62), 0x29C7: lambda: ring(0, 0, 78 + s.t*.5, s.t), 0x29C8: lambda: s.sq(75 + s.t*.6), 0x25EB: lambda: s.vb(2*far),
                0x25A3: lambda: rect(-R*.55, -R*.55, R*.55, R*.55), 0x2353: lambda: wd(W*.75, W*.7), 0x2370: lambda: s.small('?', .62).center()}
        for k, f in bops.items():
            D(k, lambda f=f: bx(f()), 3.4 if k not in (0x2353, 0x29C8) else 4)
        D(0x29C9, lambda: s.sq(R*.85).sh(-R*.35, R*.35) | s.sq(R*.85).sh(R*.35, -R*.35), 4)

        # --- tacks
        TH = W + 90
        vd = lambda L_=1, H_=1, hh=None: s.turn(L_, H_, hh)
        D(0x22A2, lambda: vd()); D(0x22A3, fx(lambda: vd())); D(0x22A4, lambda: vd().rot(-90)); D(0x22A5, lambda: vd().rot(90)); D(0x27C2, lambda: vd().rot(90))
        D(0x22A6, lambda: s.turn(1, 1, None, .62)); D(0x22A7, lambda: s.turn(1, 2, None, .62), 3); D(0x22A8, lambda: vd(1, 2), 3); D(0x22A9, lambda: vd(2, 1)); D(0x22AA, lambda: vd(3, 1), 3); D(0x22AB, lambda: vd(2, 2), 3)
        D(0x22AC, lambda: s.neg(vd(), 0)); D(0x22AD, lambda: s.neg(vd(1, 2), 0), 3); D(0x22AE, lambda: s.neg(vd(2, 1), 0)); D(0x22AF, lambda: s.neg(vd(2, 2), 0), 3)
        D(0x2AE2, lambda: vd(1, 3), 4); D(0x2AE3, fx(lambda: vd(2, 1))); D(0x2AE4, fx(lambda: vd(1, 2)), 3); D(0x2AE5, fx(lambda: vd(2, 2)), 3)
        D(0x2AE6, lambda: vd(2, 1) | bar(W + 200)); D(0x2ADE, lambda: s.turn(1, 1, None, .6).fx()); D(0x2ADF, lambda: s.turn(1, 1, W*.75, .75).rot(-90)); D(0x2AE0, lambda: s.turn(1, 1, W*.75, .75).rot(90))
        D(0x2AE1, lambda: vd().rot(90) | s.small('s', .55).sh(R*.62, 20).sh(0, 0)); D(0x27D8, lambda: s.turn(1, 1, W*1.4, 1.5).rot(90)); D(0x27D9, lambda: s.turn(1, 1, W*1.4, 1.5).rot(-90))
        D(0x2AE7, lambda: st(bar(), s.turn(1, 1, W, .8).rot(-90)), 3); D(0x2AE8, lambda: st(s.turn(1, 1, W, .8).rot(90), bar()), 3); D(0x2AE9, lambda: st(s.turn(1, 1, W, .55).rot(90), s.turn(1, 1, W, .55).rot(-90)), 3)
        dt = lambda: bar(None, R) | s.vb(W, -s.t/2 - 35) | s.vb(W, s.t/2 + 35)
        D(0x2AEA, dt, 3); D(0x2AEB, fy(dt), 3); D(0x27DA, lambda: s.vb(TH) | eq(W*1.7), 3); D(0x27DB, lambda: s.vb(TH) | bar(W*1.7)); D(0x27DD, lambda: s.turn(1, 1, None, 1.7)); D(0x27DE, fx(lambda: s.turn(1, 1, None, 1.7)))
        D(0x27DF, lambda: st(ring(0, 0, 85 + s.t*.3, s.t*.9), s.turn(1, 1, None, .7).rot(90), gap=-s.t*.5), 3); D(0x2AF1, lambda: st(s.turn(1, 1, None, .7).rot(-90), ring(0, 0, 85 + s.t*.3, s.t*.9), gap=-s.t*.5), 3)
        D(0x2336, lambda: bar(W*.9, R) | bar(W*.9, -R) | s.vb(W)); D(0x22BA, lambda: (vd().rot(-90)))
        D(0x22B9, lambda: s.hermit()); D(0x2A3C, lambda: line([(-R, -R*.6), (R*.6, -R*.6), (R*.6, R)], s.t)); D(0x2A3D, fx(lambda: line([(-R, -R*.6), (R*.6, -R*.6), (R*.6, R)], s.t)))
        D(0x22B7, lambda: s.mm('b', 'w'), 3); D(0x22B6, (fx(lambda: s.mm('b', 'w'))), 3); D(0x22B8, lambda: s.mm('', 'w'), 3); D(0x27DC, fx(lambda: s.mm('', 'w')), 3); D(0x29DF, lambda: s.mm('b', 'b'))
        D(0x22B6, lambda: s.mm('w', 'b'), 3); D(0x22B7, lambda: s.mm('b', 'w'), 3)

        # --- vertical bars
        BH = 1000
        yb = 250
        D(0x2223, lambda: s.vb(BH*.86), sb=75); D(0x2225, lambda: s.vb(BH*.86, -s.t/2 - 42) | s.vb(BH*.86, s.t/2 + 42), sb=60)
        D(0x2224, lambda: s.vneg(s.vb(BH*.86))); D(0x2226, lambda: s.vneg(s.vb(BH*.86, -s.t/2 - 42) | s.vb(BH*.86, s.t/2 + 42))); D(0x2AEE, lambda: s.vneg(s.vb(BH*.86)).fx())
        D(0x2AEF, lambda: s.vb(BH*.6, y=-130) | ring(0, 215 + s.t*.2, 85 + s.t*.35, s.t*.9)); D(0x2AF0, fy(lambda: s.vb(BH*.6, y=-130) | ring(0, 215 + s.t*.2, 85 + s.t*.35, s.t*.9)))
        pr = lambda: s.vb(BH*.86, -s.t/2 - 42) | s.vb(BH*.86, s.t/2 + 42)
        tp = lambda: s.vb(BH*.86) | s.vb(BH*.86, -s.t - 75) | s.vb(BH*.86, s.t + 75)
        D(0x2AF2, lambda: pr() | bar(W*.95)); D(0x2AF3, lambda: pr() | sim(W*1.1)); D(0x2AF4, tp, 3); D(0x2AF5, lambda: tp() | bar(W*1.25), 3)
        D(0x27CB, lambda: line([(-R*.9, -BH*.43), (R*.9, BH*.43)], s.t)); D(0x27CD, lambda: line([(-R*.9, BH*.43), (R*.9, -BH*.43)], s.t))
        D(0x29F8, lambda: line([(-R*1.1, -BH*.6), (R*1.1, BH*.6)], s.t)); D(0x29F9, lambda: line([(-R*1.1, BH*.6), (R*1.1, -BH*.6)], s.t))
        zz = lambda x=0: line([(x + (45 if i % 2 else -45), 455 - i*91) for i in range(11)], s.t*.85)
        D(0x299A, zz); D(0x29D8, zz); D(0x29D9, fx(zz)); D(0x29DA, lambda: zz(-55 - s.t*.5) | zz(55 + s.t*.5)); D(0x29DB, fx(lambda: zz(-55 - s.t*.5) | zz(55 + s.t*.5)))
        D(0x3030, lambda: line([(-455 + i*91, 45 if i % 2 else -45) for i in range(11)], s.t*.85)); D(0x2506, lambda: union(*[s.vb(250, y=y) for y in (-340, 0, 340)]))
        D(0x214A, lambda: (s.propline()))
        s.arrows(D, L, fx, fy, rots)
        s.shapes(D, L, fx, fy)
        s.misc(D, L, fx, fy)

    # ---- composite helpers used by the table --------------------------------
    def small(s, txt, k):
        """Text built from the source letters at reduced size."""
        out, x = P(), 0
        for ch in txt:
            p, w = s.src(ch, True)
            out = out | p.sh(x)
            x += w
        return out.sc(k).hcenter()

    def comma(s):
        p = s.src(',')
        return p.center()

    def propline(s):
        p, l = s.src('P').center().sh(70, 90), s.src('L').center().sh(-110, -90)
        return p | l

    def bowtie(s, l=0, r=0, k=1):
        x, y = s.R * 1.3 * k, s.R * .95 * k
        a = poly((-x, y), (0, 0), (-x, -y))
        b = a.fx()
        q = (a if l else s.hollow(a)) | (b if r else s.hollow(b))
        return q | rect(-s.t*.6, -s.t*.32, s.t*.6, s.t*.32)

    def outerjoin(s, l, r):
        x, y = s.R * 1.3, s.R * .95
        p = s.bowtie()
        e = rect(-x - 170, y - s.t, -x + 5, y) | rect(-x - 170, -y, -x + 5, -y + s.t)
        return p | (e if l else P()) | (e.fx() if r else P())

    def sinf(s, k): return s.sim(2*s.R, 95).fx()

    def sinewave(s):
        w = s.R
        return pen(f'M {-w} 0 C {-w*.75} 210 {-w*.3} 210 0 0 C {w*.3} -210 {w*.75} -210 {w} 0', s.t)

    def bow_(s, d):
        w = s.R + 5
        return pen(f'M {-w} {d*55} C {-w*.45} {-d*50} {w*.45} {-d*50} {w} {d*55}', s.t)

    def bump(s, d, w=None):
        w = w or 2 * s.R
        y = s.E * .5
        r = min(w*.19, 90)
        p = arc(0, y, r, 0, 180, s.t) | rect(-w/2, y - s.t/2, -r + s.t/2, y + s.t/2) | rect(r - s.t/2, y - s.t/2, w/2, y + s.t/2)
        return p if d > 0 else p.fy()

    def propto(s):
        w, r = s.R * 1.12, s.R * .55
        t = s.t
        d = (f'M {w} {r} C {w*.45} {r} {w*.1} {r*.45} {-w*.12} 0 C {-w*.32} {-r*.55} {-w*.45} {-r} {-w*.62} {-r}'
             f' C {-w*.9} {-r} {-w} {-r*.5} {-w} 0 C {-w} {r*.5} {-w*.9} {r} {-w*.62} {r}'
             f' C {-w*.45} {r} {-w*.32} {r*.55} {-w*.12} 0 C {w*.1} {-r*.45} {w*.45} {-r} {w} {-r}')
        return pen(d, t)

    def ltcc(s, slant=0):
        w, h = 2 * s.R, s.HL
        a = arc(w*.12, 0, h/2 - s.t/2, -78, 78, s.t)
        p = s.lt(w*.95, h) & rect(-w, -h, w*.24, h) | a
        if slant:
            p = p | s.slb(w*.95, h).sh(0, -s.t*1.12 - s.gap*.9)
        return p.center()

    def precceq(s):
        w, h = 2 * s.R, s.HL * .95
        a = s.prec(w, h)
        low = a & rect(-w, -h, w, s.t*.32)
        arm = pen(f'M {-w/2-20} 0 C {-.05*w} {-h*.05} {w/2-.12*w} {-h*.21} {w/2+30} {-h/2+s.t*.45}', s.t) & rect(-w/2, -h, w/2, h)
        return (a | arm.sh(0, -s.t*1.1 - s.gap*.95)).center()

    def stretchtri(s, c, b):
        w = 2 * s.R
        q = arc(-w*.62, 0, w*1.05, -26, 26, s.t) if not b else arc(w*.62, 0, w*1.05, 154, 206, s.t)
        return c | q

    def between(s):
        w, h = 2 * s.R, 2 * s.R + 60
        a = arc(-w*.95, 0, w*.82, -40, 40, s.t).hcenter(-s.t*.5 - 32 - 0)
        return a | a.fx()

    def curly(s):
        w, h = s.R + 25, s.R + 20
        u = pen(f'M 0 {h} C {w*.02} {-h*.1} {w*.35} {-h*.75} {w} {-h}', s.t)
        return (u | u.fx() | s.vb(h*.5, y=h*.75))

    def amalg(s):
        w, h = s.R*.72, s.R + 10
        q = s.t / 2
        return s.vb(2*h, -w) | s.vb(2*h, w) | rect(-w, -h, w, -h + s.t) | rect(-w - 80, h - s.t, -w + 80, h) | rect(w - 80, h - s.t, w + 80, h)

    def bag(s):
        return pen('M 120 454 C 60 330 -70 190 -70 0 C -70 -190 60 -210 60 -330 C 60 -420 20 -440 -60 -440', s.t*.92)

    def turn(s, v=1, h=1, H_=None, k=1):
        """Turnstile with v verticals and h horizontals."""
        H_ = H_ or 2*s.R + 90
        w = 2 * s.R * k
        g = s.t + 62
        p = P()
        for i in range(v):
            p = p | rect(i*g, -H_/2, i*g + s.t, H_/2)
        x = (v-1)*g
        gg = max(s.E * .75, s.t + 60)
        for i in range(h):
            y = (i - (h-1)/2) * gg
            p = p | rect(x + s.t/2, y - s.t/2, x + w, y + s.t/2)
        return p.hcenter()

    def hermit(s):
        r = s.R * .8
        return s.plus(r) | union(*[(rect(x*r - s.t/2, -r*.45, x*r + s.t/2, r*.45)) for x in (-1, 1)])

    def mm(s, l, r):
        q = 95 + s.t*.3
        w = s.AW * .5
        p = s.bar(2*w - 3*q)
        for k, sg in ((l, -1), (r, 1)):
            if k == 'w': p = p | ring(sg*(w - q), 0, q, s.t)
            elif k == 'b': p = p | ellipse(sg*(w - q), 0, q)
            else: p = p | rect(min(0, sg*w), -s.t/2, max(0, sg*w), s.t/2)
        return p

    # ---- arrow table --------------------------------------------------------
    def arrows(s, D, L, fx, fy, rots):
        AR, two = s.AR, s.two
        t = lambda: s.t
        LR = lambda r, l, f, n=2: (D(r, f, n), D(l, fx(f), n))   # right / left pair
        UD = lambda u, d, f, n=2: (D(u, rots(f, 90), n, sb=40), D(d, rots(f, -90), n, sb=40))
        nh = lambda p: s.neg(p, 0) if p.h > 420 else p | s.slash(430)
        S = s
        base = L(AR)
        LR(0x2192, 0x2190, base); UD(0x2191, 0x2193, base); D(0x2194, L(AR, 'c', 'c')); D(0x2195, rots(L(AR, 'c', 'c'), 90), sb=40)
        diag = L(AR, L=800)
        for c, a in ((0x2196, 135), (0x2197, 45), (0x2198, -45), (0x2199, -135)): D(c, rots(diag, a))
        d2 = L(AR, n=2, L=800)
        for c, a in ((0x21D6, 135), (0x21D7, 45), (0x21D8, -45), (0x21D9, -135)): D(c, rots(d2, a), 3)
        LR(0x219B, 0x219A, lambda: nh(AR())); D(0x21AE, lambda: nh(AR('c', 'c')))
        LR(0x219D, 0x219C, L(AR, b='~')); LR(0x21A0, 0x219E, L(AR, 'C')); UD(0x219F, 0x21A1, L(AR, 'C')); LR(0x21A3, 0x21A2, L(AR, 'c', '>'))
        LR(0x21A6, 0x21A4, L(AR, 'c', '|')); UD(0x21A5, 0x21A7, L(AR, 'c', '|')); D(0x21A8, lambda: s.stack(AR('c', 'c', L=680).rot(90), s.bar(s.HD*1.8), gap=30), sb=40)
        LR(0x21AA, 0x21A9, L(AR, 'c', 'hu')); 
        loop = lambda: AR(x0=-s.AW/2 + 120) | pen(f'M {-s.AW/2+121} 0 C -40 0 20 60 20 130 C 20 190 -20 225 -70 225 C -120 225 -160 190 -160 130 C -160 60 -130 0 -130 {-s.HD*.75}', s.t)
        LR(0x21AC, 0x21AB, loop, 3)
        D(0x21AD, L(AR, 'c', 'c', '~')); D(0x21AF, lambda: s.zig()); 
        shR = lambda: line([(-230, -330), (-230, 200), (230, 200)], s.t) | s.chevron(290, 200)
        D(0x21B1, shR); D(0x21B0, fx(shR)); D(0x21B3, fy(shR)); D(0x21B2, fx(fy(shR)))
        cr = lambda: line([(-300, 200), (200, 200), (200, -200)], s.t) | s.tipat(200, -260, -90)
        D(0x21B4, cr); D(0x21B5, lambda: line([(300, 260), (300, -100), (-250, -100)], s.t) | s.tipat(-310, -100, 180))
        D(0x23CE, lambda: s.hollow(poly((-380, -80), (-110, 190), (-110, 30), (150, 30), (150, 290), (370, 290), (370, -190), (-110, -190), (-110, -350)), s.t*.9), 3)
        cv = lambda: arc(0, -80, 290, 0, 180, s.t) | s.tipat(290, -210, -90)
        cv2 = lambda: arc(0, -80, 290, 0, 180, s.t) | rect(290 - s.t/2, -160, 290 + s.t/2, -79) | s.tipat(290, -215, -90)
        D(0x21B7, cv2); D(0x21B6, fx(cv2))
        D(0x21B8, lambda: s.bar(620, 330) | AR(L=640).rot(135).sh(0, 40)); D(0x21B9, lambda: two(AR('c|').fx(), AR('c|')), 3)
        cw = lambda a0, a1: (lambda: s.circarrow(a0, a1))
        D(0x21BB, cw(60, -230)); D(0x21BA, fx(cw(60, -230))); D(0x27F3, cw(35, -265)); D(0x27F2, fx(cw(35, -265))); D(0x2941, lambda: s.circarrow(90, -270)); D(0x2940, fx(lambda: s.circarrow(90, -270)))
        LR(0x21C0, 0x21BC, L(AR, 'u')); LR(0x21C1, 0x21BD, L(AR, 'd'))
        U = lambda k, l='': L(AR, k, l)
        D(0x21BE, rots(U('d'), 90), sb=40); D(0x21BF, rots(U('u'), 90), sb=40); D(0x21C2, rots(U('u'), -90), sb=40); D(0x21C3, rots(U('d'), -90), sb=40)
        rl = lambda: two(AR(), AR().fx()); lr = lambda: two(AR().fx(), AR())
        D(0x21C4, rl, 3); D(0x21C6, lr, 3); D(0x21C5, lambda: rl().rot(90), 3); D(0x21F5, lambda: (rl().rot(-90)), 3)
        LR(0x21C9, 0x21C7, lambda: two(AR(), AR()), 3); UD(0x21C8, 0x21CA, lambda: two(AR(), AR()), 3)
        g_ = lambda: s.t*.5 + 48
        lrh = lambda a, b: a.sh(0, g_()) | b.sh(0, -g_())
        D(0x21CC, lambda: lrh(AR('u'), AR('u').rot(180)), 3); D(0x21CB, lambda: lrh(AR('d').rot(180), AR('d')), 3)
        LR(0x21CF, 0x21CD, lambda: s.neg(AR(n=2), 0), 3); D(0x21CE, lambda: s.neg(AR('c', 'c', n=2), 0), 3)
        LR(0x21D2, 0x21D0, L(AR, n=2), 3); UD(0x21D1, 0x21D3, L(AR, n=2), 3); D(0x21D4, L(AR, 'c', 'c', n=2), 3); D(0x21D5, rots(L(AR, 'c', 'c', n=2), 90), 3, sb=40)
        LR(0x21DB, 0x21DA, L(AR, n=3), 4); UD(0x290A, 0x290B, L(AR, n=3), 4); LR(0x2B46, 0x2B45, L(AR, n=4), 6); UD(0x27F0, 0x27F1, L(AR, n=4), 6)
        LR(0x21DD, 0x21DC, L(AR, b='z')); UD(0x21DE, 0x21DF, lambda: s.vst(AR(), 2, -60))
        LR(0x21E2, 0x21E0, L(AR, b='---')); UD(0x21E1, 0x21E3, L(AR, b='---')); LR(0x21E5, 0x21E4, L(AR, 'c|')); UD(0x2912, 0x2913, L(AR, 'c|'))
        LR(0x21E8, 0x21E6, lambda: s.white()); UD(0x21E7, 0x21E9, lambda: s.white()); D(0x21EA, lambda: (s.white(1).rot(90)))
        LR(0x21F4, 0x2B30, lambda: (AR() - ellipse(-90, 0, 90 + s.t*.3)) | ring(-90, 0, 100 + s.t*.35, s.t)); LR(0x21F6, 0x2B31, lambda: s.stack(*[AR(hd=s.HD*.72)]*3, gap=20), 4)
        LR(0x21F8, 0x21F7, lambda: s.vst(AR(), 1, -60)); D(0x21F9, lambda: s.vst(AR('c', 'c'))); LR(0x21FB, 0x21FA, lambda: s.vst(AR(), 2, -60)); D(0x21FC, lambda: s.vst(AR('c', 'c'), 2))
        LR(0x21FE, 0x21FD, L(AR, 'T')); D(0x21FF, L(AR, 'T', 'T'))
        LR(0x27F4, 0x2B32, lambda: (AR(L=1040) - ellipse(-130, 0, 225)) | s.o(s.plus(900), 235).sh(-130), 4.5)
        LL = 1240
        LR(0x27F6, 0x27F5, L(AR, L=LL)); D(0x27F7, L(AR, 'c', 'c', L=LL)); LR(0x27F9, 0x27F8, L(AR, n=2, L=LL), 3); D(0x27FA, L(AR, 'c', 'c', n=2, L=LL), 3)
        LR(0x27FC, 0x27FB, L(AR, 'c', '|', L=LL)); LR(0x27FE, 0x27FD, L(AR, 'c', '|', n=2, L=LL), 3); LR(0x27FF, 0x2B33, L(AR, b='~', L=LL))
        v = s.vst
        LR(0x2900, 0x2B34, lambda: v(AR('C'), 1, -130)); LR(0x2901, 0x2B35, lambda: v(AR('C'), 2, -150)); LR(0x2903, 0x2902, lambda: v(AR(n=2), 1, -90) | s.vb(2*s.HD, -90), 3); D(0x2904, lambda: AR('c', 'c', n=2) | s.vb(2*s.HD), 3)
        LR(0x2905, 0x2B36, L(AR, 'C', '|')); LR(0x2907, 0x2906, L(AR, 'c', '|', n=2), 3); UD(0x2909, 0x2908, lambda: v(AR(), 1, -60))
        LR(0x290D, 0x290C, L(AR, b='--')); LR(0x290F, 0x290E, L(AR, b='---')); LR(0x2910, 0x2B37, L(AR, 'C', b='---')); LR(0x2911, 0x2B38, L(AR, b='.'))
        LR(0x2914, 0x2B39, lambda: v(AR('c', '>'), 1, -30)); LR(0x2915, 0x2B3A, lambda: v(AR('c', '>'), 2, -30)); LR(0x2916, 0x2B3B, L(AR, 'C', '>')); LR(0x2917, 0x2B3C, lambda: v(AR('C', '>', L=860), 1, -80)); LR(0x2918, 0x2B3D, lambda: v(AR('C', '>', L=900), 2, -90))
        tl = lambda k, r='': (lambda: AR(r, k, L=620))
        LR(0x291A, 0x2919, tl('>')); LR(0x291C, 0x291B, tl('>>'), 3)
        dia = lambda r, l: (lambda: (s.arrdia(l)))
        LR(0x291E, 0x291D, dia('', '')); LR(0x2920, 0x291F, dia('', '|'))
        D(0x2921, rots(L(AR, 'c', 'c', L=800), -45)); D(0x2922, rots(L(AR, 'c', 'c', L=800), 45))
        for c, a, h in ((0x2923, 135, 'hd'), (0x2924, 45, 'hu'), (0x2925, -45, 'hd'), (0x2926, -135, 'hu')): D(c, rots(L(AR, 'c', h, L=800), a))
        A_ = lambda a, L_=760: AR(L=L_).rot(a)
        D(0x2927, lambda: s.fan(135, 45), 3); D(0x2928, lambda: s.fan(45, -45), 3); D(0x2929, lambda: s.fan(-45, -135), 3); D(0x292A, lambda: s.fan(-135, 135), 3)
        ln_ = lambda a: rect(-380, -s.t/2, 380, s.t/2).rot(a)
        def crossing(top, a, bot, b):
            return lambda: (bot(b) - rect(-105 - s.t/2, -s.t/2 - 42, 105 + s.t/2, s.t/2 + 42).rot(a)) | top(a)
        arA = lambda a: AR(L=760).rot(a)
        D(0x292B, crossing(ln_, 45, ln_, -45)); D(0x292C, crossing(ln_, -45, ln_, 45)); D(0x292D, crossing(arA, -45, arA, 45)); D(0x292E, crossing(arA, 45, arA, -45))
        D(0x292F, crossing(ln_, -45, arA, 45)); D(0x2930, crossing(ln_, 45, arA, -45)); D(0x2931, crossing(arA, 45, arA, 135)); D(0x2932, crossing(arA, 135, arA, 45))
        LR(0x2933, 0x2B3F, lambda: pen(f'M -380 -90 C -290 90 -180 130 -80 40 C 0 -40 110 -20 {330} 0', s.t) | s.chevron(380, 0))
        cu = lambda: pen('M -300 -200 C 60 -200 200 -60 200 170', s.t) | s.tipat(200, 270, 90)
        D(0x2934, cu); D(0x2935, fy(cu)); cd = lambda: pen('M 200 300 C 200 -60 60 -160 -200 -160', s.t) | s.tipat(-300, -160, 180)
        D(0x2936, cd); D(0x2937, fx(cd))
        aa = lambda a0, a1, r=300: (lambda: s.arcarrow(a0, a1, r))
        D(0x2938, aa(65, -55)); D(0x2939, aa(115, 235)); D(0x293A, aa(30, 145)); D(0x293B, aa(210, 325))
        D(0x293C, lambda: s.arcarrow(150, 35, 300) | s.bar(230, 60)); D(0x293D, lambda: s.arcarrow(30, 145, 300) | s.plus(110).sh(0, 40)); D(0x293E, aa(10, -110)); D(0x293F, aa(170, 290))
        shrt = lambda: AR(L=440)
        LR(0x2942, 0x2943, lambda: two(AR(), shrt().fx()), 3); D(0x2944, lambda: two(shrt(), AR().fx()), 3)
        LR(0x2945, 0x2946, lambda: s.stack(AR(), s.plus(120), gap=16), 4); LR(0x2947, 0x2B3E, lambda: AR() | s.times(150).sh(-80), 3); D(0x2948, lambda: (AR('c', 'c', L=900) - ellipse(0, 0, 90 + s.t*.3)) | ring(0, 0, 100 + s.t*.35, s.t)); D(0x2949, lambda: AR('C', 'o').rot(90), sb=40)
        # harpoons with two barbs, bars
        D(0x294A, L(AR, 'd', 'u')); D(0x294B, L(AR, 'u', 'd')); D(0x294E, L(AR, 'u', 'u')); D(0x2950, L(AR, 'd', 'd'))
        # rotating +90: barb 'u' becomes left, 'd' right
        D(0x294C, rots(L(AR, 'd', 'u'), 90)); D(0x294D, rots(L(AR, 'u', 'd'), 90)); D(0x294F, rots(L(AR, 'd', 'd'), 90)); D(0x2951, rots(L(AR, 'u', 'u'), 90))
        for i, (k, l) in enumerate((('u|', ''), ('d|', ''), ('u', '|'), ('d', '|'))):
            o_ = (0x2952, 0x2956, 0x295A, 0x295E)[i]
            f = L(AR, k, l)
            D(o_, fx(f)); D(o_ + 1, f)
            # up barb-right = 'd' rot 90, down barb-right = 'u' rot -90
            sw = {'u': 'd', 'd': 'u'}[k[0]] + k[1:]
            D(o_ + 2, rots(L(AR, sw, l), 90)); D(o_ + 3, rots(L(AR, k, l), -90))
        hp = lambda a, b: a.sh(0, g_()) | b.sh(0, -g_())
        LR(0x2964, 0x2962, lambda: hp(AR('u'), AR('d')), 3); D(0x2963, lambda: hp(AR('u'), AR('d')).rot(90), 3); D(0x2965, lambda: hp(AR('u'), AR('d')).rot(-90), 3)
        far2 = lambda a, b: a.sh(0, s.HD*.5 + g_()) | b.sh(0, -g_()*1.0)
        hu, hd_ = L(AR, 'u'), L(AR, 'd')
        D(0x2966, lambda: far2(hu().fx(), hu()).center(), 3); D(0x2968, lambda: far2(hu(), hu().fx()).center(), 3); D(0x2967, lambda: far2(hd_().fx(), hd_()).center(), 3); D(0x2969, lambda: far2(hd_(), hd_().fx()).center(), 3)
        LR(0x296C, 0x296A, lambda: hp(AR('u'), s.bar(s.AW))); LR(0x296D, 0x296B, lambda: hp(s.bar(s.AW), AR('d')))
        D(0x296E, lambda: hp(AR('u'), AR('u').rot(180)).rot(90), 3); D(0x296F, lambda: hp(AR('d').rot(180), AR('d')).rot(90), 3)
        D(0x2970, L(AR, 'round', n=2), 3)
        sa = lambda: AR(hd=s.HD*.8)
        over = lambda a, b, n=4: (lambda: s.stack(a(), b(), gap=26))
        wv = lambda: s.sim(s.AW*.72); bwv = lambda: s.bsim(s.AW*.72); ap = lambda: s.approx(s.AW*.72); bap = lambda: ap().fx(); la = lambda: sa().fx()
        for c, a, b in ((0x2971, lambda: s.eq(s.AW*.72), sa), (0x2972, wv, sa), (0x2973, la, wv), (0x2974, sa, wv), (0x2975, sa, ap), (0x2B40, lambda: s.eq(s.AW*.72), la), (0x2B41, bwv, la), (0x2B42, la, bap),
                        (0x2B47, bwv, sa), (0x2B48, sa, bap), (0x2B49, wv, la), (0x2B4A, la, ap), (0x2B4B, la, bwv), (0x2B4C, sa, bwv),
                        (0x2976, s.lt, la), (0x2978, s.gt, sa), (0x2979, s.sub, sa), (0x297B, s.sup, la)):
            D(c, over(a, b), 4)
        D(0x2977, lambda: AR(L=820).fx() | s.lt().sh(60), 3); D(0x2B43, lambda: AR(L=820) | s.gt().sh(-60), 3); D(0x297A, lambda: AR(L=820).fx() | s.sub().sh(60), 3); D(0x2B44, lambda: AR(L=820) | s.sup().sh(-60), 3)
        fish = lambda: s.fish()
        LR(0x297D, 0x297C, fish); D(0x297E, rots(fish, 90)); D(0x297F, rots(fish, -90))
        D(0x279B, lambda: s.bar(s.AW*.8).sh(-60) | poly((s.AW/2, 0), (s.AW/2 - 240, 95), (s.AW/2 - 240, -95)))
        D(0x237C, lambda: line([(-260, 330), (-260, -300), (330, -300)], s.t) | s.zig().sc(.8).sh(60, 60))

    def zig(s):
        return line([(70, 390), (-90, 40), (90, -10), (-20, -270)], s.t) | s.tipat(-55, -385, -108, s.HD*.8)

    def white(s, bar=0):
        w, h, b = s.AW / 2, 235, 110
        if bar:
            p = s.hollow(poly((-w + 130, -b), (90, -b), (90, -h), (w, 0), (90, h), (90, b), (-w + 130, b)))
            return p | s.hollow(rect(-w - 30, -b, -w + 130 - 40 + s.t*.3, b), min(s.t, 45))
        return s.hollow(poly((-w, -b), (90, -b), (90, -h), (w, 0), (90, h), (90, b), (-w, b)))

    def arrdia(s, l):
        r = 105 + s.t * .2
        w = s.AW / 2
        return s.AR('c', l, x1=w - 2*r + r*.35) | poly((w, 0), (w - r, r), (w - 2*r, 0), (w - r, -r))

    def fan(s, a, b):
        q = 560
        u = lambda d: s.AR(x0=-s.t*.4, x1=q).rot(d)
        return (u(a) | u(b)).center()

    def circarrow(s, a0, a1):
        r = 285
        sg = 1 if a1 > a0 else -1
        p = arc(0, 0, r, a0, a1 - sg*0, s.t)
        a = math.radians(a1)
        off = s.HD * .45
        tx, ty = -math.sin(a) * sg, math.cos(a) * sg
        return p | s.tipat(r*math.cos(a) + tx*off, r*math.sin(a) + ty*off, a1 + 90*sg - sg*-8, s.HD*.8)

    def arcarrow(s, a0, a1, r):
        sg = 1 if a1 > a0 else -1
        p = arc(0, 0, r, a0, a1, s.t)
        a = math.radians(a1)
        tx, ty = -math.sin(a) * sg, math.cos(a) * sg
        return (p | s.tipat(r*math.cos(a) + tx*70, r*math.sin(a) + ty*70, a1 + 90*sg + sg*8, s.HD*.85)).center()

    def fish(s):
        h = s.HD
        return line([(-260, h), (-260 + h, 0), (-260, -h)], s.t) | rect(-260 + h, -s.t/2, 260 - h*.0 - s.t*.7, s.t/2) | \
            line([(260 + 0*h, 0), (260 - h, h)], s.t) | line([(260, 0), (260 - h, -h)], s.t) | s.chevron(270, 0, h)

    # ---- geometric shapes ---------------------------------------------------
    def shapes(s, D, L, fx, fy):
        R = s.R
        def both(blk, wht, f, sb=40, n=2.4):
            if blk: D(blk, f, n, sb)
            if wht: D(wht, lambda: s.hollow(f()), n, sb)
        box = lambda r: (lambda: rect(-r, -r, r, r))
        for b, w, r in ((0x25A0, 0x25A1, 290), (0x25FC, 0x25FB, 235), (0x25FE, 0x25FD, 185), (0x25AA, 0x25AB, 140)):
            both(b, w, box(r))
        for b, w, r in ((0x25CF, 0x25CB, 310), (0x26AB, 0x26AA, 250), (0x2981, 0x26AC, 195), (0x2022, 0x25E6, 135)):
            both(b, w, lambda r=r: ellipse(0, 0, r))
        D(0x25EF, lambda: ring(0, 0, 430, s.t), 2.4); D(0x2B24, lambda: ellipse(0, 0, 430))
        for b, w, f in ((0x25C6, 0x25C7, lambda: s.regular(4, 350)), (0x2B27, 0x2B28, lambda: s.loz(330, 520)), (0x29EB, 0x25CA, lambda: s.loz(400, 700)), (0x2B2A, 0x2B2B, lambda: s.loz(210, 330)), (0x2B29, None, lambda: s.regular(4, 180)),
                        (0x25AC, 0x25AD, lambda: rect(-380, -150, 380, 150)), (0x25AE, 0x25AF, lambda: rect(-150, -330, 150, 330)), (0x25B0, 0x25B1, lambda: rect(-300, -160, 300, 160).slant(35)),
                        (0x2B2C, 0x2B2D, lambda: ellipse(0, 0, 390, 220)), (0x2B2E, 0x2B2F, lambda: ellipse(0, 0, 220, 390)), (0x2605, None, lambda: s.star(400)), (0x2B51, 0x2B50, lambda: s.star(290)), 
                        (0x2B53, 0x2B54, lambda: poly((-280, 250), (90, 250), (320, 0), (90, -250), (-280, -250))), (None, 0x2394, lambda: s.regular(6, 340, 0)), (None, 0x232C, lambda: s.regular(6, 340, 90)), (None, 0x23E2, lambda: poly((-380, -170), (380, -170), (200, 170), (-200, 170)))):
            both(b, w, f)
        D(0x2606, lambda: s.hollow(s.star(400), min(s.t, 48)))
        D(0x2B52, lambda: s.hollow(s.star(235), s.t*.5)); D(0x2B50, lambda: s.hollow(s.star(290), s.t*.62))
        T = lambda k=1: s.trip(640*k, 570*k)
        for c, w, a, k in ((0x25B2, 0x25B3, 0, 1), (0x25B6, 0x25B7, -90, 1), (0x25BC, 0x25BD, 180, 1), (0x25C0, 0x25C1, 90, 1), (0x25B4, 0x25B5, 0, .68), (0x25B8, 0x25B9, -90, .68), (0x25BE, 0x25BF, 180, .68), (0x25C2, 0x25C3, 90, .68)):
            both(c, w, lambda a=a, k=k: T(k).rot(a))
        ptr = lambda: poly((-330, 190), (330, 0), (-330, -190))
        both(0x25BA, 0x25BB, ptr); both(0x25C4, 0x25C5, fx(ptr))
        rt = lambda sx, sy: (lambda: poly((-290, -290), (290, -290), (-290, 290)).sc(sx, sy))
        for b, w, x, y in ((0x25E3, 0x25FA, 1, 1), (0x25E2, 0x25FF, -1, 1), (0x25E4, 0x25F8, 1, -1), (0x25E5, 0x25F9, -1, -1)):
            both(b, w, rt(x, y))
        # partial fills
        r, q = 310, 290
        C = lambda: ellipse(0, 0, r)
        Q = lambda: rect(-q, -q, q, q)
        hc, hq = lambda: ring(0, 0, r, s.t), lambda: s.hollow(Q())
        half = {'l': (-999, -999, 0, 999), 'r': (0, -999, 999, 999), 'b': (-999, -999, 999, 0), 't': (-999, 0, 999, 999), 'ur': (0, 0, 999, 999), 'ul': (-999, 0, 0, 999)}
        for c, k in ((0x25D0, 'l'), (0x25D1, 'r'), (0x25D2, 'b'), (0x25D3, 't'), (0x25D4, 'ur')): D(c, lambda k=k: hc() | (C() & rect(*half[k])), sb=40)
        D(0x25D5, lambda: C() - (ellipse(0, 0, r - s.t) & rect(*half['ul'])), sb=40)
        D(0x25D6, lambda: C() & rect(*half['l']), sb=40); D(0x25D7, lambda: C() & rect(*half['r']), sb=40)
        D(0x25E7, lambda: hq() | (Q() & rect(*half['l'])), sb=40); D(0x25E8, lambda: hq() | (Q() & rect(*half['r'])), sb=40)
        D(0x25E9, lambda: hq() | rt(1, -1)(), sb=40); D(0x25EA, lambda: hq() | rt(-1, 1)(), sb=40)
        cg = lambda base, k: (lambda: base() | ((s.vb(1400) | s.bar(1400)) & rect(*k)) & (C() if base is hc else Q()))
        for i, k in enumerate(((-999, -s.t0/2, s.t0/2, 999), (-999, -999, s.t0/2, s.t0/2), (-s.t0/2, -999, 999, s.t0/2), (-s.t0/2, -s.t0/2, 999, 999))):
            D(0x25F0 + i, cg(hq, k), sb=40); D(0x25F4 + i, cg(hc, k), sb=40)
        D(0x25C9, lambda: hc() | ellipse(0, 0, min(165, 250 - s.t)), sb=40); D(0x25CE, lambda: hc() | ring(0, 0, min(180, 310 - s.t - 45), s.t), 4, sb=40)
        D(0x25CC, lambda: union(*[ellipse(275*math.cos(math.pi*i/6), 275*math.sin(math.pi*i/6), 30 + s.t*.12) for i in range(12)]))
        th = lambda: min(s.t, 46)
        lines = lambda a, p=116: union(*[rect(-900, i*p - th()/2, 900, i*p + th()/2) for i in range(-5, 6)]).rot(a)
        D(0x25CD, lambda: hc() | (lines(90) & C()), 4); D(0x25A4, lambda: hq() | (lines(0) & Q()), 4); D(0x25A5, lambda: hq() | (lines(90) & Q()), 4); D(0x25A6, lambda: hq() | ((lines(0) | lines(90)) & Q()), 4)
        D(0x25A7, lambda: hq() | (lines(-45) & Q()), 4); D(0x25A8, lambda: hq() | (lines(45) & Q()), 4); D(0x25A9, lambda: hq() | ((lines(45) | lines(-45)) & Q()), 4)
        D(0x25A2, lambda: s.hollow(s.rrect(290, 100))); D(0x25C8, lambda: s.hollow(s.regular(4, 350)) | s.regular(4, min(165, 285 - 1.45*s.t)))
        D(0x25D8, lambda: rect(-280, -280, 280, 280) - ellipse(0, 0, 130)); D(0x25D9, lambda: rect(-280, -280, 280, 280) - ring(0, 0, 210, 60))
        D(0x25DA, lambda: rect(-280, 0, 280, 280) - ring(0, 0, 210, 60)); D(0x25DB, lambda: rect(-280, -280, 280, 0) - ring(0, 0, 210, 60))
        for c, a in ((0x25DC, 90), (0x25DD, 0), (0x25DE, 270), (0x25DF, 180)): D(c, lambda a=a: arc(0, 0, 300, a, a + 90, s.t).center())
        D(0x25E0, lambda: arc(0, 0, 300, 0, 180, s.t)); D(0x25E1, lambda: arc(0, 0, 300, 180, 360, s.t))
        Tt = lambda: T(1)
        D(0x25EC, lambda: s.hollow(Tt()) | s.dot(0, -95)); D(0x25ED, lambda: s.hollow(Tt()) | (Tt() & rect(-999, -999, 0, 999))); D(0x25EE, lambda: s.hollow(Tt()) | (Tt() & rect(0, -999, 999, 999)))
        D(0x29E8, lambda: (s.hollow(Tt()) | (Tt() & rect(-999, -999, 0, 999))).fy()); D(0x29E9, lambda: (s.hollow(Tt()) | (Tt() & rect(0, -999, 999, 999))).fy())
        it = lambda f, w=700: s.hollow(s.trip(w, w*.9)) | f().sh(0, -w*.14)
        D(0x2A39, lambda: it(lambda: s.plus(120)), 4); D(0x2A3A, lambda: it(lambda: s.bar(240)), 3); D(0x2A3B, lambda: it(lambda: s.times(125)), 4); D(0x29CC, lambda: it(lambda: s.small('s', .55).center()), 3); D(0x27C1, lambda: it(lambda: s.hollow(s.trip(290, 260), s.t*.8)), 4)
        D(0x29CA, lambda: s.stack(s.dot(), s.hollow(s.trip(560, 500)), gap=15)); D(0x29CB, lambda: s.stack(s.hollow(s.trip(560, 500)), s.bar(560), gap=45), 3)
        D(0x29CD, lambda: s.hollow(Tt()) | s.bar(820, -285 + s.t/2)); D(0x29CE, lambda: s.stack(s.hollow(s.trip(320, 420).rot(-90)), s.hollow(s.trip(320, 420).rot(90)), gap=20), 4)
        D(0x29CF, lambda: s.row(s.rtri().fx(), s.vb(s.HL + 60), gap=35), 3); D(0x29D0, fx(lambda: s.row(s.rtri().fx(), s.vb(s.HL + 60), gap=35)), 3)
        D(0x29E1, lambda: s.stack(s.hollow(s.trip(600, 520)), s.bar(600), gap=40).fx(), 3); D(0x22BF, lambda: s.hollow(rt(-1, 1)())); D(0x2206, lambda: s.src('∆').center())
        D(0x29E0, lambda: s.sq(250).sh(-30, 30) | rect(-250, -310, 310, -310 + 2*s.t*.8) | rect(310 - 1.6*s.t, -310, 310, 250), 3)
        D(0x220E, lambda: rect(-200, -300, 200, 300)); D(0x2311, lambda: s.hollow(s.concave()))
        D(0x27E1, lambda: s.hollow(s.concave())); D(0x27E2, lambda: s.hollow(s.concave()) | rect(-480, -s.t/2, -300, s.t/2)); D(0x27E3, lambda: s.hollow(s.concave()) | rect(300, -s.t/2, 480, s.t/2))
        D(0x27E4, lambda: hq() | rect(-430, -s.t/2, -280, s.t/2)); D(0x27E5, lambda: hq() | rect(280, -s.t/2, 430, s.t/2)); D(0x27E0, lambda: s.hollow(s.loz(420, 700)) | s.bar(380))
        D(0x27D0, lambda: s.hollow(s.regular(4, 350)) | s.dot())
        dn = lambda: s.AR(L=300, hd=120).rot(-90)
        D(0x29EA, lambda: s.regular(4, 260).sh(0, 150) | s.AR(L=420).rot(-90).sh(0, -230)); D(0x29EC, lambda: ring(0, 150, 220, s.t) | s.AR(L=360).rot(-90).sh(0, -230)); D(0x29ED, lambda: ellipse(0, 150, 220) | s.AR(L=380).rot(-90).sh(0, -230))
        eb = lambda f: (lambda: f() | s.bar(300, 420) | s.bar(300, -420) | s.vb(230, 0, 320) | s.vb(230, 0, -320))
        for i, f in enumerate((lambda: s.sq(215), lambda: rect(-215, -215, 215, 215), lambda: s.hollow(s.regular(4, 260)), lambda: s.regular(4, 260), lambda: ring(0, 0, 225, s.t), lambda: ellipse(0, 0, 225))): D(0x29EE + i, eb(f))
        # further squares, diamonds and polygons
        hs2 = {0x2B12: (hq, Q, 't'), 0x2B13: (hq, Q, 'b')}
        for c, (h_, f_, k) in hs2.items(): D(c, lambda h_=h_, f_=f_, k=k: h_() | (f_() & rect(*half[k])), sb=40)
        D(0x2B14, lambda: hq() | rt(-1, -1)(), sb=40); D(0x2B15, lambda: hq() | rt(1, 1)(), sb=40)
        dm = lambda: s.regular(4, 350)
        for c, k in ((0x2B16, 'l'), (0x2B17, 'r'), (0x2B18, 't'), (0x2B19, 'b')): D(c, lambda k=k: s.hollow(dm()) | (dm() & rect(*half[k])), sb=40)
        D(0x2B1A, lambda: hq() - union(*[rect(x - 32, -999, x + 32, 999) | rect(-999, x - 32, 999, x + 32) for x in (-145, 0, 145)]))
        both(0x2B1B, 0x2B1C, box(360)); both(0x2B1D, 0x2B1E, box(85)); both(0x2B25, 0x2B26, lambda: s.regular(4, 270))
        both(0x2B1F, 0x2B20, lambda: s.regular(5, 350)); both(0x2B22, 0x2B21, lambda: s.regular(6, 350)); both(0x2B23, None, lambda: s.regular(6, 350, 0))
        # blocks
        bl = lambda x0, y0, x1, y1: (lambda: rect(x0, y0, x1, y1))
        for c, b in ((0x2580, (0, 300, 600, 800)), (0x2584, (0, -200, 600, 300)), (0x2588, (0, -200, 600, 800)), (0x258C, (0, -200, 300, 800)), (0x2590, (300, -200, 600, 800))): D(c, bl(*b), y=0, sb=0)
        def shade(k):
            z = P()
            q = Path(); n = q.getPen()
            d = {1: 26, 2: 37, 3: 45}[k]
            for i in range(12):
                for j in range(20):
                    x, y = i*50 + 25, j*50 - 175
                    if k == 1 and (i + j) % 2: continue
                    h_ = d/2 if k != 3 else 22
                    n.moveTo((x - h_, y - h_)); n.lineTo((x + h_, y - h_)); n.lineTo((x + h_, y + h_)); n.lineTo((x - h_, y + h_)); n.closePath()
            return P(q)
        for i in (1, 2, 3): D(0x2590 + i, lambda i=i: shade(i), y=0, sb=0)
        # dice, dotted circles
        pips = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
        for k, v in pips.items(): D(0x267F + k, lambda v=v: s.hollow(s.rrect(320, 60), min(s.t, 60)) | union(*[ellipse(x*150, y*150, 46) for x, y in v]))
        D(0x2686, lambda: hc() | s.dot(130, 0)); D(0x2687, lambda: hc() | s.dot(130, 0) | s.dot(-130, 0)); D(0x2688, lambda: C() - s.dot(130, 0)); D(0x2689, lambda: C() - s.dot(130, 0) - s.dot(-130, 0))
        # hollow suits from the source's solid ones
        for b, w in (('♥', 0x2661), ('♦', 0x2662), ('♠', 0x2664), ('♣', 0x2667)): D(w, lambda b=b: s.hollow(s.src(b), min(s.t, 62)), y=0)

    def rrect(s, r, c):
        return union(rect(-r + c, -r, r - c, r), rect(-r, -r + c, r, r - c), *[ellipse(x*(r - c), y*(r - c), c) for x in (-1, 1) for y in (-1, 1)])

    def concave(s):
        r = 340
        k = r * .28
        return fill(f'M {r} 0 C {k*1.6} {k*.45} {k*.45} {k*1.6} 0 {r} C {-k*.45} {k*1.6} {-k*1.6} {k*.45} {-r} 0 C {-k*1.6} {-k*.45} {-k*.45} {-k*1.6} 0 {-r} C {k*.45} {-k*1.6} {k*1.6} {-k*.45} {r} 0 Z')

    # ---- miscellaneous ------------------------------------------------------
    def misc(s, D, L, fx, fy):
        R, src = s.R, s.src
        t = lambda: s.t
        turn = lambda ch: (lambda: s.src(ch).center().rot(180))
        # turned letters
        for c, ch in ((0x2132, 'F'), (0x2141, 'G'), (0x2142, 'L'), (0x2144, 'Y'), (0x2127, 'Ω'), (0x2129, 'ι'), (0x214B, '&')):
            D(c, lambda ch=ch: s.src(ch).center().rot(180).sh(0, (s.src(ch).box[1] + s.src(ch).box[3]) / 2), y=0, sb=50)
        D(0x2143, lambda: src('L').fx(), y=0, sb=60)
        D(0x2207, lambda: src('Δ').center().fy().sh(0, 328), y=0, sb=14)
        D(0x2201, lambda: arc(0, 0, 165, 20, 180, s.t).sh(0, 170) | rect(-165 - s.t/2, -171, -165 + s.t/2, 171) | arc(0, 0, 165, 180, 340, s.t).sh(0, -170))
        D(0x2204, lambda: src('∃').center() | s.slash(840))
        es = lambda r=270: ring(0, 0, r, s.t) | s.slash(2*r + 190, k=.75)
        D(0x2205, es); D(0x2300, lambda: ring(0, 0, 250, s.t) | line([(-270, -270), (270, 270)], s.t))
        D(0x29B0, fx(es)); D(0x29B1, lambda: (s.stack(s.bar(400), es(230), gap=25)), 3); D(0x29B2, lambda: s.stack(ring(0, 0, 80, s.t*.8), es(230), gap=12), 3)
        D(0x29B3, lambda: s.stack(s.AR(L=460, hd=130), es(230), gap=15), 3); D(0x29B4, lambda: s.stack(s.AR(L=460, hd=130).fx(), es(230), gap=15), 3)
        # angles
        an = lambda: s.angle()
        ma = lambda: s.angle() | (arc(-300, -230, 270, -5, 60, s.t) & s.anglefill())
        D(0x2220, an); D(0x2221, lambda: s.angle(1)); D(0x2222, lambda: s.angle(2)); D(0x221F, lambda: line([(-230, 290), (-230, -260), (320, -260)], s.t))
        D(0x22BE, lambda: line([(-230, 290), (-230, -260), (320, -260)], s.t) | arc(-230, -260, 330, 0, 90, s.t)); D(0x299C, lambda: line([(-230, 290), (-230, -260), (320, -260)], s.t) | line([(-230, 0), (30, 0), (30, -260)], s.t*.9)); D(0x299D, lambda: line([(-230, 290), (-230, -260), (320, -260)], s.t) | arc(-230, -260, 370, 0, 90, s.t) | s.dot(-95, -125, s.rd*.8))
        D(0x299B, fx(lambda: s.angle(1))); D(0x29A0, fx(lambda: s.angle(2))); D(0x29A1, lambda: s.angle(2).rot(90)); D(0x29A2, lambda: an().rot(180)); D(0x29A3, fx(an))
        D(0x29A4, lambda: s.stack(an(), s.bar(600), gap=40), 3); D(0x29A5, fx(lambda: s.stack(an(), s.bar(600), gap=40)), 3); D(0x299E, lambda: an() | s.small('s', .5).sh(120, -150)); D(0x299F, lambda: line([(-300, -230), (300, -230)], s.t) | line([(-300, -230), (230, 60)], s.t))
        wa = lambda: line([(-330, 170), (0, -170), (330, 170)], s.t)
        D(0x29A6, wa); D(0x29A7, fy(wa)); D(0x27C0, lambda: s.angle() | line([(-300, -230), (280, -30)], s.t))
        mr = lambda: line([(330, -200), (-250, -200), (60, 250)], s.t) | arc(-250, -200, 330, -12, 55, s.t*.9) | s.tipat(95, 300, 55, 130)
        for i, (x, y, r_) in enumerate(((1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0))): D(0x29A8 + i, lambda x=x, y=y: mr().sc(x, y), 3)
        mr2 = lambda: mr().tr(0, 1, 1, 0)
        for i, (x, y) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))): D(0x29AC + i, lambda x=x, y=y: mr2().sc(x, y), 3)
        D(0x27D3, lambda: (line([(-230, -230), (230, -230), (230, 230)], s.t) | s.dot(-20, 20))); D(0x27D4, lambda: line([(-230, -230), (-230, 230), (230, 230)], s.t) | s.dot(20, -20))
        # corners, not signs
        co = lambda: line([(-105, -230), (-105, 0), (115, 0)], s.t)
        nt = lambda: line([(-R, 60), (R, 60), (R, -160)], s.t)
        D(0xAC, nt); D(0x2310, fx(nt)); D(0x2319, lambda: nt().fx().fy()); D(0x2AEC, lambda: line([(-R, 80), (R, 80), (R, -190)], s.t) | rect(-R, -20 - s.t*.75, R, -20 + s.t*.25), 3); D(0x2AED, fx(lambda: line([(-R, 80), (R, 80), (R, -190)], s.t) | rect(-R, -20 - s.t*.75, R, -20 + s.t*.25)), 3)
        # infinity
        inf = lambda: s.src('∞').center()
        D(0x221E, inf); D(0x29DC, lambda: inf() - rect(60, -400, 400, -s.t*.2) | P()); D(0x29DD, lambda: s.stack(s.bow_(-1), inf(), gap=20)); D(0x29DE, lambda: inf() | s.vb(560))
        # arcs, frown/smile
        D(0x2322, lambda: pen('M -330 -70 C -180 110 180 110 330 -70', s.t)); D(0x2323, lambda: pen('M -330 70 C -180 -110 180 -110 330 70', s.t)); D(0x2312, lambda: arc(0, -100, 290, 0, 180, s.t)); D(0x2313, lambda: arc(0, -100, 290, 0, 180, s.t) | s.bar(580 + s.t, -100))
        D(0x2317, lambda: s.sq(300) | s.vb(600, -100) | s.vb(600, 100) | s.bar(600, 100) | s.bar(600, -100), 5); D(0x2332, lambda: (s.hollow(poly((-380, 0), (380, 140), (380, -140)), s.t*.9)), 2.4)
        D(0x233D, lambda: s.circ() | s.vb(900)); D(0x233F, lambda: line([(-190, -350), (190, 350)], s.t) | s.bar(420)); D(0x2340, lambda: line([(-190, 350), (190, -350)], s.t) | s.bar(420))
        D(0x23E3, lambda: s.hollow(s.regular(6, 360, 0)) | ring(0, 0, 200, s.t), 3.4); D(0x23E4, lambda: s.bar(560)); D(0x23E5, lambda: s.hollow(rect(-250, -130, 250, 130).slant(25))); D(0x23E6, lambda: s.stack(s.sim(520), s.bar(520), gap=60)); D(0x23E7, lambda: (arc(-330, 0, 260, -60, 60, s.t) | arc(330, 0, 260, 120, 240, s.t) | s.bar(660)))
        vs = lambda: line([(-240, 120), (-240, 0), (240, 0), (240, 120)], s.t)
        D(0x2423, vs, y=-110); D(0x2422, lambda: s.src('b') | line([(-20, 560), (330, 60)], s.t), y=0)
        D(0x27CC, lambda: arc(-560, 0, 420, -48, 48, s.t).sh(0, 0) | rect(-290, 312 - s.t/2, 330, 312 + s.t/2)); D(0x2038, lambda: s.wedge(260, 200), y=20); D(0x2043, lambda: rect(-120, -60, 120, 60), y=290); (None)
        # currency / letters
        D(0x1B5, lambda: src('Z') | rect(src('Z').box[0] + 60, 328 - s.t/2, src('Z').box[2] - 60, 328 + s.t/2), y=0)
        D(0x212B, lambda: src('Å'), y=0, sb=4); D(0x2107, lambda: src('Ɛ') if src('Ɛ', probe=True) else src('ε').sc(1.3), y=0, sb=50)
        D(0x214A, s.propline, sb=40)
        # solar, planets, music, warning
        D(0x2609, lambda: ring(0, 0, 310, s.t) | s.dot(0, 0, s.rd*1.2)); D(0x2621, lambda: s.danger()); 
        moon = lambda: ellipse(0, 0, 330) - ellipse(150, 0, 275)
        D(0x263E, lambda: s.hollow(moon(), min(s.t, 60))); D(0x263D, fx(lambda: s.hollow(moon(), min(s.t, 60)))); D(0x26A5, lambda: s.src('♀').center() | (s.AR(L=300, hd=120).rot(45).sh(290, 330))); D(0x26B2, lambda: ring(0, 150, 200, s.t) | s.vb(330, 0, -200))
        nh = lambda: ellipse(0, 0, 125, 92).rot(22)
        D(0x2669, lambda: nh().sh(0, -290) | rect(120 - s.t*.8, -270, 120, 390)); D(0x266D, lambda: rect(-140, -330, -140 + s.t, 430) | pen('M -110 -20 C 20 130 170 70 130 -60 C 100 -160 0 -240 -110 -310', s.t)); D(0x266E, lambda: s.vb(700, -110, 110) | s.vb(700, 110, -110) | line([(-110, 90), (110, 150)], s.t*1.35) | line([(-110, -150), (110, -90)], s.t*1.35)); D(0x266F, lambda: s.vb(760, -85, -20) | s.vb(760, 85, 20) | line([(-210, 60), (210, 160)], s.t*1.3) | line([(-210, -160), (210, -60)], s.t*1.3))
        D(0x267E, lambda: ring(0, 0, 390, s.t) | s.src('∞').center().sc(.9), 3)
        D(0x2720, lambda: union(*[poly((0, 0), (150, 330), (0, 250), (-150, 330)).rot(90*i) for i in range(4)])); D(0x272A, lambda: ellipse(0, 0, 370) - s.star(270)); D(0x2736, lambda: s.regular(6, 360, 90, 165)); D(0x273D, lambda: union(*[fill('M 0 20 C 40 150 90 250 60 310 C 35 355 -35 355 -60 310 C -90 250 -40 150 0 20 Z').rot(60*i) for i in range(6)]) | ellipse(0, 0, 45))
        D(0x3012, lambda: s.bar(560, 300) | s.bar(560, 110) | s.vb(480, 0, -110), 3)
        # primes: raised in text; script alternates are made in build.py
        D(0x20DD, lambda: ring(0, 0, 520, s.t*.8)); D(0x20DE, lambda: s.sq(480)); D(0x20DF, lambda: s.hollow(s.regular(4, 640))); D(0x20E4, lambda: s.hollow(s.trip(1150, 1000)))
        # Z notation
        D(0x2A1F, lambda: (s.dot(0, 170) | pen('M 0 20 C 90 0 90 -160 -40 -230', s.t))); D(0x2A3E, lambda: ring(0, 170, 80 + s.t*.3, s.t*.8) | pen('M 0 20 C 90 0 90 -160 -40 -230', s.t)); D(0x2A20, lambda: s.row(s.gt(300, 360), s.gt(300, 360), gap=-60)); D(0x2A21, lambda: line([(-100, -390), (-100, 360), (100, 360), (100, 50)], s.t))
        sb_ = lambda: s.hollow(s.trip(s.HL + 20, 2*R*.95).rot(90))
        D(0x2A64, lambda: sb_() | s.bar(2*R + 60), 4); D(0x2A65, fx(lambda: sb_() | s.bar(2*R + 60)), 4); D(0x2A1E, lambda: s.hollow(s.trip(760, 680).rot(90)))
        D(0x27CA, lambda: s.vb(760) | s.bar(260)) 

    def anglefill(s): return poly((-300, -230), (600, -230), (600, 900))

    def angle(s, k=0):
        p = line([(250, 310), (-270, -230), (330, -230)], s.t) & rect(-900, -900, 330, 285)
        if k:
            p = p | arc(-250, -230, 320, -18 if k == 1 else -25, 62 if k == 1 else 68, s.t*.9)
        if k == 2:
            p = (p)
            return ((p))
        return p

    def danger(s):
        t = s.t
        return pen('M -190 330 L 60 330 C 190 330 190 130 60 60 L -60 -60 C -190 -130 -190 -330 -60 -330 L 190 -330', t)

