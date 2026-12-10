"""render original class sprites (22/37 tiles) with palette line 0: python orig.py OUT.png [classes]"""
import sys, os
ROOT = os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/'); os.chdir(ROOT)
sys.path.insert(0, ROOT + '/tools'); sys.path.insert(0, ROOT + '/saga')
import gfx
from pixelart import RGB0
R = gfx.R
def o16(a): return int.from_bytes(R[a:a+2], 'big')
def tiles(cid):
    return gfx.decode_res(o16(0x2C48C + 2 * cid))
def frame(data, t0, n=2):
    px = [[0]*(8*n) for _ in range(8*n)]
    k = t0
    for tx in range(n):
        for ty in range(n):
            p = gfx.tile_px(data, k); k += 1
            for y in range(8):
                for x in range(8): px[ty*8+y][tx*8+x] = p[y*8+x]
    return px
def frames(data):
    nt = len(data)//32
    fr = [frame(data, 0), frame(data, 4)]
    w = [[0]*16 for _ in range(8)]
    for k in range(2):
        p = gfx.tile_px(data, 8+k)
        for y in range(8):
            for x in range(8): w[y][k*8+x] = p[y*8+x]
    fr.append(w)
    if nt >= 37:
        for f in range(3): fr.append(frame(data, 10+9*f, 3))
    else:
        for f in range(3): fr.append(frame(data, 10+4*f))
    return fr
def render(rows, path, Z=4, bg=(80,120,80)):
    # rows: list of (label, frames)
    W = max(sum(len(f[0])+4 for f in fr) for _, fr in rows) + 4
    H = sum(max(len(f) for f in fr)+4 for _, fr in rows) + 4
    img = [[bg]*W for _ in range(H)]
    y0 = 2
    for _, fr in rows:
        x0 = 2
        for f in fr:
            for y, row in enumerate(f):
                for x, v in enumerate(row):
                    if v: img[y0+y][x0+x] = RGB0[v]
            x0 += len(f[0]) + 4
        y0 += max(len(f) for f in fr) + 4
    rgb = bytearray()
    for row in img:
        line = bytearray()
        for c in row: line += bytes(c)*1
        line = b''.join(bytes(line[3*i:3*i+3])*Z for i in range(W))
        rgb += line*Z
    gfx.write_png(path, W*Z, H*Z, rgb)
if __name__ == '__main__':
    cl = [int(c) for c in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(0, 91)
    rows = []
    for c in cl:
        try: rows.append((c, frames(tiles(c))))
        except Exception as e: print(c, e)
    render(rows, sys.argv[1])
