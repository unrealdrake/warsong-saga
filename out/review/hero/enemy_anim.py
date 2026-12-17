"""Battle and map GIFs for enemy drafts: python enemy_anim.py herald6 wyrm12"""
import sys, os, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import io, contextlib
from draw import *
from PIL import Image, ImageDraw
mods = sys.argv[1:] or ['herald6', 'wyrm12']
with contextlib.redirect_stdout(io.StringIO()):
    ms = [importlib.import_module(m) for m in mods]
os.chdir(ROOT)
import orig
Z = 4; W, H = 200, 88
SKY, GRASS = (72, 144, 216), (36, 108, 36)
ENEMY = orig.frames(orig.tiles(2))[3]
for name, m in zip(mods, ms):
    S, A, F = m.BIG; P = m.PROJ; hy = 40 - len(S)
    def scene(hero, proj_x=None, hit=False, step=0):
        im = Image.new('RGB', (W*Z, H*Z), SKY)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 40*Z, W*Z, 64*Z], fill=GRASS)
        d.rectangle([0, 64*Z, W*Z, H*Z], fill=(30, 90, 30))
        paste(im, hero, 20*Z, hy*Z, Z)
        if not hit or step % 2 == 0:
            paste(im, [r[::-1] for r in ENEMY], 160*Z, 24*Z, Z)
        if proj_x is not None: paste(im, P, proj_x*Z, (hy + 6)*Z, Z)
        paste(im, m.SMALL[step % 2], (20 + (step * 4) % 140)*Z, 68*Z, Z)
        return im
    fr, du = [], []; t = [0]
    def add(hero, ms_, **kw): fr.append(scene(hero, step=t[0] // 1, **kw)); du.append(ms_); t[0] += 1
    for _ in range(3): add(S, 260)
    for _ in range(2): add(A, 220)
    for x in range(44, 156, 8): add(A if x < 90 else S, 50, proj_x=x)
    for _ in range(4): add(S, 90, hit=True)
    for _ in range(3): add(S, 260)
    for _ in range(2): add(A, 220)
    for x in range(44, 156, 8): add(A if x < 90 else S, 50, proj_x=x)
    for _ in range(4): add(S, 90, hit=True)
    for _ in range(2): add(S, 260)
    for _ in range(4): add(F, 300)
    out = ROOT + '/out/review/hero/%s_battle.gif' % name
    fr[0].save(out, save_all=True, append_images=fr[1:], duration=du, loop=0); print(out)
