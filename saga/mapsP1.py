"""New maps for scenarios 1-20. Each design returns (tileset, sketch); quilt() turns it into tiles.
Original scenario indices used for stamps (0-based): 0 Baltia castle, 1 road to Sulras, 2 Sulras,
6 Anzel, 9 Valk (castle on the lake), 10 Dalsis, 12 stone city, 13 town, 15 cave, 17 Seneferia ruins."""
import os
from mapgen import TileRules, Sketch, quilt, seams, tidy, repair, bridges

SAMPLES = {1: [0, 5, 9, 10, 17], 2: [2, 12, 13], 3: [1, 3, 4, 6, 7, 8, 14, 16], 6: [15], 7: [11, 18, 19]}
_rules = {}


def rules(rom, ts):
    if ts not in _rules:
        _rules[ts] = TileRules(rom, ts, SAMPLES[ts])
    return _rules[ts]


def design(n, R):
    """returns a Sketch for scenario n (1..20)"""
    if n == 1:      # Baltia burns: the castle in the north-east, the escape across the southern river
        import baltia
        return baltia.design(R)
    if n == 2:      # mountain road to Sulras: two passes, a burned bridge, the city gate in the north
        import winter
        return winter.design(R)
    if n == 3:      # night in Sulras: the church, the canals, the Duke's palace, Malvese's guildhall (saga/night.py)
        import night
        return night.design(R)
    if n == 4:      # the drowned south of the Dead Wood: the chapel island, black pools, log causeways (saga/bog.py)
        import bog
        return bog.design(R)
    if n == 5:      # the ridge pass: Lance holds the high ground at the end of a valley
        import vanguard
        return vanguard.design(R)
    if n == 6:      # the siege of Baltia from the river side
        import rebuilt
        return rebuilt.design(R)
    if n == 7:      # Anzel in the plain, a river behind it, hills in the south
        import siege
        return siege.design(R)
    if n == 8:      # the pursuit: the enemy runs for the dark wood in the north-west
        import pursuit
        return pursuit.design(R)
    if n == 9:      # the delta of the Worth in spring flood: three arms, islands, two fords (saga/delta.py)
        import delta
        return delta.design(R)
    if n == 10:     # Valk on its lake, two causeways
        import valk
        return valk.design(R)
    if n == 11:     # Dalsis: the fortress-city behind a moat, siege camps all around
        import dalsis
        return dalsis.design(R)
    if n == 12:     # the Twin Towers: two halls joined by a bridge-corridor
        import towers
        return towers.design(R)
    if n == 13:     # the city of stone: ruins and rubble, the mirror square in the north
        import stonecity
        return stonecity.design(R)
    if n == 14:     # a village in a forest clearing, wolves all around
        import wolves
        return wolves.design(R)
    if n == 15:     # a harbour town; the dragon comes from the sea
        import urn
        return urn.design(R)
    if n == 16:     # the dragon's lair under Allenst: see saga/allenst.py (passport there)
        import allenst
        return allenst.design(R)
    if n == 17:     # wings over Seneferia: ash valleys between peaks
        m = Sketch(R, 32, 64); m.fill('grass')
        for i, (x, y, r) in enumerate(((5, 10, 5), (26, 18, 6), (6, 34, 6), (25, 44, 5), (10, 54, 4))):
            m.blob('peak', x, y, r, seed=170 + i)
        m.path('road', [(16, 63), (14, 40), (18, 20), (15, 0)], 2, seed=176)
        m.blob('trees', 20, 30, 4, seed=177)
        return 3, m
    if n == 18:     # Seneferia, the sand-swallowed capital: see saga/seneferia.py (passport there)
        import seneferia
        return seneferia.design(R)
    if n == 19:     # the catacombs under Seneferia: see saga/crypt.py (passport there)
        import crypt
        return crypt.design(R)
    if n == 20:     # the heart of the shrine: the altar above, a great hall and two side chapels
        import confine
        return confine.design(R)
    raise ValueError(n)


def build(rom, n, seed=0):
    ts = {1: 1, 2: 3, 3: 2, 4: 3, 5: 3, 6: 1, 7: 3, 8: 3, 9: 3, 10: 1, 11: 1, 12: 7, 13: 2, 14: 2, 15: 2,
          16: 6, 17: 3, 18: 1, 19: 7, 20: 7}[n]
    R = rules(rom, ts)
    m = design(n, R)
    ts2, sk = m
    assert ts2 == ts
    grid = quilt(sk, seed=seed + n * 13)
    tidy(R, sk, grid)
    bridges(R, sk, grid)
    if not os.environ.get('SAGA_NOREPAIR'):      # S7: changing terrain kinds there stalls an enemy phase - pictures only
        repair(rom, ts, grid, fixed=frozenset(sk.fixed), **({'groups': ()} if n == 7 else {}))
        bridges(R, sk, grid)                     # repair may swap a bridge piece for the other direction
    if getattr(sk, 'post', None): sk.post(grid)  # a design's own last word on the tiles (S16: lava only where drawn)
    if not os.environ.get('SAGA_NOMEND'):       # broken pieces: no half rock, wall stub or lone shore (2026-12-18)
        from mapgen import mend
        from mapcheck import new_slots
        import mapsP2
        mend(R, grid, fixed=frozenset(sk.fixed), new=new_slots(n), soft=() if n in mapsP2.HANDMADE else frozenset(sk.fixed))
        if n in (5, 22, 35):                     # relief pieces mend left cut off: redrawn by a local search (2026-12-19)
            from vanguard import settle, unit_cells
            settle(R, grid, keep=set(sk.fixed) | unit_cells(n))
    import roadmend
    if roadmend.on(n): print('roads S%d:' % n, roadmend.mend(R, grid, n, fixed=frozenset(sk.fixed)))
    return ts, grid, seams(R, grid)
