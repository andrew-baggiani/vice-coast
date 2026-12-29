# The name of the game as one drawing: two lines set to the same width, the lower one standing in water.
# Letters: Barlow Condensed (SIL Open Font License). usage: python3 gen/ui/logo.py <folder with the woff2 files> > site part (printed as two <svg>)
import sys, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
SRC = sys.argv[1]
def word(txt, w, track=-6, s=1.0, x0=0, y0=700):
    f = TTFont(f'{SRC}/barlow-condensed-latin-{w}-normal.woff2'); gs = f.getGlyphSet(); cm = f.getBestCmap(); x = 0; pen = SVGPathPen(gs, ntos=lambda v: '%.0f' % v)
    first = None
    for ch in txt:
        g = cm[ord(ch)]; adv, lsb = f['hmtx'][g]
        if first is None: first = lsb; x = -lsb
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x0 + x * s, y0))); x += adv + track
    from fontTools.pens.boundsPen import BoundsPen
    b = BoundsPen(gs); gs[cm[ord(txt[-1])]].draw(b); last = f['hmtx'][cm[ord(txt[-1])]][0]
    return pen.getCommands(), x - track - (last - b.bounds[2])
def wave(y, amp, W, n):
    s = f'M-60 {y}'; x = -60; k = 0; seg = (W + 120) / n
    while x < W + 60: s += f'q{seg/4:.0f} {(-amp if k % 2 else amp)*1.6:.0f} {seg/2:.0f} 0'; x += seg / 2; k += 1
    return s, x
def logo(top, low, i, label, wt=('600', '900'), gap=70):
    _, B = word(low, wt[1]); _, A = word(top, wt[0]); s = B / A; h1 = 700 * s; a, _ = word(top, wt[0], s=s, y0=h1); y0 = h1 + gap + 700; b, _ = word(low, wt[1], y0=y0); W = round(B); H = round(y0)
    yl = y0 - 262; w1, x1 = wave(yl, 11, W, 7); w2, x2 = wave(yl + 17, 11, W, 7)
    return (f'<svg class="{i}" viewBox="0 0 {W} {H+6}" role="img" aria-label="{label}"><defs><path id="{i}p" d="{b}"/><clipPath id="{i}a"><path d="{w1}V-20H-60z"/></clipPath><clipPath id="{i}b"><path d="{w2}V{H+90}H-60z"/></clipPath></defs>'
            f'<path fill="#fff" d="{a}"/><use href="#{i}p" fill="#fff" clip-path="url(#{i}a)"/><g clip-path="url(#{i}b)"><use href="#{i}p" fill="#7fe3dc" transform="translate({y0*.1228:.0f}) skewX(-7)"/></g></svg>')
print(logo('VICE', 'COAST', 'lgv', 'Vice Coast')); print(logo('VENICE', 'FLORIDA', 'lgt', 'Venice, Florida', ('700', '900'))); print(logo('VICE', 'COAST', 'lgc', 'Vice Coast'))
