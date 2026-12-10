"""PART I reworked: every scenario 1-20 gets its own rules, rosters, map edits and events.

Base data of each scenario (map, deploy slots, allies, enemy positions) comes from the original game;
`mods` change original enemies by index, `add` appends new enemy commanders, `reinf` defines waves
('R<k>' = an original reinforcement group), `edits` repaint map rectangles with a terrain type,
`events` replace the original event list completely.
Dialogue: ('script', addr) reuses a text written in story1.SCRIPTS for that original script.
"""
from story2 import (G, H, E, GARETT, BALDAROV, CALAIS, MINA, SABRA, TIBERON, THORNE, BAYARD, CARLEON, LANCE,
                    ODREN, ALFADOR, PALE, VESNA, HERALD, VORN, HADRIAN, CRANE, KORD, MOMUS, GERYON, MALVESE, CHAOS,
                    LARMOR, WIGHT, KRAKEN, BASILISK, WYVERN, GDRAGON, SHAMAN, WEREWOLF, GORGO, NECRO, SORCERER,
                    SOLD, HORSE, DELF, LIZARD, RSOLD, SKEL, LEVI, GARG, BARB, GOLEM, FIGHTER, LORD, KNIGHT, GKNIGHT,
                    SERPENTK, WIZARD, ARCHMAGE, BISHOP, HERALDC, DKNIGHT, LICHC, WARLORD, GRAVELORD, GHOUL, BARCHER,
                    DRIDER, WRAITH, PIKE, HOLYK, XBOW, TEMPLAR, SERPENT, DRAKE, ASHW)
ROYALG, KAISER, CONJURER, FIREEL, GSLIME, QANT = 40, 37, 51, 62, 47, 48
SLIME, ANT, WOLFM, STYRA, CRAWLER, ELEM = 80, 81, 82, 84, 85, 90
NAXOS, MORTIMUS, GANELON, PYTHION, LANCE_E, STONE = 61, 62, 64, 27, 37, 76

P1 = []


def S(**kw):
    P1.append(kw)


# ====================================================================== 1
S(n=1, obj=('Garett reaches the', 'south road', 'Garett falls / turn 16'),
  mods={0: dict(cls=SERPENTK, lvl=6), 2: dict(lvl=4, merc=PIKE), 3: dict(cls=WARLORD, lvl=6)},
  reinf={'breach': [(30, KNIGHT, 4, 3, 13, 6, HORSE), (32, KNIGHT, 4, 27, 13, 6, HORSE)],
         'mask': [(HERALD, HERALDC, 9, 26, 2, 0, DELF, 1)]},
  edits=[(12, 28, 22, 31, 'road')],
  events=[
    (('turn', 1), [('script', 0x33A34)]),
    (('turn', 2), [('script', 0x33CD2)]),
    (('turn', 3), [('reinf', 'breach'), ('say', [
        (0x5B, "The west and east walls are breached! Cavalry inside the courtyard!"),
        (G, "They know every weak point of our walls... Someone gave them the plans!"),
    ])]),
    (('turn', 5), [('reinf', 'mask'), ('say', [
        (H(HERALD), "Run, little prince. Run to Sulras. Everything goes exactly as planned."),
        (G, "Who is that on the tower? A white mask...?"),
        (0x001, "No time, Prince! To the south gate!"),
    ])]),
    (('dead', HERALD), [('say', [(H(HERALD), "A shadow cannot be cut, prince. We will meet again.")])]),
    (('dead', ALFADOR), [('script', 0x339D4)]),
    (('rect', 10, 27, 23, 31), [('script', 0x33C22), ('win',)]),
    (('turn', 16), [('say', [(0x5B, "The south gate is sealed! We are trapped!")]), ('lose',)]),
  ])

