import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import arch6
from draw import *
# Archsage 100 - battle frames 24x24 [stand, strike, rear]. S = v6 (no staff: lightning gathering between the palms).
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
def clear(g, x0, y0, x1, y1):
    for y in range(y0, y1):
        for x in range(x0, x1): g[y][x] = '.'
S = cp(arch6.S)
# ---- strike: both arms flung straight out, palms open, the bolt tearing out of them to the frame's edge
A = cp(S)
clear(A, 18, 4, 24, 14)
put(A, 8, 14, 'kuuuuuyss')                 # far arm, longer
put(A, 9, 14, 'knnnnnkk')
put(A, 10, 14, 'kuuunnnyss')               # near arm, longer
put(A, 11, 14, 'knnnnnnkk'); put(A, 12, 15, 'knnk')
put(A, 9, 22, 'ww'); put(A, 8, 23, 'c'); put(A, 10, 23, 'c')   # the bolt leaving the palms
for x, y in ((21, 6), (23, 12), (20, 13)): A[y][x] = '+'
A[5][22] = '*'
# ---- rear: the arms drawn back to the chest, the lightning swelling into a crackling knot, arcs licking up
B = cp(S)
clear(B, 14, 3, 24, 14)
for y in range(8, 13): put(B, y, 14, 'n')
put(B, 8, 14, 'kuuyss'); put(B, 9, 14, 'knnkk')
put(B, 10, 14, 'kuuuyss'); put(B, 11, 14, 'knnnkk'); put(B, 12, 15, 'knk')
put(B, 4, 20, 'c'); put(B, 5, 19, 'cw'); put(B, 6, 20, 'wc'); put(B, 7, 19, 'cww'); put(B, 8, 20, 'wwc')
put(B, 9, 19, 'cwwc'); put(B, 10, 21, 'wc'); put(B, 11, 20, 'c')
for x, y in ((22, 3), (23, 6), (18, 4), (23, 10), (22, 12)): B[y][x] = '+'
for x, y in ((21, 2), (17, 6)): B[y][x] = '*'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
# ---- walk 16x16: the ancestor's walk head rows 0-5 pixel for pixel (without his staff), the new body: purple mantle
# behind with the red lining, navy robe with the gold seam, the hands thrust forward with a spark between them
import orig
L = '.ldsbcuyrgGmpnkw'
OW = [[''.join(L[v] for v in r) for r in orig.frames(orig.tiles(27))[k]] for k in (0, 1)]
def walk(k, legs, dy=0):
    g = [list('.' * 16) for _ in range(16)]
    for y in range(6):
        for x, c in enumerate(OW[0][y][:11]):
            if c != '.' and y + dy < 16: g[y + dy][x] = c
    body = {6: "kpkkkyyyykk", 7: "kpkunnnnykkuuyss", 8: "kppkunnnynknnkk", 9: "kppkunnnynk", 10: "kppkkkrkkyk",
            11: "kppkunnnnyk", 12: "kprkunnnnnyk", 13: "krpkunnnnnyk"}
    body.update(legs)
    for y, r in sorted(body.items()):
        Y = y + dy if y < 14 else y
        if Y < 16: put(g, Y, 0, r)
    for (x, y), c in {(15, 6): '+', (15, 8): 'c', (14, 5): '*'}.items():
        if 0 <= y + dy < 16: g[y + dy][x] = c
    return [''.join(r) for r in g]
W1 = walk(0, {14: "krpkyyyyyyyk", 15: ".kk.kddk.kddk"})
W2 = walk(1, {14: "kryyyyyyyyk", 15: "....kddkddk"}, 1)
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile 16x8: a jagged horizontal bolt, white core in a light-blue glow (no outline, like the originals)
PROJ_R = ["................",
          "....c.......c...",
          "c..cwc.....cwc..",
          "wccw.wc...cw.wcc",
          ".ww...wccww...ww",
          "........ww......",
          "................",
          "................"]
_M = dict(zip(L, range(16)))
PROJ = [[_M[c] for c in r] for r in PROJ_R]
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    Z = 8
    im = Image.new('RGB', (3 * (24 * Z + 16), 24 * Z + 24), (74, 110, 60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(zip(BIG, ('stand', 'strike', 'rear'))):
        paste(im, f, i * (24 * Z + 16), 20, Z); d.text((i * (24 * Z + 16) + 4, 4), t, fill=(255, 255, 255))
    im.save(ROOT + '/out/review/hero/arch_frames.png')
    os.chdir(ROOT)
    Og = orig.frames(orig.tiles(27))
    Z = 8; im = Image.new('RGB', (1300, 2 * (24 * Z + 40) + 90), (74, 110, 60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((Og[:3], Og[3:6], 'original 27 Arch Mage'), (SMALL + [PROJ], BIG, 'Archsage 100 (new)'))):
        y = 10 + row * (24 * Z + 40); d.text((4, y), lab, fill=(255, 255, 255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    im.save(ROOT + '/out/review/hero/arch_sheet.png')
    # map: walk cycle on terrain, game scale x4 (+ MP4: the phone may not animate a GIF)
    mf = []
    for i in range(8):
        im = Image.new('RGB', (64 * 4, 24 * 4), (36, 108, 36))
        paste(im, SMALL[i % 2], (8 + i * 4) * 4, 4 * 4, 4)
        mf.append(im)
    mf[0].save(ROOT + '/out/review/hero/arch_map.gif', save_all=True, append_images=mf[1:], duration=220, loop=0)
    import subprocess
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '3', '-i', ROOT + '/out/review/hero/arch_map.gif',
                    '-vf', 'fps=25,format=yuv420p', ROOT + '/out/review/hero/arch_map.mp4'], check=True)
