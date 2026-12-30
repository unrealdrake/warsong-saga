"""PART I on the new maps (saga/mapsP1.py). Same format as story2.SCEN, plus:
   newmap=True   the scenario uses the generated map of the same number
   ('script', addr) reuses a text from story1.SCRIPTS (speaker codes are translated automatically).
Allies keep the characters of the original scenarios: the hero roster grows the same way."""
from story2 import *
from story1 import IF, GIF
from story1b import ROYALG, KAISER, CONJURER, FIREEL, GSLIME, QANT, SLIME, ANT, WOLFM, STYRA, CRAWLER, ELEM, \
    NAXOS, MORTIMUS, GANELON, PYTHION, LANCE_E, STONE

KING, WARLOCK, CROCK, CLERIC, DRAGONK, KMASTER, ROYALGUARD = 8, 25, 21, 29, 23, 13, 40
GUARD, CITIZEN, MERMAN, GRYPHON, ARCHER, MONK = 71, 72, 69, 70, 67, 68
C = CMD
P1 = []


def S(**kw):
    kw['newmap'] = True
    P1.append(kw)


# ====================================================================== 1  Escape from Baltia
S(n=1, music=(7, 10), cfg=1, money=1000, maxdep=2, fixed=(HERALD,),     # B14
  obj=('Garett reaches south road', '', "Garett falls"),
  deploy=[(19, 4), (21, 4)],
  allies=[(ALFADOR, KING, 2, 19, 2, 4, 65), (CALAIS, WARLOCK, 4, 12, 9, 4, GUARD), (SABRA, 3, 4, 27, 9, 4, 65),
          (TIBERON, CROCK, 5, 19, 13, 4, MERMAN)],
  enemies=[(GERYON, WARLORD, 4, 19, 27, 6, PIKE), (C[0], KNIGHT, 3, 4, 8, 5, HORSE), (C[1], FIGHTER, 3, 28, 11, 6, SOLD),
           (C[2], FIGHTER, 3, 6, 26, 5, DELF)],
  reinf={'breach': [(C[3], KNIGHT, 3, 1, 2, 5, HORSE), (C[4], KNIGHT, 3, 30, 15, 5, HORSE)],
         'mask': [(HERALD, HERALDC, 4, 30, 3, 0, DELF)]},
  roles={13: ('hold',), 2: ('hold', 16, ALFADOR), 4: ('hold',), 5: ('hold',),
         HERALD: ('goto', (19, 4), 6)},   # defenders hold the gates (Calais may help the King once her gate is
                                          # clear); the Herald comes down from his tower for the King (p7)
  events=[
    (('turn', 1), [('script', 0x33A34)]),
    (('turn', 2), [('script', 0x33CD2)]),
    (('turn', 3), [('reinf', 'breach'), ('say', [
        (0x5B, "Riders inside the walls, west and east! They knew where the old breaches were!"),
        (G, "Someone gave them our plans..."),
    ])]),
    (('turn', 4), [('say', [
        (H(CALAIS), "My king, the inner gate is breached. I go to burn the archive."),
        (H(ALFADOR), "Go. And Calais... thank you, for everything."),
    ])]),
    (('turn', 5), [('reinf', 'mask'), ('say', [
        (H(HERALD), "Run, little prince. Run to Sulras. Everything goes exactly as planned."),
        (G, "A white mask on the tower... Who is that?"),
        (H(BALDAROV), "No time, Prince! Geryon holds the south road. Break through, or take the west ford!"),
    ])]),
    (('dead', HERALD), [('say', [(H(HERALD), "A shadow cannot be cut, prince.")])]),
    (('dead', ALFADOR), [('clear', ALFADOR), ('script', 0x339D4), ('say', [(G, "FATHER! No...!"), (0x5B, "We lost sight of the King!")])]),
    (('dead', CALAIS), [('clear', CALAIS), ('say', [(H(CALAIS), "Not... like this... not before..."),
                                 (0x5B, "Lady Calais is down! The gate cannot hold!")])]),
    (('dead', SABRA), [('clear', SABRA), ('say', [(H(SABRA), "Not a scratch... this time..."),
                                (0x5B, "Sabra is down! The wall is breached!")])]),
    (('dead', TIBERON), [('clear', TIBERON), ('say', [(H(TIBERON), "The tide... takes me home..."),
                                  (0x5B, "Tiberon is down! The castle is lost!")])]),
    (('dead', GERYON), [('say', [(E(0), "Gah... the road is yours... for now!")])]),
    (('herodead', GARETT), [('say', [(G, "I... cannot go on...")]), ('lose',)]),
    (('herodead', BALDAROV), [('say', [(H(BALDAROV), "My oath... not yet... fulfilled...")])]),      # 2026-12-20: a guest's death no longer loses
    (('charrect', GARETT, 12, 29, 26, 31), [('script', 0x33C22), ('win',)]),
  ])

