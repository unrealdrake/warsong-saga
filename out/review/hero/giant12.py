"""Revenant 104 v12: giant11 with the head lifted (the user: the head looked pressed down between the shoulders).
The helmet and both horns go up LIFT rows; the horns lose LIFT rows of their straight part (rows 2..1+LIFT) so
the tips stay in the frame; under the lifted chin a dark-blue gorget fills the gap; the horn bases left behind
become collar."""
import giant11
LIFT = 3
G0 = [list(r) for r in giant11.S]
HELM = {(x, y) for y in range(8, 22) for x in range(17, 34)}
HORN_L = {(x, y) for y in range(0, 9) for x in range(10, 17)} | {(x, y) for y in range(9, 15) for x in range(12, 17)}
HORN_R = {(x, y) for y in range(0, 13) for x in range(30, 38)}
MODE = 'helm'                                    # 'helm': only the helmet goes up, the horns stay
M = {(x, y) for (x, y) in (HELM - HORN_R if MODE == 'helm' else HELM | HORN_L | HORN_R) if G0[y][x] != '.'}
REGION = HELM | HORN_L | HORN_R
def new_row(y):
    return y if y < 2 else (None if y < 2 + LIFT else y - LIFT)
GORGET = ['kuuunnnnnnnnndk', 'kunnnnnnnnnnddk', 'kkkkkkkkkkkkkkk']
def build():
    g = [r[:] for r in G0]
    for (x, y) in M: g[y][x] = '.'
    moved = {}
    for (x, y) in M:
        ny = new_row(y)
        if ny is not None: moved[(x, ny)] = G0[y][x]
    for (x, y), c in moved.items():
        if MODE != 'helm' or (x, y) not in HORN_R or G0[y][x] == '.' or c != '.': g[y][x] = c
    for (x, y) in M:
        if (x, y) in moved: continue
        if 18 <= x <= 32 and y >= 22 - LIFT: g[y][x] = GORGET[y - (22 - LIFT)][x - 18]
        elif y >= 12: g[y][x] = 'd'
    for j, r in enumerate(GORGET):
        for i, c in enumerate(r): g[22 - LIFT + j][18 + i] = c
    for j, r in enumerate(CHEST):                 # breastplate + a round-topped far pauldron (no old chin, no diagonal)
        assert len(r) == 24, (j, len(r))
        for i, c in enumerate(r): g[22 + j][17 + i] = c
    return [''.join(r) for r in g]
CHEST = ['k' + 'll' + 'dddd' + 'k' * 16 + '.',
         'k' + 'l' + 'ddddd' + 'k' + 'cuuuuuuuuuunnd' + 'k' + '.',
         'k' + 'l' + 'ddddd' + 'k' + 'cuunnnnnnnnnnd' + 'd' + 'k',
         'k' + 'd' + 'ddddd' + 'k' + 'unnnnnnnnnnddd' + 'd' + 'k',
         'k' + 'd' + 'ddddd' + 'k' + 'unnnnnnddddddd' + 'd' + 'k',
         'k' + 'd' + 'ddddd' + 'k' + 'nnnnnddddddddd' + 'k' + 'k']
S = build()
if __name__ == '__main__':
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from draw import grid, paste
    from PIL import Image
    Z = 8
    im = Image.new('RGB', (48 * Z * 2 + 40, 80 * Z), (70, 110, 70))
    paste(im, [r[::-1] for r in grid(giant11.S, 48)], 0, 0, Z)
    paste(im, [r[::-1] for r in grid(S, 48)], 48 * Z + 40, 0, Z)
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giant12_cmp.png'))