# ====================================================================== 2
S(n=2, obj=('Mina reaches the gate', 'of Sulras', 'Garett or Mina falls'),
  mods={0: dict(cls=SHAMAN, lvl=4), 2: dict(lvl=4, merc=DELF)},
  reinf={'ambush': [(MALVESE, SHAMAN, 6, 28, 38, 6, BARB)], 'riders': 'R12'},
  edits=[(15, 20, 20, 22, 'shallow')],
  events=[
    (('turn', 1), [('script', 0x33E04)]),
    (('turn', 2), [('say', [
        (0x5B, "Prince! The bridge north of here is burning!"),
        (G, "They cut our road on purpose. We'll wade through the ford, the water is shallow."),
    ])]),
    (('turn', 4), [('reinf', 'ambush'), ('say', [
        (H(MALVESE), "Malvese the Red greets you! Leave the singing girl and walk away alive."),
        (H(MINA), "Why does everybody want me?!"),
        (G, "Stay behind me, Mina. Nobody takes you."),
    ])]),
    (('turn', 7), [('reinf', 'riders'), ('say', [
        (H(CARLEON), "Riders of Sulras, forward! Protect the travelers!"),
        (G, "Cavalry from the city... the Duke's colors!"),
    ])]),
    (('charrect', MINA, 6, 0, 26, 5), [('script', 0x33FD4), ('win',)]),
    (('dead', MINA), [('script', 0x341D8), ('lose',)]),
  ])

# ====================================================================== 3
S(n=3, obj=('Defeat Malvese', 'protect the church', 'Garett falls / church'),
  mods={0: dict(lvl=8, n=8, merc=BARB), 1: dict(merc=DELF), 2: dict(merc=DELF), 4: dict(cls=WIZARD, lvl=3)},
  reinf={'torch': [(74, SHAMAN, 4, 2, 29, 6, BARB)]},
  events=[
    (('turn', 1), [('script', 0x3425E)]),
    (('turn', 2), [('script', 0x34768)]),
    (('turn', 4), [('reinf', 'torch'), ('say', [
        (0x5B, "Torch-bearers on the west road! They want to burn the church!"),
        (G, "Don't let a single one reach the church square!"),
    ])]),
    (('enemyrect', 12, 18, 21, 25), [('say', [
        (H(MINA), "They're breaking down the church door! Garett!"),
        (G, "No... we were too slow..."),
    ]), ('lose',)]),
    (('dead', MALVESE), [('script', 0x34416), ('item', 1 << 1), ('win',)]),
    (('dead', MINA), [('script', 0x397B4), ('lose',)]),
  ])

# ====================================================================== 4
S(n=4, obj=('Survive until turn 9', 'or destroy the slimes', 'Garett is defeated'),
  mods={1: dict(lvl=3), 2: dict(lvl=3)},
  reinf={'friends': 'R1', 'spawn1': [(68, GSLIME, 3, 2, 2, 6, SLIME)], 'spawn2': [(69, GSLIME, 4, 29, 29, 6, SLIME)],
         'mask': [(HERALD, HERALDC, 9, 30, 1, 0, DELF, 1)]},
  edits=[(10, 22, 13, 25, 'shallow'), (24, 2, 27, 4, 'shallow')],
  events=[
    (('turn', 1), [('script', 0x347BA)]),
    (('turn', 3), [('reinf', 'spawn1'), ('say', [
        (0x5B, "The swamp is bubbling... more of them are crawling out!"),
    ])]),
    (('turn', 4), [('reinf', 'friends'), ('script', 0x34934)]),
    (('turn', 5), [('reinf', 'spawn2'), ('reinf', 'mask'), ('say', [
        (H(HERALD), "Sing, little bird. The swamp listens to you. So do I."),
        (G, "The white mask again! He's herding them!"),
    ])]),
    (('dead', HERALD), [('say', [(H(HERALD), "Not today. The song is not ripe yet.")])]),
    (('turn', 9), [('script', 0x34986), ('item', 1 << 6), ('win',)]),
    (('alldead',), [('script', 0x34986), ('item', 1 << 6), ('win',)]),
  ])

# ====================================================================== 5
S(n=5, obj=('Defeat Lance Kalzas', '', 'Garett is defeated'),
  mods={0: dict(lvl=8, merc=HORSE), 1: dict(merc=PIKE), 2: dict(merc=PIKE, cls=KNIGHT)},
  reinf={'archers': [(19, FIGHTER, 4, 30, 30, 8, DELF)], 'pikes': [(20, FIGHTER, 5, 31, 2, 8, PIKE)]},
  events=[
    (('turn', 1), [('script', 0x34BC8)]),
    (('turn', 3), [('reinf', 'archers'), ('script', 0x34FA0)]),
    (('turn', 4), [('script', 0x35006)]),
    (('turn', 6), [('reinf', 'pikes'), ('say', [
        (0x5C, "Imperial pikemen! Our horses won't break that wall!"),
        (G, "Then go around them. Strike at Lance himself!"),
    ])]),
    (('dead', LANCE_E), [('script', 0x34D7C), ('win',)]),
  ])