# ====================================================================== 2  The Road to Sulras
S(n=2, music=(6, 8), cfg=1, money=500, maxdep=2,
  roles={MINA: ('follow', 2)},   # p4 AI-4: Mina stays behind Garett
  obj=('Mina reaches Sulras gate', 'or rout enemies (turn 5+)', 'Garett/Baldarov/Mina falls'),
  deploy=[(15, 58), (18, 58)],
  allies=[(MINA, CLERIC, 1, 16, 61, 5, CITIZEN)],
  enemies=[(74, SHAMAN, 3, 20, 46, 5, BARB), (C[5], FIGHTER, 2, 8, 38, 5, BARB), (74, SHAMAN, 2, 24, 27, 5, BARB),
           (C[6], FIGHTER, 3, 12, 18, 6, DELF), (74, SHAMAN, 3, 18, 10, 5, BARB)],
  reinf={'ambush': [(MALVESE, SHAMAN, 5, 28, 41, 6, BARB)],
         'riders': [(CARLEON, 2, 8, 16, 5, 4, HORSE)]},
  events=[
    (('turn', 1), [('script', 0x33E04)]),
    (('turn', 2), [('say', [
        (0x5B, "Prince! The bridge over the gorge is burning!"),
        (G, "Then we cross at the ford. The water is shallow there."),
    ])]),
    (('turn', 5), [('reinf', 'ambush'), ('say', [
        (H(MALVESE), "Malvese the Red greets you! Leave the singing girl and walk away alive."),
        (H(MINA), "Why does everybody want me?!"),
        (G, "Stay behind me, Mina."),
    ])]),
    (('turn', 7), [('reinf', 'riders'), ('say', [
        (H(CARLEON), "Riders of Sulras, forward! Protect the travelers!"),
        (G, "The Duke's colors! Help from the city!"),
    ])]),
    (('charrect', MINA, 6, 0, 26, 6), [('script', 0x33FD4), ('win',)]),
    (('dead', MINA), [('script', 0x341D8), ('lose',)]),
    (('dead', CARLEON), [('say', [(H(CARLEON), "I'm hit... Go on, Garett! Sulras is close!"),
                                  (0x5B, "The Duke is wounded! Get him behind our lines!")])]),
    (('alldead', 5), [('script', 0x33FD4), ('win',)]),
  ])

# ====================================================================== 3  Night of Knives
S(n=3, music=(6, 8), cfg=3, money=750, maxdep=2,
  obj=('Defeat Malvese, hold church', '', 'Garett/Baldarov/Mina falls'),
  deploy=[(31, 25), (35, 25)],
  allies=[(THORNE, 2, 2, 41, 25, 6, 65), (MINA, CLERIC, 1, 32, 17, 6, CITIZEN)],
  enemies=[(MALVESE, SHAMAN, 7, 58, 4, 7, BARB), (74, SHAMAN, 2, 4, 26, 5, BARB), (74, SHAMAN, 2, 60, 26, 5, BARB),
           (C[7], FIGHTER, 3, 12, 3, 5, DELF), (74, WIZARD, 3, 22, 1, 4, BARB), (74, SHAMAN, 2, 46, 2, 5, BARB)],
  reinf={'torch': [(74, SHAMAN, 3, 2, 30, 6, BARB)], 'sewer': [(C[8], FIGHTER, 3, 62, 15, 6, DELF)]},
  roles={6: ('defend', 6), 3: ('defend', 6)},
  events=[
    (('turn', 1), [('script', 0x3425E)]),
    (('turn', 2), [('script', 0x34768)]),
    (('turn', 4), [('reinf', 'torch'), ('say', [
        (0x5B, "Torch-bearers on the west road! They want to burn the church!"),
        (G, "Not one of them reaches the church square!"),
    ])]),
    (('turn', 6), [('reinf', 'sewer'), ('say', [
        (0x5C, "More of them climbing out of the canal in the east!"),
        (G, "From the canals?! They know this city better than we do."),
    ])]),
    (('enemyrect', 28, 14, 37, 20), [('say', [
        (H(MINA), "They're breaking down the church door! Garett!"),
        (G, "No... we were too slow..."),
    ]), ('lose',)]),
    (('dead', MALVESE), [('script', 0x34416), ('say', [      # ST-18: Mina stays in Sulras, follows him in S4
        (G, "No. Stay with the Duke, Mina. The road is no place for you."),
        (H(MINA), "...As you wish, Prince."),
    ]), ('item', 1 << 1), ('win',)]),
    (('dead', MINA), [('script', 0x397B4), ('lose',)]),
    (('dead', THORNE), [('say', [(H(THORNE), "I can't stand... Hold the gate without me..."),
                                 (0x5B, "Captain Thorne is wounded! Carry him to the church!")])]),
  ])

# ====================================================================== 4  Wood of Dead Souls
S4_ARRIVAL = [(H(THORNE), "Charge! For Sulras!"), (H(MINA), "Garett! I brought the Duke's guard!"),
              (G, "Mina?! I told you to stay in Sulras!"),
              (H(MINA), "The scouts saw a trap. I begged the Duke for riders and came myself.")]
S4_VICTORY = [(0x5B, "They're falling back into the swamp!"),
              (G, "I saw a figure in a white mask on the hill... then nothing."),
              (H(THORNE), "She woke the Duke at midnight, Prince. Sulras pays its debts."),
              (G, "You came at the right moment, Thorne."),
              (H(THORNE), "The Duke also sent this Cross. Blessed by the old abbey."),
              (H(MINA), "Garett... the slimes moved toward me every time I hummed."),
              (G, "Then we learn why together. You ride with us now, Mina.")]
