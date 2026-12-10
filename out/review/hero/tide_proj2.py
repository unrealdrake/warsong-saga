import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
TRIDENT = [            # the Tide Lord hurls his trident; sea water streams off it
".uu......kkkkk..",
"...ccuu.kyyyywk.",
"kkkkkkkkkykkkkk.",
"yyyyyyyyyyyyyyyw",
"kkkkkkkkkykkkkk.",
"...ccuu.kyyyywk.",
".uu......kkkkk..",
"....cc..........",
]
WAVE = [               # a breaker rolling at the enemy, foam curling over the front
"........kkkk....",
"......kkwwwwk...",
"....kkcccuucwk..",
"..kkccuuunnucwk.",
"kkcccuunnk.kucwk",
"wcccuunnk...kuck",
"cuuuunnnk...kwk.",
"nnnnnnnnnkkkk...",
]
for P in (TRIDENT, WAVE):
    for r in P: assert len(r) == 16, r
PXS = {'trident': [[M[c] for c in r] for r in TRIDENT], 'wave': [[M[c] for c in r] for r in WAVE]}
if __name__ == '__main__':
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        import tide_sheet
    os.chdir(ROOT)
    import orig
    Z = 4; W, H = 200, 64
    ENEMY = [r[::-1] for r in orig.frames(orig.tiles(2))[0]]
    EH = [r[::-1] for r in orig.frames(orig.tiles(2))[3]]
    S, A, B = tide_sheet.BIG
    for name, P in PXS.items():
        def scene(hero, px=None, hit=False, enemy=ENEMY):
            im = Image.new('RGB', (W*Z, H*Z), (72, 144, 216))
            ImageDraw.Draw(im).rectangle([0, 40*Z, W*Z, H*Z], fill=(36, 108, 36))
            paste(im, hero, 16*Z, 18*Z, Z); paste(im, enemy, 160*Z, 26*Z, Z)
            if px is not None: paste(im, P, px*Z, 26*Z, Z)
            return im
        fr, du = [], []
        def add(im, ms): fr.append(im); du.append(ms)
        add(scene(S), 500); add(scene(B), 350); add(scene(A), 150)
        for x in range(38, 156, 8): add(scene(A if x < 70 else S, px=x), 45)
        add(scene(S, enemy=EH), 250); add(scene(S), 600)
        fr[0].save(ROOT + '/out/review/hero/tide_battle_%s.gif' % name, save_all=True, append_images=fr[1:], duration=du, loop=0)
        fr[8].save(ROOT + '/out/review/hero/tide_battle_%s.png' % name)
    big = Image.new('RGB', (2*(16*14+20), 8*14), (74, 110, 60))
    for i, P in enumerate(PXS.values()): paste(big, P, i*(16*14+20), 0, 14)
    big.save(ROOT + '/out/review/hero/tide_proj2.png')
