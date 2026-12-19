"""Unit moves for the maps redrawn on 2026-12-19 (approved and embedded the same day): story1c.P1 / story2.SCEN
positions that stood on walls or water of the new maps are remapped here at import time."""
MOVES = {
    1: {(27, 9): (26, 9), (28, 11): (30, 11)},
    6: {(9, 13): (7, 11), (19, 6): (12, 5), (9, 16): (12, 19), (25, 16): (26, 12), (14, 12): (9, 13),
        (24, 12): (17, 13), (12, 9): (11, 10), (26, 27): (25, 29), (30, 30): (30, 26)},
    11: {(39, 36): (43, 36)},
    25: {(8, 7): (8, 5), (1, 14): (1, 10)},
    21: {(9, 11): (9, 13), (19, 11): (19, 13)},
}


def apply(scens):
    for s in scens:
        mv = MOVES.get(s['n'])
        if not mv: continue
        s['deploy'] = [mv.get(tuple(p), tuple(p)) for p in s.get('deploy', [])]
        f = lambda u: u[:3] + mv.get((u[3], u[4]), (u[3], u[4])) + u[5:]
        for k in ('allies', 'enemies'):
            if k in s: s[k] = [f(u) for u in s[k]]
        if 'reinf' in s: s['reinf'] = {k: [f(u) for u in v] for k, v in s['reinf'].items()}
        for e in s.get('events', []):                         # 'goto' roles and the like keep their own targets
            pass