S(n=4, music=(7, 12), cfg=1, money=800, maxdep=3, fixed=(HERALD,), press=1.3,   # B14, S4 dip
  roles={MINA: ('follow', 2)},   # p4 AI-4 (Mina arrives with the friends); the Herald holds the tower (hold flag)
  obj=('Hold 9 turns or kill slimes', '', 'Garett/Baldarov/Mina falls'),
  deploy=[(19, 15), (21, 15), (20, 17)],
  enemies=[(68, GSLIME, 2, 12, 10, 6, SLIME), (68, GSLIME, 2, 24, 10, 6, SLIME), (69, GSLIME, 2, 14, 22, 6, SLIME),
           (69, GSLIME, 2, 26, 22, 5, SLIME), (68, GSLIME, 2, 8, 16, 5, SLIME)],
  reinf={'friends': [(THORNE, 2, 3, 1, 18, 4, 65), (MINA, CLERIC, 3, 1, 20, 6, GUARD)],
         'spawn1': [(69, GSLIME, 3, 2, 2, 6, SLIME)], 'spawn2': [(68, GSLIME, 3, 29, 29, 6, SLIME)],
         'mask': [(HERALD, HERALDC, 4, 30, 1, 0, DELF, 1)]},
  events=[
    (('turn', 1), [('script', 0x347BA)]),
    (('turn', 2), [('reinf', 'spawn1'), ('say', [(0x5B, "The swamp is bubbling... more of them are crawling out!")])]),
    (('turn', 4), [('reinf', 'friends'), ('say', S4_ARRIVAL)]),
    (('turn', 5), [('reinf', 'spawn2'), ('reinf', 'mask'), ('say', [
        (H(HERALD), "Sing, little bird. The swamp listens to you. So do I."),
        (G, "The white mask again! He's herding them!"),
    ])]),
    (('dead', HERALD), [('say', [(H(HERALD), "Not today. The song is not ripe yet.")])]),
    # K1: Mina and Thorne join the party however early the battle is won (their reinforcement comes on turn 4)
    (('turn', 9), [('say', S4_VICTORY), ('item', 1 << 6), ('setclass', MINA, CLERIC), ('setclass', THORNE, 2), ('win',)]),
    (('alldead', 0, 4), [('say', [
        (0x5B, "Riders from Sulras!"),
        (G, "You found us!"),
        (H(MINA), "I begged the Duke for riders. I won't sit in Sulras while you fight."),
        (H(THORNE), "The Duke also sent this Cross. Blessed by the old abbey."),
        (G, "You both ride with us."),
    ]), ('item', 1 << 6), ('setclass', MINA, CLERIC), ('setclass', THORNE, 2), ('win',)]),
    (('alldead', 4), [('say', S4_VICTORY), ('item', 1 << 6), ('setclass', MINA, CLERIC), ('setclass', THORNE, 2), ('win',)]),
  ])

# ====================================================================== 5  The Imperial Vanguard
S(n=5, music=(7, 10), cfg=1, money=800, maxdep=5,
  obj=('Defeat Lance on the ridge', '', 'Garett/Baldarov/Mina falls'),
  deploy=[(14, 29), (18, 29), (12, 30), (20, 30), (16, 30)],
  enemies=[(LANCE_E, ROYALG, 6, 16, 3, 8, HORSE), (C[0], KNIGHT, 3, 14, 12, 6, HORSE), (C[1], KNIGHT, 3, 18, 12, 6, HORSE),
           (C[2], FIGHTER, 3, 11, 19, 7, PIKE), (C[3], FIGHTER, 3, 21, 19, 7, PIKE)],
  reinf={'archers': [(19, FIGHTER, 3, 2, 30, 7, DELF)], 'pikes': [(20, FIGHTER, 4, 30, 30, 7, PIKE)]},
  roles={LANCE_E: ('defend', 5)},   # 2026-12-08: Lance holds the ridge (he charged down alone and the battle ended on turn 4)
  events=[
    (('turn', 1), [('script', 0x34BC8)]),
    (('turn', 3), [('reinf', 'archers'), ('say', [(0x5C, "Archers on the west hill! Shields up!")]), ('script', 0x34FA0)]),
    (('turn', 4), [('script', 0x35006)]),
    (('turn', 6), [('reinf', 'pikes'), ('say', [
        (0x5C, "Imperial pikemen behind us! Horses won't break that wall!"),
        (G, "Then go around them. Strike at Lance himself!"),
    ])]),
    (('dead', LANCE_E), [('script', 0x34D7C), ('win',)]),
  ])

# ====================================================================== 6  Baltia Reborn
S(n=6, music=(6, 12), cfg=1, money=1000, maxdep=4,
  roles={TIBERON: ('follow', 2)},   # p4 AI-4: Tiberon must survive
  obj=('Defeat Geryon', '', 'Garett or Mina falls'),
  deploy=[(14, 27), (18, 27), (22, 27), (26, 27)],
  allies=[(TIBERON, CROCK, 6, 9, 13, 5, MERMAN)],
  enemies=[(GERYON, WARLORD, 6, 19, 6, 7, RSOLD), (C[4], KNIGHT, 3, 9, 16, 6, HORSE), (C[5], KNIGHT, 3, 25, 16, 6, HORSE),
           (C[6], FIGHTER, 4, 14, 12, 7, PIKE), (C[7], FIGHTER, 4, 24, 12, 7, PIKE), (C[8], FIGHTER, 3, 12, 9, 5, DELF)],
  reinf={'flank': [(30, KNIGHT, 4, 30, 30, 6, HORSE)]},
  events=[
    (('turn', 1), [('script', 0x35050)]),
    (('turn', 2), [('say', [
        (H(TIBERON), "Prince! I broke out of the cellar, but they're hunting me inside the walls!"),
        (G, "Hold on, Tiberon! Over the bridge, everyone!"),
    ])]),
    (('turn', 3), [('script', 0x350EE)]),
    (('turn', 5), [('reinf', 'flank'), ('say', [
        (0x5C, "Cavalry behind us, from the east bank!"),
        (G, "Hold the bridge from both sides!"),
    ])]),
    (('dead', TIBERON), [('say', [(H(TIBERON), "I'm bleeding... I'll hide in the cellars, Prince!")])]),
    (('dead', GERYON), [('script', 0x35144), ('item', 1 << 4), ('win',)]),
  ])

