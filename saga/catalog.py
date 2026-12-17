"""Render the structure catalogue: python saga/catalog.py -> out/review/maps/catalog/*.png (each structure quilted through
the real map pipeline on a small field).  Look at the pictures; that is the test."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from romlib import Rom
from mapgen import Sketch, quilt, seams, tidy, repair, bridges, render
import mapsP1
import structures as S
OUT = os.path.join(HERE, '..', 'out', 'review', 'maps', 'catalog')


def demos():
    def v1(m):
        m.fill('grass'); m.blob('trees', 3, 3, 4, seed=1); m.blob('trees', 44, 30, 5, seed=2)
        k = S.village(m, 6, 5, 40, 27, seed=4, houses=8, ts=2)
        m.path('road', [(0, k['street'][0][1]), (3, k['street'][0][1])], 2, wobble=0)
        return 2, m
    def c1(m):
        m.fill('grass'); m.blob('trees', 3, 30, 5, seed=1)
        k = S.castle(m, 6, 4, 29, 25, gate='s', moat=2, seed=3)
        m.path('road', [k['gate'], (k['gate'][0], 39)], 2, wobble=0); return 1, m
    def c2(m):
        m.fill('grass'); k = S.castle(m, 6, 4, 29, 25, gate='s', moat=2, state='ruined', seed=5)
        m.path('road', [k['gate'], (k['gate'][0], 39)], 2, wobble=0); return 1, m
    def f1(m):
        m.fill('grass'); m.blob('peak', 4, 4, 5, seed=3)
        S.farmstead(m, 4, 4, seed=1, ts=2); S.chapel(m, 24, 3, seed=2, ts=2); S.graveyard(m, 22, 18, 36, 26, ts=2, seed=3)
        S.mill(m, 4, 20, seed=3, ts=2); return 2, m
    def w1(m):
        m.fill('grass'); m.blob('hills', 12, 12, 7, seed=1); S.watchpost(m, 9, 9, seed=1)
        S.watchpost(m, 26, 22, seed=2, state='ruined'); S.camp(m, 8, 26, seed=1); return 3, m
    return [('village', 2, 48, 32, v1), ('castle', 1, 36, 40, c1), ('castle_ruined', 1, 36, 40, c2),
            ('farm_chapel_mill', 2, 44, 32, f1), ('watch_camp', 3, 36, 36, w1)]


def main():
    rom = Rom(open(os.path.join(HERE, '..', 'rom', 'Warsong (USA).gen'), 'rb').read())
    os.makedirs(OUT, exist_ok=True)
    for name, ts, W, H, fn in demos():
        R = mapsP1.rules(rom, ts)
        ts2, m = fn(Sketch(R, W, H))
        grid = quilt(m, seed=7); tidy(R, m, grid); bridges(R, m, grid)
        repair(rom, ts, grid, fixed=frozenset(m.fixed)); bridges(R, m, grid)
        p = os.path.join(OUT, name + '.png'); render(rom, ts, grid, p, [])
        from PIL import Image
        Image.open(p).resize((W * 20, H * 20), Image.NEAREST).save(p)
        print(name, 'ok, seams', seams(R, grid))
    from PIL import Image
    ims = [Image.open(os.path.join(OUT, n + '.png')) for n in ('village', 'castle', 'castle_ruined', 'farm_chapel_mill', 'watch_camp')]
    h = 560; ims = [i.resize((i.width * h // i.height, h)) for i in ims]
    sheet = Image.new('RGB', (sum(i.width for i in ims[:3]) + 20, h * 2 + 10), 'white')
    x = 0
    for i in ims[:3]: sheet.paste(i, (x, 0)); x += i.width + 10
    x = 0
    for i in ims[3:]: sheet.paste(i, (x, h + 10)); x += i.width + 10
    sheet.save(os.path.join(OUT, 'catalog.png'))


if __name__ == '__main__':
    main()
