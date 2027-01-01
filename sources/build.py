#!/usr/bin/env python3
"""Build the Sans Pro Math family from Source Sans Pro 3.006.

usage: build.py [Weight ...]
"""
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildMathTable
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont

from big import Big
import geom
from geom import *
from letters import BB, SCR, bbold, greek_extra, hebrew, script, weierstrass
from symbols import Sym

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAMILY, PS, VERSION = 'Sans Pro Math', 'SansProMath', '1.000'
# name: (usWeightClass, weight used for \mathbf, weight used for blackboard bold)
WEIGHTS = {'ExtraLight': (200, 'Semibold', 'ExtraLight'), 'Light': (300, 'Semibold', 'ExtraLight'), 'Regular': (400, 'Bold', 'Light'),
           'Semibold': (600, 'Black', 'Regular'), 'Bold': (700, 'Black', 'Regular'), 'Black': (900, 'Black', 'Regular')}
UPPER, LOWER, DIGITS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz', '0123456789'
GREEK = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡϴΣΤΥΦΧΨΩ∇αβγδεζηθικλμνξοπρςστυφχψω∂ϵϑϰϕϱϖ'      # order of U+1D6A8...
HOLES = {0x1D49D: 0x212C, 0x1D4A0: 0x2130, 0x1D4A1: 0x2131, 0x1D4A3: 0x210B, 0x1D4A4: 0x2110, 0x1D4A7: 0x2112, 0x1D4A8: 0x2133, 0x1D4AD: 0x211B, 0x1D4BA: 0x212F, 0x1D4BC: 0x210A, 0x1D4C4: 0x2134,
         0x1D455: 0x210E, 0x1D53A: 0x2102, 0x1D53F: 0x210D, 0x1D545: 0x2115, 0x1D547: 0x2119, 0x1D548: 0x211A, 0x1D549: 0x211D, 0x1D551: 0x2124}


def find_source(name):
    d = os.environ.get('SOURCE_SANS_DIR')
    if d:
        return os.path.join(d, name)
    r = subprocess.run(['kpsewhich', name], capture_output=True, text=True).stdout.strip()
    if not r:
        sys.exit(f'{name} not found: it is in TeX Live up to 2025 (package "sourcesanspro"); otherwise set SOURCE_SANS_DIR, see README')
    return r


class Face:
    """A Source Sans font as a supplier of outlines."""
    cache = {}

    def __init__(f, weight, italic=False):
        stem = {('Regular', True): 'RegularIt'}.get((weight, italic), weight + ('It' if italic else ''))
        f.font = TTFont(find_source(f'SourceSansPro-{stem}.otf'))
        ver = f.font['name'].getDebugName(5)
        if not ver.startswith('Version 3.'):
            sys.exit(f'need Source Sans Pro 3.x, found {ver}')
        f.cmap, f.gs = f.font.getBestCmap(), f.font.getGlyphSet()
        f.italic, f.memo = italic, {}
        f.angle = -f.font['post'].italicAngle if italic else 0

    @classmethod
    def get(cls, w, it=False):
        if (w, it) not in cls.cache:
            cls.cache[w, it] = cls(w, it)
        return cls.cache[w, it]

    def glyph(f, name):
        if name not in f.memo:
            q = Path()
            f.gs[name].draw(q.getPen(glyphSet=f.gs))
            q.simplify(fix_winding=True)
            f.memo[name] = (P(q), f.gs[name].width)
        return f.memo[name]

    def __call__(f, ch, adv=False, probe=False):
        if probe:
            return ord(ch) in f.cmap
        n = f.cmap[ord(ch)]
        # Mathematical code points distinguish the two theta and phi shapes; the text
        # face swaps theta and changes the default phi in its italics.
        if ch in 'φϕ':
            n = 'phi.a' if (ch == 'φ') != f.italic else 'phi'
        elif ch in 'θϑ' and f.italic:
            n = 'uni03D1' if ch == 'θ' else 'theta'
        r = f.glyph(n)
        return r if adv else r[0]


