"""Find and decode 'tile block' records (tall 8x16 font labels) in the original ROM.
record: word type (1 = rows, 2 = columns?), word w, word h, $FA..$FF control (fa=palette 0), tiles ..., $FF.
tile stream: byte = tile (+tile base at run time); $FE n t = n copies of tile t."""
import sys, os
R = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rom', 'Warsong (USA).gen'), 'rb').read()
w16 = lambda a: int.from_bytes(R[a:a + 2], 'big')

ALPHA = [chr(97 + i) for i in range(26)] + [chr(65 + i) for i in range(26)] + ['-']
TOP = {}
for g, ch in enumerate(ALPHA):
    t = (g // 16) * 32 + g % 16
    TOP[t] = ch
    TOP[t + 16] = None            # bottom half


def parse(a):
    """a = address of the header (type,w,h); returns (end, tiles) or None"""
    typ, w, h = w16(a), w16(a + 2), w16(a + 4)
    if typ not in (1, 2) or not (1 <= w <= 40 and 1 <= h <= 30): return None
    p = a + 6
    tiles = []
    ctl = []
    while p < len(R) and len(tiles) < w * h + 8:
        b = R[p]; p += 1
        if b == 0xFF: break
        if b >= 0xFA and b != 0xFE:
            ctl.append(b); continue
        if b == 0xFE:
            n, t = R[p], R[p + 1]; p += 2
            tiles += [t] * n; continue
        tiles.append(b)
    if len(tiles) != w * h: return None
    return p, typ, w, h, ctl, tiles


def scan(lo=0x30000, hi=0x33000):
    out = []
    for i in range(lo + 6, hi):
        if R[i] >= 0xFA and R[i] != 0xFE and R[i - 1] != 0xFA:
            a = i - 6
            r = parse(a)
            if r and r[4] and max(r[5]) < 0x80:
                out.append((a,) + r)
    return out


def grid(typ, w, h, tiles):
    """rows x cols grid (list of lists)"""
    if typ == 2:      # column-major
        return [[tiles[c * h + r] for c in range(w)] for r in range(h)]
    return [[tiles[r * w + c] for c in range(w)] for r in range(h)]


def text(g):
    lines = []
    for r in range(0, len(g) - 1, 2):
        s = ''
        for c in range(len(g[r])):
            t = g[r][c]
            s += TOP.get(t) or ('.' if t == 0x65 else '#' if t not in TOP else '?')
        lines.append(s)
    return lines


def is_text(typ, w, h, tiles):
    if h % 2 or w > 40: return False
    g = grid(typ, w, h, tiles)
    letters = 0
    for r in range(0, h, 2):
        for c in range(w):
            t, b = g[r][c], g[r + 1][c]
            if TOP.get(t) is not None:
                if b != t + 16: return False
                letters += 1
            elif t not in (0x65,) and b != t:
                pass
    return letters >= 2


if __name__ == '__main__':
    lo = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0x30000
    hi = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x33000
    for a, end, typ, w, h, ctl, tiles in scan(lo, hi):
        if not is_text(typ, w, h, tiles): continue
        g = grid(typ, w, h, tiles)
        print(hex(a), 'type', typ, 'w', w, 'h', h, 'ctl', [hex(c) for c in ctl], end - a, 'bytes')
        for l in text(g): print('    ', l)
