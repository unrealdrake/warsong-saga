"""The 34 new classes assembled from the hand-drawn bases in sprites2 / sprites2_more."""
from sprites2 import build, colour, INF, ROBE, P, stamp
from sprites2_more import RIDER, WOLF, WYRM, SERPENT, WRAITH, GHOUL

WINGS = P('''
.......##.
.....##MM#
...##MMMm#
..#MMMmm#.
.#MMmMm#..
#MMmMm#...
#MmM##....
#mm#......
.##.......''', 10, 9)


def with_wings(fr, at=((7, 0), (7, 0), (8, 0), (7, 2), None)):
    out = []
    for k, f in enumerate(fr):
        f = [r[:] for r in f]
        if at[k]:
            under = [r[:] for r in f]
            stamp(f, WINGS, *at[k])
            for y in range(16):                          # the wing goes behind the body
                for x in range(16):
                    if under[y][x] not in ('.', '#'): f[y][x] = under[y][x]
        out.append(f)
    return out


C = {
    91: (INF, 'hair', 'greatsword', None, dict(armor='steel', cloth='white', head='black', accent='gold')),          # Sword Saint
    92: (INF, 'crown', 'greatsword', 'kite', dict(armor='gold', cloth='red', head='black', accent='gold')),          # High King
    93: (RIDER, 'helm', 'sword', None, dict(beast='white', armor='blue', cloth='sky', head='blue', accent='gold')),  # Rune Knight
    94: (INF, 'hood', 'bow', None, dict(armor='brown', cloth='green', head='green', accent='yellow', eye='white')),  # Star Ranger
    95: (RIDER, 'feather', 'spear', None, dict(beast='brown', armor='gold', cloth='red', head='gold', accent='white')),  # Cavalier Lord
    96: (RIDER, 'horns', 'sword', None, dict(beast='shadow', armor='purple', cloth='violet', head='purple', accent='sky')),  # Spellblade
    97: (INF, 'helm', 'axe', 'tower', dict(armor='iron', cloth='blue', head='iron', accent='gold')),                # Bastion
    98: (SERPENT, None, None, None, dict(beast='teal', mane='sky', eye='yellow')),                  # Tide Lord
    99: (WYRM, None, None, None, dict(beast='red', mane='orange', eye='yellow')),                                  # Dragon Lord
    100: (ROBE, 'hood', 'staff', None, dict(cloth='navy', head='navy', accent='gold', eye='ice')),                # Archsage
    101: (ROBE, 'halo', 'staff', None, dict(cloth='white', head='grey', accent='gold', eye='ice')),             # Hierophant
    102: (ROBE, 'hair', 'harp', None, dict(cloth='sky', head='orange', accent='gold')),                          # Songkeeper
    103: (ROBE, 'halo', 'spear', None, dict(cloth='white', head='brown', accent='gold', mane='sky')),            # Seraph (UI-10: wings visible on the robe)
    104: (INF, 'crown', 'greatsword', None, dict(armor='steel', cloth='purple', head='black', skin='pale', accent='gold', eye='ice')),  # Pale King (UI-05)
    105: (RIDER, 'horns', 'spear', None, dict(beast='iron', armor='iron', cloth='crimson', head='iron', accent='bone', eye='red')),  # Death Knight (UI-05)
    106: (ROBE, 'skull', 'scythe', None, dict(cloth='violet', head='bone', accent='green', eye='green')),         # Lich
    107: (ROBE, 'mask', 'orb', None, dict(cloth='purple', head='steel', accent='white', eye='magenta')),          # Herald (UI-11: white mask)
    108: (WYRM, None, None, None, dict(beast='steel', mane='crimson', eye='orange')),                             # Ash Wyrm (UI-05)
    109: (INF, 'feather', 'spear', 'round', dict(armor='steel', cloth='blue', head='steel', accent='yellow', mane='white')),  # Valkyrie
    110: (INF, 'horns', 'axe', 'round', dict(armor='iron', cloth='crimson', head='iron', accent='bone')),         # Warlord
    111: (ROBE, 'hood', 'staff', None, dict(cloth='crimson', head='black', accent='gold', eye='red')),            # Dark Bishop (UI-05)
    112: (ROBE, 'skull', 'staff', None, dict(cloth='teal', head='bone', accent='green', eye='green')),            # Grave Lord (UI-12: not the Lich's twin)
    113: (GHOUL, None, None, None, dict(skin='ghoul', cloth='brown', boots='black', blade='bone', eye='red')),    # Ghoul (UI-08)
    114: (INF, 'skull', 'bow', None, dict(armor='bone', cloth='black', head='bone', boots='black', accent='grey', eye='red')),  # Bonebow
    115: (RIDER, 'helm', 'sword', None, dict(beast='iron', armor='iron', cloth='crimson', head='iron', accent='grey', eye='red')),  # Reaver (UI-05)
    116: (WRAITH, None, None, None, dict(cloth='sky', mane='white', eye='red')),                                  # Wraith
    117: (INF, 'sallet', 'pike', None, dict(armor='steel', cloth='orange', head='brown', accent='yellow')),       # Pikeman (UI-07)
    118: (RIDER, 'helm', 'spear', None, dict(beast='white', armor='steel', cloth='sky', head='steel', accent='yellow')),  # Paladin (UI-20: brighter hire icon)
    119: (INF, 'sallet', 'crossbow', None, dict(armor='brown', cloth='green', head='iron', accent='grey')),       # Arbalest
    120: (INF, 'helm', 'sword', 'kite', dict(armor='white', cloth='red', head='white', accent='steel')),          # Templar (UI-07)
    121: (SERPENT, None, None, None, dict(beast='green', mane='yellow', eye='red')),                              # Serpent
    122: (WYRM, None, None, None, dict(beast='gold', mane='yellow', eye='red')),                                  # Drake (UI-20: brighter hire icon)
    123: (WOLF, None, None, None, dict(beast='white', mane='sky', eye='yellow')),                                 # Moon Lord
    124: (WOLF, None, None, None, dict(beast='iron', mane='black', eye='red')),                                   # Dire Wolf
}
WINGED = {103, 109}