# ====================================================================== 7  The Lion of Anzel
S(n=7, music=(6, 8), cfg=2, money=1000, maxdep=6,
  obj=('Defeat Momus', '', 'Garett, Mina or Calais'),
  # The vanguard can enter the south gate on turn one or intercept Momus in the western fields.
  deploy=[(30, 19), (33, 19), (28, 22), (35, 22), (30, 25), (33, 25)],
  allies=[(BAYARD, 4, 8, 31, 10, 8, 66)],
  enemies=[(MOMUS, LORD, 6, 6, 14, 6, BARB), (C[0], FIGHTER, 4, 20, 9, 7, DELF), (C[2], FIGHTER, 4, 42, 9, 7, SOLD),
           (C[3], KNIGHT, 4, 48, 20, 6, HORSE), (C[4], SERPENTK, 3, 30, 3, 7, LIZARD), (KORD, WARLORD, 5, 58, 15, 7, BARB)],
  reinf={'lance': [(LANCE_E, ROYALG, 7, 2, 2, 7, HORSE), (C[5], KNIGHT, 5, 4, 4, 5, HORSE)]},
  roles={BAYARD: ('hold', 0), C[3]: ('defend', 6), C[4]: ('defend', 4)},
  events=[
    (('turn', 1), [('script', 0x3563E)]),
    (('turn', 3), [('script', 0x3581E)]),
    (('turn', 5), [('say', [
        (E(5), "Kord's axes are here, captain! Who do we chop first?"),
        (H(BAYARD), "Berserkers from the east! Highness, hurry!"),
    ])]),
    (('turn', 8), [('reinf', 'lance'), ('script', 0x35862)]),
    (('dead', BAYARD), [('script', 0x35A8E)]),
    # 2026-12-30: Bayard may fall and the battle still be won - then his soldier tells what he saw
    (('dead', MOMUS), [('fallen', BAYARD), ('say', [
        (0x100 + LANCE_E, "Retreat. We lost this one honestly."),
        (G, "Bayard! Where are you?"),
        (0x5B, "He held the gate to the last, Highness. He never doubted you would come."),
        (G, "I came too late. Forgive me, Lion of Anzel."),
        (0x5B, "From the tower he saw Pythion's mage with a prisoner. One rider carried their orders."),
        (G, "My father! Where?"),
        (0x5B, "Toward Dalsis. They are in no hurry. As if they want you to follow."),
        (G, "Cut off that courier! We need those orders."),
    ]), ('win',)]),
    (('dead', MOMUS), [('alive', BAYARD), ('script', 0x3592A), ('win',)]),
    (('dead', LANCE_E), [('say', [(H(LANCE_E), "Hngh... fall back! This isn't over, Garett!")])]),
    (('dead', KORD), [('say', [(E(0), "Kord! You hacked through a hundred men, and fall to a boy?!")])]),
  ])

# ====================================================================== 8  Pursuit
S(n=8, music=(7, 8), cfg=2, money=1200, maxdep=7,
  roles={25: ('goto', (4, 4), 2)},   # p4 AI-5: the commander flees to the dark wood
  obj=('Catch commander before wood', '', 'Garett/Mina/Calais/escape'),
  deploy=[(18, 28), (21, 28), (24, 28), (3, 15), (3, 18), (6, 16), (27, 29)],
  enemies=[(25, LORD, 5, 24, 14, 4, RSOLD), (C[0], FIGHTER, 3, 20, 10, 7, DELF), (C[1], FIGHTER, 3, 27, 9, 7, DELF),
           (C[2], FIGHTER, 4, 22, 18, 7, SOLD), (C[3], FIGHTER, 4, 27, 17, 7, SOLD)],
  reinf={'lance': [(LANCE_E, ROYALG, 8, 31, 2, 7, HORSE), (C[4], KNIGHT, 7, 31, 5, 6, HORSE)]},
  events=[
    (('turn', 1), [('script', 0x35BA8)]),
    (('turn', 5), [('reinf', 'lance'), ('script', 0x35D50)]),
    (('charrect', 25, 0, 0, 8, 8), [('say', [
        (H(25), "Into the trees! They'll never find us now!"),
        (G, "They got away..."),
    ]), ('lose',)]),
    (('dead', 25), [('script', 0x35E4E), ('win',)]),
    (('dead', LANCE_E), [('say', [(H(LANCE_E), "Hngh... fall back! This isn't over, Garett!")])]),
  ])

