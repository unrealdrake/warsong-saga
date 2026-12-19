"""SUMMER: tileset 28, the green lands of the original look with farm and camp props (2026-12-18).

Every tile of the outdoor tileset 3 stays the original one in the original shared palette (no own palette); only the
slots autumn_art.py repaints as props get the same drawings here in summer colours: tent 49, haystack 44, banner 39,
palisade 19, ploughed field 47, green wheat 48.  Used by the summer maps of the river country (S9, S26 ...)."""
import autumn_art as A

TID, SRC = 28, 3
THEME = {9: TID, 26: TID, **({7: TID} if __import__('os').environ.get('SAGA_DRAFT') else {})}
TENT, HAY, BANNER, PALISADE, FURROW, WHEAT = A.TENT, A.HAY, A.BANNER, A.PALISADE, A.FURROW, A.WHEAT
PROPS, BAN = A.PROPS, A.BAN
PXSRC = dict(A.PXSRC)
# autumn palette index -> original palette index (0 black 1 sand 2 brown 3 rust 4 dark brown 5 light grey 6 green
# 7 dark green 8 lavender 9 gold 10 light blue 11 navy 12 grey 13 charcoal 14 black 15 white)
A2O = {0: 0, 1: 1, 2: 9, 3: 3, 4: 3, 5: 4, 6: 1, 7: 2, 8: 2, 9: 4, 10: 10, 11: 11, 12: 5, 13: 12, 14: 13, 15: 6}
TENT_C = {**A2O, 1: 15, 6: 5}


def paint(m, t, px, N):
    if m in A.DRAW:
        key = (m, N)
        if key not in A._cache: A._cache[key] = A.DRAW[m](N)
        cm = TENT_C if m == TENT else A2O
        return [[cm[A._cache[key][(x, y)]] if (x, y) in A._cache[key] else px[y][x] for x in range(N)] for y in range(N)]
    if m == PALISADE:
        w = max(3, N // 6)
        out = []
        for y in range(N):
            row = []
            for x in range(N):
                top = (N // 10) + 2 * abs(x % w - (w - 1) / 2)
                row.append(px[y][x] if y < top else A2O[A.palisade(x, y, N)])
            out.append(row)
        return out
    if m == FURROW: return [[{7: 6, 8: 2, 9: 4}[A.field(x, y, N, False)] for x in range(N)] for y in range(N)]
    if m == WHEAT: return [[{1: 9, 2: 9, 8: 2, 6: 1}[A.field(x, y, N, True)] for x in range(N)] for y in range(N)]
    if t in (8, 10, 12, 13):                    # stone works: grey stone, not the blue of the original castle floors
        return [[{10: 5, 11: 12, 8: 12}.get(c, c) for c in row] for row in px]
    return [row[:] for row in px]
