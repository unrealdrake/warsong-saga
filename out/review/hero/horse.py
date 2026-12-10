"""horse silhouette from anatomical control points -> filled, shaded letter grid (side view, facing right)"""
import sys, os, math; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
W = 24
def inside(pts, x, y):
    c = False; n = len(pts)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i+1) % n]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1) + x1: c = not c
    return c
def seg_d(px, py, a, b):
    (ax, ay), (bx, by) = a, b; dx, dy = bx-ax, by-ay
    t = max(0, min(1, ((px-ax)*dx + (py-ay)*dy) / (dx*dx + dy*dy)))
    return math.hypot(px-ax-t*dx, py-ay-t*dy)
# body + neck + head as one outline (x right, y down); ground at y=23
BODY = [(1.0,11.0),(4,9.6),(9,10.2),(12.5,9.4),(15,6.5),(17.2,3.2),(18.2,1.8),(19.2,2.6),(21.5,5.0),(23.6,7.4),(23.4,8.8),(21.6,9.0),
        (19.8,8.0),(18.6,9.4),(18.4,12.5),(17.4,15.6),(13,16.2),(8,16.2),(4.5,16.8),(1.8,16.0),(0.6,13.5)]
EAR = [(17.6,2.4),(17.4,0.2),(18.6,1.8)]
# legs: polylines with widths (thigh -> hock -> hoof)
LEGS = [([(3.6,14.0),(2.8,18.4),(3.4,22.2)], [3.2,1.8,1.6]),     # near hind, hock back
        ([(6.6,15.0),(7.4,18.8),(7.0,22.2)], [2.6,1.6,1.6]),     # far hind
        ([(15.4,14.5),(15.2,19.0),(15.4,22.2)], [2.8,1.7,1.6]),  # near fore, straight
        ([(17.2,14.5),(18.8,18.2),(18.2,20.8)], [2.4,1.6,1.6])]  # far fore, lifted
TAIL = [((1.2,11.5),(0.4,15.5),(0.8,18.5))]
def fill():
    g = [['.']*W for _ in range(W)]
    for y in range(W):
        for x in range(W):
            px, py = x+.5, y+.5
            if inside(BODY, px, py) or inside(EAR, px, py): g[y][x] = 'l'
            if seg_d(px, py, (1.4,11.0), (0.6,14.5)) < 1.1 or seg_d(px, py, (0.6,14.5), (1.0,18.6)) < 0.8: g[y][x] = 'L'
            for pts, ws in LEGS:
                for i in range(len(pts)-1):
                    if seg_d(px, py, pts[i], pts[i+1]) <= (ws[i]+ws[i+1])/2 * 0.5: g[y][x] = 'L' if pts is not LEGS[1][0] and pts is not LEGS[3][0] else 'D'
    # tone: light from upper-left
    out = [r[:] for r in g]
    for y in range(W):
        for x in range(W):
            c = g[y][x]
            if c == '.': continue
            up = y == 0 or g[y-1][x] == '.'; left = x == 0 or g[y][x-1] == '.'
            down = y == W-1 or g[y+1][x] == '.'; right = x == W-1 or g[y][x+1] == '.'
            if c == 'D': out[y][x] = 'd' if not left else 'l'
            elif up or (left and not down): out[y][x] = 'w'
            elif down or right: out[y][x] = 'd'
            else: out[y][x] = 'l' if c == 'L' or y > 12 else 'w'
    return out
if __name__ == '__main__':
    g = fill()
    rows = [''.join(r) for r in g]
    print('\n'.join(rows))
    F = grid(rows, W)
    os.chdir(ROOT)
    im = Image.new('RGB', (24*10+80, 24*10), (74,110,60))
    paste(im, F, 0, 0, 10); paste(im, F, 24*10+20, 20, 2)
    im.save(ROOT + '/out/review/hero/horse1.png')