# ====================================================================== 9  Torrents of Worth
S(n=9, music=(6, 10), cfg=2, money=1200, maxdep=7,
  obj=('Garett crosses the river', '', 'Garett, Mina or Calais'),
  deploy=[(22, 28), (26, 28), (30, 28), (34, 28), (38, 28), (42, 28), (46, 28)],
  enemies=[(C[4], SERPENTK, 4, 12, 12, 7, SERPENT), (C[5], GKNIGHT, 3, 50, 12, 7, PIKE), (C[0], FIGHTER, 5, 12, 20, 7, SOLD),
           (C[1], FIGHTER, 5, 50, 20, 7, SOLD), (C[2], FIGHTER, 5, 32, 12, 7, DELF)],
  reinf={'kraken': [(71, KRAKEN, 3, 30, 16, 6, LEVI), (71, KRAKEN, 3, 42, 9, 6, LEVI)],
         'lance': [(LANCE_E, ROYALG, 8, 60, 2, 8, HORSE)]},
  events=[
    (('turn', 1), [('script', 0x35FCE), ('say', [(0x5C, "Two fords: west of the islands and far in the east!")])]),
    (('turn', 6), [('reinf', 'kraken'), ('script', 0x36084)]),
    (('turn', 7), [('reinf', 'lance'), ('script', 0x36132)]),
    (('turn', 9), [('script', 0x3620A)]),
    (('charrect', GARETT, 0, 0, 63, 4), [('script', 0x361D2), ('say', [
        (0x5B, "Orders from Lance at the ferry. Free passage for villagers of both kingdoms."),
        (G, "Leave the ferry standing."),
    ]), ('win',)]),
    (('dead', LANCE_E), [('say', [(H(LANCE_E), "Hngh... fall back! This isn't over, Garett!")])]),
  ])

# ====================================================================== 10  Castle on the Water
S(n=10, music=(9, 8), cfg=2, money=1200, maxdep=7,
  obj=('Defeat commander by turn 14', '', 'Garett/Mina/Calais/turn 14'),
  deploy=[(8, 28), (12, 28), (16, 28), (20, 28), (2, 12), (2, 15), (2, 18)],
  enemies=[(25, LORD, 5, 16, 10, 6, RSOLD), (C[0], SERPENTK, 3, 25, 10, 7, SERPENT), (C[1], SERPENTK, 3, 26, 21, 7, SERPENT),
           (57, BISHOP, 4, 14, 15, 6, DELF), (56, ARCHMAGE, 2, 18, 15, 6, SOLD), (C[2], FIGHTER, 6, 16, 22, 7, PIKE)],
  reinf={'relief': [(C[6], GKNIGHT, 3, 1, 2, 7, DELF), (C[6], GKNIGHT, 3, 3, 5, 7, SOLD)]},
  events=[
    (('turn', 1), [('script', 0x363F2)]),
    (('turn', 2), [('script', 0x36858)]),
    (('turn', 4), [('script', 0x3648E)]),
    (('turn', 9), [('reinf', 'relief'), ('script', 0x364DE)]),
    (('turn', 14), [('script', 0x365E0), ('say', [(G, "Their whole army is here... we must fall back!")]), ('lose',)]),
    (('dead', 25), [('script', 0x3660A), ('item', 1 << 5), ('win',)]),
  ])

# ====================================================================== 11  The Gates of Dalsis
S(n=11, music=(7, 8), cfg=2, money=1400, maxdep=7,
  obj=('Garett reaches Dalsis keep', '', 'Garett, Mina or Calais'),
  deploy=[(25, 57), (29, 57), (33, 57), (37, 57), (27, 60), (31, 60), (35, 60)],
  enemies=[(56, ARCHMAGE, 6, 31, 28, 7, DELF), (C[0], ROYALG, 5, 22, 21, 7, PIKE), (C[1], GKNIGHT, 5, 37, 20, 7, PIKE),
           (C[2], GKNIGHT, 5, 39, 36, 7, SOLD), (C[3], GKNIGHT, 5, 20, 34, 7, SOLD)],
  reinf={'lance': [(LANCE_E, ROYALG, 9, 2, 49, 8, HORSE)],
         'monsters': [(73, WYVERN, 3, 30, 2, 7, GARG), (73, WYVERN, 3, 61, 50, 7, GARG)]},
  roles={56: ('defend', 6)},
  events=[
    (('turn', 1), [('script', 0x368B6)]),
    (('turn', 5), [('reinf', 'lance'), ('script', 0x368FE)]),
    (('turn', 7), [('reinf', 'monsters'), ('script', 0x36948)]),
    (('turn', 9), [('script', 0x36AB8)]),
    (('charrect', GARETT, 28, 24, 36, 32), [('script', 0x36AEC), ('win',)]),
    (('dead', LANCE_E), [('say', [(H(LANCE_E), "Hngh... fall back! This isn't over, Garett!")])]),
  ])