def build(weight):
    cls_, boldw, bbw = WEIGHTS[weight]
    up, it, bup, bit = Face.get(weight), Face.get(weight, True), Face.get(boldw), Face.get(boldw, True)
    bx = lambda c: up(c).box
    m, p, e, l = bx('−'), bx('+'), bx('='), bx('<')
    t = m[3] - m[1]
    axis = round((m[1] + m[3]) / 2)
    sym = Sym(t, (p[2] - p[0]) / 2, e[3] - e[1] - t, l[3] - l[1], up, axis)
    big = Big(sym)
    G = {'.notdef': (sym.sq(250).sh(290, 330), 580), 'space': (P(), up.gs[up.cmap[32]].width)}
    cmap = {0x20: 'space', 0xA0: 'space'}
    ital, acc, aliases = {}, {}, {}

    def add(cp, shape, adv, name=None, a=None, ic=None):
        n = name or ('uni%04X' % cp if cp < 0x10000 else 'u%05X' % cp)
        G[n] = (shape, adv)
        cmap[cp] = n
        if a is not None:
            acc[n] = a
        if ic:
            ital[n] = ic
        return n

    # 1. everything useful from the upright text face
    want = set(range(0x21, 0x7F)) | set(range(0xA1, 0x180)) | set(range(0x391, 0x3CA)) | {0x3D1, 0x3D5, 0x3DD, 0x131, 0x237} | set(range(0x2010, 0x2070)) | {0x20AC, 0x2113}
    want |= {0x2070, *range(0x2074, 0x2080)} | set(range(0x2080, 0x208A)) | {0x2202, 0x2203, 0x2200, 0x2264, 0x2265}
    um = unicode_math_symbols()
    want |= {c for c in um if c < 0x1D400}
    for c in sorted(want & set(up.cmap)):
        s_, w = up(chr(c), True)
        if not s_.empty:
            add(c, s_, w)
    # 2. drawn symbols override the text face, then delimiters and operators
    for c in sym.defs:
        s_, w = sym.build(c)
        add(c, s_, w)
    # 2b. pieces used by mathtools (\xmapsto, \xhookrightarrow, \xhookleftarrow): amsmath/mathtools
    # build these arrows from \mapstochar, \lhook and \rhook, which are old cmsy characters and
    # print wrong glyphs with unicode-math; sanspromath.sty points them at these glyphs.
    sym.t = sym.t0
    bar = sym.bar(sym.t0).rot(90) if False else sym.vb(2 * sym.HD * .95, 0, 0)
    add(0xE08D, bar.sh(34 - bar.box[0], sym.A), round(sym.t0), name='mapstochar')   # next glyph starts at its right edge
    lh = sym.AR('', 'hu', L=520)
    lhs = lh.sh(34 - lh.box[0], sym.A)
    add(0xE08E, lhs, round(lhs.box[2] + 133 - 40), name='lhook')                    # \joinrel = -3mu = -167, 40 overlap
    rh = lh.fx()
    rhs = rh.sh(-rh.box[0], sym.A)
    add(0xE08F, rhs, round(rhs.box[2] + 34), name='rhook')
    for n, (s_, w) in big.glyphs.items():
        G[n] = (s_, w)
    cmap.update(big.cmap)
    ital.update(big.ital)
    acc.update(big.acc)

    # 3. letters
    def letter(cp, face, ch, extra=None):
        s_, w = extra[ch] if extra and ch in extra else face(ch, True)
        x0, y0, x1, y1 = s_.box
        k = math.tan(math.radians(face.angle)) if face.italic else 0
        ic = max(0, round(x1 - w + 24)) if face.italic else 0
        a = w / 2 if not k else (x0 + x1) / 2 + k * (y1 - y0) * .18
        add(cp, s_, w, a=a, ic=ic if ic > 4 else 0)

    ex = {f: greek_extra(f, tt, f.angle) for f, tt in ((up, t), (it, t))}
    tb = bup('−').box
    tb = tb[3] - tb[1]
    exb = {f: greek_extra(f, tb, f.angle) for f in (bup, bit)}
    E_ = {**ex, **exb}
    nabla = lambda f: (f('Δ').slant(-f.angle).center().fy().sh(0, 328).slant(f.angle), f('Δ', True)[1])
    for f in E_:
        nb, w = nabla(f)
        nb = nb.sh((w - nb.w) / 2 - nb.box[0])
        E_[f]['∇'] = (nb, w)
    for c in range(0x391, 0x3CA):
        if c in up.cmap:
            letter(c, up, chr(c))
    for ch in 'ϖϱϰϵϴϜ':
        letter(ord(ch), up, ch, E_[up])
    for ch in LOWER + UPPER + DIGITS:
        letter(ord(ch), up, ch)
    be = E_[up]['ϵ']
    add(0x3F6, be[0].fx().sh(be[1]), be[1])

    def latin(base, face, caps=True):
        for i, ch in enumerate(UPPER + LOWER):
            cp = HOLES.get(base + i, base + i)
            letter(cp, face, ch)
    latin(0x1D400, bup); latin(0x1D434, it); latin(0x1D468, bit)
    alias = lambda cp, target: cmap.__setitem__(cp, cmap[target])
    for i in range(52):          # the family is already sans serif
        alias(0x1D5A0 + i, ord((UPPER + LOWER)[i])); alias(0x1D5D4 + i, 0x1D400 + i)
        alias(0x1D608 + i, HOLES.get(0x1D434 + i, 0x1D434 + i)); alias(0x1D63C + i, 0x1D468 + i)
    for i in range(10):
        letter(0x1D7CE + i, bup, DIGITS[i]); alias(0x1D7E2 + i, 0x30 + i); alias(0x1D7EC + i, 0x1D7CE + i)
    for base, f in ((0x1D6A8, bup), (0x1D6E2, it), (0x1D71C, bit)):
        for i, ch in enumerate(GREEK):
            letter(base + i, f, ch, E_[f])
    for i in range(58):
        alias(0x1D756 + i, 0x1D6A8 + i); alias(0x1D790 + i, 0x1D71C + i)
    letter(0x1D7CA, bup, 'Ϝ', E_[bup]); letter(0x1D7CB, bup, 'ϝ')
    letter(0x1D6A4, it, 'ı'); letter(0x1D6A5, it, 'ȷ')
    # Planck constant over 2 pi
    h, hw = it('h', True)
    b = h.box
    add(0x210F, h | line([(b[0] + 5, 505), (b[0] + 285, 600)], t * .9), hw, ic=ital.get('uni210E'))
    # fixed-width letters: source shapes on a common advance
    MW = 560
    for i, ch in enumerate(UPPER + LOWER + DIGITS):
        s_, w = up(ch, True)
        if ch in 'iIlj':
            s_ = mono_serif(ch, s_, t)
        if s_.w > MW - 50:
            s_ = s_.sc((MW - 50) / s_.w, 1)
        x = s_.box
        add((0x1D670 + i) if i < 52 else 0x1D7F6 + i - 52, s_.sh((MW - x[0] - x[2]) / 2), MW)
    # blackboard bold
    bbf, bbi = Face.get(bbw), Face.get(bbw, True)
    for i, ch in enumerate(UPPER + LOWER + DIGITS):
        cp = HOLES.get(0x1D538 + i, 0x1D538 + i) if i < 52 else 0x1D7D8 + i - 52
        s_, w = bbold(ch, bbf)
        add(cp, s_, round(w), a=w / 2)
    for cp, ch in ((0x213C, 'π'), (0x213D, 'γ'), (0x213E, 'Γ'), (0x213F, 'Π')):
        s_, w = bbold(ch, bbf)
        add(cp, s_, round(w))
    for cp, ch in ((0x2145, 'D'), (0x2146, 'd'), (0x2147, 'e'), (0x2148, 'i'), (0x2149, 'j')):
        s_, w = bbold(ch, bbf)
        add(cp, s_.slant(it.angle), round(w), ic=max(0, round(s_.slant(it.angle).box[2] - w + 24)))
    # script
    for base, tk in ((0x1D49C, t * .88 + 4), (0x1D4D0, tb * .92 + 4)):
        tk = min(tk, 112)
        for i, ch in enumerate(UPPER + LOWER):
            s_, w = script(ch, tk)
            add(HOLES.get(base + i, base + i), s_, round(w), a=s_.box[0] + s_.w * .56, ic=28 if ch.isupper() else 0)
    for c, (s_, w) in hebrew(t).items():
        add(c, s_, w)
    add(0x2118, *weierstrass(t))
    add(0x3C, *sym.build(0x3C)); add(0x3E, *sym.build(0x3E))

    # 4. primes: text-size marks plus lower, larger alternates for script sizes
    pr, pw = up('′', True)
    x0, y0, x1, y1 = pr.box
    step = max(105, (x1 - x0) * .55 + t * .75)
    subs = {}
    for base, mir in ((0x2032, 0), (0x2035, 1)):
        for k in range(1, 5 if not mir else 4):
            cp = {0: (0x2032, 0x2033, 0x2034, 0x2057), 1: (0x2035, 0x2036, 0x2037)}[mir][k - 1]
            q = union(*[pr.sh(i * step) for i in range(k)])
            q = q.fx() if mir else q
            q = q.sh(45 - q.box[0])
            n = add(cp, q, q.w + 80)
            z = q.sc(1.35)
            z = z.sh(20 - z.box[0], 25 - z.box[1])
            G[n + '.st'] = (z, z.w + 40)
            subs[n] = n + '.st'

    # 5. stretching
    vvar = {k: v for k, v in big.vvar.items() if k in G and len(v) > 1}
    hvar = dict(big.hvar)
    hasm = dict(big.hasm)
    for cp, (v, asm) in big.hbase.items():
        hvar[cmap[cp]] = [cmap[cp]] + v
        hasm[cmap[cp]] = asm
    height = lambda n: G[n][0].h
    width = lambda n: G[n][0].w

    order = ['.notdef', 'space'] + sorted(n for n in G if n not in ('.notdef', 'space'))
    used = set(cmap.values())
    # drop glyphs nothing refers to
    ref = used | set(subs) | set(subs.values()) | {'.notdef', 'space'}
    for d in (vvar, hvar):
        for v in d.values(): ref |= set(v)
    for d in (big.vasm, hasm):
        for v in d.values(): ref |= {x[0] for x in v}
    order = [n for n in order if n in ref]

    cs, metrics, bounds = {}, {}, {}
    for n in order:
        shp, adv = G[n]
        adv = max(0, round(adv))
        pen_ = T2CharStringPen(adv, None, roundTolerance=.5)
        if not shp.empty:
            # wind counter-clockwise outer contours, as PostScript outlines require
            q = Path(); q.addPath(shp.p)
            q.convertConicsToQuads(.1)
            q.simplify(fix_winding=True, clockwise=False)
            q.draw(pen_)
            bounds[n] = q.bounds
            lsb = round(q.bounds[0])
        else:
            lsb = 0
        cs[n] = pen_.getCharString()
        metrics[n] = (adv, lsb)

    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    ps = f'{PS}-{weight}'
    ribbi = weight in ('Regular', 'Bold')
    lic = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: http://scripts.sil.org/OFL'
    copy_ = "Copyright 2026 Joel A. Kulesza. Portions copyright 2010-2020 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'."
    fb.setupCFF(ps, {'FullName': f'{FAMILY} {weight}', 'FamilyName': FAMILY, 'Weight': weight, 'version': VERSION, 'Copyright': copy_, 'isFixedPitch': False}, cs, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1024, descent=-400)
    names = dict(copyright=copy_, familyName=FAMILY if ribbi else f'{FAMILY} {weight}', styleName=weight if ribbi else 'Regular', uniqueFontIdentifier=f'{VERSION};{ps}', fullName=f'{FAMILY} {weight}', version=f'Version {VERSION}', psName=ps,
                 description='OpenType math companion to a humanist sans-serif text family.', licenseDescription=lic, licenseInfoURL='http://scripts.sil.org/OFL')
    if not ribbi:
        names.update(typographicFamily=FAMILY, typographicSubfamily=weight)
    fb.setupNameTable(names)
    y1 = max(v[3] for v in bounds.values()); y0 = min(v[1] for v in bounds.values())
    fb.setupOS2(sTypoAscender=750, sTypoDescender=-250, sTypoLineGap=200, usWinAscent=1100, usWinDescent=500, usWeightClass=cls_, fsType=0, sxHeight=round(bx('x')[3]), sCapHeight=round(bx('H')[3]),
                fsSelection=0x20 if weight == 'Bold' else 0x40, achVendID='NONE')
    fb.setupPost(underlinePosition=-75, underlineThickness=50)
    f = fb.font
    f['OS/2'].recalcCodePageRanges(f)     # Windows applications look at these
    f['head'].macStyle = 1 if weight == 'Bold' else 0
    f['head'].fontRevision = 1.0
    f['OS/2'].recalcUnicodeRanges(f)

    # MATH table
    xh, ch_ = round(bx('x')[3]), round(bx('H')[3])
    rule = round(t)
    C = dict(ScriptPercentScaleDown=72, ScriptScriptPercentScaleDown=56, DelimitedSubFormulaMinHeight=1300, DisplayOperatorMinHeight=1380, MathLeading=150, AxisHeight=axis,
             AccentBaseHeight=xh, FlattenedAccentBaseHeight=ch_, SubscriptShiftDown=200, SubscriptTopMax=390, SubscriptBaselineDropMin=130, SuperscriptShiftUp=380, SuperscriptShiftUpCramped=300,
             SuperscriptBottomMin=125, SuperscriptBaselineDropMax=260, SubSuperscriptGapMin=170, SuperscriptBottomMaxWithSubscript=390, SpaceAfterScript=45,
             UpperLimitGapMin=130, UpperLimitBaselineRiseMin=150, LowerLimitGapMin=140, LowerLimitBaselineDropMin=580,
             StackTopShiftUp=450, StackTopDisplayStyleShiftUp=690, StackBottomShiftDown=350, StackBottomDisplayStyleShiftDown=690, StackGapMin=190, StackDisplayStyleGapMin=400,
             StretchStackTopShiftUp=300, StretchStackBottomShiftDown=590, StretchStackGapAboveMin=130, StretchStackGapBelowMin=130,
             FractionNumeratorShiftUp=430, FractionNumeratorDisplayStyleShiftUp=700, FractionDenominatorShiftDown=370, FractionDenominatorDisplayStyleShiftDown=690, FractionNumeratorGapMin=70, FractionNumDisplayStyleGapMin=140,
             FractionRuleThickness=rule, FractionDenominatorGapMin=70, FractionDenomDisplayStyleGapMin=140, SkewedFractionHorizontalGap=300, SkewedFractionVerticalGap=60,
             OverbarVerticalGap=130, OverbarRuleThickness=rule, OverbarExtraAscender=50, UnderbarVerticalGap=130, UnderbarRuleThickness=rule, UnderbarExtraDescender=50,
             RadicalVerticalGap=90, RadicalDisplayStyleVerticalGap=140, RadicalRuleThickness=rule, RadicalExtraAscender=50, RadicalKernBeforeDegree=60, RadicalKernAfterDegree=-210, RadicalDegreeBottomRaisePercent=62)
    va = lambda d, size: {k: [(n, size(n)) for n in v] for k, v in d.items()}
    aa = lambda d: {k: ([(n, 1 if x else 0, round(s0), round(e0), round(z)) for n, s0, e0, z, x in v], 0) for k, v in d.items() if k in ref}
    ext = {n for d in (vvar,) for v in d.values() for n in v[1:]}
    buildMathTable(f, constants=C, italicsCorrections={k: round(v) for k, v in ital.items() if k in ref and round(v)}, topAccentAttachments={k: round(v) for k, v in acc.items() if k in ref},
                   extendedShapes=ext, minConnectorOverlap=30, vertGlyphVariants=va(vvar, height), horizGlyphVariants=va(hvar, width), vertGlyphAssembly=aa(big.vasm), horizGlyphAssembly=aa(hasm))
    dtl = {'i': 'uni0131', 'j': 'uni0237'}
    fea = 'languagesystem DFLT dflt; languagesystem math dflt; languagesystem latn dflt;\nfeature ssty {\n' + ''.join(f'  sub {a} by {z};\n' for a, z in subs.items()) + '} ssty;\nfeature dtls {\n' + \
        f"  sub {cmap[0x69]} by {cmap[0x131]};\n  sub {cmap[0x6A]} by {cmap[0x237]};\n  sub {cmap[0x1D456]} by {cmap[0x1D6A4]};\n  sub {cmap[0x1D457]} by {cmap[0x1D6A5]};\n}} dtls;\n"
    fb.addOpenTypeFeatures(fea)
    os.makedirs(os.path.join(ROOT, 'fonts'), exist_ok=True)
    out = os.path.join(ROOT, 'fonts', ps + '.otf')
    fb.save(out)
    if geom.FAILED:
        sys.exit(f'{ps}: {len(geom.FAILED)} boolean operations failed their checks: {geom.FAILED[:5]}')
    um_ = unicode_math_symbols()
    print(f'{ps}: {len(order)} glyphs, {len(cmap)} code points, {len(um_ & set(cmap))}/{len(um_)} unicode-math symbols')
    return out