# ====================================================================== 6
S(n=6, obj=('Defeat Geryon', 'free the prisoners', 'Garett or Tiberon falls'),
  mods={0: dict(cls=WARLORD, lvl=5, n=6), 1: dict(merc=PIKE), 2: dict(merc=PIKE)},
  allies_add=[(TIBERON, 21, 3, 15, 4, 0, 69)],
  reinf={'moat': [(30, KNIGHT, 4, 2, 30, 6, HORSE)]},
  events=[
    (('turn', 1), [('script', 0x35050)]),
    (('turn', 2), [('say', [
        (H(TIBERON), "Prince! I broke out of the cellar! But they will come for me!"),
        (G, "Tiberon! Hold on, we're coming!"),
    ])]),
    (('turn', 3), [('script', 0x350EE)]),
    (('turn', 5), [('reinf', 'moat'), ('script', 0x355FE)]),
    (('dead', TIBERON), [('say', [(H(TIBERON), "The tide... recedes...")]), ('lose',)]),
    (('dead', GERYON), [('script', 0x35144), ('item', 1 << 4), ('win',)]),
  ])

# ====================================================================== 7
S(n=7, obj=('Defeat Momus', 'Bayard must survive', 'Garett or Bayard falls'),
  mods={0: dict(cls=WARLORD, lvl=8, n=8, merc=BARB), 5: dict(char=KORD, cls=WARLORD, lvl=5, merc=BARB)},
  reinf={'lance': 'R2'},
  events=[
    (('turn', 1), [('script', 0x3563E)]),
    (('turn', 3), [('script', 0x3581E)]),
    (('turn', 5), [('say', [
        (E(5), "Kord's axes are here, captain! Who do we chop first?"),
        (0xA1, "Their berserkers are coming from the south!"),
    ])]),
    (('turn', 8), [('reinf', 'lance'), ('script', 0x35862)]),
    (('dead', BAYARD), [('script', 0x35A8E), ('lose',)]),
    (('dead', MOMUS), [('script', 0x3592A), ('win',)]),
  ])

# ====================================================================== 8
S(n=8, obj=('Catch the commander', 'before the woods', 'Garett falls / escape'),
  mods={0: dict(lvl=6, ai=0)},
  reinf={'lance': 'R3'},
  edits=[(10, 2, 13, 6, 'forest')],
  events=[
    (('turn', 1), [('script', 0x35BA8)]),
    (('turn', 5), [('reinf', 'lance'), ('script', 0x35D50)]),
    (('charrect', 25, 0, 0, 7, 7), [('say', [
        (0x008, "Into the trees! They'll never find us now!"),
        (G, "They got away..."),
    ]), ('lose',)]),
    (('dead', 25), [('script', 0x35E4E), ('win',)]),
  ])

# ====================================================================== 9
S(n=9, obj=('Garett crosses to', 'the north bank', 'Garett is defeated'),
  mods={0: dict(merc=SERPENT), 1: dict(merc=PIKE)},
  reinf={'kraken': 'R4', 'lance': 'R5'},
  edits=[(40, 8, 41, 22, 'shallow')],
  events=[
    (('turn', 1), [('script', 0x35FCE), ('say', [
        (0x5C, "Look, east of the hill! The flood left a shallow ford!"),
    ])]),
    (('turn', 6), [('reinf', 'kraken'), ('script', 0x36084)]),
    (('turn', 7), [('reinf', 'lance'), ('script', 0x36132)]),
    (('turn', 9), [('script', 0x3620A)]),
    (('rect', 0, 0, 63, 6), [('script', 0x361D2), ('win',)]),
  ])

