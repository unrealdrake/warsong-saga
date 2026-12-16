"""CONCEPT picture of a sky level (not engine data): floating islands over clouds, a marble sky citadel, rope bridges
(the only ground route) and flyer-only islets. Sky = terrain kind 'highmnt' in the real map (impassable for foot,
cavalry, swimmers; cost 1 for flyers); islands = normal ground. python saga/sky_concept.py -> out/review/maps/sky_concept.png"""
import os, sys, random, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from romlib import Rom
import gfx
from PIL import Image, ImageDraw, ImageFilter

rom = Rom(open(os.path.join(HERE, '..', 'rom', 'Warsong (USA).gen'), 'rb').read())
pal = gfx.palette(0x23DF4)
d = 0x23F10
while rom.o16(d) != 3: d += 18
G = gfx.decode_res(rom.o16(d + 2)) + gfx.decode_res(rom.o16(d + 4))


def tile(t):
    im = Image.new('RGB', (16, 16)); px = im.load()
    for s in range(4):
        tp = gfx.tile_px(G, t * 4 + s); tx, ty = (s & 1) * 8, (s >> 1) * 8
        for i, c in enumerate(tp): px[tx + i % 8, ty + i // 8] = pal[c]
    return im


W, H, S = 32, 48, 16
rnd = random.Random(5)
K = [['sky'] * W for _ in range(H)]


def island(cx, cy, rx, ry, k='land'):
    for y in range(H):
        for x in range(W):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 + rnd.uniform(-.12, .12): K[y][x] = k


def box(x0, y0, x1, y1, floor='floor'):
    for x in range(x0, x1 + 1):
        K[y0][x] = K[y1][x] = 'wallh'
    for y in range(y0, y1 + 1):
        K[y][x0] = 'walll'; K[y][x1] = 'wallr'
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1): K[y][x] = floor


def bridge(x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            K[y][x] = 'bridgeV' if x0 == x1 else 'bridgeH'


# --- the archipelago, north (enemy) to south (heroes)
island(16, 8, 12, 7)                                   # the sky citadel island
box(8, 2, 24, 11)                                      # citadel wall
box(14, 3, 18, 6)                                      # keep
for (x, y) in ((8, 2), (24, 2), (8, 11), (24, 11)): box(x - 1 if x == 24 else x, y - 1 if y == 11 else y, x + 2 if x == 24 else x + 2, y + 2 if y == 2 else y + 1)
K[11][15] = K[11][16] = 'floor'; K[6][16] = 'floor'
island(7, 21, 5, 4); island(25, 19, 5, 4)              # two mid islands (ruined temple / orchard)
box(23, 16, 27, 20); K[20][25] = 'floor'
island(16, 30, 7, 4)                                   # the middle isle: a crossroads
box(13, 27, 19, 31, 'floor'); K[31][16] = 'floor'
island(8, 40, 6, 5); island(24, 41, 6, 5)              # the heroes' landing
island(16, 45, 8, 3)
island(2, 33, 2, 2); island(30, 33, 2, 2); island(30, 7, 2, 2) ; island(2, 10, 2, 2)   # flyer-only islets
bridge(15, 12, 16, 17); island(16, 18, 3, 2)           # citadel gate -> bridge -> small isle
bridge(10, 21, 13, 21) if False else None
bridge(11, 19, 14, 19); bridge(18, 19, 22, 19)         # isle -> mid islands
bridge(16, 20, 16, 26)                                 # down to the crossroads isle
bridge(10, 31, 12, 31); bridge(20, 31, 22, 31); bridge(8, 32, 8, 35); bridge(24, 32, 24, 36)
bridge(10, 41, 21, 41); bridge(16, 38, 16, 44)
for _ in range(60):                                    # trees, stones on the land
    x, y = rnd.randrange(W), rnd.randrange(H)
    if K[y][x] == 'land' and rnd.random() < .5: K[y][x] = 'tree'

# --- sky background: a vertical gradient with clouds
bg = Image.new('RGB', (W * S, H * S)); px = bg.load()
top, bot = pal[10], pal[11]
for y in range(H * S):
    t = y / (H * S)
    for x in range(W * S):
        px[x, y] = tuple(int(top[i] * (1 - .55 * t) + bot[i] * .55 * t) for i in range(3))
cl = Image.new('L', (W * S, H * S), 0); dc = ImageDraw.Draw(cl)
for _ in range(120):
    cx, cy = rnd.randrange(W * S), rnd.randrange(H * S); w = rnd.randint(20, 70)
    for k in range(4): dc.ellipse([cx + k * w // 3 - w // 3, cy - w // 5 + (k % 2) * 4, cx + k * w // 3 + w // 3, cy + w // 5], fill=255)
cl = cl.point(lambda v: 255 if v > 128 else 0)
white = Image.new('RGB', bg.size, pal[15]); grey = Image.new('RGB', bg.size, pal[5])
bg.paste(grey, (0, 3), cl); bg.paste(white, (0, 0), cl)            # a light cloud with a grey underside, pixel-hard like the game
out = bg.copy()
land = [13, 13, 13, 47, 48]
T = {k: tile(v) for k, v in dict(wallh=40, walll=45, wallr=46, floor=43, tree=18, bridgeV=33, bridgeH=34).items()}
dr = ImageDraw.Draw(out)
for y in range(H):
    for x in range(W):
        k = K[y][x]
        if k == 'sky': continue
        if k == 'land': out.paste(tile(rnd.choice(land)), (x * S, y * S))
        else:
            if k == 'tree': out.paste(tile(13), (x * S, y * S))
            out.paste(T[k], (x * S, y * S), None if k != 'tree' else T[k].convert('L').point(lambda v: 255 if v > 0 else 0))
# rock undersides: every land cell with sky below grows stalactites
rock, dark = pal[2], pal[4]
for y in range(H - 1):
    for x in range(W):
        if K[y][x] not in ('sky', 'bridgeV', 'bridgeH') and K[y + 1][x] == 'sky':
            hgt = rnd.randint(8, 22)
            for i in range(S):
                hh = hgt - abs(i - 8) * hgt // 10
                for j in range(max(0, hh)):
                    if (y + 1) * S + j < H * S: out.putpixel((x * S + i, (y + 1) * S + j), dark if j > hh - 4 else rock)
out.resize((W * 24, H * 24), Image.NEAREST).save(os.path.join(HERE, '..', 'out', 'review', 'maps', 'sky_concept.png'))
print('ok')
