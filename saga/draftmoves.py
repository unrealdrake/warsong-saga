"""Unit positions for the map drafts (2026-12-19): a draft map moves some units; the moves apply only with
SAGA_DRAFT=1, so the maps in the ROM keep their own positions until the user approves a draft.  On embedding a
draft, write its moves into story1c.py / story2.py and drop them here."""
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
