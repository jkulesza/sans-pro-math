#!/usr/bin/env python3
"""Integrity checks on one built font: check.py Weight"""
import os, re, subprocess, sys
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
w = sys.argv[1]
f = TTFont(f'{R}/fonts/SansProMath-{w}.otf')
cm, gs, order = f.getBestCmap(), f.getGlyphSet(), set(f.getGlyphOrder())
bad = []
def info(g):
    b, a = BoundsPen(gs), AreaPen(gs)
    gs[g].draw(b); gs[g].draw(a)
    return b.bounds, a.value
I = {g: info(g) for g in order}
for g, (b, a) in I.items():
    if b is None:
        if g != 'space': bad.append(f'{g}: empty')
    elif a <= 0: bad.append(f'{g}: non-positive ink area {a:.0f}')
m = f['MATH'].table
v = m.MathVariants
for cov, cons, ax in ((v.VertGlyphCoverage, v.VertGlyphConstruction, 1), (v.HorizGlyphCoverage, v.HorizGlyphConstruction, 0)):
    for g, c in zip(cov.glyphs, cons):
        sizes = [r.AdvanceMeasurement for r in c.MathGlyphVariantRecord]
        if sizes != sorted(sizes): bad.append(f'{g}: variants not increasing {sizes}')
        for r in c.MathGlyphVariantRecord:
            b = I[r.VariantGlyph][0]
            if abs(b[ax + 2] - b[ax] - r.AdvanceMeasurement) > 2: bad.append(f'{r.VariantGlyph}: size mismatch')
        if c.GlyphAssembly:
            P = c.GlyphAssembly.PartRecords
            if not any(p.PartFlags & 1 for p in P): bad.append(f'{g}: assembly has no extender')
            for p in P:
                b = I[p.glyph][0]
                if abs(b[ax + 2] - b[ax] - p.FullAdvance) > 2: bad.append(f'{p.glyph}: part size mismatch')
                if ax and abs(b[1]) > 1: bad.append(f'{p.glyph}: part not on the baseline')
# distinct symbols must have distinct outlines (sans aliases and known twins aside)
from fontTools.pens.recordingPen import RecordingPen
seen = {}
for u, g in cm.items():
    p = RecordingPen(); gs[g].draw(p)
    seen.setdefault(str(p.value), {})[g] = u
dup = [' '.join(f'U+{u:04X}' for u in d.values()) for d in seen.values() if len(d) > 1]
t = open(subprocess.run(['kpsewhich', 'unicode-math-table.tex'], capture_output=True, text=True).stdout.strip()).read()
U = {int(x, 16) for x in re.findall(r'UnicodeMathSymbol\{"([0-9A-Fa-f]+)\}', t)}
print(f'{w}: {len(order)} glyphs, {len(U & set(cm))}/{len(U)} symbols, {len(bad)} problems, {len(dup)} sets of identical shapes')
for b in bad[:12]: print('  ', b)
if w == 'Regular': print('   identical:', '; '.join(dup))
sys.exit(bool(bad))
