import sys, math
sys.path.insert(0, '.'); from draw import *
from PIL import Image
W = 24
def tube(g, pts, w0, w1, tone_fn):
    # pts: centreline; width tapers w0->w1
    n = len(pts) - 1
    for y in range(W):
        for x in range(W):
            best = None
            for i in range(n):
                (ax, ay), (bx, by) = pts[i], pts[i+1]
                dx, dy = bx-ax, by-ay; L2 = dx*dx+dy*dy
                t = max(0, min(1, ((x+.5-ax)*dx + (y+.5-ay)*dy) / L2))
                px, py = ax+t*dx, ay+t*dy
                d = math.hypot(x+.5-px, y+.5-py)
                u = (i + t) / n; r = w0 + (w1-w0)*u
                if d <= r and (best is None or d/r < best[0]):
                    L = math.sqrt(L2); nx, ny = -dy/L, dx/L
                    s = ((x+.5-px)*nx + (y+.5-py)*ny) / r      # -1..1 across
                    best = (d/r, s, nx, ny, u)
            if best:
                _, s, nx, ny, u = best
                lx, ly = -0.7, -0.7                              # light from upper-left
                lit = s*(nx*lx + ny*ly)
                g[y][x] = tone_fn(lit, x, y, u)
def sea(lit, x, y, u):
    if lit > 0.45: return 'w' if (x*3 + y*5) % 7 == 0 else 'c'
    if lit > -0.25: return 'c' if (x + y) % 5 == 0 and lit > 0.1 else 'u'
    return 'n'
g = [['.']*W for _ in range(W)]
# serpent: tail curl at left, coil on the ground, hump under the rider, neck rising to the head at right
tube(g, [(2.5,12),(2,16),(4,19.5),(9,20.5),(15,20),(18.5,17.5),(18.5,13.5),(17.5,9.5)], 1.2, 3.0, sea)
tube(g, [(6,16),(10,16.5),(15,15.5)], 2.6, 2.6, sea)
for y,row in enumerate(g): g[y] = ''.join(row)
def over(g, art, ox, oy):
    g = [list(r) for r in g]
    for j, r in enumerate(art):
        for i, c in enumerate(r):
            if c != ' ': g[oy+j][ox+i] = c
    return [''.join(r) for r in g]
HEAD = [          # sea-dragon head facing right, gold fin crest, open jaw
 "  yy    ",
 " yybcc  ",
 " ybcccww",
 " ucwcrcc",
 " uccccck",
 " uuccnww",
 "  uun.  ",
 "  nn    "]
g = over(g, HEAD, 15, 3)
RIDER = [         # Tiberon: finned helm, grey plate, sea-cloak, trident
 "     y y y ",
 "     y y y ",
 "     yyyyy ",
 " w w   y   ",
 " wdlw  y   ",
 "dllwlk y   ",
 "dllkss y   ",
 "dlkkbs y   ",
 "ndlllbdy   ",
 "nulwllly   ",
 "nudlll y   ",
 "nudldd y   ",
 " uddb  y   ",
 "  dkb  b   ",
 "   kk      "]
g = over(g, RIDER, 5, 0)
g[22] = '....____________________'[:W]; g[22] = '...' + '_'*16 + '.....'
F = grid(g, W)
# preview: original 22 big, current 98 big, new draft
import orig, sprites2_classes as SC
os.chdir(ROOT)
Z = 8; im = Image.new('RGB', (3*(24*Z+16), 24*Z+40), (74,110,60))
paste(im, orig.frames(orig.tiles(22))[3], 0, 30, Z)
paste(im, SC.big_frames(98)[0], 24*Z+16, 30, Z)
paste(im, F, 2*(24*Z+16), 30, Z)
from PIL import ImageDraw
d = ImageDraw.Draw(im)
for i, t in enumerate(('orig 22', 'now 98', 'draft')): d.text((i*(24*Z+16)+4, 8), t, fill=(255,255,255))
im.save(ROOT + '/out/review/hero/tide1.png')
print('\n'.join(''.join(c) for c in g))
