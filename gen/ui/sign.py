# The name of the game is a beach sign. This draws what is printed on it (as outlines, so no font is needed later) and the flat version for the screen.
# Letters: Barlow Condensed and Barlow, which grew out of the lettering on Californian road signs and plates (SIL Open Font License).
# usage: python3 gen/ui/sign.py <folder with the @fontsource packages> <out folder>
import sys, math, random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
SRC, OUT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/') + '/'
W, H = 3200, 1560
F = {}
def font(fam, w):
    k = (fam, w)
    if k not in F: F[k] = TTFont(f'{SRC}/{fam}/files/{fam}-latin-{w}-normal.woff2')
    return F[k]
def line(txt, fam, w, x0, x1, base, cap=None, track=0, align='fit'):
    """txt between x0 and x1 with its feet on base. fit: as wide as the room; else the cap height is given. Returns path, cap height, boxes of every letter"""
    f = font(fam, w); gs = f.getGlyphSet(); cm = f.getBestCmap(); L = []; x = 0
    for ch in txt:
        g = cm[ord(ch)]; b = BoundsPen(gs); gs[g].draw(b); L.append((g, x, b.bounds)); x += f['hmtx'][g][0] + track
    ink = [q for q in L if q[2]]; a = ink[0][1] + ink[0][2][0]; z = ink[-1][1] + ink[-1][2][2]; CAP = f['OS/2'].sCapHeight or 700
    s = (x1 - x0) / (z - a) if align == 'fit' else cap / CAP; ox = x0 if align in ('fit', 'left') else x1 - (z - a) * s if align == 'right' else (x0 + x1 - (z - a) * s) / 2
    pen = SVGPathPen(gs, ntos=lambda v: '%.0f' % v); boxes = []
    for g, px, b in L:
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, ox + (px - a) * s, base)))
        boxes.append(None if not b else (ox + (px - a + b[0]) * s, base - b[3] * s, ox + (px - a + b[2]) * s, base - b[1] * s))
    return pen.getCommands(), CAP * s, boxes
BC = 'barlow-condensed'
M = 96                       # margin to the edge of the plate
band = (70, 402)             # the red strip
word, _, _ = line('WARNING', BC, 800, 0, W, 336, cap=196, track=70, align='middle')
top, foot = 492, 1262        # NO stands from here to here
no, _, bx = line('NO', BC, 900, M, 0, foot, cap=foot - top, track=6, align='left'); o = bx[1]
rx = o[2] + 110
low, h2, _ = line('ON DUTY', BC, 900, rx, W - M, foot)
lg, h1, _ = line('LIFEGUARD', BC, 900, rx, W - M, foot - h2 - 1)
gap = (foot - top) - h1 - h2
lg, h1, _ = line('LIFEGUARD', BC, 900, rx, W - M, top + h1)
tag, _, _ = line('SWIM AT YOUR OWN RISK', BC, 700, 0, W, 1452, cap=112, track=58, align='middle')
hole = ((o[0] + o[2]) / 2, (o[1] + o[3]) / 2, (o[2] - o[0]))
print('NO', [round(v) for v in o], 'gap', round(gap), 'cap', round(h1), round(h2), 'hole', [round(v) for v in hole])
RED, INK, WHITE = '#d63a17', '#15181c', '#f3efe6'
svg = lambda body, w=W, h=H, extra='': f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{extra}>{body}</svg>'
art = lambda red, ink, white: f'<rect width="{W}" height="{H}" fill="{white}"/><rect x="0" y="{band[0]}" width="{W}" height="{band[1]-band[0]}" fill="{red}"/><path fill="{white}" d="{word}"/><path fill="{red}" d="{no}"/><path fill="{ink}" d="{lg}{low}"/><path fill="{ink}" d="{tag}"/>'
open(OUT + 'print.svg', 'w').write(svg(art(RED, INK, WHITE)))
# where ink lies, for its thickness: white = printed
open(OUT + 'ink.svg', 'w').write(svg(f'<rect width="{W}" height="{H}"/><g fill="#fff"><rect x="0" y="{band[0]}" width="{W}" height="{band[1]-band[0]}"/><path d="{no}{lg}{low}{tag}"/></g><path d="{word}"/>'))
open(OUT + 'hole.txt', 'w').write(' '.join('%.1f' % v for v in hole))

# ---- the flat mark: NO with a hole shot through the O, LIFEGUARD over ON DUTY. The torn star is the same one as on the sheet (sign_wear.py)
def polar(cx, cy, f, n): return 'M' + 'L'.join('%.0f %.0f' % (cx + math.cos(a) * f(a), cy + math.sin(a) * f(a)) for a in (i / n * math.tau for i in range(n))) + 'z'
VW, VH = W - 2 * M, foot - top; cx, cy, cw = hole; r = cw * .245
def torn(a, k=1): t = math.atan2(math.sin(a), math.cos(a)); return r * 1.16 * k * (1 + .42 * abs(math.sin(t * 4.5 + 1.1)) ** 3 + .20 * math.sin(t * 3 + 2) + .10 * math.sin(t * 11))
def round_(a): return r * .98 * (1 + .035 * math.sin(3 * a + 1) + .03 * math.sin(7 * a) + .025 * math.sin(11 * a + 2))
def flat(cls, no_, rest, label, steel='#c3cad0'):
    star = polar(cx, cy, torn, 84); gone = polar(cx, cy, lambda a: torn(a, 1.10), 60); mid = polar(cx, cy, round_, 44)
    mask = f'<mask id="{cls}m" maskUnits="userSpaceOnUse" x="{M}" y="{top-20}" width="{VW}" height="{VH+40}"><path fill="#fff" d="{no}"/><path d="{gone}"/></mask>'
    shine = f'<path fill="#fff" fill-opacity=".85" d="M{cx-r*1.3:.0f} {cy-r*.1:.0f}L{cx-r*1.02:.0f} {cy-r*.1:.0f}A{r:.0f} {r:.0f} 0 0 1 {cx+r*.1:.0f} {cy-r*1.02:.0f}L{cx+r*.1:.0f} {cy-r*1.32:.0f}A{r*1.3:.0f} {r*1.3:.0f} 0 0 0 {cx-r*1.3:.0f} {cy-r*.1:.0f}z"/>'
    return f'<svg class="{cls}" viewBox="{M} {top-10} {VW} {VH+20}" role="img" aria-label="{label}"><defs>{mask}</defs><rect x="{M}" y="{top-8}" width="{o[2]-M+4:.0f}" height="{VH+16}" fill="{no_}" mask="url(#{cls}m)"/><path fill="{steel}" fill-rule="evenodd" d="{star}{mid}"/><path fill="{rest}" d="{lg}{low}"/></svg>'
open(OUT + 'mark.svg', 'w').write(flat('lgc', '#ff5b32', '#fff', 'No Lifeguard on Duty').replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
print(len(open(OUT + 'mark.svg').read()), 'characters in the flat mark')
