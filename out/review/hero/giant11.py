import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image, ImageDraw
import giant10, giant7base
# Revenant 104 giant v11: v10 with both arms redrawn by hand so they read apart from the body.
#  raised arm: gauntlet cupping the flame, gold cuff, vambrace with a navy sheen and a second gold band, going down
#  behind the far pauldron; staff arm: an armoured forearm reaching forward-down, gold cuff, a fist with knuckles
#  closed round the staff (the staff passes through it).
W, H = 48, 80
G = [list(r) for r in giant10.S]
OWN = giant7base.OWN
def over(x, y, rows):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ' ' and 0 <= x + i < W and 0 <= y + j < H: G[y + j][x + i] = c
# --- raised arm: clear the old one (left of the collar/cape) and draw it again
for y in range(13, 30):
    for x in range(0, 10):
        if OWN[y][x] in (None, 'fore2') and not (y >= 22 and x >= 7): G[y][x] = '.'
over(0, 12, [' k  k k  k ',
             ' kuk kuk kk',
             'kunnnnunndk',
             'kunnnnnnddk',
             ' kunnndddk ',
             ' kdddddddk ',
             ' kyyyyyybk ',
             '  kunnddk  ',
             '  kunnddk  ',
             '  kunnddk  ',
             '  kunnnddk ',
             '  kyyyyybk ',
             '   kunnddk ',
             '   kunnddk ',
             '   kunndk  ',
             '    kundk  ',
             '    kundk  '])
# --- staff arm: clear the old sleeve and gauntlet, keep the staff, draw the forearm and the fist
for y in range(36, 47):
    for x in range(29, 45):
        if OWN[y][x] == 'sleeve' or (x >= 38 and y <= 45): G[y][x] = '.'
for y in range(36, 47): G[y][42] = 'd'; G[y][43] = 'k'
over(28, 36, [' kkkkk           ',
              'kuuuunkk         ',
              'kdnnnnuukk  kkkk ',
              'kddnnnnuukykuunnk',
              ' kddnnnnukykunknk',
              '  kddddnnkykunknk',
              '   kdddddkykddddk',
              '    kkkkkkkkkkkk ',
              ])
# under the forearm: the belt end and the robe top show again
for y in range(44, 47):
    for x in range(32, 42):
        if G[y][x] == '.' and OWN[y][x] in ('belt', 'torso', 'robe'): G[y][x] = 'd'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT)
    f = grid(S, W)
    im = Image.new('RGB', (48 * 8 + 48 * 2 + 30, 80 * 8 + 20), (74, 110, 60)); paste(im, f, 10, 10, 8); paste(im, f, 48 * 8 + 20, 10, 2)
    im.save(ROOT + '/out/review/hero/giant11.png')
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant11_battle.png')