# ====================================================================== 10
S(n=10, obj=('Defeat the commander', 'before turn 14', 'Garett falls / turn 14'),
  mods={1: dict(merc=SERPENT), 2: dict(merc=SERPENT), 4: dict(lvl=3)},
  reinf={'relief': 'R6'},
  events=[
    (('turn', 1), [('script', 0x363F2)]),
    (('turn', 2), [('script', 0x36858)]),
    (('turn', 4), [('script', 0x3648E)]),
    (('turn', 9), [('reinf', 'relief'), ('script', 0x364DE)]),
    (('turn', 14), [('script', 0x365E0), ('say', [(G, "Their whole army is here... we must retreat!")]), ('lose',)]),
    (('dead', 25), [('script', 0x3660A), ('item', 1 << 5), ('win',)]),
  ])

# ====================================================================== 11
S(n=11, obj=('Garett reaches the', 'keep of Dalsis', 'Garett is defeated'),
  mods={0: dict(cls=ARCHMAGE, lvl=7), 1: dict(cls=ROYALG, merc=PIKE), 2: dict(merc=PIKE)},
  reinf={'lance': 'R7', 'monsters': 'R8'},
  events=[
    (('turn', 1), [('script', 0x368B6)]),
    (('turn', 5), [('reinf', 'lance'), ('script', 0x368FE)]),
    (('turn', 7), [('reinf', 'monsters'), ('script', 0x36948)]),
    (('turn', 9), [('script', 0x36AB8)]),
    (('rect', 28, 26, 36, 36), [('script', 0x36AEC), ('win',)]),
  ])

# ====================================================================== 12
S(n=12, obj=('Defeat Emperor Pythion', '', 'Garett is defeated'),
  mods={1: dict(char=HADRIAN, cls=ROYALG, lvl=8), 5: dict(merc=PIKE), 6: dict(merc=PIKE)},
  events=[
    (('turn', 1), [('script', 0x36FD0), ('script', 0x36B54)]),
    (('turn', 4), [('say', [
        (0x008, "Guards! Close the inner gates! Nobody leaves the towers!"),
        (G, "He's sealing us in with him...!"),
    ])]),
    (('dead', HADRIAN), [('say', [
        (E(1), "My Emperor... forgive me... I could not hold the gate..."),
        (G, "Hadrian of the guard. He fought like a lion."),
    ]), ('script', 0x36BAC)]),
    (('dead', PYTHION), [('script', 0x36CFE), ('item', 1 << 0), ('item', 1 << 3), ('win',)]),
  ])

# ====================================================================== 13
S(n=13, obj=('Slay every basilisk', 'find the old mirror', 'Garett is defeated'),
  deploy=[(12, 36), (18, 36), (15, 38), (12, 40), (14, 42), (17, 42), (20, 40)],
  mods={0: dict(lvl=8, ai=1), 1: dict(ai=1), 2: dict(ai=1), 3: dict(merc=SLIME)},
  reinf={'third': [(65, BASILISK, 6, 2, 60, 4, STYRA)]},
  edits=[(4, 30, 8, 33, 'rubble'), (22, 44, 26, 46, 'rubble')],
  events=[
    (('turn', 1), [('script', 0x370D0), ('say', [
        (0x5B, "Don't meet their eyes! The old mirror stands in the north square, Highness!"),
    ])]),
    (('rect', 15, 17, 17, 19), [('unpetrify',), ('script', 0x371F2)]),
    (('turn', 8), [('reinf', 'third'), ('say', [(0x5C, "Another basilisk! Don't look into its eyes!")])]),
    (('turn', 3), [('script', 0x372C0)]),
    (('alldead',), [('script', 0x372F2), ('item', 1 << 8), ('win',)]),
  ])

# ====================================================================== 14
S(n=14, obj=('Slay the pack leader', 'protect the villagers', 'Garett / villagers fall'),
  mods={0: dict(lvl=9, n=6, merc=WOLFM)},
  reinf={'pack': 'R9'},
  events=[
    (('turn', 1), [('script', 0x37558)]),
    (('turn', 2), [('script', 0x378CE), ('reinf', 'pack'), ('script', 0x37608)]),
    (('turn', 6), [('script', 0x377C4)]),
    (('turn', 8), [('script', 0x3771E)]),
    (('left', 0), [('script', 0x376D8), ('win',)]),
    (('dead', 70), [('say', [(G, "The leader is down! Clear out the rest!")])]),
    (('dead', 12), [('say', [(0x5B, "The villagers in the west quarter... they're gone.")]), ('lose',)]),
  ])