# ====================================================================== 12  The Twin Towers
S(n=12, music=(6, 10), cfg=3, money=1400, maxdep=8,
  obj=('Defeat Emperor Pythion', '', 'Garett, Mina or Calais'),
  deploy=[(4, 27), (7, 27), (10, 27), (5, 25), (20, 27), (23, 27), (26, 27), (24, 25)],
  enemies=[(PYTHION, KAISER, 6, 24, 4, 8, RSOLD), (HADRIAN, ROYALG, 7, 8, 4, 7, PIKE), (56, ARCHMAGE, 4, 22, 12, 7, SOLD),
           (57, BISHOP, 5, 27, 12, 7, DELF), (55, WIZARD, 6, 5, 14, 7, DELF), (C[0], GKNIGHT, 2, 10, 18, 7, PIKE),
           (C[1], GKNIGHT, 2, 21, 20, 7, PIKE), (C[2], GKNIGHT, 2, 27, 20, 7, SOLD)],
  events=[
    (('turn', 1), [('script', 0x36FD0), ('script', 0x36B54)]),
    (('turn', 2), [('say', [      # ST-19: Pythion's motive (the scene of the unused original script $36BAC)
        (E(0), "Alfador's son. You have his eyes. The eyes of a man who sold the world."),
        (G, "Where is my father?!"),
        (E(0), "I did not invade Baltia for greed. I came to stop what your father started!"),
        (G, "Lies!"),
    ])]),
    (('turn', 4), [('say', [
        (E(0), "Guards! Close the gallery! Nobody crosses between the towers!"),
        (G, "He's splitting us apart... fight through, both sides!"),
    ])]),
    (('dead', HADRIAN), [('say', [
        (E(1), "My Emperor... forgive me... I could not hold the gate..."),
        (G, "Hadrian of the guard. He fought like a lion."),
    ])]),
    (('dead', PYTHION), [('script', 0x36CFE), ('item', 1 << 0), ('item', 1 << 3), ('win',)]),
  ])

# ====================================================================== 13  City of Stone
S(n=13, music=(6, 8), cfg=2, money=1400, maxdep=7,
  roles={LANCE: ('follow', 2)},   # p4 AI-4: his death loses the battle
  obj=('Slay basilisks, find mirror', '', 'Garett, Mina or Calais'),
  deploy=[(12, 40), (16, 40), (20, 40), (14, 42), (18, 42), (12, 44), (20, 44)],
  allies=[(LANCE, DRAGONK, 9, 16, 8, 7, GRYPHON)],
  enemies=[(65, BASILISK, 7, 15, 59, 5, STYRA, 1), (65, BASILISK, 5, 9, 55, 4, STYRA, 1), (65, BASILISK, 5, 22, 55, 4, STYRA, 1),
           (68, GSLIME, 6, 7, 30, 7, SLIME), (68, GSLIME, 6, 24, 29, 7, SLIME), (69, QANT, 5, 3, 48, 7, ANT),
           (69, QANT, 5, 29, 44, 7, ANT)],
  reinf={'third': [(65, BASILISK, 6, 2, 62, 4, STYRA)]},
  events=[
    (('turn', 1), [('script', 0x370D0), ('say', [(0x5B, "Don't meet their eyes! The old mirror stands in the north square!")])]),
    (('rect', 14, 16, 18, 20), [('unpetrify',), ('script', 0x371F2), ('script', 0x372C0)]),
    (('turn', 3), [('say', [(0x5C, "That statue by the well... it wears the armor of a Dalsis knight.")])]),   # ST-05
    (('turn', 8), [('reinf', 'third'), ('say', [(0x5C, "Another basilisk from the south gate!")])]),
    (('alldead',), [('unpetrify',), ('say', [(0x5B, "The mirror catches the light. The last stone cracks away.")]), ('script', 0x372F2), ('item', 1 << 8), ('win',)]),
    (('herodead', LANCE), [('say', [(H(LANCE), "Not like this... Garett... our duel..."),
                                (0x5B, "The Black Knight has fallen!")])]),
  ])

# ====================================================================== 14  The Wolf Pack
S(n=14, music=(7, 12), cfg=2, money=1500, maxdep=6, band=(1, 0),   # B10: levels stay 6-7
  obj=('Slay the pack', '', 'Heroes or villagers fall'),
  deploy=[(28, 12), (32, 12), (36, 12), (28, 20), (32, 20), (36, 20)],
  allies=[(12, FIGHTER, 2, 25, 14, 6, CITIZEN), (11, FIGHTER, 2, 38, 18, 6, CITIZEN)],
  enemies=[(70, WEREWOLF, 7, 4, 16, 5, WOLFM)],
  reinf={'pack': [(70, WEREWOLF, 7, 6, 4, 6, WOLFM), (70, WEREWOLF, 6, 6, 28, 6, WOLFM), (70, WEREWOLF, 7, 58, 4, 6, WOLFM),
                  (70, WEREWOLF, 6, 58, 28, 6, WOLFM), (70, WEREWOLF, 7, 60, 16, 6, WOLFM)]},
  roles={12: ('defend', 5)},
  events=[
    (('turn', 1), [('script', 0x37558)]),
    (('turn', 2), [('script', 0x378CE), ('reinf', 'pack'), ('script', 0x37608)]),
    (('turn', 5), [('script', 0x377C4)]),
    # 2026-12-16: 123 is now a hooded moon sorcerer and 124 a chimera (user: 'rewrite the scenario'): at moonrise the
    # pack leaders shed their wolf skins - the Herald's moon priests - and the bitten villagers swell into chimeras
    (('turn', 8), [('say', [
        (0x5B, "The moon is rising! Look at the pack leaders... they're tearing off their own hides!"),
        (0x5C, "Those aren't wolves! Men in dark hoods, with a crescent on the chest!"),
    ]), ('transform', WEREWOLF, 123), ('transform', WOLFM, 124), ('sound', 0x22), ('sound', 0x24), ('say', [
        (G, "Moon priests. The Herald's priests were leading the pack all along."),
        (0x5B, "And the wolves are swelling... a lion's jaws, goat horns, a serpent for a tail!"),
        (G, "Chimeras. The priests are twisting our people into worse. Cut down the priests first!"),
    ])]),     # p5 A6: moonrise, a bell and a boom
    (('turnalive', 10, 11), [('betray', 11), ('sound', 0x2A), ('say', [      # only if the guard captain is still alive (B10: turn 10)
        (0x5B, "The moon... I can't hold it back... GET AWAY FROM ME!"),
        (0x000, "The guard captain was bitten! The moon is twisting him too!"),
    ])]),
    (('alldead', 2, 8), [('say', [
        (0x5B, "The moon is still low! The bitten are waking up. My sister knows me again!"),
        (G, "Get them indoors before moonrise. Leave no one out here."),
    ]), ('win',)]),
    (('alldead', 8), [('say', [
        (G, "It's over. The moon is setting."),
        (0x5C, "Highness... the chimeras. They're shrinking back into people. Our neighbors."),
        (0x5B, "The priests left only empty robes. And a white mask nailed to the well."),
        (G, "The Herald did this. Every one of them had a name. Bury them with honor."),
    ]), ('win',)]),
    (('dead', 12), [('say', [(0x5B, "The villagers in the west quarter... they're gone.")]), ('lose',)]),
  ])

