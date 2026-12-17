"""Collect the approved hero frames (out/review/hero/*) into saga/hero_art.json for the build.

  python out/review/hero/export_heroes.py

For every hero class: 'small' = [walk1, walk2] 16x16; small classes add 'battle' = [stand, attack, fallen] 16x16
(the original's combat frames 3-5); big classes add 'big' = [stand, strike, rear] 24x24; 'proj' = 16x8 projectile.
Pixels are palette line-0 indices 0..15. saga/sprites2_classes.py reads this file before any older art.
"""
import sys, os, io, json, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'spr')]
import importlib
NAMES = 'rune_sheet cav_all spell_all bast_all tide_sheet tide_proj2 drag_all song_all seraph_all valk_all saint_all king_all star_all arch_all hiero_all giant13_map valk7 star6 drag7 tide7 dk_all lich_all herald14 wyrm20 warlord_all bishop_all grave_all ghoul2 bonebow2 wraith2 pike2 arb2 templar1 drake2 reaver6 paladin1 serpent1 moon4 chim1'.split()
for n in NAMES:                       # some scripts read files relative to the cwd at import time
    os.chdir(HERE)
    with contextlib.redirect_stdout(io.StringIO()): globals()[n] = importlib.import_module(n)
os.chdir(HERE)
HEROES = {
    93: (rune_sheet, rune_sheet.PROJ),
    95: (cav_all, cav_all.PROJ),
    96: (spell_all, spell_all.PROJ),
    97: (bast_all, bast_all.PROJ),
    98: (tide7, tide7.PROJ),                  # 2026-12-13 sprite-sanity audit: water in the coils
    99: (drag7, drag7.PROJ),                  # 2026-12-13 audit: wyvern tones in order, solid lance
    102: (song_all, song_all.PROJ),
    103: (seraph_all, seraph_all.PROJ),
    109: (valk7, valk7.PROJ),                 # 2026-12-13 audit: orig 59 dragon, rider the bright spot
    91: (saint_all, saint_all.PROJ),
    92: (king_all, king_all.PROJ),
    94: (star6, star6.PROJ),                  # 2026-12-13 audit: folds in the black suit
    100: (arch_all, arch_all.PROJ),
    101: (hiero_all, hiero_all.PROJ),
    104: (giant13_map, giant13_map.PROJ),     # 2026-12-13: map frames only (combat: saga/giant104.py)
    105: (dk_all, dk_all.PROJ),               # 2026-12-13: Death Knight, scythe on a black horse
    106: (lich_all, lich_all.PROJ),           # 2026-12-13: Lich, green hood, skull, soul-flame staff
    107: (herald14, herald14.PROJ),           # 2026-12-14 v14 (big 24x24): white mask 3/4, slim purple robe, silver staff; shot: ghost mask
    108: (wyrm20, wyrm20.PROJ),               # 2026-12-14 v20: lindworm (two forelegs), membrane wing, fire breath
    110: (warlord_all, warlord_all.PROJ),     # 2026-12-16 (big): horned warlord, red beard, fur mantle, bearded axe; shot: spinning axe
    111: (bishop_all, bishop_all.PROJ),       # 2026-12-16 (big): dark bishop 3/4, mitre, hood, orb staff; shot: cyan orb
    112: (grave_all, grave_all.PROJ),         # 2026-12-16 (big): grave lord, bone crown, navy shroud, green censer; shot: soul fire
    113: (ghoul2, ghoul2.PROJ),        # 2026-12-16 mercenary (small), ghoul on the skeleton 83 pose
    114: (bonebow2, bonebow2.PROJ),    # 2026-12-16 mercenary (small), skeleton archer, navy hood
    116: (wraith2, wraith2.PROJ),      # 2026-12-16 mercenary (small), hooded spirit, cyan eyes
    117: (pike2, pike2.PROJ),          # 2026-12-16 mercenary (small), ancestor head, red plume and tabard, pike
    119: (arb2, arb2.PROJ),            # 2026-12-16 mercenary (small), kettle helm, brigandine, crossbow
    120: (templar1, templar1.PROJ),    # 2026-12-16 mercenary (small), great helm, white surcoat, red cross
    122: (drake2, drake2.PROJ),        # 2026-12-16 mercenary (small), red dragonling, brown wing
    115: (reaver6, reaver6.PROJ),      # 2026-12-16 mercenary (big), grey-black horse after 38, green hood, huge lance
    118: (paladin1, paladin1.PROJ),    # 2026-12-16 mercenary (big), white horse with the 17 head and a blue chanfron
    121: (serpent1, serpent1.PROJ),    # 2026-12-16 mercenary (big), green sea serpent, red crest
    123: (moon4, moon4.PROJ),          # 2026-12-16 mercenary (big), hooded moon sorcerer, floating crescent
    124: (chim1, chim1.PROJ),          # 2026-12-16 mercenary (big), chimera: lion, goat head, serpent tail
}
def px(f, w, h):
    f = [[int(v) for v in r] for r in f]
    assert len(f) == h and all(len(r) == w for r in f), (len(f), [len(r) for r in f])
    assert all(0 <= v <= 15 for r in f for v in r), sorted({v for r in f for v in r})
    return f
out = {}
for cid, (m, proj) in HEROES.items():
    e = {'small': [px(f, 16, 16) for f in m.SMALL], 'proj': px(proj, 16, 8)}
    if hasattr(m, 'BATTLE'): e['battle'] = [px(f, 16, 16) for f in m.BATTLE]
    else: e['big'] = [px(f, 24, 24) for f in m.BIG]
    out[str(cid)] = e
path = os.path.join(HERE, '..', '..', '..', 'saga', 'hero_art.json')
with open(path, 'w') as fh:
    fh.write('{\n' + ',\n'.join('"%s": %s' % (k, json.dumps(v, separators=(',', ':'))) for k, v in out.items()) + '\n}\n')
print('wrote', os.path.normpath(path), {k: sorted(v) for k, v in out.items()})
