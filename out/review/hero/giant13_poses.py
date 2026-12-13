"""Revenant 104 v13: all the frames the game needs, from the part map (giant13) and its colouring (giant13c):
body, noflame (the flame gone, the gauntlet stays clenched), raised (the near arm up, no staff in the body),
staff (skull + shaft, a separate sprite thrown up UP rows), fist (the gauntlet over the raised shaft), eyes."""
import giant13, giant13c
from draw import M
W, H = giant13.W, giant13.H
UP = 15
def num(rows): return [[M[c] if M[c] > 0 else 0 for c in r] for r in rows]
BODY = giant13c.S
def noflame():
    g = [list(r) for r in BODY]
    P = giant13.PARTS
    for y in range(13):
        for x in range(13):
            if y < 12 and (P[y][x] in 'F.' or g[y][x] in 'pmw'): g[y][x] = '.'
    return [''.join(r) for r in g]
NOFLAME = noflame()
RAISED = giant13c.colour(giant13.PARTS_RAISED, giant13.ORDER_RAISED)
def staff():
    """12 wide (x 36..47 of the frame): the skull rows 0..12 as in the body, then the shaft down to row 82"""
    P = giant13.PARTS
    g = [['.'] * 12 for _ in range(83)]
    for y in range(13):
        for x in range(36, 48):
            near = any(0 <= y + dy < H and 0 <= x + dx < W and P[y + dy][x + dx] == 'Z'
                       for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
            if near and BODY[y][x] != '.': g[y][x - 36] = BODY[y][x]
    for y in range(13, 83):
        row = 'klddk' if y < 82 else 'kkkkk'
        if y in (14, 50, 66): row = 'kyyyk'
        for i, ch in enumerate(row): g[y][4 + i] = ch
    return [''.join(r) for r in g]
STAFF = staff()
FIST = ['kkkkkkk', 'kcuuunk', 'kununuk', 'knnnnnk', 'kkkkkkk']
FIST_XY = (39, 4)
EYES = [(x, y) for y in range(H) for x in range(W) if 18 <= x <= 30 and 10 <= y <= 14 and BODY[y][x] == 'r']
EYEBOX = (19, min(y for _, y in EYES) - 3)