# ====================================================================== 15  Roar of the Dragon
S(n=15, music=(7, 8), cfg=2, money=1500, maxdep=4, press=1.35,   # S15 dip
  obj=('Defeat the Dragon', '', 'Heroes fall / city burns'),
  deploy=[(14, 13), (17, 13), (14, 16), (17, 16)],
  allies=[(12, FIGHTER, 2, 5, 22, 6, CITIZEN), (12, FIGHTER, 2, 10, 26, 6, CITIZEN), (12, FIGHTER, 2, 4, 29, 6, CITIZEN)],
  enemies=[(66, GDRAGON, 8, 28, 16, 0, SKEL), (72, GORGO, 5, 24, 26, 6, STYRA), (72, GORGO, 5, 24, 6, 6, STYRA),
           (VORN, GRAVELORD, 5, 2, 2, 6, GHOUL)],
  reinf={'efreet': [(14, FIREEL, 9, 12, 4, 0, ELEM)], 'wings': [(73, WYVERN, 5, 29, 2, 5, GARG)]},
  roles={12: ('defend', 5), 66: ('goto', (16, 21), 1)},   # p4 AI-6: the dragon flies to the city gate, then attacks
  events=[
    (('turn', 1), [('script', 0x3791A), ('sound', 0x2A), ('music', 0x10)]),   # p5 A6: the dragon
    (('turn', 2), [('script', 0x37F5C)]),
    (('turn', 4), [('reinf', 'wings'), ('sound', 0x39), ('say', [
        (0x5B, "Wyverns over the rooftops! They follow the dragon!"),
        (E(3), "I am Vorn. The dragon was promised to my master. Do not interfere."),
        (G, "A necromancer guiding the dragon?!"),
    ])]),
    (('rect', 9, 1, 15, 7), [('script', 0x37C78), ('reinf', 'efreet'), ('script', 0x37D54)]),
    (('charrect', 66, 0, 19, 14, 31), [('script', 0x37F0C), ('lose',)]),   # the dragon itself
    (('dead', 66), [('script', 0x37E44), ('win',)]),
    (('dead', 14), [('script', 0x37DFC)]),                                 # ST-03: the Soul of Fire leaves
    (('dead', VORN), [('say', [(H(VORN), "Death is a door that swings both ways, Garett...")])]),
  ])

# ====================================================================== 16  Valley of Allenst (the dragon's caves)
S(n=16, music=(6, 12), cfg=2, money=1600, maxdep=8,
  obj=('Slay the Dragon in its lair', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(13, 25), (16, 25), (19, 25), (14, 27), (18, 27), (16, 22), (12, 23), (20, 23)],
  enemies=[(66, GDRAGON, 7, 24, 9, 6, DRAKE), (72, GORGO, 5, 8, 8, 7, CRAWLER), (72, GORGO, 5, 22, 13, 7, CRAWLER),
           (69, QANT, 6, 6, 11, 7, ANT), (69, QANT, 5, 27, 12, 7, ANT), (68, GSLIME, 5, 10, 5, 7, SLIME),
           (69, QANT, 6, 4, 22, 7, ANT), (68, GSLIME, 6, 24, 24, 7, SLIME)],
  events=[
    (('turn', 1), [('script', 0x37FCE)]),
    (('rect', 13, 14, 19, 18), [('script', 0x3805E)]),
    (('turn', 6), [('script', 0x38154)]),
    (('dead', 66), [('script', 0x381D6), ('win',)]),
  ])

