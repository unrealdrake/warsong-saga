"""2026-12-22, fifth round (user: "ноги всё равно видны, почему не сделать просто плащ, но не сильно широкий").
91 and 94: ONE cloth to the ground, narrow, no black line inside it - a fold is only a darker tone. Everything above stays approved."""
import sys
import legs as G
from legs import W, B, A, P, t, ROOT
def drape(f, rows, x0, y0, keep):
    """rows from y0 down to the ground line; left of the cloth is cleared, right of it only columns >= keep stay (arm, blade, star)"""
    g = [list(r) for r in f]
    for y in range(y0, 24):
        r = rows[y - y0] if y < 23 else rows[22 - y0].replace(rows[22 - y0].strip('.'), 'k' * len(rows[22 - y0].strip('.')))
        for x in range(24):
            if x < keep(y) or y == 23: g[y][x] = '.'
        for i, c in enumerate(r):
            if c != '.' and 0 <= x0 + i < 24: g[y][x0 + i] = c
    return [''.join(r) for r in g]
# 91: from the shoulders down; the steel collar, the golden arm and the blade stay in front
ST = ['..krrrybk', '..krrrrrbbk', '.krrrrrrbbk', '.krrrrbrrbbk', '.krrrrbrrbbk', '.krrrbrrrbbk', '.krrrbrrrbbk', '.krrrbrrrbbk', '.krrrbrrrbbk',
      'krrrrbrrrbbk', 'krrrbrrrrbbk', 'krrrbrrrbbbk', 'krrrbrrrbbbk', 'krrrbrrrbbbbk', 'kbbbbbbbbbbbk']
LU = ['....krrrybk', '....krrrrrbbk', '...krrrrrrbbk', '...krrrrbrrbbk', '..krrrrrbrrbbk', '..krrrrbrrrbbk', '..krrrrbrrrbbk', '..krrrbrrrbbk', '.krrrrbrrrbbk',
      '.krrrbrrrrbbk', '.krrrbrrrbbbk', 'krrrrbrrrbbbk', 'krrrbrrrrbbbk', 'krrrbrrrrbbbbk', 'kbbbbbbbbbbbbk']
o = [t(f) for f in P.MOT0['91']['battle']]
def right(f, low, x1):                  # what stays right of the cloth: the arm down to row `low`, below it only the blade
    def keep(y):
        if y <= low: return 0
        xs = [x for x in range(x1, 24) if f[y][x] in 'lwys'] if y <= 19 else []
        return min(xs) - 1 if xs else 24
    return keep
def mantle(f, rows, x0, y0, low, x1):
    left = [''.join('.' if x < 12 and y >= y0 and x < x0 + (len(r) - len(r.lstrip('.'))) else c for x, c in enumerate(f[y])) if y < 23 else f[y]
            for y in range(24) for r in [rows[min(max(y - y0, 0), len(rows) - 1)]]]
    return drape(left, rows, x0, y0, right(f, low, x1))
B[91] = [mantle(o[0], ST, 2, 8, 12, 15), mantle(o[1], ST, 1, 8, 12, 15), mantle(o[2], ST, 3, 8, 12, 16),
         mantle(o[3], LU, 2, 8, 12, 24), mantle(o[4], LU[:6] + LU[7:], 2, 9, 13, 19), mantle(o[5], ST, 1, 8, 12, 15)]
DK = ['..kddnnnnk', '.kldddnnnnk', '.kldddnnnnk', '.klddndnnnk', '.klddndnnnk', '.klddndnnnk', 'kldddndnnnk', 'klddnddnnnk', 'klddnddnnnk', 'klddnddnnnk', 'klddnddnnnnk', 'klddnddnnnnk', 'knnnnnnnnnnk']
o = [t(f) for f in P.MOT0['94']['battle']]
B[94] = [drape(o[i], DK[y - 10:], x, y, lambda q, i=i: 15 if q <= (14 if i == 5 else 12) else 24) for i, (x, y) in enumerate(((4, 10), (3, 10), (5, 11), (4, 10), (5, 11), (4, 12)))]
def step(f, rows, x0, y0, right):
    g = [list(r) for r in f]
    for j, r in enumerate(rows):
        for x in range(right): g[y0 + j][x] = '.'
        for i, c in enumerate(r):
            if c != '.': g[y0 + j][x0 + i] = c
    return [''.join(r) for r in g]
w = [t(f) for f in P.MOT0['91']['walk']]
R1 = ['krrrbrrbbk', 'krrrbrrbbk', 'krrbrrbbbk', 'krrbrrbbbk', '.kkkkkkkk.']
R2 = ['krrrbrrbbk', 'krrrbrrbbk', '.krrbrrbbk', '.krrbrrbbk', '..kkkkkkk.']
W[91] = [step(w[0], R1, 1, 11, 11), step(w[1], R2, 1, 11, 11)]
w = [t(f) for f in P.MOT0['94']['walk']]
N1 = ['.klddnnnk', '.klddnnnk', 'klddndnnk', 'klddndnnk', '.kkkkkkk.']
N2 = ['.klddnnnk', '.klddnnnk', '.kldndnnk', '.kldndnnk', '..kkkkkk.']
W[94] = [step(w[0], N1, 2, 11, 12), step(w[1], N2, 2, 11, 12)]
if __name__ == '__main__':
    if sys.argv[1] == '--embed': A.embed(sys.argv[2] if len(sys.argv) > 2 else ROOT)
    else: A.view(sys.argv[1], [int(v) for v in sys.argv[2].split(',')])