def material_frames(cid):
    base, head, weapon, shield, look = C[cid]
    # Every original sprite faces right (the engine mirrors the right-hand army in combat itself). The hand-drawn
    # bases and heads here were drawn facing left, so riders and beasts walked backwards and the humanoids looked
    # away from their own weapon hand. Mirror the animal bodies, keep weapons in the front hand, turn the heads.
    import os
    old = os.environ.get('SAGA_OLDSPR', '')
    if old == '1' or str(cid) in old.split(','):
        fr = build(base if base in (INF, ROBE) else mirrored(base), head, weapon, shield, face_right=True)
        return with_wings(fr) if cid in WINGED else fr
    if base is INF or base is ROBE:                     # 2026-12-09: redrawn to the original proportions (sprites5)
        import sprites5
        fr = sprites5.build(sprites5.INF if base is INF else sprites5.ROBE, head, weapon, shield)
    elif base is RIDER:
        import sprites5
        fr = sprites5.build(sprites5.RIDER, head, weapon, shield)
    elif base is WOLF:                                   # 2026-12-09: heavier wolf (sprites5)
        import sprites5
        fr = [[r[:] for r in f] for f in sprites5.WOLF]
    elif base is WRAITH:
        import sprites4
        fr = [[r[:] for r in f] for f in sprites4.WRAITH]
    else:
        fr = build(mirrored(base), head, weapon, shield, face_right=True)
    if cid in WINGED:
        import sprites4
        fr = sprites4.with_wings(fr)
    return fr


def mirrored(base):
    from sprites2 import HEADS, FALLEN_HEAD, SHIELDS
    hw = len(next(iter(HEADS.values()))[0])
    out = dict(base, frames=[[r[::-1] for r in f] for f in base['frames']])
    out['head'] = [None if h is None else (16 - h[0] - (len(FALLEN_HEAD[0]) if k == 4 else hw), h[1])
                   for k, h in enumerate(base['head'])]
    out['hand'] = [None if h is None else (min(15, 15 - h[0] + 7), h[1], h[2])   # front edge of the mirrored torso
                   for k, h in enumerate(base['hand'])]
    out['shield'] = list(base['shield'])
    return out