# ====================================================================== 17  Wings over Seneferia
S(n=17, music=(7, 8), cfg=2, money=1800, maxdep=8,       # sky level: floating isles of Seneferia (saga/skymaps.py)
  obj=('Destroy all enemies', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(10, 58), (13, 59), (19, 59), (22, 58), (11, 61), (15, 61), (19, 61), (23, 61)],
  enemies=[(VORN, GRAVELORD, 6, 16, 4, 7, GHOUL), (73, WYVERN, 6, 29, 36, 7, GARG), (73, WYVERN, 6, 2, 26, 7, GARG),
           (73, WYVERN, 5, 29, 15, 7, DRAKE), (73, WYVERN, 5, 2, 36, 7, DRAKE), (72, GORGO, 5, 16, 19, 7, STYRA),
           (73, WYVERN, 4, 29, 49, 7, GARG), (73, WYVERN, 4, 2, 15, 7, GARG)],
  events=[
    (('turn', 1), [('script', 0x385AA)]),
    (('turn', 3), [('say', [
        (E(0), "Vorn again, little prince. Seneferia has waited a long time for guests."),
        (G, "You were with the dragon! Who is your master?"),
        (E(0), "Someone who will wear a crown you know well."),
        (E(0), "The song calls the wyverns, little singer. Soon it will call something bigger."),
    ])]),
    (('turn', 5), [('script', 0x3870C)]),
    (('alldead',), [('script', 0x3874E), ('win',)]),
    (('dead', VORN), [('say', [(H(VORN), "You close the door. I know where the window is, Garett...")])]),
  ])

# ====================================================================== 18  Seneferia
S(n=18, music=(6, 10), cfg=2, money=1800, maxdep=8,
  obj=('Defeat Naxos', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(13, 29), (16, 29), (19, 29), (13, 31), (16, 31), (19, 31), (10, 30), (22, 30)],
  enemies=[(NAXOS, CONJURER, 6, 15, 16, 7, GOLEM), (63, LARMOR, 4, 6, 6, 7, SKEL), (69, QANT, 6, 24, 5, 7, ANT),
           (69, QANT, 6, 6, 25, 7, ANT), (68, GSLIME, 7, 25, 24, 7, SLIME), (63, LARMOR, 5, 26, 15, 7, SKEL)],
  reinf={'golems': [(63, LARMOR, 5, 2, 15, 6, GOLEM), (63, LARMOR, 5, 30, 2, 6, GOLEM)]},
  events=[
    (('turn', 1), [('script', 0x387EE)]),
    (('turn', 2), [('script', 0x389AC)]),
    (('turn', 4), [('reinf', 'golems'), ('script', 0x389E0)]),
    (('dead', NAXOS), [('script', 0x38A1A), ('item', 1 << 7), ('win',)]),
  ])

# ====================================================================== 19  The Elusive Knight
S(n=19, music=(6, 12), cfg=2, money=2000, maxdep=8,
  obj=('Defeat Mortimus', '', 'Garett, Mina or Calais'),
  deploy=[(3, 3), (6, 3), (9, 3), (3, 6), (6, 6), (9, 6), (4, 8), (8, 8)],
  enemies=[(MORTIMUS, SORCERER, 7, 17, 16, 7, GHOUL), (57, GRAVELORD, 6, 26, 26, 7, GHOUL), (55, WIZARD, 6, 20, 3, 7, DELF),
           (55, WIZARD, 6, 4, 26, 7, DELF), (25, LORD, 5, 27, 14, 7, RSOLD), (25, LORD, 5, 15, 27, 7, RSOLD)],
  reinf={'risen': [(52, DKNIGHT, 5, 29, 2, 6, GHOUL), (53, DKNIGHT, 5, 2, 29, 6, GHOUL)]},
  events=[
    (('turn', 1), [('script', 0x38CC2)]),
    (('turn', 2), [('script', 0x38DFE)]),
    (('turn', 4), [('script', 0x38E20), ('reinf', 'risen'), ('sound', 0x24), ('say', [
        (0x5C, "Dead knights rising from the floor!"),
        (G, "Mortimus is raising the fallen. Find him, fast!"),
    ])]),
    (('turn', 6), [('script', 0x38F46), ('revive', 1), ('sound', 0x24)]),
    (('dead', MORTIMUS), [('script', 0x38E60), ('win',)]),
  ])

# ====================================================================== 20  The Confinement
S(n=20, music=(7, 12), cfg=2, money=2000, maxdep=8,
  obj=('Defeat Chaos', '', 'Garett, Mina or Calais'),
  deploy=[(27, 57), (30, 57), (33, 57), (36, 57), (28, 60), (31, 60), (34, 60), (37, 60)],
  enemies=[(GANELON, WIGHT, 8, 32, 12, 7, WRAITH), (63, LARMOR, 6, 8, 36, 7, GHOUL), (63, LARMOR, 6, 56, 36, 7, GHOUL),
           (63, LARMOR, 7, 24, 32, 7, SKEL), (63, LARMOR, 7, 40, 32, 7, SKEL), (63, LARMOR, 5, 30, 46, 7, SKEL),
           (63, LARMOR, 5, 32, 24, 7, SKEL)],
  reinf={'chaos': [(CHAOS, 60, 9, 32, 6, 8, ELEM)]},
  events=[
    (('turn', 1), [('script', 0x38F72)]),
    (('turn', 3), [('script', 0x390BA), ('revive', 1), ('sound', 0x24)]),
    (('dead', GANELON), [('reinf', 'chaos'), ('sound', 0x2A), ('music', 0x10), ('script', 0x390FC)]),   # p5 A6/A9: Chaos
    (('dead', CHAOS), [('script', 0x3933E), ('win',)]),
  ])

import os as _os
if True:      # the redrawn maps' unit moves (saga/draftmoves.py, 2026-12-19)
    import draftmoves
    draftmoves.apply(P1)