def mono_serif(ch, p, t):
    b = p.box
    m = (b[0] + b[2]) / 2
    if ch == 'I':
        return p | rect(m - 160, 0, m + 160, t) | rect(m - 160, b[3] - t, m + 160, b[3])
    if ch == 'i':
        return p | rect(m - 160, 0, m + 160, t) | rect(m - 150, 486 - t, m, 486)
    if ch == 'l':
        x = p.spans(400)[0]
        m = (x[0] + x[1]) / 2
        return (p & rect(-99, 60, 999, 999)) | rect(x[0], 0, x[1], 100) | rect(m - 160, 0, m + 160, t) | rect(m - 150, b[3] - t, m, b[3])
    x = p.spans(300)[0]
    return p | rect(x[0] - 130, 486 - t, x[1], 486)


_um = None


def unicode_math_symbols():
    global _um
    if _um is None:
        path = subprocess.run(['kpsewhich', 'unicode-math-table.tex'], capture_output=True, text=True).stdout.strip()
        _um = {int(x, 16) for x in re.findall(r'UnicodeMathSymbol\{"([0-9A-Fa-f]+)\}', open(path).read())}
    return _um


if __name__ == '__main__':
    todo = sys.argv[1:] or list(WEIGHTS)
    if len(todo) == 1:
        build(todo[0])
    else:                       # weights are independent; leave one core free
        with ProcessPoolExecutor(max(1, min(len(todo), (os.cpu_count() or 2) - 1))) as pool:
            list(pool.map(build, todo))
