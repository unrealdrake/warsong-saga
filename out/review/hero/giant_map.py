"""Revenant 104 giant: the 16x16 map frames (walk1, walk2) - draft. Sheet: the frames x8, beside the giant."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid, paste, ROOT
from pixelart import RGB0
from PIL import Image
import giant11
# v2 (2026-12-13): nothing touches the frame's edge (the outline fits), helm in three blues with the horns grown out
# of it, a real skull, a tall flame, big pauldrons, the cloak in three greys widening to the hem, legs that step
BODY = [
    '................',
    '..w.w......w....',
    '.mwm.l....l.....',
    '.pmp.luunnl.....',
    '..u.dunrnrk.lwl.',
    '..u.duunnnk.dwd.',
    '..cud.knnk..lll.',
    '.cuuunkyykuuud..',
    '.unnnknnnnknuu..',
    '..lddkyyyykd.d..',
    '..ldddrrbddd.d..',
    '.rldddrrbddd.d..',
    '.rlddkrrbkdd.d..',
    '.rlddkrrbkdd.d..',
]
W1 = BODY + [
    '.rlddkrrbkdd.d..',
    '..ll.nn..nn..d..',
]
W2 = [r.replace('.w.w', '.m.w', 1) if i == 1 else r for i, r in enumerate(BODY)] + [
    '.rldddrrbddd.d..',
    '...l.nn...nn.d..',
]
F = [grid([r.replace(' ', '.') for r in f], 16) for f in (W1, W2)]
if __name__ == '__main__':
    Z = 8
    im = Image.new('RGB', (16 * Z * 2 + 48 * 4 + 60, 80 * 4 + 20), (60, 110, 60))
    for i, f in enumerate(F): paste(im, f, 10 + i * (16 * Z + 10), 10, Z)
    paste(im, grid(giant11.S, 48), 16 * Z * 2 + 40, 10, 4)
    for i, f in enumerate(F): paste(im, f, 10 + i * 40, 16 * Z + 30, 2)
    im.save(ROOT + '/out/review/hero/giant_map.png')