def hero_art():
    """2026-12-10: the approved hero sprites (out/review/hero, exported by out/review/hero/export_heroes.py):
    {cid: {'small': [walk1, walk2], 'battle': [stand, attack, fallen] | 'big': [3 x 24x24], 'proj': 16x8}}"""
    import json, os
    global _HERO_ART
    try: return _HERO_ART
    except NameError: pass
    _HERO_ART = {int(k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hero_art.json'))).items()}
    return _HERO_ART


def pixels(cid):
    import sprites10                                    # 2026-12-09: foot units after Wesnoth poses, hand-drawn (round 8)
    h = hero_art().get(cid)
    if h:                                               # hero: its own walk frames (+ 16x16 combat frames if small)
        rest = h.get('battle') or (sprites10.PIX[cid][2:5] if cid in sprites10.PIX else [colour(f, C[cid][4]) for f in material_frames(cid)][2:5])
        return [[r[:] for r in f] for f in h['small'] + rest]
    if cid in sprites10.PIX: return [[r[:] for r in f] for f in sprites10.PIX[cid]]
    return [colour(f, C[cid][4]) for f in material_frames(cid)]


if __name__ == '__main__':
    import os
    from sprites2 import preview
    items = [(str(c), material_frames(c), C[c][4]) for c in sorted(C)]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
    preview(items[:17], os.path.join(out, 'sprites2_a.png'), Z=4)
    preview(items[17:], os.path.join(out, 'sprites2_b.png'), Z=4)


# 2026-12-08: riders and monsters get the 37-tile format of the original cavalry and dragons: three 24x24 combat
# frames drawn in sprites3 (stand, strike, rear / wings up) instead of the small 16x16 ones
BIG = {91, 92, 93, 94, 95, 100, 101, 96, 97, 98, 99, 105, 107, 108, 110, 111, 112, 115, 118, 121, 123, 124}     # 97 Bastion, 91 Sword Saint, 92 High King, 94 Star Ranger: hero art has 24x24 frames (2026-12-10); 101 Hierophant (2026-12-11); 107 Herald (2026-12-14)
# not 122 Drake: no flying mercenary uses the 37-tile handler ($0488 hung S22)


def big_frames(cid):
    if cid in hero_art() and 'big' in hero_art()[cid]:  # 2026-12-10: approved hero art first
        return [[r[:] for r in f] for f in hero_art()[cid]['big']]
    import json, os                                     # 2026-12-09: user's atlas first
    ga = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gpt_atlas.json')))
    if str(cid) in ga and ga[str(cid)]['big']: return [[r[:] for r in f] for f in ga[str(cid)]['big']]
    import big13                                        # 2026-12-09: riders redrawn by hand
    if cid in big13.RC: return [big13.to_px(f) for f in big13.frames(cid)]
    import bigbeasts                                    # 2026-12-09: beasts grown from their approved map figures
    if cid in bigbeasts._B(): return [bigbeasts.to_px(f) for f in bigbeasts.frames(cid)]
    import sprites3
    base, head, weapon, shield, look = C[cid]
    from sprites2_more import WYRM, SERPENT, WOLF
    if base is WYRM: fr = sprites3.beast_frames('wyrm')
    elif base is SERPENT: fr = sprites3.beast_frames('serpent')
    elif base is WOLF: fr = sprites3.beast_frames('wolf')
    else:
        fr = sprites3.rider_frames(dict(helm=head if head in sprites3.HELM else 'helm', weapon=weapon,
                                        shield=bool(shield), cape=cid in (95,), barding=cid in (93, 105, 118)))
    return [colour(f, dict(look, blade=look.get('blade', 'white') if base in (WYRM, SERPENT, WOLF) else look.get('blade', 'steel')))
            for f in fr]


def resource(cid):
    """22 tiles (4bpp) for the class: walk1, walk2, weapon 16x8, attack, guard, fallen
    (37 tiles for BIG: walk1, walk2, weapon, three 24x24 combat frames)"""
    import pixelart
    fr = pixels(cid)
    w = pixelart.weapon_tile(pixelart.WEAPON_OF[cid])
    wpx = [[pixelart.HW[v] for v in row] for row in w.p]
    import sprites6                                     # 2026-12-09: each class throws its own thing
    if sprites6.proj(cid): wpx = sprites6.proj(cid)
    if cid in hero_art(): wpx = [r[:] for r in hero_art()[cid]['proj']]

    def tile(px, tx, ty):
        out = bytearray()
        for y in range(8):
            for x in range(0, 8, 2):
                out.append((px[ty * 8 + y][tx * 8 + x] << 4) | px[ty * 8 + y][tx * 8 + x + 1])
        return bytes(out)
    order = [(0, 0), (0, 1), (1, 0), (1, 1)]
    t = []
    for f in fr[:2]: t += [tile(f, x, y) for x, y in order]
    t += [tile(wpx, 0, 0), tile(wpx, 1, 0)]
    if cid in BIG:
        for f in big_frames(cid): t += [tile(f, x, y) for x in range(3) for y in range(3)]
        return b''.join(t)
    for f in fr[2:5]: t += [tile(f, x, y) for x, y in order]
    return b''.join(t)