# ====================================================================== 15
S(n=15, obj=('Defeat the Dragon', 'it must not reach the city', 'Garett falls / city'),
  mods={0: dict(lvl=8), 3: dict(char=VORN, cls=GRAVELORD, lvl=6, merc=GHOUL)},
  reinf={'efreet': 'R10'},
  events=[
    (('turn', 1), [('script', 0x3791A)]),
    (('turn', 2), [('script', 0x37F5C)]),
    (('turn', 4), [('say', [
        (E(3), "I am Vorn. The dragon was promised to my master. Do not interfere."),
        (G, "A necromancer guiding the dragon?!"),
    ])]),
    (('rect', 4, 0, 12, 6), [('script', 0x37C78), ('reinf', 'efreet'), ('script', 0x37D54)]),
    (('enemyrect', 0, 20, 8, 31), [('script', 0x37F0C), ('lose',)]),
    (('dead', 66), [('script', 0x37E44), ('win',)]),
  ])

# ====================================================================== 16
S(n=16, obj=('Defeat the Dragon', '', 'Garett is defeated'),
  mods={0: dict(lvl=6, n=8)},
  events=[
    (('turn', 1), [('script', 0x37FCE)]),
    (('rect', 10, 10, 20, 20), [('script', 0x3805E)]),
    (('turn', 6), [('script', 0x38154)]),
    (('dead', 66), [('script', 0x381D6), ('win',)]),
  ])

# ====================================================================== 17
S(n=17, obj=('Destroy all enemies', '', 'Garett is defeated'),
  mods={0: dict(char=VORN, cls=GRAVELORD, lvl=6, merc=GHOUL), 1: dict(merc=DRAKE)},
  events=[
    (('turn', 1), [('script', 0x385AA)]),
    (('turn', 3), [('say', [
        (E(0), "Vorn again, little prince. Seneferia has waited a long time for guests."),
        (G, "You were with the dragon! Who is your master?"),
        (E(0), "Someone who will wear a crown you know well."),
    ])]),
    (('turn', 5), [('script', 0x3870C)]),
    (('alldead',), [('script', 0x3874E), ('win',)]),
  ])

# ====================================================================== 18
S(n=18, obj=('Defeat Naxos', '', 'Garett is defeated'),
  mods={0: dict(lvl=7, merc=GOLEM)},
  events=[
    (('turn', 1), [('script', 0x387EE)]),
    (('turn', 2), [('script', 0x389AC)]),
    (('turn', 5), [('script', 0x389E0)]),
    (('dead', NAXOS), [('script', 0x38A1A), ('item', 1 << 7), ('win',)]),
  ])

# ====================================================================== 19
S(n=19, obj=('Defeat Mortimus', '', 'Garett is defeated'),
  mods={0: dict(lvl=9, merc=GHOUL), 1: dict(cls=GRAVELORD, merc=GHOUL), 6: dict(merc=SKEL), 7: dict(merc=SKEL)},
  events=[
    (('turn', 1), [('script', 0x38CC2)]),
    (('turn', 2), [('script', 0x38DFE)]),
    (('turn', 4), [('script', 0x38E20)]),
    (('turn', 6), [('script', 0x38F46)]),
    (('dead', MORTIMUS), [('script', 0x38E60), ('win',)]),
  ])

# ====================================================================== 20
S(n=20, obj=('Defeat Chaos', '', 'Garett is defeated'),
  mods={0: dict(lvl=9, merc=WRAITH), 1: dict(merc=GHOUL), 2: dict(merc=GHOUL)},
  reinf={'chaos': 'R11'},
  events=[
    (('turn', 1), [('script', 0x38F72)]),
    (('turn', 3), [('script', 0x390BA)]),
    (('dead', GANELON), [('reinf', 'chaos'), ('script', 0x390FC)]),
    (('dead', CHAOS), [('script', 0x3933E), ('win',)]),
  ])
