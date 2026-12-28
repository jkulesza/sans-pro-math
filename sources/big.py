"""Extensible delimiters, radicals, n-ary operators and accents."""
import math
from geom import *

DELIM = [1200, 1500, 1800, 2100, 2400, 3000]
WIDE = [420, 600, 800, 1050, 1400, 1800]
RAD = [1250, 1550, 1900, 2350, 2900]
BOT, H0 = -176, 908          # vertical extent of the source's own parenthesis
MID = BOT + H0 / 2
FAR = 99999


class Big:
    def __init__(b, sym):
        b.s = sym
        b.t = sym.t0
        b.glyphs, b.cmap = {}, {}
        b.vvar, b.vasm, b.hvar, b.hasm, b.acc, b.ital = {}, {}, {}, {}, {}, {}
        b.delims()
        b.radicals()
        b.nary()
        b.accents()
        b.harrows()

    def put(b, name, p, l=34, r=34, cp=None, adv=None):
        x0, _, x1, _ = p.box
        b.glyphs[name] = (p.sh(l - x0), (x1 - x0 + l + r) if adv is None else adv)
        if cp:
            b.cmap[cp] = name
        return name

    # ---- cutting straight-sided shapes into assembly pieces --------------
    def cut(b, name, p, regions, vert=True, l=0, r=0):
        """regions: (suffix, lo, hi, is_ext) along the growth axis. All pieces keep a
        common side bearing so that they line up."""
        X0, Y0, X1, Y1 = p.box
        out = []
        for i, (suf, lo, hi, ext) in enumerate(regions):
            n = f'{name}.{suf}'
            if vert:
                q = (p & rect(-9999, lo, 9999, hi)).sh(l - X0)
                # LuaTeX clamps negative depth to zero, so pieces must sit on the baseline
                q = q.sh(0, -q.box[1])
                b.glyphs[n] = (q, X1 - X0 + l + r)
            else:
                q = p & rect(lo, -9999, hi, 9999)
                x0, _, x1, _ = q.box
                b.glyphs[n] = (q.sh(-x0), x1 - x0)
            size = q.h if vert else q.w
            c = min(size * .45, 180) if not ext else size * .9
            out.append((n, 0 if i == 0 else c, 0 if i == len(regions) - 1 else c, size, ext))
        return out

    def delims(b):
        s, t = b.s, b.t
        td = t * .88

        def paren(H, T=td):
            w = 120 + H * .075
            h = H / 2
            p = pen(f'M {w} {h+25} C {w*.33} {h*.66} 0 {h*.36} 0 0 C 0 {-h*.36} {w*.33} {-h*.66} {w} {-h-25}', T)
            return p & rect(-999, -h, 999, h)

        def lparen_asm(H, T):
            w, h, c = 330, H / 2, 900
            u = pen(f'M {w} {h+25} C {w*.33} {h-c*.34} 0 {h-c*.64} 0 {h-c} L 0 -1', T)
            return (u | u.fy()) & rect(-999, -h, 999, h)

        def brack(H, T=td, top=1, bot=1, w=None):
            h, w = H / 2, w or 150 + H * .03
            p = rect(0, -h, T, h)
            if top: p = p | rect(0, h - T, w, h)
            if bot: p = p | rect(0, -h, w, -h + T)
            return p

        def brace(H, T=td, w=None):
            h, w = H / 2, w or 180 + H * .035
            m, r = w * .5, min(H * .14, 210)
            u = pen(f'M {w} {h-T/2} L {w*.92} {h-T/2} C {m*1.05} {h-T/2} {m} {h-r*.45} {m} {h-r-T/2} L {m} {r} C {m} {r*.45} {m*.8} 0 {T*.3} 0', T)
            return u | u.fy()

        def moust(H, T=td):
            h, w = H / 2, 200 + H * .04
            m, r = w * .5, min(H * .14, 210)
            return pen(f'M {w} {h-T/2} L {w*.92} {h-T/2} C {m*1.05} {h-T/2} {m} {h-r*.45} {m} {h-r-T/2} L {m} {-h+r+T/2} C {m} {-h+r*.45} {m*.95} {-h+T/2} {w*.08} {-h+T/2} L 0 {-h+T/2}', T)

        def group(H, T=td):
            h, w = H / 2, 150 + H * .03
            r = min(H * .2, 260)
            return pen(f'M {w} {h-T/2} C {w*.4} {h-T/2} 0 {h-r*.45} 0 {h-r} L 0 {-h+r} C 0 {-h+r*.45} {w*.4} {-h+T/2} {w} {-h+T/2}', T)

        def tort(H, T=td):
            h, w = H / 2, 130 + H * .03
            c = min(H * .13, 200)
            return (line([(w + 40, h - T*.6 + 40*c/w), (0, h - c), (0, -h + c), (w + 40, -h + T*.6 - 40*c/w)], T) & rect(-999, -h, w, h))

        def angle(H, T=td):
            h, w = H / 2, 170 + H * .075
            return line([(w * 1.2, h * 1.2), (0, 0), (w * 1.2, -h * 1.2)], T) & rect(-999, -h, 9999, h)

        bar = lambda H, T=td, n=1: union(*[rect(i*(T + 72), -H/2, i*(T + 72) + T, H/2) for i in range(n)])
        sl = lambda H, T=td: line([(-H*.19, -H*.6), (H*.19, H*.6)], T) & rect(-9999, -H/2, 9999, H/2)

        def dbl(f, g=None):
            return lambda H, T=td: f(H, T) | (f(H, T).sh(g or T + 62) if f is not brack else P())

        def wbrack(H, T=td):
            T = min(T, 80)
            w = 215 + H * .03
            return brack(H, T, w=w) | rect(T + 58, -H/2, 2*T + 58, H/2)

        def wparen(H, T=td):
            T = min(T, 80)
            p = paren(H, T)
            return p | (rect(p.box[2] - T - 5, -H/2, p.box[2] - 5, H/2))

        def wbrace(H, T=td):
            T = min(T, 80)
            p = brace(H, T, 230 + H * .035)
            return p | rect(p.box[2] - T, -H/2, p.box[2], H/2)

        def wtort(H, T=td):
            T = min(T, 80)
            p = tort(H, T)
            return p | tort(H, T).sh(T + 58)

        def zimg(H, T=td):
            p = paren(H, T)
            return (group(H, T) | rect(group(H, T).box[2] - T, -H/2, group(H, T).box[2], H/2))

        def zbind(H, T=td):
            p = angle(H, T)
            return p | rect(p.box[2] - T*.6, -H/2, p.box[2] + T*.4, H/2)

        def tick(top, H, T=td):
            p = brack(H, T, w=230)
            y = H/2 if top else -H/2
            sg = -1 if top else 1
            return p | line([(T, y + sg*200), (230, y + sg*T*.5)], T*.8) & rect(0, -H/2, 230, H/2)

        base = {}
        F = lambda f: (lambda H, T=td: f(H, T).fx())

        AIR = 115        # extra space outside enlarged paired delimiters

        def reg(cp, f, name, src=None, lr=(70, 40), n=6, air=(0, 0)):
            """A delimiter: base glyph plus DELIM sizes."""
            l, r = lr
            if src:
                p, w = s.src(src, True)
                b.glyphs[name] = (p, w)
            else:
                b.put(name, f(H0).sh(0, MID), l, r)
            b.cmap[cp] = name
            v = [name]
            for i, H in enumerate(DELIM[:n]):
                v.append(b.put(f'{name}.v{i+1}', f(H, td * (1 + .035 * (i + 1))).sh(0, s.A), l + air[0], r + air[1]))
            b.vvar[name] = v

        def pair(a, z, f, na, nz, src=(None, None), lr=(70, 40)):
            reg(a, f, na, src[0], lr, air=(AIR, 0))
            reg(z, F(f), nz, src[1], lr[::-1], air=(0, AIR))

        Ta = td * 1.22
        pair(0x28, 0x29, paren, 'parenleft', 'parenright', '()', (78, 34))
        pair(0x5B, 0x5D, brack, 'bracketleft', 'bracketright', '[]', (92, 34))
        pair(0x7B, 0x7D, brace, 'braceleft', 'braceright', '{}', (44, 44))
        pair(0x2308, 0x2309, lambda H, T=td: brack(H, T, 1, 0), 'ceilleft', 'ceilright', lr=(92, 34))
        pair(0x230A, 0x230B, lambda H, T=td: brack(H, T, 0, 1), 'floorleft', 'floorright', lr=(92, 34))
        pair(0x27E8, 0x27E9, angle, 'angleleft', 'angleright', lr=(60, 45))
        pair(0x27EA, 0x27EB, lambda H, T=td: angle(H, min(T, 80)) | angle(H, min(T, 80)).sh(min(T, 80) * 1.1 + 85), 'dblangleleft', 'dblangleright', lr=(60, 45))
        pair(0x27E6, 0x27E7, wbrack, 'dblbracketleft', 'dblbracketright', lr=(85, 34))
        pair(0x27EE, 0x27EF, group, 'groupleft', 'groupright', lr=(80, 40))
        pair(0x23B0, 0x23B1, moust, 'moustacheleft', 'moustacheright', lr=(50, 50))
        pair(0x2772, 0x2773, tort, 'tortleft', 'tortright', lr=(80, 40)); pair(0x27EC, 0x27ED, wtort, 'wtortleft', 'wtortright', lr=(80, 40))
        pair(0x2983, 0x2984, wbrace, 'wbraceleft', 'wbraceright', lr=(44, 70)); pair(0x2985, 0x2986, wparen, 'wparenleft', 'wparenright', lr=(70, 70))
        pair(0x2987, 0x2988, zimg, 'zimgleft', 'zimgright', lr=(70, 70)); pair(0x2989, 0x298A, zbind, 'zbindleft', 'zbindright', lr=(60, 70))
        pair(0x298B, 0x298C, lambda H, T=td: brack(H, T, w=180) | rect(0, -H/2 - T*.8 - 70, 180, -H/2 - 70), 'brackubarleft', 'brackubarright', lr=(85, 40))
        pair(0x298D, 0x2990, lambda H, T=td: tick(1, H, T), 'bracktickul', 'bracktickur', lr=(85, 40)); pair(0x298F, 0x298E, lambda H, T=td: tick(0, H, T), 'bracktickll', 'bracktickLR', lr=(85, 40))
        pair(0x2991, 0x2992, lambda H, T=td: angle(H, T) | s.dot(150 + H*.09, 0, s.rd*.9), 'angdotleft', 'angdotright', lr=(60, 45))
        lp = lambda H, T: paren(H, min(T, 72))
        pair(0x2993, 0x2994, lambda H, T=td: lp(H, T) | line([(210 + H*.12, 170), (15, 0), (210 + H*.12, -170)], min(T, 72)), 'parenless', 'parengtr', lr=(60, 40))
        pair(0x2995, 0x2996, lambda H, T=td: lp(H, min(T, 60)) | lp(H, min(T, 60)).sh(105) | line([(120, 150), (330, 0), (120, -150)], min(T, 60)), 'dblparengtr', 'dblparenless', lr=(60, 40))
        pair(0x2997, 0x2998, lambda H, T=td: tort(H, T).filled() | poly((0, H/2 - min(H*.13, 200)), (130 + H*.03, H/2), (130 + H*.03 - 40, H/2 - 160), (130 + H*.03 - 40, -H/2 + 160), (130 + H*.03, -H/2), (0, -H/2 + min(H*.13, 200))), 'btortleft', 'btortright', lr=(80, 40))
        pair(0x29FC, 0x29FD, lambda H, T=td: pen(f'M {180+H*.06} {H*.5} C {130+H*.04} {H*.2} 90 {H*.05} 0 0 C 90 {-H*.05} {130+H*.04} {-H*.2} {180+H*.06} {-H*.5}', T), 'curvangleft', 'curvangright', lr=(60, 45))
        reg(0x7C, bar, 'bar', '|'); reg(0x2016, lambda H, T=td: bar(H, T, 2), 'dblbar', lr=(75, 75)); reg(0x2980, lambda H, T=td: bar(H, T, 3), 'tplbar', lr=(75, 75))
        # relation-style bars grow too, and their base glyph is the operator form
        reg(0x2223, bar, 'divides', lr=(75, 75)); reg(0x2225, lambda H, T=td: bar(H, T, 2), 'parallel', lr=(75, 75))
        reg(0x2F, sl, 'slash', '/', (30, 30)); reg(0x5C, F(sl), 'backslash', '\\', (30, 30))
        b.vvar['uni2044'] = ['uni2044']
        # vertical arrows
        for cp, r, l, n, a in ((0x2191, 'c', '', 1, 90), (0x2193, 'c', '', 1, -90), (0x2195, 'c', 'c', 1, 90), (0x21D1, 'c', '', 2, 90), (0x21D3, 'c', '', 2, -90), (0x21D5, 'c', 'c', 2, 90)):
            nm = 'varrow%04X' % cp
            f = lambda H, T=td: s.AR(r, l, n=n, L=H).rot(a)
            s.t = min(s.t0, 340 / 3) if n == 2 else s.t0
            b.put(nm, f(s.AH).sh(0, s.A), 40, 40)
            b.vvar[nm] = [nm] + [b.put(f'{nm}.v{i+1}', f(H).sh(0, s.A), 40, 40) for i, H in enumerate(DELIM)]
            b.cmap[cp] = nm
            e = 420
            rg = [('b', -1000, -1000 + e, 0), ('x', -200, 200, 1), ('t', 1000 - e, 1000, 0)]
            b.vasm[nm] = b.cut(nm, f(2000), rg, l=40, r=40)
            s.t = s.t0
        # assemblies (heights chosen inside straight runs)
        Hs = 3000
        def asm(name, p, rg, lr, cps=()):
            b.vasm[name] = b.cut(name, p, rg, l=lr[0], r=lr[1])
            for c, (n, *_) in zip(cps, b.vasm[name]):
                b.cmap[c] = n
        three = lambda e=600: [('b', -1500, -1500 + e, 0), ('x', -200, 200, 1), ('t', 1500 - e, 1500, 0)]
        pa = lparen_asm(Hs, Ta)
        ba = brack(Hs, Ta, w=240)
        ca, fa = brack(Hs, Ta, 1, 0, 240), brack(Hs, Ta, 0, 1, 240)
        br = brace(Hs, Ta, 300)
        five = [('b', -1500, -950, 0), ('x', -750, -400, 1), ('m', -350, 350, 0), ('x', -750, -400, 1), ('t', 950, 1500, 0)]
        ga, ma, ta_ = group(Hs, Ta), moust(Hs, Ta), tort(Hs, Ta)
        for nm, p, rg, lr, cps in (('parenleft', pa, three(1050), (78, 34), (0x239D, 0x239C, 0x239B)), ('parenright', pa.fx(), three(1050), (34, 78), (0x23A0, 0x239F, 0x239E)),
                                   ('bracketleft', ba, three(), (92, 34), (0x23A3, 0x23A2, 0x23A1)), ('bracketright', ba.fx(), three(), (34, 92), (0x23A6, 0x23A5, 0x23A4)),
                                   ('braceleft', br, five, (44, 44), (0x23A9, 0x23AA, 0x23A8, 0x23AA, 0x23A7)), ('braceright', br.fx(), five, (44, 44), (0x23AD, 0x23AA, 0x23AC, 0x23AA, 0x23AB)),
                                   ('groupleft', ga, three(), (80, 40), ()), ('groupright', ga.fx(), three(), (40, 80), ()), ('moustacheleft', ma, three(), (50, 50), ()), ('moustacheright', ma.fx(), three(), (50, 50), ()),
                                   ('tortleft', ta_, three(), (80, 40), ()), ('tortright', ta_.fx(), three(), (40, 80), ()),
                                   ('dblbracketleft', wbrack(Hs, Ta), three(), (85, 34), ()), ('dblbracketright', wbrack(Hs, Ta).fx(), three(), (34, 85), ())):
            asm(nm, p, rg, (lr[0] + AIR * nm.endswith('left'), lr[1] + AIR * nm.endswith('right')), cps)
        for nm, p, lr, rg in (('ceilleft', ca, (92, 34), 't'), ('ceilright', ca.fx(), (34, 92), 't'), ('floorleft', fa, (92, 34), 'b'), ('floorright', fa.fx(), (34, 92), 'b')):
            r3 = three()
            asm(nm, p, [r3[1], r3[2]] if rg == 't' else [r3[0], r3[1]], (lr[0] + AIR * nm.endswith('left'), lr[1] + AIR * nm.endswith('right')))
        for nm, k in (('bar', 1), ('dblbar', 2), ('tplbar', 3), ('divides', 1), ('parallel', 2)):
            w = b.glyphs[nm + '.v1'][1] if k == 1 else None
            asm(nm, bar(Hs, Ta, k), [('b', -1000, -400, 0), ('x', -200, 200, 1)], (75, 75))
        # right-hand pieces whose extender is shared by code point only
        ip = rect(0, -200, t, 200)
        b.put('uni23AE', ip, 60, 60, 0x23AE); b.put('uni23AF', rect(0, s.A - t/2, 600, s.A + t/2), 0, 0, 0x23AF)
        b.put('uni23B8', rect(0, -300, td, 800), 0, 300, 0x23B8); b.put('uni23B9', rect(0, -300, td, 800), 300, 0, 0x23B9)

    def radicals(b):
        s, t = b.s, b.t
        td = min(t * .95, 105)

        def rad(H, i=0):
            h = H / 2
            x1, x2 = 235 + 12*i, 235 + 12*i + 175 + H * .055
            y = -h + H * (.5 if H < 1300 else .5 - .02*i - .04)
            p = line([(0, y - 45), (105, y), (x1, -h + td*.9), (x2, h - t/2), (x2 + 60, h - t/2)], td, join='miter', miter=3)
            cap = rect(x2 - td*.3, h - t, x2 + 70, h)
            return (p & rect(-99, -h, x2 + 70 - td, h) | cap) & rect(-99, -h, x2 + 70, h)

        def put(n, p):
            x0 = p.box[0]
            b.glyphs[n] = (p.sh(30 - x0), p.box[2] - x0 + 30)
        put('radical', rad(1000).sh(0, 310))
        for i, H in enumerate(RAD):
            put(f'radical.v{i+1}', rad(H, i + 1).sh(0, s.A))
        b.cmap[0x221A] = 'radical'
        b.vvar['radical'] = ['radical'] + [f'radical.v{i+1}' for i in range(len(RAD))]
        h = 1500
        x = 420
        p = line([(0, -480), (115, -430), (x - td*.2, -h + td), ], td, join='miter') | poly((x - td, -h), (x, -h), (x, h), (x - td, h)) | rect(x - td, h - t, x + 90, h)
        p = p & rect(-99, -h, x + 90, h)
        X0, X1 = p.box[0], p.box[2]
        parts = []
        for suf, lo, hi, ext in (('b', -h, -200, 0), ('x', 0, 400, 1), ('t', 1000, h, 0)):
            q = p & rect(-999, lo, 9999, hi)
            b.glyphs['radical.' + suf] = (q.sh(30 - X0, -q.box[1]), X1 - X0 + 30)
            c = 180 if not ext else 360
            parts.append(('radical.' + suf, 0 if suf == 'b' else c, 0 if suf == 't' else c, q.h, ext))
        b.vasm['radical'] = parts
        b.cmap[0x23B7] = 'radical.b'
        for cp, ch in ((0x221B, '3'), (0x221C, '4')):
            r, w = b.glyphs['radical']
            b.glyphs['uni%04X' % cp] = (r.sh(60) | s.small(ch, .5).sh(135, 430), w + 60)
            b.cmap[cp] = 'uni%04X' % cp

    def nary(b):
        s = b.s
        A = s.A
        t0 = b.t

        def thick(i): return (min(t0 * 1.06 + 5, t0 + 8), min(t0 * 1.2 + 10, t0 + 22))[i]

        def op_(cp, f, sizes=(1000, 1400), sb=50, ital=0, thin=1):
            n = 'uni%04X' % cp
            vs = []
            for i, H in enumerate(sizes):
                s.t = thick(i) * thin
                nm = n if i == 0 else n + '.disp'
                b.put(nm, f(H).center(None or 0, 0).sh(0, A), sb, sb)
                if ital:            # the engines pull subscripts left by this amount
                    b.ital[nm] = H * ital
                vs.append(nm)
            s.t = t0
            b.cmap[cp] = n
            b.vvar[n] = vs

        def summ(H, double=False):
            w, h, t = H * .39, H / 2, s.t
            e = t * .75                      # short vertical edge at the left corners
            run, dy = w * 1.2, h - e
            hx = t * math.hypot(run, dy) / dy        # horizontal width of a diagonal
            a = run - w - hx * .5                    # left notch
            xi = -w + hx + (t - e) / dy * (a + w)    # inner corner under the bar
            p = poly((-w, -h), (w, -h), (w, -h + t), (xi, -h + t), (a + hx, 0), (xi, h - t),
                     (w * .9, h - t), (w * .9, h), (-w, h), (-w, h - e), (a, 0), (-w, -h + e))
            if double:
                k = (a + w) / dy
                g = hx * 2 + 55                      # parallel copy of the diagonals
                top = -w - k * e
                p = p | poly((top + g, h), (top + g + hx, h), (a + g + hx, 0), (top + g + hx, -h), (top + g, -h), (a + g, 0))
            return p

        def prod(H):
            w, h, t = H * .39, H / 2, s.t
            return rect(-w, h - t, w, h) | rect(-w*.78 - t*.5, -h, -w*.78 + t*.5, h) | rect(w*.78 - t*.5, -h, w*.78 + t*.5, h)
        k = .92
        op_(0x2211, summ); op_(0x220F, prod); op_(0x2210, lambda H: prod(H).fy())
        op_(0x2140, lambda H: summ(H, True), thin=.8)
        op_(0x22C0, lambda H: s.wedge(H*.82, H*k)); op_(0x22C1, lambda H: s.vee(H*.82, H*k)); op_(0x22C2, lambda H: s.cap(H*.78, H*k)); op_(0x22C3, lambda H: s.cup(H*.78, H*k))
        op_(0x2A00, lambda H: s.o(s.dot(0, 0, H*.075 + s.t*.3), H*.47)); op_(0x2A01, lambda H: s.o(s.plus(H), H*.47)); op_(0x2A02, lambda H: s.o(s.times(H), H*.47))
        op_(0x2A03, lambda H: s.cup(H*.78, H*k) | s.dot(0, H*.06, H*.06 + s.t*.3)); op_(0x2A04, lambda H: s.cup(H*.78, H*k) | s.plus(H*.19).sh(0, H*.07)); op_(0x2A05, lambda H: s.sqcup(H*.76, H*k).fy()); op_(0x2A06, lambda H: s.sqcup(H*.76, H*k))
        op_(0x2A07, lambda H: s.wedge(H*.8, H*k).sh(-H*.2) | s.wedge(H*.8, H*k).sh(H*.2)); op_(0x2A08, lambda H: s.vee(H*.8, H*k).sh(-H*.2) | s.vee(H*.8, H*k).sh(H*.2)); op_(0x2A09, lambda H: s.times(H*.46))
        op_(0x2A0A, lambda H: (summ(H) | rect(-H*.36, -s.t/2, H*.36, s.t/2)))
        op_(0x2AFC, lambda H: s.vb(H, -H*.16) | s.vb(H) | s.vb(H, H*.16)); op_(0x2AFF, lambda H: s.hollow(rect(-H*.11, -H/2, H*.11, H/2)))
        b.put('uni2AFB', union(*[line([(i*(t0 + 55) - 130, -420), (i*(t0 + 55) + 130, 420)], t0) for i in range(3)]).sh(0, A), cp=0x2AFB)
        b.put('uni2AFD', union(*[line([(i*(t0 + 60) - 130, -420), (i*(t0 + 60) + 130, 420)], t0) for i in range(2)]).sh(0, A), cp=0x2AFD)
        b.put('uni2AFE', s.hollow(rect(-t0 - 40, -400, t0 + 40, 400)).sh(0, A), cp=0x2AFE)

        # integrals
        IS = (1250, 2050)
        hook = lambda H: H * .045 + 22 + s.t*.42      # radius of the integral's hooks

        def S(H, lean=5, end=37):
            """Straight stem leaning from upper left to lower right; each hook rises to
            its top, then follows a circle round to the angle end."""
            r, h, t = hook(H), H / 2, s.t
            m = -math.tan(math.radians(lean))
            top = h - t/2
            y0 = top - r * 1.75                      # the stem ends here
            cx = m * top + r * 1.02                  # centre of the hook
            u = pen(f'M 0 0 L {m*y0} {y0} C {m*(y0+r*.95)} {y0+r*.95} {cx-r*.56} {top} {cx} {top}', t)
            u = u | arc(cx, top - r, r, 91, end, t)
            return u | u.rot(180)
        gapi = lambda H: 1.8 * hook(H) + s.t * 1.2 + 45      # hooks clear the next stem
        multi = lambda n: (lambda H: union(*[S(H).sh((i - (n-1)/2) * gapi(H)) for i in range(n)]))
        I = lambda cp, f: op_(cp, f, IS, 40, .03)
        I(0x222B, S); I(0x222C, multi(2)); I(0x222D, multi(3)); I(0x2A0C, multi(4))
        rr = lambda H: H * .1 + 45
        I(0x222E, lambda H: S(H) | ring(0, 0, rr(H) + s.t*.5, s.t))
        ov = lambda H, n: s.hollow(union(rect(-(n-1)*gapi(H)/2, -rr(H), (n-1)*gapi(H)/2, rr(H)), ellipse(-(n-1)*gapi(H)/2, 0, rr(H)*1.0), ellipse((n-1)*gapi(H)/2, 0, rr(H)*1.0)).sc(1.15, 1.15))
        I(0x222F, lambda H: multi(2)(H) | ov(H, 2)); I(0x2230, lambda H: multi(3)(H) | ov(H, 3))
        hd = lambda H: s.HD * .55
        def arrowarc(H, a0, a1):
            r = rr(H) + s.t*.1
            sg = 1 if a1 > a0 else -1
            a = math.radians(a1)
            return arc(0, 0, r, a0, a1, s.t) | s.tipat(r*math.cos(a) - math.sin(a)*sg*55, r*math.sin(a) + math.cos(a)*sg*55, a1 + 90*sg + sg*14, hd(H))
        I(0x2231, lambda H: S(H) | arrowarc(H, 150, 10)); I(0x2A11, lambda H: S(H) | arrowarc(H, 30, 170))
        I(0x2232, lambda H: S(H) | ring(0, 0, rr(H) + s.t*.5, s.t) | s.tipat(rr(H), -60, -90, hd(H))); I(0x2233, lambda H: S(H) | ring(0, 0, rr(H) + s.t*.5, s.t) | s.tipat(rr(H), 60, 90, hd(H)))
        rb = lambda H, k=1: s.bar(H*.2*k + 60)
        I(0x2A0D, lambda H: S(H) | rb(H)); I(0x2A0E, lambda H: S(H) | rb(H).sh(0, s.t*.5 + 32) | rb(H).sh(0, -s.t*.5 - 32)); I(0x2A0F, lambda H: (S(H) | line([(-H*.1 - 30, -H*.05 - 10), (H*.1 + 30, H*.05 + 10)], s.t)))
        I(0x2A10, lambda H: (S(H) | rb(H, 1.4) | arc(0, 0, rr(H), 0, 180, s.t)))
        I(0x2A12, lambda H: S(H) | (s.sq(rr(H) + s.t*.4) & rect(0, -900, 900, 900)).fx()); I(0x2A13, lambda H: S(H) | arc(0, 0, rr(H), 90, 270, s.t)); I(0x2A14, lambda H: S(H) | arc(0, 0, rr(H), -90, 90, s.t) | s.dot(rr(H)*.45 + s.t*.5, 0, s.rd*.6)); I(0x2A15, lambda H: S(H) | s.dot(0, 0, rr(H)*.62))
        I(0x2A16, lambda H: S(H) | s.sq(rr(H) + s.t*.4)); I(0x2A17, lambda H: S(H) | s.AR('c', 'hd', L=H*.22 + 190, hd=hd(H)*1.2).fx()); I(0x2A18, lambda H: S(H) | s.times(rr(H))); I(0x2A19, lambda H: S(H) | s.cap(rr(H)*2 + s.t, rr(H)*2 + s.t)); I(0x2A1A, lambda H: S(H) | s.cup(rr(H)*2 + s.t, rr(H)*2 + s.t))
        # the bar counts towards the height, or TeX takes the text size for display
        barred = lambda H, d: S(H - 60 - s.t).sh(0, -d * (60 + s.t)/2) | s.bar(H*.22, d * (H - s.t)/2)
        I(0x2A1B, lambda H: barred(H, 1)); I(0x2A1C, lambda H: barred(H, -1)); I(0x2A0B, lambda H: summ(H*.72).sh(-H*.03) | S(H))
        # integral / summation pieces
        s.t = t0
        up = S(2050, 0)
        b.put('uni2320', (up & rect(-999, 0, 999, 2000)).sh(0, 0), 60, 60, 0x2320); b.put('uni2321', (up & rect(-999, -2000, 999, 0)), 60, 60, 0x2321)
        sm = summ(1400)
        b.put('uni23B2', sm & rect(-999, 0, 999, 999), 50, 50, 0x23B2); b.put('uni23B3', sm & rect(-999, -999, 999, 0), 50, 50, 0x23B3)

    def accents(b):
        s, t = b.s, b.t
        ta = min(t * .82, 88)
        Y = 572                     # underside of accents above x-height letters

        def put(n, p, cp=None):
            x0, _, x1, _ = p.box
            b.glyphs[n] = (p.sh(-x0), x1 - x0)
            b.acc[n] = -x0 if x0 < 0 < x1 else (x1 - x0) / 2
            if cp:
                b.cmap[cp] = n

        def src(cp):
            return s.src(chr(cp))
        # simple accents straight from the source
        for cp in (0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x307, 0x308, 0x309, 0x30A, 0x30C, 0x310, 0x312, 0x31A):
            put('uni%04X' % cp, src(cp).hcenter(), cp)
        put('uni0315', s.src(',').center().sh(0, 660), 0x315)

        def wide(cp, f, widths=WIDE, asm=None, base=True, under=False):
            n = 'uni%04X' % cp
            v = [n]
            if base:
                put(n, f(300), cp)
            for i, w in enumerate(widths):
                put(f'{n}.h{i+1}', f(w))
                v.append(f'{n}.h{i+1}')
            b.hvar[n] = v
            if asm:
                p, rg = asm
                b.hasm[n] = b.cut(n, p, rg, vert=False)

        def tent(w):
            h = 95 + w * .075
            return (line([(-w/2 - 60, Y - 60*h/(w/2)), (0, Y + h), (w/2 + 60, Y - 60*h/(w/2))], ta, miter=2) & rect(-w/2, 0, w/2, 2000))
        wide(0x302, tent, base=False); wide(0x30C, lambda w: tent(w).sh(0, -Y).fy().sh(0, Y + 95 + w*.075), base=False)

        def tilde(w, sg=1):
            h = 38 + w * .035
            x = w / 2
            return pen(f'M {-x} {-h} C {-x*.72} {h*1.9} {-x*.34} {h*1.5} 0 0 C {x*.34} {-h*1.5} {x*.72} {-h*1.9} {x} {h}', ta)
        up = lambda p, y=Y: p.sh(0, y - p.box[1])
        dn = lambda p, y=-90: p.sh(0, y - p.box[3])
        wide(0x303, lambda w: up(tilde(w)), base=False); wide(0x330, lambda w: dn(tilde(w)))
        brv = lambda w: up(pen(f'M {-w/2} {90+w*.06} C {-w*.3} {-10-w*.02} {w*.3} {-10-w*.02} {w/2} {90+w*.06}', ta))
        wide(0x306, brv, base=False); wide(0x311, lambda w: up(brv(w).fy()))
        # rules
        br = lambda w: rect(-w/2, 0, w/2, t)
        three = [('l', -300, -100, 0), ('x', -100, 100, 1)]
        for cp, f in ((0x305, lambda w: up(br(w), Y + 40)), (0x332, lambda w: dn(br(w)))):
            wide(cp, f, asm=(f(600), three))
        put('uni0333', dn(br(300) | br(300).sh(0, -t - 60)), 0x333)

        def cutw(f, e=260, mid=None):
            W = 2400
            if mid:
                return f(W), [('l', -W/2, -W/2 + e, 0), ('x', -800, -500, 1), ('m', -mid, mid, 0), ('y', 500, 800, 1), ('r', W/2 - e, W/2, 0)]
            return f(W), [('l', -W/2, -W/2 + e, 0), ('x', -150, 150, 1), ('r', W/2 - e, W/2, 0)]
        # arrows and harpoons
        hda = lambda w: min(120, 60 + w * .14) + t * .1
        def aw(r, l):
            def f(w):
                s.t = ta
                p = s.AR(r, l, L=w, hd=hda(w))
                s.t = s.t0
                return p
            return f
        for o, u, r, l in ((0x20D7, 0x20EF, 'c', ''), (0x20D6, 0x20EE, '', 'c'), (0x20E1, 0x34D, 'c', 'c')):
            f = aw(r, l)
            fo, fu = (lambda w, f=f: up(f(w))), (lambda w, f=f: dn(f(w)))
            wide(o, fo, asm=cutw(fo)); wide(u, fu, asm=cutw(fu))
        for o, r, l, d in ((0x20D1, 'u', '', up), (0x20D0, '', 'u', up), (0x20EC, 'd', '', dn), (0x20ED, '', 'd', dn)):
            f = aw(r, l)
            g = lambda w, f=f, d=d: d(f(w))
            wide(o, g, asm=cutw(g))
        # brackets, parentheses and braces
        td = t * .85
        def obrack(w): return rect(-w/2, 90, w/2, 90 + td) | rect(-w/2, 0, -w/2 + td, 95) | rect(w/2 - td, 0, w/2, 95)
        def oparen(w):
            c = min(w * .3, 420)
            return pen(f'M {-w/2} 0 C {-w/2+c*.35} 110 {-w/2+c*.7} 150 {-w/2+c} 150 L {w/2-c} 150 C {w/2-c*.7} 150 {w/2-c*.35} 110 {w/2} 0', td)
        def obrace(w):
            r, h = min(w * .2, 150), 105
            q = td / 2
            u = pen(f'M {-w/2+q} 0 C {-w/2+q} {h*.7} {-w/2+r*.45} {h} {-w/2+r+q} {h} L {-r} {h} C {-r*.45} {h} 0 {h*1.35} 0 {2*h+30}', td)
            return u | u.fx()
        def otort(w):
            c = min(w * .2, 130)
            return line([(-w/2, 0), (-w/2 + c, 120), (w/2 - c, 120), (w/2, 0)], td)
        ws = [500, 750, 1000, 1400, 1800, 2400]
        for o, u, f, e, m in ((0x23B4, 0x23B5, obrack, 260, None), (0x23DC, 0x23DD, oparen, 650, None), (0x23DE, 0x23DF, obrace, 330, 330), (0x23E0, 0x23E1, otort, 330, None)):
            fo, fu = (lambda w, f=f: up(f(w), Y + 40)), (lambda w, f=f: dn(f(w).fy(), -110))
            wide(o, fo, ws, cutw(fo, e, m)); wide(u, fu, ws, cutw(fu, e, m))
        put('uni23B6', up(obrack(400), 480) | dn(obrack(400).fy(), 380), 0x23B6); wide(0x20E9, lambda w: up(obrack(w)))
        # remaining marks
        d = lambda x, y=0: ellipse(x, y, s.rd * .82)
        for cp, n in ((0x20DB, 3), (0x20DC, 4)): put('uni%04X' % cp, up(union(*[d((i - (n-1)/2) * (120 + t*.35)) for i in range(n)]), Y + 20), cp)
        put('uni20E8', dn(union(*[d((i - 1) * (120 + t*.35)) for i in range(3)])), 0x20E8); put('uni20F0', up(s.ast(95)), 0x20F0); put('uni20E7', line([(-250, 700), (250, 700), (250, -60)], ta), 0x20E7)
        put('uni0338', s.slash(1000).sh(0, s.A), 0x338); put('uni20D2', s.vb(1000).sh(0, s.A), 0x20D2)

    def harrows(b):
        """Horizontal growth of arrows and rules."""
        s = b.s
        defs = {0x2192: ('c', '', 1), 0x2190: ('', 'c', 1), 0x2194: ('c', 'c', 1), 0x21D2: ('c', '', 2), 0x21D0: ('', 'c', 2), 0x21D4: ('c', 'c', 2), 0x21A6: ('c', '|', 1), 0x21A4: ('|', 'c', 1), 0x21AA: ('c', 'hu', 1), 0x21A9: ('hu', 'c', 1),
                0x21C0: ('u', '', 1), 0x21C1: ('d', '', 1), 0x21BC: ('', 'u', 1), 0x21BD: ('', 'd', 1), 0x21A0: ('C', '', 1), 0x219E: ('', 'C', 1), 0x2907: ('c', '|', 2), 0x2906: ('|', 'c', 2), 0x21DB: ('c', '', 3), 0x21DA: ('', 'c', 3)}
        fs = {cp: (lambda L, a=a: s.AR(a[0], a[1], n=a[2], L=L), a[2]) for cp, a in defs.items()}
        g = lambda: s.t*.5 + 48
        fs[0x21CC] = (lambda L: s.AR('u', L=L).sh(0, g()) | s.AR('u', L=L).rot(180).sh(0, -g()), 2)
        fs[0x21CB] = (lambda L: s.AR('d', L=L).rot(180).sh(0, g()) | s.AR('d', L=L).sh(0, -g()), 2)
        fs[0x21C4] = (lambda L: s.two(s.AR(L=L), s.AR(L=L).fx()), 2); fs[0x21C6] = (lambda L: s.two(s.AR(L=L).fx(), s.AR(L=L)), 2)
        fs[0x3D] = (lambda L: s.eq(L), 1); fs[0x2212] = (lambda L: s.bar(L), 1)
        b.hbase = {}
        for cp, (f, n) in fs.items():
            nm = 'harr%04X' % cp
            s.t = min(s.t0, 340 / (n + 1))
            v = [b.put(f'{nm}.h{i+1}', f(w).sh(0, s.A), 0, 0) for i, w in enumerate((1200, 1700, 2300))]
            asm = b.cut(nm, f(2400).sh(0, s.A), [('l', -1200, -750, 0), ('x', -150, 150, 1), ('r', 750, 1200, 0)], vert=False)
            b.hbase[cp] = (v, asm)
            s.t = s.t0
