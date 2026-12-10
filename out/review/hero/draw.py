"""letter grids -> palette frames with auto black outline; preview vs original"""
import sys, os
ROOT=os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/'); sys.path[:0]=[ROOT+'/out/review/spr', ROOT+'/tools', ROOT+'/saga']
from pixelart import RGB0
M = {'.':0,'l':1,'d':2,'s':3,'b':4,'c':5,'u':6,'y':7,'r':8,'g':9,'G':10,'m':11,'p':12,'n':13,'k':14,'w':15,'_':-1,'+':-5,'*':-15}
def grid(rows, W):
    rows = [r.ljust(W, '.') for r in rows]
    for i, r in enumerate(rows): assert len(r) == W, (i, len(r), r)
    px = [[M[c] for c in r] for r in rows]
    H = len(px); out = [r[:] for r in px]
    for y in range(H):
        for x in range(W):
            if px[y][x] == 0 and any(0 <= y+dy < H and 0 <= x+dx < W and px[y+dy][x+dx] > 0 and px[y+dy][x+dx] != 2 + 100
                                     for dy, dx in ((0,1),(1,0),(0,-1),(-1,0))):
                out[y][x] = 14
    # '_' = ground shadow (dark grey, no outline); '+' light blue glow, '*' white sparkle (no outline)
    return [[(2 if v == -1 else -v) if v < 0 else v for v in r] for r in out]
def paste(im, f, x, y, z):
    for j, r in enumerate(f):
        for i, v in enumerate(r):
            if v: im.paste(RGB0[v], (x+i*z, y+j*z, x+i*z+z, y+j*z+z))
    return len(f[0])*z
