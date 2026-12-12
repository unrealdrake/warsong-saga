"""Revenant 104 giant: the 16x16 map frames (walk1, walk2) - draft. Sheet: the frames x8, beside the giant."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid, paste, ROOT
from pixelart import RGB0
from PIL import Image
import giant11
W1 = [
    '.m..............',
    'mpm.l.....l.lwkl',
    'mwm.ll...ll.lll.',
    '.u..lknnnkl..d..',
    '.u..knrnrnk..d..',
    '.uu.kknnnkk..d..',
    '..uuukkykkuuud..',
    '...ddkulukdddd..',
    '..ddkdnyndkdyd..',
    '..dlkddrddkdkd..',
    '.ddlkdrrrdkddd..',
    '.dlkddryrddkdd..',
    '.dlddkrrrkddkd..',
    '.rdkddrrrddkrd..',
    '.rddkdrrrdkddd..',
    '..ddd.dk.dddd...',
]
W2 = [
    '..m.............',
    '.mpm.l...l..lwkl',
    '.mwm.ll.ll..lll.',
    '..u.lknnnkl..d..',
    '..u.knrnrnk..d..',
    '..uukknnnkk..d..',
    '...uukkykkuuud..',
    '...ddkulukdddd..',
    '..ddkdnyndkdyd..',
    '..dlkddrddkdkd..',
    '.ddlkdrrrdkddd..',
    '.dlkddryrddkdd..',
    '.dlddkrrrkddkd..',
    '.rdkddrrrddkrd..',
    '.rddkdrrrdkddd..',
    '..dd.ddk.kddd...',
]
F = [grid([r.replace(' ', '.') for r in f], 16) for f in (W1, W2)]
if __name__ == '__main__':
    Z = 8
    im = Image.new('RGB', (16 * Z * 2 + 48 * 4 + 60, 80 * 4 + 20), (60, 110, 60))
    for i, f in enumerate(F): paste(im, f, 10 + i * (16 * Z + 10), 10, Z)
    paste(im, grid(giant11.S, 48), 16 * Z * 2 + 40, 10, 4)
    for i, f in enumerate(F): paste(im, f, 10 + i * 40, 16 * Z + 30, 2)
    im.save(ROOT + '/out/review/hero/giant_map.png')
