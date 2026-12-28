"""Small outline-geometry kernel on top of skia-pathops.

A shape `P` is a filled outline supporting | - & and affine transforms.
Curves and polylines are inked with real stroke widths, so a small or stacked
form keeps the stroke weight of the surrounding font instead of being scaled.
"""
import math
import re
import pathops
from pathops import Path, PathOp, LineCap, LineJoin, op, simplify

CAPS = {'butt': LineCap.BUTT_CAP, 'round': LineCap.ROUND_CAP, 'square': LineCap.SQUARE_CAP}
JOINS = {'miter': LineJoin.MITER_JOIN, 'round': LineJoin.ROUND_JOIN, 'bevel': LineJoin.BEVEL_JOIN}


FAILED = []         # boolean operations that never satisfied their checks


class P:
    __slots__ = ('p',)

    def __init__(self, path=None):
        self.p = path if path is not None else Path()

    def _op(self, o, kind):
        # Skia's boolean engine occasionally drops contours on near-degenerate
        # intersections. Check the result against simple area bounds and retry
        # with an imperceptible nudge.
        a, b = abs(self.p.area), abs(o.p.area)
        res = None
        for dx, dy in ((0, 0), (.013, .007), (-.011, .017), (.031, -.023), (-.047, -.029), (.083, .061),
                       (-.13, .11), (.19, -.17), (-.23, -.21), (.29, .31)):
            q = o.p if not (dx or dy) else o.p.transform(1, 0, 0, 1, dx, dy)
            try:
                # Results must be non-zero wound: transform() drops an even-odd fill
                # type, which would fill in every counter.
                r = op(self.p, q, kind, fix_winding=True, keep_starting_points=False)
            except pathops.PathOpsError:
                continue
            n, tol = abs(r.area), 2 + .002 * (a + b)
            ok = {PathOp.UNION: max(a, b) - tol <= n <= a + b + tol,
                  PathOp.DIFFERENCE: a - b - tol <= n <= a + tol,
                  PathOp.INTERSECTION: n <= min(a, b) + tol}[kind]
            if ok and kind == PathOp.UNION and a and b:
                A, B, R = self.p.bounds, o.p.bounds, r.bounds
                want = (min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3]))
                ok = all(abs(u - v) < 1 for u, v in zip(want, R))
            if ok:
                return P(r)
            res = r
        FAILED.append((kind.name, a, b))
        return P(res)

    def __or__(self, o): return self._op(o, PathOp.UNION)
    def __sub__(self, o): return self._op(o, PathOp.DIFFERENCE)
    def __and__(self, o): return self._op(o, PathOp.INTERSECTION)

    def tr(self, a=1, b=0, c=0, d=1, e=0, f=0):
        # skia order: scaleX, skewY, skewX, scaleY, translateX, translateY
        return P(self.p.transform(a, b, c, d, e, f))

    def sh(self, x=0, y=0): return self.tr(e=x, f=y)
    def sc(self, x, y=None): return self.tr(a=x, d=x if y is None else y)
    def fx(self): return self.tr(a=-1)
    def fy(self): return self.tr(d=-1)

    def rot(self, deg):
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        return self.tr(c, s, -s, c)

    def slant(self, deg): return self.tr(c=math.tan(math.radians(deg)))

    @property
    def empty(self): return not len(list(self.p.segments))

    @property
    def box(self):
        return (0, 0, 0, 0) if self.empty else tuple(self.p.bounds)

    @property
    def w(self): b = self.box; return b[2] - b[0]
    @property
    def h(self): b = self.box; return b[3] - b[1]

    def center(self, x=0, y=0):
        b = self.box
        return self.sh(x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2)

    def hcenter(self, x=0):
        b = self.box
        return self.sh(x - (b[0] + b[2]) / 2)

    def spans(self, y, eps=1):
        """Ink intervals (x0, x1) along a horizontal line."""
        b = self.box
        cut = self & rect(b[0] - 5, y - eps, b[2] + 5, y + eps)
        iv = sorted((c.bounds[0], c.bounds[2]) for c in cut.p.contours)
        out = []
        for a, z in iv:
            if out and a <= out[-1][1] + .5:
                out[-1][1] = max(z, out[-1][1])
            else:
                out.append([a, z])
        return [tuple(i) for i in out]

    def filled(self):
        """Outline with its counters filled in."""
        out = P()
        for c in self.p.contours:
            q = Path()
            q.addPath(c)
            q = P(q)
            if not c.clockwise and q.p.area:
                q.p.reverse()
            out = out | q
        return out

    def draw(self, pen):
        q = Path()
        q.addPath(self.p)
        q.convertConicsToQuads(0.1)
        q.draw(pen)


def union(*ps):
    r = P()
    for p in ps:
        if isinstance(p, (list, tuple)):
            p = union(*p)
        r = r | p
    return r


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def poly(*pts):
    q = Path()
    pen = q.getPen()
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()
    q.simplify(fix_winding=True)
    return P(q)


K = 0.5522847498


def ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    q = Path()
    n = q.getPen()
    n.moveTo((cx + rx, cy))
    n.curveTo((cx + rx, cy + K * ry), (cx + K * rx, cy + ry), (cx, cy + ry))
    n.curveTo((cx - K * rx, cy + ry), (cx - rx, cy + K * ry), (cx - rx, cy))
    n.curveTo((cx - rx, cy - K * ry), (cx - K * rx, cy - ry), (cx, cy - ry))
    n.curveTo((cx + K * rx, cy - ry), (cx + rx, cy - K * ry), (cx + rx, cy))
    n.closePath()
    return P(q)


def ring(cx, cy, r, t):
    """Circle whose *outer* radius is r."""
    t = min(t, .56 * r)         # keep small rings open in heavy weights
    return ellipse(cx, cy, r) - ellipse(cx, cy, r - t)


def _stroke(q, t, cap, join, miter=12):
    q.stroke(t, CAPS[cap], JOINS[join], miter)
    q.convertConicsToQuads(0.1)
    q.simplify(fix_winding=True)
    return P(q)


def line(pts, t, close=False, cap='butt', join='miter', miter=12):
    q = Path()
    n = q.getPen()
    n.moveTo(pts[0])
    for p in pts[1:]:
        n.lineTo(p)
    n.closePath() if close else n.endPath()
    return _stroke(q, t, cap, join, miter)


def _parse(d):
    q = Path()
    n = q.getPen()
    open_ = False
    for cmd, args in re.findall(r'([MLCZ])([^MLCZ]*)', d):
        v = [float(x) for x in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?', args)]
        pts = list(zip(v[::2], v[1::2]))
        if cmd == 'M':
            if open_:
                n.endPath()
            n.moveTo(pts[0])
            open_ = True
        elif cmd == 'L':
            for p in pts:
                n.lineTo(p)
        elif cmd == 'C':
            for i in range(0, len(pts), 3):
                n.curveTo(*pts[i:i + 3])
        else:
            n.closePath()
            open_ = False
    if open_:
        n.endPath()
    return q


def pen(d, t, cap='butt', join='miter'):
    """Ink an SVG-style path string (absolute M L C Z)."""
    return _stroke(_parse(d), t, cap, join)


def fill(d):
    q = _parse(d)
    q.simplify(fix_winding=True)
    return P(q)


def arc(cx, cy, rx, a0, a1, t, ry=None, cap='butt'):
    """Inked arc; rx, ry are centre-line radii, angles in degrees."""
    ry = rx if ry is None else ry
    n = max(1, math.ceil(abs(a1 - a0) / 45))
    s = math.radians((a1 - a0) / n)
    k = 4 / 3 * math.tan(s / 4)
    a = math.radians(a0)
    q = Path()
    w = q.getPen()
    w.moveTo((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for _ in range(n):
        b = a + s
        w.curveTo((cx + rx * (math.cos(a) - k * math.sin(a)), cy + ry * (math.sin(a) + k * math.cos(a))),
                  (cx + rx * (math.cos(b) + k * math.sin(b)), cy + ry * (math.sin(b) - k * math.cos(b))),
                  (cx + rx * math.cos(b), cy + ry * math.sin(b)))
        a = b
    w.endPath()
    return _stroke(q, t, cap, 'miter')


def spline(pts, t, cap='butt', tension=1.0, closed=False):
    """Inked Catmull-Rom spline through pts (centripetal-ish handle lengths)."""
    n = len(pts)

    def tan(i):
        if closed:
            a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        elif i in (0, n - 1):
            return None
        else:
            a, b = pts[i - 1], pts[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1
        return dx / m, dy / m
    q = Path()
    w = q.getPen()
    w.moveTo(pts[0])
    for i in range(n if closed else n - 1):
        p, r = pts[i], pts[(i + 1) % n]
        d = math.hypot(r[0] - p[0], r[1] - p[1])
        ta, tb = tan(i), tan((i + 1) % n)
        # chord-aware handle length approximates a circular arc
        def ln(u):
            if u is None:
                return d / 3
            cosv = max(-1, min(1, ((r[0] - p[0]) * u[0] + (r[1] - p[1]) * u[1]) / (d or 1)))
            return tension * d * 2 / (3 * (1 + max(cosv, 0.1)))
        c1 = (p[0] + ta[0] * ln(ta), p[1] + ta[1] * ln(ta)) if ta else None
        c2 = (r[0] - tb[0] * ln(tb), r[1] - tb[1] * ln(tb)) if tb else None
        if c1 is None and c2 is None:
            w.lineTo(r)
            continue
        if c1 is None:
            c1 = (p[0] + (c2[0] - p[0]) / 2, p[1] + (c2[1] - p[1]) / 2)
        if c2 is None:
            c2 = (r[0] + (c1[0] - r[0]) / 2, r[1] + (c1[1] - r[1]) / 2)
        w.curveTo(c1, c2, r)
    w.closePath() if closed else w.endPath()
    return _stroke(q, t, cap, 'round')
