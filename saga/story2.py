"""PART II - "SONG OF ASHES": scenarios 21-40.

Unit tuple: (char, class, level, x, y, mercs, merc_class[, ai])   ai: 0 attack, 1 hold position
Positions are snapped to the nearest tile the class can stand on.
Speakers: G = Garett (group 0), H(c) = portrait of character c, E(k) = k-th enemy group of the scenario.
Events: (condition, [actions])
  conditions: ('turn', n) ('dead', char) ('alldead', [first_turn, exclusive_end]) ('herodead', char) ('rect', x0, y0, x1, y1)
              ('charrect', char, x0, y0, x1, y1) ('left', n)
  among the actions: ('alive', char) / ('fallen', char) - the event happens only if he lives / has fallen;
              ('once', key) - of the events with the same key only the first one happens
  actions:    ('say', [...lines]) ('reinf', name) ('win',) ('lose',) ('remove', char) ('item', n) ('setclass', char, cls) ('sethp', char, hp)
"""
G = 0x000
def H(c): return 0x50 + c
def E(k): return 0x08 + k
def HS(c): return 0x100 + c     # portrait of c, the line is skipped when c is dead / not present (events.SPK_PRESENT)
def GS(c): return 0x150 + c     # Garett, only if c is alive and present (a reply to c)

# heroes
GARETT, BALDAROV, CALAIS, MINA, SABRA, TIBERON, THORNE, BAYARD, CARLEON, LANCE = range(10)
ODREN, ALFADOR = 10, 13
PALE, VESNA, HERALD, VORN, HADRIAN, CRANE, KORD, SERAPHINE = 23, 24, 28, 29, 33, 34, 35, 36
HOLLOW, BONECAP, GRAVEK, ASHWYRM, LEVIATHAN, DREAD1, DREAD2, DREAD3, LICH = 38, 44, 45, 46, 49, 52, 53, 54, 60
MOMUS, GERYON, CHAOS, MALVESE, SOLDIER = 18, 26, 67, 75, 11
OSWIN, KESTREL = 58, 59                  # traitors (allies that betray)
LICH2 = BONECAP                          # the second lich of S36 (char ids must be unique in a scenario)
CMD = [15, 16, 17, 19, 20, 21, 22, 30, 31, 32, 39, 40, 41, 42, 43, 47, 48, 50, 51]   # generic commanders
MON = [65, 66, 68, 69, 70, 71, 72, 73]                                                  # "Monster" slots
# classes
FIGHTER, LORD, KNIGHT, GKNIGHT, SERPENTK, WIZARD, ARCHMAGE, BISHOP, NECRO, SORCERER = 34, 36, 39, 42, 43, 44, 45, 46, 50, 52
LARMOR, WIGHT, KRAKEN, BASILISK, WYVERN, GDRAGON, SHAMAN, WEREWOLF, GORGO = 53, 54, 55, 57, 58, 59, 61, 49, 56
SOLD, HORSE, DELF, LIZARD, RSOLD, SKEL, LEVI, GARG, BARB, GOLEM = 75, 76, 77, 78, 79, 83, 87, 88, 89, 86
SAINT_, HKING, RUNEK, DRAGONLORD, ARCHSAGE, SONGK, SERAPH = 91, 92, 93, 99, 100, 102, 103
PALEKING, DKNIGHT, LICHC, HERALDC, ASHW, VALK, WARLORD, DBISHOP, GRAVELORD = range(104, 113)
GHOUL, BARCHER, DRIDER, WRAITH, PIKE, HOLYK, XBOW, TEMPLAR, SERPENT, DRAKE = range(113, 123)
CHAOS40 = 63                             # Chaos of S40: a much stronger copy of class 60 (content.CLONE_CLASSES)

# lines of the extra reinforcement waves (campaign.add_waves) for maps where "banners on the horizon" make no sense
WAVES_HALL = ["More of them, from the {d} halls!", "Footsteps in the {d} corridors!",
              "They're coming through the {d} doors!", "Another column, from the {d} wing!"]
WAVES_CAVE = ["Something is crawling out of the {d} tunnels!", "More of them, from the {d} caves!",
              "Echoes in the {d} passages... they're coming!", "The {d} tunnels are full of them!"]
WAVES_CITY = ["More of them, from the {d} streets!", "Movement between the {d} statues!",
              "They're coming over the {d} rooftops!", "Another band, from the {d} alleys!"]

SCEN = []


def S(**kw):
    SCEN.append(kw)


# ====================================================================== 21
S(n=21, title='The Coronation', map=5, music=(15, 8), cfg=1, money=2000, maxdep=6, wave_lines=WAVES_HALL,
  roles={HERALD: ('defend', 6)},   # p4 AI-14: the Herald holds the hall
  narr="For a year the scouts searched the east. No trace of Alfador. On the morning of Garett's coronation the silent ring stirred.",
  obj=('Destroy all enemies', '', 'Garett, Mina or Calais'),
  deploy=[(13, 4), (15, 4), (14, 6), (12, 6), (16, 6), (14, 8)],
  enemies=[(HERALD, HERALDC, 4, 14, 20, 6, DELF), (HOLLOW, LARMOR, 3, 7, 15, 6, GHOUL), (HOLLOW, LARMOR, 3, 22, 15, 6, GHOUL),
           (CMD[0], FIGHTER, 5, 9, 11, 6, SOLD), (CMD[1], FIGHTER, 5, 19, 11, 6, SOLD)],
  reinf={'gate': [(DREAD1, DKNIGHT, 3, 6, 26, 6, DRIDER), (DREAD2, DKNIGHT, 3, 24, 26, 6, DRIDER)]},
  events=[
    (('turn', 1), [('say', [
        (H(ODREN), "By the grace of the Light, I crown thee Garett, King of Baltia..."),
        (H(MINA), "Garett... the bells stopped ringing."),
        (G, "The guards at the gate... they're not moving."),
        (E(0), "Long live the King! For one more hour, at least."),
        (G, "A white mask... You! The Herald!"),
        (E(0), "You remember me? I'm touched. I came to deliver an invitation."),
        (E(0), "Your father wishes to see you. He has a new crown now. Made of bone."),
        (G, "My father is dead!"),
        (E(0), "He is. And he sits on the throne of Dalsis. The dead knew their king."),
        (G, "...Father? What have you done to him?!"),
        (H(SABRA), "Assassins on the stairs! Protect the King!"),
        (G, "No coronation without a fight, then. Draw swords!"),
    ])]),
    (('turn', 3), [('reinf', 'gate'), ('sound', 0x39), ('say', [
        (H(THORNE), "Riders at the gate! Their horses have no eyes!"),
        (G, "Dead men riding... What has the Herald unleashed?"),
    ])]),
    (('dead', HERALD), [('say', [
        (E(0), "Ha! You cut a shadow. I was never here, little king."),
        (H(MINA), "The Herald melted into smoke!"),
    ])]),
    (('alldead',), [('say', [
        (G, "Is everyone alive?"),
        (0x5B, "The dead wear our armor from twenty years ago!"),
        (H(CALAIS), "Soldiers who fell in the Seneferia war. Someone has called them back."),
        (0x5B, "A rider from the east! Dalsis is burning!"),
        (G, "Dalsis... So the Herald did not lie."),
        (0x5B, "A pale king sits on Pythion's throne. His army does not bleed."),
        (G, "A pale king... It's Father's body."),
        (G, "I have the crown. The feast can wait. We ride east."),
    ]), ('win',)]),
  ])

# ====================================================================== 22
S(n=22, title='Riders in the Rain', map=1, music=(6, 8), cfg=1, money=1600, maxdep=6,
  roles={VESNA: ('follow', 2), LANCE: ('follow', 2)},   # p4 AI-4
  narr="On the old road from Dalsis, refugees fled west through cold rain. Behind them came the riders of the Pale King.",
  obj=('Vesna reaches the north end', '', 'Heroes or Vesna fall'),
  deploy=[(12, 8), (14, 10), (10, 10), (16, 12), (12, 12), (14, 14)],
  allies=[(VESNA, VALK, 5, 13, 40, 4, RSOLD), (LANCE, DRAGONLORD, 9, 15, 44, 6, DRAKE)],
  # 2026-12-08: the road north is left open (Lance fell by turn 2 charging the band on it, Vesna was boxed in
  # by turn 4 before the player could arrive): the ghoul bands and the sorcerer wait on the flanks, Dread 1 starts
  # further back
  enemies=[(HADRIAN, DKNIGHT, 5, 17, 60, 6, DRIDER), (DREAD1, DKNIGHT, 3, 7, 56, 6, DRIDER), (BONECAP, SORCERER, 3, 21, 24, 6, BARCHER),
           (CMD[2], FIGHTER, 3, 24, 33, 6, GHOUL), (CMD[3], FIGHTER, 3, 5, 24, 6, GHOUL)],
  reinf={'wraith': [(GRAVEK, WIGHT, 4, 6, 2, 6, WRAITH), (DREAD2, DKNIGHT, 4, 25, 2, 6, DRIDER)]},
  events=[
    (('turn', 1), [('say', [
        (H(VESNA), "Keep moving! Do not look back at the riders!"),
        (G, "A woman leads the refugees... with Dalsis colors."),
        (H(LANCE), "She is Vesna, daughter of Pythion. And I am her shield, for now."),
        (G, "Lance?! You're alive!"),
        (H(VESNA), "I found him under the shrine. I knew a way out. He went back twice to carry my people."),
        (H(LANCE), "Three times. You were the last."),
        (E(0), "Princess. The Pale King requests your presence."),
        (E(0), "Alive is preferred. Not required."),
        (H(VESNA), "Hadrian! You swore to my father!"),
        (E(0), "I fell defending the towers. The crown raised me, princess."),
        (E(0), "The crown that raised me has a new head."),
        (G, "Protect the princess! Bring her north to us!"),
    ])]),
    (('turn', 4), [('reinf', 'wraith'), ('sound', 0x39), ('say', [
        (H(THORNE), "Wraiths in the north! They want to cut the road!"),
        (H(LANCE), "Vesna, stay behind me. I won't lose another master."),
        (G, "Hold the road open at any cost!"),
    ])]),
    (('charrect', VESNA, 0, 0, 31, 12), [('say', [
        (H(VESNA), "We made it... You are Garett of Baltia?"),
        (G, "I am. When Pythion fell, he tried to warn me. I wish I'd listened."),
        (H(VESNA), "My father was a hard man, but not a cruel one. The Pale King is both."),
        (G, "Who is he?"),
        (H(VESNA), "He came from Seneferia with an army of the dead."),
        (H(VESNA), "He called me 'Pythion's girl'... in the voice of the prisoner in our vault."),
        (G, "...My father's voice."),
        (H(LANCE), "Garett. Our duel will have to wait again."),
        (G, "You keep promising. Stay with us, Lance."),
    ]), ('win',)]),
    (('dead', VESNA), [('say', [(H(VESNA), "Father... I'm sorry...")]), ('lose',)]),
    (('dead', HADRIAN), [('say', [(H(HADRIAN), "My master will mend me. He mends everything.")])]),
    # 2026-12-30: nobody left to fight and nothing happened - Vesna only follows Garett, so he is told to lead on
    (('alldead', 5), [('say', [
        (H(VESNA), "The road is clear! Lead us north, knight. We follow you!"),
        (G, "To the north end of the road! Vesna, stay close to me!"),
    ])]),
  ])

# ====================================================================== 23
S(n=23, title='The Princess of Dalsis', map=13, music=(9, 12), cfg=2, money=1600, maxdep=6,
  roles={VESNA: ('follow', 5)},   # p4 AI-4 (wide: the east road is in bow range of Vorn's men)
  narr="Vesna sought shelter in Mirel. That night the Herald sent a familiar face to the gates.",
  obj=('Destroy all enemies', '', 'Heroes fall'),
  deploy=[(20, 13), (24, 15), (33, 10), (41, 13), (39, 21), (45, 19)],
  allies=[(VESNA, VALK, 6, 31, 15, 4, RSOLD), (SOLDIER, FIGHTER, 2, 23, 22, 6, 72)],
  enemies=[(MALVESE, SHAMAN, 7, 55, 10, 6, BARB), (CMD[4], GKNIGHT, 5, 5, 17, 6, DRIDER), (CMD[5], WIZARD, 6, 58, 16, 6, DELF),
           (CMD[6], FIGHTER, 4, 6, 10, 6, DELF), (VORN, GRAVELORD, 5, 58, 25, 6, GHOUL)],
  reinf={'wolves': [(MON[3], 123, 6, 5, 23, 6, 124), (MON[4], 123, 6, 55, 21, 6, 124)]},
  events=[
    (('turn', 1), [('say', [
        (E(0), "Remember me, little prince? Look at the scar."),
        (G, "Malvese! We left you dying in Sulras."),
        (E(0), "Your monks stitched me up. One of them wears a white mask."),
        (H(VESNA), "My father kept records of a masked figure at court. It came and went like smoke."),
        (H(CALAIS), "...Smoke can be cleared. Let us not waste time on talk."),
        (G, "Defend the town! Nobody touches the princess!"),
    ])]),
    (('turn', 4), [('betray', SOLDIER), ('sound', 0x2A), ('say', [
        (H(SOLDIER), "He showed me my boys, Princess. He can bring them home."),
        (H(VESNA), "Traitor! You swore an oath to my father!"),
        (H(MINA), "Those are shadows! They don't know your name!"),
        (G, "Close ranks around Vesna!"),
    ])]),
    (('turn', 3), [('say', [
        (E(4), "I am Vorn. I gather the dead for the Pale King. You will make fine soldiers."),
        (H(MINA), "That necromancer... he feels cold, like the arrow that took Baldarov."),
    ])]),
    (('turn', 5), [('reinf', 'wolves'), ('sound', 0x39), ('say', [
        (H(THORNE), "Wolves from the woods... bigger than before, with eyes like moons!"),
    ])]),
    (('dead', VESNA), [('say', [(H(VESNA), "I... failed my people...")])]),
    (('dead', VORN), [('say', [(H(VORN), "Third time, Garett. Aren't you tired of burying me?")])]),
    (('alldead',), [('say', [
        (H(VESNA), "You fought for a Dalsis princess as if I were Baltian."),
        (G, "Our fathers were enemies. We don't have to be."),
        (H(VESNA), "Then hear me. The Pale King gathers the dead in the valley of Allenst."),
        (H(VESNA), "He seeks the dragon's bones."),
        (H(CARLEON), "A dragon of bone... Allenst is on the way to Seneferia."),
        (G, "Then we go to Allenst. Will you ride with us, Vesna?"),
        (H(VESNA), "To the end. Dalsis owes the world a debt."),
        (H(MINA), "She's brave. And she looks at you a lot."),
        (GS(MINA), "Mina... are you jealous?"),
        (H(MINA), "Of course not. Walk faster, Your Majesty."),
    ]), ('win',)]),
  ])

# ====================================================================== 24
S(n=24, title='Fog of Allenst', map=14, music=(7, 10), cfg=2, money=1800, maxdep=6,
  roles={VESNA: ('follow', 5)},   # p4 AI-4 (wide: she keeps out of bow range around Garett)
  narr="A grey fog lay over the valley of Allenst. In it, the dead were digging.",
  obj=('Defeat Vorn', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(7, 20), (8, 26), (1, 27), (2, 30), (5, 23), (4, 28)],
  allies=[(VESNA, VALK, 6, 3, 24, 4, PIKE)],
  enemies=[(VORN, GRAVELORD, 7, 29, 20, 6, GHOUL),   # p6 UI-01: was (31, 28), in the lake
           (MON[1], GDRAGON, 6, 25, 24, 0, SKEL), (BONECAP, NECRO, 5, 25, 30, 6, BARCHER),
           (CMD[7], FIGHTER, 5, 20, 20, 6, GHOUL), (CMD[8], FIGHTER, 5, 18, 28, 6, SKEL), (GRAVEK, WIGHT, 5, 12, 10, 6, WRAITH)],
  reinf={'fog': [(DREAD1, DKNIGHT, 5, 8, 3, 6, DRIDER), (DREAD2, DKNIGHT, 5, 28, 3, 6, DRIDER)]},
  events=[
    (('turn', 1), [('say', [
        (G, "The dragon we killed... they dug up its bones."),
        (E(0), "Welcome back to Allenst, slayer. My master needs a mount worthy of him."),
        (E(1), "GRRRRAAAAA..."),
        (H(MINA), "It's moving! The bone dragon!"),
        (G, "The dragon is awake! Stop Vorn before he raises the whole valley!"),
    ])]),
    (('turn', 4), [('reinf', 'fog'), ('sound', 0x39), ('say', [
        (H(SABRA), "More riders in the fog, behind us!"),
    ])]),
    (('turn', 3), [('revive',), ('sound', 0x24), ('say', [
        (E(0), "Rise, my children. Death is only a rest between battles."),
        (H(MINA), "The fallen ghouls are getting up again!"),
        (G, "Kill the necromancer, or this never ends!"),
    ])]),
    (('turn', 6), [('revive',), ('sound', 0x24), ('say', [(E(0), "Again! Rise again!")])]),
    (('dead', VORN), [('say', [
        (E(0), "The Pale King... will raise me... again..."),
        (G, "The graves are still. We stopped the army."),
        (H(MINA), "The skull! It's pulling every bone after it, up into the clouds!"),
        (H(CALAIS), "Look, Vorn carried a letter. A seal of white wax... a mask."),
        (G, "From the Herald? What does it say?"),
        (H(CALAIS), "The lake fortress of Valk. The rest is burnt."),
        (H(TIBERON), "Valk? My tide-guard has held it since we took it from Dalsis!"),
        (H(MINA), "Why save us the trouble of finding it?"),
        (H(CALAIS), "Because someone wants us there. I'll go first."),
        (G, "Then Valk is our next road."),
    ]), ('win',)]),
  ])

# ====================================================================== 25
S(n=25, title='The Drowned Fortress', map=9, music=(7, 8), cfg=2, money=1800, maxdep=7,
  narr="Valk had stood on its lake for three hundred years. Now the lake itself rose against it.",
  obj=('Defeat the Leviathan', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(5, 19), (8, 20), (12, 19), (11, 22), (9, 25), (14, 23), (16, 26)],
  enemies=[(LEVIATHAN, KRAKEN, 8, 23, 9, 6, SERPENT), (MON[5], KRAKEN, 5, 8, 7, 6, LEVI), (MON[6], KRAKEN, 5, 23, 17, 6, LEVI),
           (CMD[9], SERPENTK, 6, 22, 12, 6, SERPENT), (CMD[10], SERPENTK, 6, 18, 5, 6, SERPENT), (GRAVEK, WIGHT, 6, 15, 13, 6, GHOUL)],
  reinf={'tide': [(MON[7], KRAKEN, 6, 1, 14, 6, SERPENT), (MON[2], KRAKEN, 6, 30, 14, 6, SERPENT)]},
  events=[
    (('turn', 1), [('say', [
        (H(TIBERON), "The tide-guard's banners... underwater. Valk is drowned."),
        (H(TIBERON), "My brother captained the Valk garrison. His banner is on the lake floor."),
        (G, "Something huge is moving under the surface."),
        (E(0), "BLOOOOORGH..."),
        (H(TIBERON), "The Leviathan of Tide! It hasn't risen in a hundred years!"),
        (H(CALAIS), "Someone woke it. Someone who knew where it slept."),
        (G, "Then let's put it back to sleep. Forever."),
    ])]),
    (('turn', 4), [('reinf', 'tide'), ('sound', 0x39), ('say', [(H(TIBERON), "More krakens from the deep!")])]),
    (('dead', LEVIATHAN), [('say', [
        (H(TIBERON), "His signal pole... Twelve cuts. My brother got twelve boats out."),
        (G, "A royal chain around its neck. Who put it there?"),
        (H(TIBERON), "My king's chain... The Pale King put it there?"),
        (0x5B, "A runner from Anzel begs for help. They still hold the walls."),
        (G, "Who commands the attackers?"),
        (0x5B, "He could only weep, sire."),
    ]), ('win',)]),
  ])

# ====================================================================== 26
S(n=26, title='The Oathbreaker', map=6, music=(6, 8), cfg=2, money=1800, maxdep=6,
  roles={BAYARD: ('follow', 2), VESNA: ('follow', 2)},   # p4 AI-4: Bayard (guest, his death loses) and Vesna
  narr="Four days of forced march from Valk brought them to Anzel. Bayard's lions still held the walls. But the gate was opening from the inside.",
  obj=('Defeat the Death Knight', '', 'Heroes fall'),
  deploy=[(15, 23), (18, 25), (21, 27), (24, 28), (28, 29), (32, 30)],
  guests=(BAYARD,),
  allies=[(SOLDIER, FIGHTER, 5, 51, 7, 6, RSOLD), (BAYARD, 19, 6, 22, 24, 6, HORSE), (VESNA, VALK, 7, 18, 28, 4, PIKE)],
  enemies=[(BALDAROV, DKNIGHT, 8, 51, 13, 8, DRIDER), (HADRIAN, DKNIGHT, 6, 43, 7, 6, DRIDER), (CMD[11], FIGHTER, 6, 24, 8, 6, GHOUL),
           (CMD[12], KNIGHT, 6, 34, 12, 6, DRIDER), (BONECAP, NECRO, 6, 53, 15, 6, BARCHER), (DREAD3, DKNIGHT, 6, 24, 16, 6, DRIDER)],   # p6 UI-01: Bone Captain was in the lake (50, 22)
  events=[
    (('turn', 1), [('say', [
        (H(SOLDIER), "The gate! Someone opened the gate from inside!"),
        (G, "Who could open Anzel's gate?"),
        (E(0), "One who knows every key in Baltia, my prince."),
        (G, "...That voice... no. No!"),
        (H(MINA), "Baldarov?!"),
        (E(0), "I died on the road to Baltia. The King brought me back. I owe him everything."),
        (H(MINA), "Vorn took your body... so the arrow was his?"),
        (E(0), "Vorn carried me off the road that night. I woke a year later, in the dark."),
        (E(0), "But Vorn never shot an arrow in his life, child."),
        (G, "The King? Baldarov, he's Chaos wearing my father's skin!"),
        (E(0), "My oath was to Alfador. Not to his soul. Not to his son."),
        (E(0), "To the King. I am sorry."),
        (H(BAYARD), "Then you are a traitor, old man!"),
    ])]),
    (('turn', 3), [('say', [
        (E(1), "The princess is with them. Take her alive!"),
        (HS(VESNA), "Hadrian... you will answer for my father's guard."),
    ])]),
    (('herodead', BAYARD), [('say', [(H(BAYARD), "Anzel... never fell... while I lived...")])]),
    (('dead', HADRIAN), [('say', [(H(HADRIAN), "Again... Sew me up again, master. There is less of me each time.")])]),
    (('dead', BALDAROV), [('say', [
        (E(0), "Enough. I will not kill you, Garett. Not today."),
        (G, "Then come home!"),
        (E(0), "There is no home for a dead man."),
        (E(0), "Ask your court mage why my wound never healed... Ask Calais."),
        (G, "Calais?"),
        (H(CALAIS), "I know that wound. Give me a moment."),
        (G, "Return my seal first. Until I know the truth, all orders go through me."),
        (H(BAYARD), "He's fleeing east. Do we pursue?"),
        (G, "...No. Hold Anzel. Tomorrow we follow."),
    ]), ('win',)]),
  ])

# ====================================================================== 27
S(n=27, title='Ashes of Anzel', map=7, music=(7, 12), cfg=2, money=2000, maxdep=7,
  narr="At dawn the dead returned, ten times as many. Anzel could not be held. Garett ordered a fighting retreat to the western hills.",
  obj=('Survive 12 turns', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(30, 16), (30, 21), (30, 25), (29, 29), (25, 30), (21, 30), (17, 30)],
  enemies=[(HADRIAN, DKNIGHT, 7, 21, 21, 8, DRIDER), (CMD[13], GKNIGHT, 6, 20, 24, 6, GHOUL), (CMD[14], GKNIGHT, 6, 23, 19, 6, GHOUL),
           (DREAD1, DKNIGHT, 6, 24, 21, 6, DRIDER), (BONECAP, NECRO, 6, 23, 23, 6, BARCHER)],
  reinf={'wave2': [(DREAD2, DKNIGHT, 7, 2, 2, 6, DRIDER), (GRAVEK, WIGHT, 7, 2, 28, 6, WRAITH)]},
  events=[
    (('turn', 1), [('say', [
        (G, "They're everywhere. Fall back to the hills, in order!"),
        (E(0), "Run, little king. The dead are patient."),
        (0x5B, "We need twelve hours to get the refugees over the ridge!"),
        (G, "Then we give them twelve hours."),
        (H(CALAIS), "Hold this boy, Garett. Here, over the wound."),
        (G, "Frost... Just like the arrow."),
        (H(CALAIS), "My spell stops the blood until a healer comes."),
        (G, "And if no healer comes?"),
        (H(CALAIS), "The wound stays open. Listen. He's breathing again."),
        (G, "Get him a healer. Calais... stay with him."),
    ])]),
    (('turn', 5), [('reinf', 'wave2'), ('sound', 0x39), ('say', [
        (H(SABRA), "They're flanking from the west too!"),
        (G, "Don't let them close the circle!"),
    ])]),
    (('turn', 8), [('say', [
        (H(CALAIS), "Garett... perhaps we should leave the refugees. We cannot save everyone."),
        (G, "We save everyone we can, Calais. That's the only kind of king I want to be."),
        (H(CALAIS), "...Of course, Your Majesty."),
    ])]),
    (('dead', HADRIAN), [('say', [(H(HADRIAN), "I felt that one. Strange. I had forgotten pain.")])]),
    (('turn', 12), [('say', [
        (0x5B, "The last cart is over the ridge!"),
        (G, "Everyone, disengage! Now!"),
        (H(THORNE), "Riders on the ridge... mercenaries? They're charging the undead!"),
        (H(MOMUS), "Ha! Fresh meat that doesn't bite back! Lads, earn your pay!"),
        (G, "Captain Momus? You fought us at Anzel last year!"),
        (H(MOMUS), "And I'll fight anyone, Highness. The dead don't pay. You do."),
        (H(BAYARD), "Momus! You burned my outer town!"),
        (H(MOMUS), "Shall we talk business? I'll even rebuild what I burned, if the pay is good."),
    ]), ('win',)]),
  ])

# ====================================================================== 28
S(n=28, title="The Mercenary's Price", map=4, music=(7, 8), cfg=1, money=1200, maxdep=6,
  narr="Momus' price was steep: half of Baltia's treasury and a pardon. Garett paid. Then they crossed the mountains together.",
  obj=('Defeat the Grave Knight', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(2, 18), (2, 24), (6, 28), (11, 29), (20, 29), (4, 21)],
  allies=[(MOMUS, WARLORD, 7, 8, 27, 8, BARB), (KESTREL, KNIGHT, 6, 9, 22, 6, HORSE)],
  enemies=[(GRAVEK, WIGHT, 8, 26, 2, 6, WRAITH), (CMD[15], GKNIGHT, 6, 21, 3, 6, GHOUL), (CMD[16], GKNIGHT, 6, 27, 6, 6, GHOUL),
           (DREAD1, DKNIGHT, 6, 15, 2, 6, DRIDER), (DREAD2, DKNIGHT, 6, 30, 10, 6, DRIDER), (MON[0], BASILISK, 6, 18, 12, 4, 84)],
  events=[
    (('turn', 1), [('say', [
        (H(MOMUS), "The pass is held by the Grave Knight. Old Seneferia blood. Nasty."),
        (G, "Why do you fight for us, Momus? Truly?"),
        (H(MOMUS), "My men died at Anzel. The Pale King raised them. I'd like to bury them properly."),
        (G, "...That's a good reason."),
        (H(MOMUS), "Also the gold. Mostly the gold. Charge!"),
    ])]),
    (('turn', 2), [('say', [
        (HS(KESTREL), "Ten years with you, Momus, and still no pension."),
        (HS(MOMUS), "Pension? You'd drink it in a week."),
    ])]),
    (('turn', 4), [('betray', KESTREL), ('sound', 0x2A), ('say', [
        (H(KESTREL), "Gold that never runs out, Momus. The dead don't need wages."),
        (HS(MOMUS), "Kestrel, you snake! We rode together for ten years!"),
        (H(KESTREL), "And I was paid for every one of them. Nothing personal."),
        (HS(MOMUS), "Then this is nothing personal either. Lads, kill him!"),
        (HS(MOMUS), "Pay his wife for the whole month. She kept her word."),
    ])]),
    (('turn', 3), [('say', [
        (H(MINA), "Garett... last night I dreamed of the song. A woman singing it in a white abbey."),
        (G, "Your mother?"),
        (H(MINA), "My mother died when I was five. That's what they told me."),
    ])]),
    (('dead', GRAVEK), [('say', [
        (HS(MOMUS), "That's the pass. Beyond is the river of souls."),
        (0x5B, "Beyond the river is the White Abbey. The monks can tend our wounded."),
        (H(MINA), "An abbey... white walls...?"),
        (G, "We'll see. To the river!"),
    ]), ('win',)]),
  ])

# ====================================================================== 29
S(n=29, title='River of Souls', map=8, music=(6, 10), cfg=2, money=2000, maxdep=6,
  narr="The river Worth ran black with ash. Spirits drifted over the water, whispering the names of the drowned.",
  obj=('Garett reaches eastern bank', '', 'Garett/Mina/Calais/Lance'),
  deploy=[(12, 23), (20, 24), (25, 27), (30, 29), (36, 29), (42, 29)],
  guests=(CALAIS,),
  allies=[(MOMUS, WARLORD, 7, 49, 24, 8, BARB), (CALAIS, 27, 7, 40, 30, 6, 71)],
  roles={CALAIS: ('defend', 1)},
  enemies=[(LICH, LICHC, 7, 34, 11, 6, WRAITH), (MON[5], KRAKEN, 6, 20, 15, 6, LEVI), (MON[6], KRAKEN, 6, 45, 14, 6, LEVI),
           (CMD[17], SERPENTK, 6, 52, 3, 6, SERPENT), (CMD[18], GKNIGHT, 6, 26, 2, 6, DRIDER), (DREAD3, DKNIGHT, 6, 45, 3, 6, DRIDER)],
  events=[
    (('turn', 1), [('say', [
        (E(0), "Who crosses the river of souls? Pay the toll, living ones. Pay with breath."),
        (G, "A lich guards the ford. Cross fast, don't fight in the water!"),
        (H(CALAIS), "Garett, let me lead the vanguard. My spells can part the mist."),
        (G, "I'll walk beside you. Take my hand."),
    ])]),
    (('turn', 4), [('say', [
        (E(0), "Let go. It's easier to cross alone."),
        (H(CALAIS), "Eyes ahead, Garett. Just like your first lesson."),
    ])]),
    (('herodead', CALAIS), [('say', [(H(CALAIS), "Not... like this... not before... the song..."),
                                     (G, "CALAIS!")]), ('lose',)]),
    (('charrect', GARETT, 40, 0, 63, 8), [('say', [
        (G, "We're across. Calais? Your hand is so cold..."),
        (H(MINA), "I heard her calling from the far bank."),
        (G, "Impossible. I was holding..."),
        (H(MINA), "An empty glove. And her staff is drifting away."),
        (G, "CALAIS!"),
        (HS(MOMUS), "The abbey's no place for a sellsword. I'll take my lads home and dig some graves."),
        (GS(MOMUS), "Thank you, Momus. Your pardon is written."),
    ]), ('remove', CALAIS), ('win',)]),
  ])

# ====================================================================== 30
S(n=30, title='The Abbey of Ashes', map=17, music=(7, 8), cfg=2, money=2000, maxdep=7, wave_lines=WAVES_HALL,
  narr="The White Abbey of Saint Ilse stood in the ruins on the edge of old Seneferia. Its gates were open, and its abbot smiled.",
  obj=('Defeat Abbot Crane', '', 'Garett/Mina/Lance/Seraphine'),
  deploy=[(28, 19), (28, 22), (28, 25), (28, 28), (30, 19), (30, 22), (30, 25)],
  allies=[(SERAPHINE, SERAPH, 6, 24, 12, 4, TEMPLAR), (OSWIN, BISHOP, 6, 24, 22, 5, 68)],
  roles={SERAPHINE: ('defend', 1)},
  enemies=[(CRANE, DBISHOP, 8, 13, 9, 6, TEMPLAR), (HOLLOW, LARMOR, 7, 19, 22, 6, SKEL), (CMD[0], BISHOP, 6, 6, 13, 6, DELF),
           (CMD[1], BISHOP, 6, 7, 23, 6, DELF), (CMD[2], GKNIGHT, 7, 4, 19, 6, TEMPLAR), (MON[3], LARMOR, 6, 6, 9, 4, GOLEM)],
  events=[
    (('turn', 1), [('say', [
        (HS(OSWIN), "This way, King. The abbot... is expecting you."),
        (E(0), "Welcome, King of Baltia. And you must be little Mina."),
        (E(0), "You have your mother's eyes."),
        (H(MINA), "You knew my mother?"),
        (E(0), "I keep her. She sings for us every night."),
        (E(0), "Fragments, anyway. The Herald wants the true verse from you, child."),
        (E(0), "The Herald pays handsomely for her song."),
        (G, "Monsters wearing robes. Free her!"),
        (H(SERAPHINE), "Mina...? My Mina? Don't come in! It's a trap!"),
        (H(MINA), "Mother!"),
    ])]),
    (('turn', 3), [('betray', OSWIN), ('sound', 0x2A), ('say', [
        (H(OSWIN), "Forgive me, King. The Abbot promised that none of us would ever die."),
        (G, "Brother Oswin?! You led us through the gate!"),
        (E(0), "Of course he did. Every lamb comes home to its shepherd."),
        (HS(SERAPHINE), "Oswin! They made me that promise twelve years ago!"),
    ])]),
    (('herodead', MINA), [('say', [(H(MINA), "Mother... I'm sorry...")]), ('lose',)]),
    (('dead', SERAPHINE), [('say', [(H(SERAPHINE), "Mina... live...")]), ('lose',)]),
    (('dead', CRANE), [('say', [
        (E(0), "Twelve years... and she never gave us the last verse..."),
        (H(MINA), "Mother... who brought you here?"),
        (H(SERAPHINE), "The Herald. The one who wrote the pact for Alfador."),
        (G, "Tell me the name."),
        (H(SERAPHINE), "Who taught you your letters, child?"),
        (G, "No."),
        (H(SERAPHINE), "Who held you the night your mother died?"),
        (G, "Calais... She was my family."),
        (H(SERAPHINE), "I heard her through the mask. Eyes ahead, she said. The same words she used with you."),
        (H(SERAPHINE), "She needed a grown voice to bind Chaos to her will. They broke mine trying to make me sing."),
        (H(MINA), "You sang to me in my sleep. I heard you."),
        (H(SERAPHINE), "The harp carried what little I had left. Take it. I'll teach you the last verse now."),
    ]), ('item', 1 << 2), ('win',)]),
  ])

# ====================================================================== 31
S(n=31, title='The Masked Herald', map=2, music=(7, 12), cfg=3, money=2200, maxdep=7,
  narr="On the road west from the abbey came the news: Calais had taken Sulras in a single night. 'Bring the girl. Or watch the city die.'",
  obj=('Defeat the Herald', '', 'Garett, Mina or Lance'),
  deploy=[(17, 25), (35, 8), (20, 27), (33, 11), (15, 22), (35, 14), (24, 26)],
  allies=[(SERAPHINE, SERAPH, 7, 19, 27, 4, TEMPLAR)],
  roles={SERAPHINE: ('defend', 2), CALAIS: ('defend', 6)},   # p4 AI-14: the Herald waits for Garett
  enemies=[(CALAIS, HERALDC, 8, 55, 23, 6, DELF), (MALVESE, SHAMAN, 7, 42, 13, 6, BARB), (CMD[3], GRAVELORD, 6, 32, 29, 6, GHOUL),
           (CMD[4], GRAVELORD, 6, 56, 12, 6, GHOUL), (CMD[5], GKNIGHT, 6, 22, 5, 6, SKEL), (HOLLOW, LARMOR, 7, 52, 2, 6, SKEL),
           (CMD[6], GKNIGHT, 6, 47, 24, 6, SKEL)],
  events=[
    (('turn', 1), [('say', [
        (E(0), "Hello, Garett. No mask today. You deserve to see the face of your teacher."),
        (G, "Calais... why?"),
        (E(0), "I held you when you cried. I wanted your children to grow up without swords."),
        (G, "So you gave the enemy our plans?"),
        (E(0), "I marked the breach. I traced Mina with that list. I led you to the blade."),
        (G, "And the arrow?"),
        (E(0), "Mine. Baldarov saw me give the order. I froze his blood to kill him. Vorn came for the body."),
        (E(0), "You opened the seal for me. But your father held on. For a year he has fought us both."),
        (H(MINA), "Now you need the verse Mother taught me."),
        (E(0), "I kept you alive for it. Even when the beasts heard your song and broke loose."),
        (E(0), "One song and every sword will fall. No king will ever send a child to war again."),
        (G, "And who will ever be free to say no to you?"),
        (H(CARLEON), "My city... my people... You will pay for every house, Calais."),
        (H(THORNE), "The south gate is mine. I'll take it back first."),
        (G, "Calais! I'm taking back Sulras!"),
    ])]),
    (('dead', MALVESE), [('say', [(E(1), "The Herald... never pays... the dead...")])]),
    (('dead', CALAIS), [('say', [
        (E(0), "Hear the people choking? Step outside the ward, Mina, and I'll let them breathe."),
        (H(MINA), "Let them go first. There... Now take me."),
        (G, "MINA!"),
        (E(0), "The song comes with me."),
        (E(0), "Come to the City of Stone if you want her back. Alone, if you like."),
        (HS(SERAPHINE), "She took her... into the old basilisk city..."),
        (G, "Then I'll tear that city apart, stone by stone."),
    ]), ('remove', MINA), ('win',)]),
  ])

# ====================================================================== 32
S(n=32, title='Into the City of Stone', map=12, music=(6, 8), cfg=2, money=2200, maxdep=7, wave_lines=WAVES_CITY,
  narr="Beyond the square they had saved, the eastern streets still slept in stone. Mina's voice drifted from a locked tower.",
  obj=('Mina reaches south square', '', 'Garett, Mina or Lance'),
  deploy=[(12, 43), (18, 43), (15, 46), (12, 49), (13, 52), (16, 53), (20, 52)],
  allies=[(MINA, SONGK, 1, 16, 8, 4, TEMPLAR), (SERAPHINE, SERAPH, 7, 18, 47, 4, TEMPLAR)],
  roles={CALAIS: ('defend', 4), MINA: ('follow', 2)},   # p3 B11; p4 AI-4
  enemies=[(CALAIS, HERALDC, 7, 28, 4, 6, GHOUL), (MON[0], BASILISK, 8, 7, 39, 6, 84), (MON[1], BASILISK, 8, 23, 28, 6, 84),
           (MON[4], 47, 7, 2, 30, 6, 80), (MON[5], 48, 7, 30, 20, 6, 81), (CMD[7], NECRO, 7, 10, 20, 6, GHOUL)],
  reinf={'wyrm': [(ASHWYRM, ASHW, 6, 28, 1, 4, GARG)]},
  events=[
    (('turn', 1), [('say', [
        (H(MINA), "Garett! I can hear you! She chained my voice, but not my feet!"),
        (G, "Mina! Run south, to us!"),
        (E(0), "Stay, little bird. Your song opens the gate I need."),
        (H(SERAPHINE), "Mina, sing the reversed verse! The one that breaks chains!"),
        (H(MINA), "...La... la-lirien..."),
        (E(0), "Clever mother. Basilisks! Bring her back!"),
    ])]),
    (('turn', 8), [('reinf', 'wyrm'), ('sound', 0x2A), ('say', [(H(THORNE), "An ash wyrm! It's diving for Mina!")])]),
    (('dead', MINA), [('say', [(H(MINA), "Garett...")]), ('lose',)]),
    (('charrect', MINA, 0, 40, 31, 63), [('say', [
        (G, "Mina!"),
        (H(MINA), "You came for me. Of course you did, you stubborn king."),
        (GS(MINA), "I'd tear down every city of stone for you, Mina."),
        (H(MINA), "I broke the chain after the first notes. Listen... the empty street is singing them back."),
        (G, "She kept the echo."),
        (H(MINA), "I saw through her eyes before I broke free."),
        (H(MINA), "The Pale King keeps someone in the Twin Towers of Dalsis."),
        (H(MINA), "Someone in armor, who prays every night."),
        (G, "Baldarov..."),
        (H(MINA), "He's fighting the dark inside him. We can still reach him."),
        (H(MINA), "And Garett... the Herald cursed tonight: 'the old king fights me still.'"),
        (G, "Father is still in there..."),
    ]), ('win',)]),
  ])

# ====================================================================== 33
S(n=33, title='Baldarov', map=11, music=(7, 10), cfg=2, money=2200, maxdep=6, wave_lines=WAVES_HALL,
  narr="From the City of Stone the road ran north to Dalsis. In the Twin Towers, an old knight stood guard over an empty throne.",
  obj=('Defeat Baldarov', '', 'Garett/Mina/Lance falls'),
  deploy=[(5, 3), (9, 3), (6, 8), (8, 8), (3, 6), (11, 6)],
  allies=[(VESNA, VALK, 8, 7, 11, 6, PIKE)],
  roles={BALDAROV: ('defend', 3), LICH: ('defend', 4)},   # p3 B16; p4 AI-14
  enemies=[(BALDAROV, DKNIGHT, 9, 24, 4, 8, DRIDER), (HADRIAN, DKNIGHT, 8, 14, 23, 6, DRIDER), (LICH, LICHC, 7, 25, 10, 6, WRAITH),
           (DREAD1, DKNIGHT, 7, 27, 9, 6, GHOUL), (DREAD2, DKNIGHT, 7, 4, 21, 6, GHOUL), (CMD[8], GKNIGHT, 7, 10, 17, 6, SKEL)],
  events=[
    (('turn', 1), [('say', [
        (E(0), "You should not have come, Prince."),
        (G, "King, Baldarov. They crowned me while you were dead."),
        (E(0), "Then I salute the King... and I must still stop him."),
        (H(MINA), "Baldarov! Calais shot you with a cursed arrow!"),
        (H(MINA), "The Pale King isn't Alfador, it's Chaos!"),
        (E(0), "I know, child. I have always known. But the body is my king's. An oath is an oath."),
        (G, "Then I'll beat that oath out of you!"),
    ])]),
    (('turn', 4), [('say', [
        (E(1), "Baldarov hesitates. If he falls, I'll take his command."),
        (H(LANCE), "Hadrian. You and I have unfinished business too."),
    ])]),
    (('dead', HADRIAN), [('say', [(H(HADRIAN), "Pythion... why do I hear your voice, my old friend?")])]),
    (('dead', BALDAROV), [('say', [
        (E(0), "...Well struck. Just like your father, the day he beat me at fourteen."),
        (G, "Listen to the ring, Baldarov."),
        (H(ALFADOR), "Baldarov... Guard my son..."),
        (E(0), "...with my life. My king! You're still in there."),
        (E(0), "I swore to guard you, Garett. I nearly killed you for that same oath."),
        (E(0), "My sword is yours, King Garett. Until the true Alfador can take it back."),
        (H(MINA), "Welcome home."),
        (G, "Welcome back, old friend. Father would be proud."),
        (E(0), "Not yet, my King. Not until I stand before him."),
    ]), ('setclass', BALDAROV, SAINT_), ('win',)]),
  ])

# ====================================================================== 34
S(n=34, title='The Dalsis Gambit', map=10, music=(4, 8), cfg=2, money=2400, maxdep=7,
  narr="With the towers in her hands, Vesna could open the city gates while the Pale King's army was away.",
  obj=('Defeat Hadrian', '', 'Heroes fall'),
  deploy=[(17, 19), (18, 46), (14, 23), (47, 45), (42, 18), (51, 43), (47, 22)],
  allies=[(VESNA, VALK, 9, 15, 44, 8, PIKE)],
  enemies=[(HADRIAN, DKNIGHT, 9, 31, 32, 8, DRIDER), (CMD[9], GKNIGHT, 7, 22, 25, 6, GHOUL), (CMD[10], GKNIGHT, 7, 37, 24, 6, GHOUL),
           (CMD[11], GKNIGHT, 7, 39, 40, 6, SKEL), (CMD[12], GKNIGHT, 7, 20, 38, 6, SKEL), (LICH, LICHC, 7, 31, 29, 6, WRAITH)],
  reinf={'guard': [(DREAD1, DKNIGHT, 8, 31, 2, 6, DRIDER), (DREAD2, DKNIGHT, 8, 2, 30, 6, DRIDER)]},
  roles={VESNA: ('defend', 3)},
  events=[
    (('turn', 1), [('say', [
        (H(VESNA), "My father's city. The dead walk its streets in his soldiers' armor."),
        (H(VESNA), "Open the east gate to the refugees. Even those in Baltian blue. I'll answer to the council."),
        (G, "My men will hold it with yours."),
        (E(0), "Princess. You came home. How touching. I'll seat you beside your father's bones."),
        (H(VESNA), "Hadrian, you were his oldest friend!"),
        (E(0), "And now I am immortal. Friendship is for the brief."),
    ])]),
    (('turn', 6), [('reinf', 'guard'), ('sound', 0x39), ('say', [(H(BALDAROV), "The palace guard! They know these walls, careful!"),
                                               (HS(VESNA), "Those are my father's guards... I knew their names.")])]),
    (('dead', VESNA), [('say', [(H(VESNA), "Dalsis... forgive me...")])]),
    (('dead', HADRIAN), [('say', [
        (E(0), "My lord... Pythion... I am... sorry..."),
        (H(LANCE), "That was for the Twin Towers, Hadrian. Rest."),
        (H(VESNA), "He remembered, at the end."),
        (H(LANCE), "Princess. Dalsis is yours again."),
        (H(VESNA), "Ours, Lance. Dalsis and Baltia. No more wars between us."),
        (H(VESNA), "Father's throne. Empty. I thought I would feel something."),
        (H(LANCE), "Save me a seat there. Somewhere near the kitchen."),
        (H(VESNA), "Beside me, Lance. Or nowhere."),
        (H(BALDAROV), "My King. Scouts report the Pale King's army turned back."),
        (H(BALDAROV), "He is flying to Seneferia, on the bone dragon."),
        (G, "And Calais?"),
        (H(BALDAROV), "Ahead of him. Racing for the shrine."),
    ]), ('win',)]),
  ])

# ====================================================================== 35
S(n=35, title='Wings of Ash', map=16, music=(15, 12), cfg=2, money=2400, maxdep=8,      # sky level: basalt isles over a lava abyss (saga/skymaps.py)
  narr="The road to Seneferia crossed the Ash Peaks. The sky over them was black with wings.",
  obj=('Destroy all enemies', '', 'Garett/Mina/Lance/Baldarov'),
  deploy=[(8, 56), (13, 54), (19, 55), (23, 57), (8, 60), (13, 61), (18, 60), (23, 61)],
  allies=[(SERAPHINE, SERAPH, 8, 16, 58, 4, TEMPLAR)],
  roles={SERAPHINE: ('defend', 2)},
  enemies=[(ASHWYRM, ASHW, 9, 16, 4, 6, DRAKE), (MON[7], ASHW, 8, 29, 14, 6, DRAKE), (MON[0], ASHW, 8, 2, 8, 6, DRAKE),
           (MON[1], WYVERN, 7, 29, 33, 6, GARG), (MON[2], WYVERN, 7, 2, 36, 6, GARG), (MON[3], GORGO, 7, 22, 27, 6, 84)],
  reinf={'flock': [(MON[4], WYVERN, 8, 29, 3, 8, GARG), (MON[5], WYVERN, 8, 2, 8, 8, GARG)]},
  events=[
    (('turn', 1), [('sethp', ASHWYRM, 16), ('say', [
        (H(THORNE), "The peaks are moving... no, those are wings!"),
        (G, "Ash wyrms. Calais must have woken every beast in the north."),
        (H(LANCE), "Finally, something that flies. Leave the sky to me."),
        (G, "Archers and spears to the front! Mages, cover them!"),
    ])]),
    (('turn', 5), [('reinf', 'flock'), ('sound', 0x39), ('say', [(H(LANCE), "Another flock from the summit!")])]),
    (('alldead',), [('say', [
        (H(LANCE), "Garett. When this is over... the duel. I mean it this time."),
        (G, "Loser buys the wine. Bring your purse."),
        (H(LANCE), "Two cups. Vesna promised me a seat at her table."),
        (H(MINA), "Boys."),
        (H(MINA), "Mother always stopped here. One note short. Now I know why."),
        (H(MINA), "If I finish it... will it hurt?"),
        (HS(SERAPHINE), "Only those who stay behind."),
        (G, "Mina?"),
        (H(MINA), "Nothing. Let's go."),
        (GS(MINA), "...Mina, you're a terrible liar."),
    ]), ('win',)]),
  ])

# ====================================================================== 36
S(n=36, title='Labyrinth of Echoes', map=15, music=(5, 12), cfg=2, money=2600, maxdep=7, wave_lines=WAVES_CAVE,
  narr="Under Seneferia lay caves that remembered every word spoken in them. Here, echoes could kill.",
  obj=('Defeat the Lich', '', 'Garett/Mina/Lance/Baldarov'),
  deploy=[(17, 3), (20, 6), (24, 5), (28, 6), (30, 9), (29, 2), (28, 12)],
  allies=[(SERAPHINE, SERAPH, 8, 22, 3, 4, TEMPLAR)],
  roles={SERAPHINE: ('defend', 2), LICH: ('defend', 5)},   # p4 AI-14: the Lich in his labyrinth
  enemies=[(LICH, LICHC, 9, 13, 16, 8, WRAITH), (MON[0], GORGO, 8, 15, 27, 6, 85), (MON[1], GORGO, 8, 20, 25, 6, 85),
           (MON[2], 48, 8, 28, 25, 6, 81), (LICH2, LICHC, 8, 11, 8, 6, WRAITH), (GRAVEK, WIGHT, 8, 4, 14, 6, GHOUL),
           (CMD[13], NECRO, 8, 4, 28, 6, GHOUL)],
  events=[
    (('turn', 1), [('sethp', LICH, 15), ('say', [
        (H(MINA), "Garett... listen... the walls are whispering my mother's voice."),
        (E(0), "The Lirien song... sing it for me, child..."),
        (E(0), "...and let the echo carry it to the Herald..."),
        (HS(SERAPHINE), "Don't sing, Mina! Every note you sing here, Calais hears!"),
        (G, "Then we fight in silence. Kill the lich!"),
    ])]),
    (('turn', 5), [('say', [
        (H(BALDAROV), "My King. If I fall in the shrine, tell Alfador... I kept the oath."),
        (G, "Tell him yourself. That's an order."),
        (H(MINA), "It's so hard not to sing... the song wants out."),
    ])]),
    (('dead', LICH), [('say', [
        (H(MINA), "The echo is fading. Garett, hum one note into the ring."),
        (G, "I can hear my voice in your harp!"),
        (H(MINA), "Only while I let you in. One touch and both voices stop."),
        (G, "Mina. The last verse. What does it cost?"),
        (H(MINA), "...The singer's life. It can be sung once in a lifetime, and it takes that lifetime."),
        (G, "Then nobody sings it."),
        (H(MINA), "If nobody sings, Chaos takes the world. Or Calais does. Garett, it's my choice."),
        (G, "...Then I'll find another way before you have to make it."),
    ]), ('win',)]),
  ])

# ====================================================================== 37
S(n=37, title='The Last Melody', map=18, music=(7, 8), cfg=2, money=2800, maxdep=8, wave_lines=WAVES_HALL,
  narr="In the inner shrine, Calais had already begun the ritual. Chaos's power poured into her like black water.",
  obj=('Defeat Calais', '', 'Garett/Mina/Lance/Baldarov'),
  deploy=[(28, 19), (28, 22), (28, 25), (28, 28), (30, 19), (30, 22), (30, 25), (30, 28)],
  allies=[(SERAPHINE, SERAPH, 8, 30, 16, 4, TEMPLAR)],
  roles={SERAPHINE: ('defend', 2), CALAIS: ('defend', 6)},   # p4 AI-14
  enemies=[(CALAIS, HERALDC, 9, 8, 19, 8, WRAITH), (HOLLOW, LARMOR, 9, 19, 22, 8, SKEL), (CMD[14], NECRO, 8, 15, 26, 8, GHOUL),
           (CMD[15], DBISHOP, 8, 20, 9, 8, DELF), (CMD[16], DBISHOP, 8, 15, 15, 8, DELF), (MON[6], LARMOR, 8, 28, 9, 8, GOLEM),
           (DREAD3, DKNIGHT, 8, 24, 17, 8, DRIDER)],
  events=[
    (('turn', 1), [('sethp', CALAIS, 18), ('say', [
        (E(0), "Too late, Garett. I can feel the whole world from here."),
        (E(0), "Every war. Every scream. I can stop them all."),
        (G, "By becoming the thing you were supposed to seal!"),
        (E(0), "Your father did it for one victory. I do it for eternity. Who is the better ruler?"),
        (H(BALDAROV), "Neither of you, mage."),
        (E(0), "Baldarov. You should be dead. Twice."),
        (H(BALDAROV), "I keep disappointing you."),
    ])]),
    (('turn', 4), [('say', [
        (E(0), "Chaos... why do you resist me?! I am your master now!"),
        (H(MINA), "It's not obeying her! Something inside it is fighting!"),
    ])]),
    (('dead', CALAIS), [('say', [
        (H(MINA), "That's my voice from the city! She's singing over it. One touch..."),
        (E(0), "The echo! What have you done?"),
        (H(MINA), "Take my voice. Finish the verse yourself. You'll die, but Chaos will be bound."),
        (E(0), "And when I'm gone, who will stop the next war?"),
        (G, "We will have to learn."),
        (E(0), "Eyes ahead, Garett... just once more. Don't watch me die."),
        (E(0), "The pact is under the throne. Chaos saw it in your father's mind. Alfador..."),
        (E(0), "...he fought me... every night... for a year..."),
        (E(0), "He holds Chaos... like a man holding a fire... in his bare hands... help him..."),
        (G, "Rest, teacher."),
        (H(BALDAROV), "She shot the arrow that killed me. I still can't hate her."),
        (H(MINA), "The Pale King is flying to Baltia. If he burns that page we'll never know the last line."),
    ]), ('win',)]),
  ])

# ====================================================================== 38
S(n=38, title='Father and Son', map=0, music=(6, 10), cfg=1, money=3000, maxdep=6,
  roles={PALE: ('defend', 6), VESNA: ('follow', 2)},   # p4 AI-14, AI-4
  narr="Garett rode west from Seneferia without rest. But the Pale King came home to Baltia first, on wings of bone.",
  obj=('Drive off the Pale King', '', 'Garett/Mina/Lance/Baldarov'),
  deploy=[(13, 3), (15, 3), (12, 5), (16, 5), (14, 7), (14, 5)],
  allies=[(VESNA, VALK, 9, 19, 5, 6, PIKE)],
  enemies=[(PALE, PALEKING, 9, 16, 15, 8, DRIDER), (MON[1], GDRAGON, 8, 27, 17, 0, SKEL), (HOLLOW, LARMOR, 9, 6, 5, 8, SKEL),
           (CMD[17], GKNIGHT, 8, 23, 5, 8, GHOUL), (DREAD1, DKNIGHT, 9, 10, 14, 8, DRIDER), (DREAD2, DKNIGHT, 9, 20, 14, 8, DRIDER)],
  events=[
    (('turn', 1), [('sound', 0x2A), ('music', 0x10), ('say', [     # p5 A6: the Pale King
        (E(0), "Garett. My son. You kept my chair warm."),
        (G, "Father..."),
        (E(0), "Kneel, and I will let you rule beside me. Forever."),
        (E(0), "No one in Baltia will ever die again."),
        (G, "No one will ever live again, either."),
        (H(BALDAROV), "My King... Alfador... if you are in there... fight it!"),
        (E(0), "Baldarov. My loyal dog. You broke your leash."),
        (H(BALDAROV), "No, my king. I am finally keeping it."),
        (E(0), "I chained the beast of Tide. I can chain every soul here. Bring me the pact!"),
        (H(TIBERON), "Twelve boats slipped your chain, monster."),
    ])]),
    (('turn', 5), [('revive',), ('sound', 0x24), ('say', [(E(0), "Baltia's dead serve their king. Stand up, all of you."),
                                          (H(BALDAROV), "Those are Baltian soldiers... our own dead!"),
                                          (G, "Forgive us. We'll bury you again, properly.")])]),
    (('turn', 3), [('say', [
        (E(0), "Gar...ett... the ring... the song... I can't... hold..."),
        (G, "Father?!"),
        (E(0), "SILENCE, OLD MAN. HE IS MINE."),
        (H(BALDAROV), "I heard him. My king is still in there."),
    ])]),
    (('dead', PALE), [('say', [
        (H(BALDAROV), "The throne split! A page... His seal is still on it."),
        (H(MINA), "The missing line! At the Spire a willing second voice may pay the singer's price."),
        (E(0), "Then I shall tear the Spire down before you reach it!"),
        (G, "Father!"),
        (H(ALFADOR), "Garett... my boy... I am still here... come quickly... I cannot hold it much longer..."),
        (H(MINA), "That was his true voice."),
        (G, "To Seneferia. All of us. This ends now."),
    ]), ('win',)]),
  ])

# ====================================================================== 39
S(n=39, title='The Dead Wood', map=3, music=(2, 8), cfg=1, money=3000, maxdep=7,
  narr="East again, for the last time. The road to the Spire led through a forest of white trees that remembered Lance Kalzas.",
  obj=('Destroy all enemies', '', 'Garett, Mina or Baldarov'),
  deploy=[(21, 13), (19, 15), (17, 17), (23, 15), (21, 17), (19, 19), (25, 17)],
  guests=(LANCE,),
  allies=[(LANCE, DRAGONLORD, 9, 21, 15, 6, DRAKE), (VESNA, VALK, 9, 20, 14, 6, PIKE)],
  roles={LANCE: ('defend', 2), VESNA: ('defend', 1)},
  enemies=[(GRAVEK, WIGHT, 9, 12, 5, 8, WRAITH), (DREAD1, DKNIGHT, 9, 23, 5, 8, DRIDER), (DREAD2, DKNIGHT, 9, 29, 13, 8, DRIDER),
           (DREAD3, DKNIGHT, 9, 6, 18, 8, DRIDER), (BONECAP, GRAVELORD, 9, 9, 25, 8, BARCHER), (CMD[18], GKNIGHT, 9, 4, 8, 8, GHOUL)],
  reinf={'last': [(LICH, LICHC, 9, 30, 30, 8, WRAITH), (MON[2], ASHW, 9, 2, 30, 6, DRAKE)]},
  events=[
    (('turn', 1), [('say', [
        (H(LANCE), "I know this wood. My father died here, in the old war. Fighting beside Alfador."),
        (G, "Then let's honor him by getting through it."),
        (E(0), "Lance... my son... Alfador sold us both. Lay down your sword."),
        (H(LANCE), "Don't answer when the dead call your name. My father taught me that."),
        (H(MINA), "If kin answers kin, the whole host goes to rest. The living go with them."),
        (H(LANCE), "Garett, our duel. After the Spire. Promise me."),
        (G, "I promise."),
    ])]),
    (('turn', 3), [('transform', GHOUL, WRAITH), ('sound', 0x29), ('say', [
        (H(MINA), "The ghouls... their bodies are dissolving into the fog..."),
        (H(LANCE), "Wraiths! This wood turns the dead into ghosts. Aim for the commanders!"),
    ])]),
    (('turn', 5), [('once', 'last'), ('reinf', 'last'), ('sound', 0x39), ('say', [
        (H(LANCE), "They're surrounding the rear! Garett, go ahead! I'll hold them!"),
        (GS(LANCE), "Lance, not again!"),
        (H(LANCE), "Last time it worked, didn't it? Go!"),
        (H(MINA), "The dead wood is not finished with us!"),
    ])]),
    (('dead', GRAVEK), [('say', [
        (E(0), "Lance... can you hear me?"),
        (H(LANCE), "Even the empty armor calls my name."),
    ])]),
    (('herodead', LANCE), [('say', [(H(LANCE), "Not like this... Garett... our duel..."), (G, "LANCE!")])]),
    # 2026-12-30: everybody beaten before turn 5 - the last wave comes at once, there is no victory without it
    (('alldead', 0, 5), [('once', 'last'), ('reinf', 'last'), ('sound', 0x39), ('say', [
        (HS(LANCE), "Too quiet... They're surrounding the rear! Garett, go ahead! I'll hold them!"),
        (GS(LANCE), "Lance, not again!"),
        (HS(LANCE), "Last time it worked, didn't it? Go!"),
        (HS(MINA), "The dead wood is not finished with us!"),
    ])]),
    # Lance fell in the battle: no farewell with a dead man
    (('alldead',), [('fallen', LANCE), ('music', 2), ('say', [
        (HS(MINA), "The lights in the trees... all going out."),
        (G, "Lance... You left without our duel."),
        (HS(VESNA), "He saved my people. Three times. I saved him only once."),
        (G, "I'll buy the wine anyway. Two cups."),
        (G, "...Rest, Black Knight. You were the best of us."),
        (HS(VESNA), "I will hold the Dead Wood behind you. Dalsis and Baltia, together."),
    ]), ('remove', LANCE), ('win',)]),
    (('alldead',), [('alive', LANCE), ('music', 2), ('say', [      # p5 A8: the farewell under track 02, no fanfare after it (mechanics VJ)
        (G, "Their armor is filling up again! We'll never get through!"),
        (H(LANCE), "Vesna saved my life once. Tell her what I did with it."),
        (G, "Lance, don't answer him!"),
        (H(LANCE), "I hear you, Father. I'm here."),
        (H(MINA), "The lights in the trees... all going out. Lance, your hands!"),
        (H(LANCE), "Seems you won our duel."),
        (G, "We haven't even crossed swords!"),
        (H(LANCE), "I know..."),
        (H(LANCE), "Garett... buy the wine anyway..."),
        (HS(VESNA), "Lance..."),
        (G, "...Rest, Black Knight. You were the best of us."),
        (HS(VESNA), "I will hold the Dead Wood behind you. Dalsis and Baltia, together."),
    ]), ('remove', LANCE), ('win',)]),
  ])

# ====================================================================== 40
S(n=40, title='Song of Ashes', map=19, music=(16, 8), cfg=2, money=0, maxdep=8,
  roles={PALE: ('defend', 8)},   # p4 AI-14: the Pale King on his throne
  pinned=(CHAOS,),                # Chaos returns at full strength (L9, 8 troops), the tuning keeps its hands off
  narr="At the top of the Spire of Seneferia, Chaos waited in the body of a king. Behind its eyes, a father was still fighting.",
  obj=('Defeat the Pale King', '', 'Garett, Mina or Baldarov'),
  deploy=[(23, 49), (25, 58), (27, 51), (29, 59), (34, 59), (36, 51), (38, 58), (40, 49)],
  enemies=[(PALE, PALEKING, 9, 32, 29, 8, DRIDER), (HOLLOW, LARMOR, 9, 57, 26, 8, SKEL), (GRAVEK, WIGHT, 9, 7, 26, 8, WRAITH),
           (DREAD1, DKNIGHT, 9, 57, 32, 8, DRIDER), (DREAD2, DKNIGHT, 9, 5, 32, 8, DRIDER), (LICH, LICHC, 9, 57, 56, 8, GHOUL),
           (MON[1], GDRAGON, 9, 6, 56, 0, SKEL)],
  reinf={'chaos': [(CHAOS, CHAOS40, 9, 32, 12, 8, 90)]},
  events=[
    (('turn', 1), [('sethp', PALE, 20), ('sound', 0x2A), ('say', [
        (E(0), "You came, little king. With the Songkeeper. How generous."),
        (G, "Let my father go."),
        (E(0), "He made a deal. Twenty years of peace for his body. I am owed."),
        (H(MINA), "When he falls I'll sing. I know what it costs."),
        (G, "Then let me be the second voice."),
        (H(MINA), "Let me choose when the time comes."),
        (G, "I promise."),
        (G, "Everyone! For Baltia, for Dalsis, for every soul he took!"),
    ])]),
    (('dead', PALE), [('reinf', 'chaos'), ('sethp', CHAOS, 30), ('sound', 0x2A), ('music', 0x10), ('say', [
        (H(ALFADOR), "Garett... the body is broken... Chaos is coming out of it..."),
        (E(7), "I AM CHAOS. WITHOUT A BODY, I AM EVERYWHERE."),
        (G, "Mina. What do you need me to do?"),
        (H(MINA), "Hold Warsong. Whatever you hear, don't let go."),
        (G, "The ring... I haven't sung yet."),
        (H(ALFADOR), "Mina... may I?"),
        (H(MINA), "Do you know how the song ends?"),
        (H(ALFADOR), "Your mother asked me that. I never let her finish."),
        (H(MINA), "Come in after me."),
    ])]),
    (('dead', CHAOS), [('say', [
        (E(7), "YOU CANNOT DESTROY WHAT THE WORLD CREATES..."),
        (H(ALFADOR), "No. But we can choose not to feed you. Sing, Mina. Sing it through me."),
        (H(MINA), "Lirien... la... lirien..."),
        (E(7), "THE SONG... BOUND IN A WILLING SOUL... NO... NOOO..."),
        (H(ALFADOR), "It is done. Garett... I sold a piece of tomorrow. You bought it back."),
        (G, "Father, stay! Mina, heal him!"),
        (H(ALFADOR), "No more bargains, my son. Be a better king than I was."),
        (H(ALFADOR), "Baldarov... thank you, old friend."),
        (H(BALDAROV), "My King. The oath is fulfilled."),
        (H(ALFADOR), "...Warsong... is quiet... at last..."),
        (H(MINA), "He's gone. And... I'm still here. He paid my price."),
        (GS(MINA), "Then stay, Mina. Stay with me."),
        (H(MINA), "Ask me properly, Your Majesty. When the bells ring again."),
        (G, "Listen... the ring. Those are the bells of Baltia!"),
        (H(MINA), "Well, Your Majesty? I'm listening."),
        (G, "Mina, will you marry me?"),
        (H(MINA), "Yes. Now take me home."),
    ]), ('setclass', LANCE, DRAGONLORD), ('win',)]),
  ])

# ---- 2026-12-18 balance pass (docs/balance.md): the bosses of Part II grow scenario by scenario ----
# (scenario, character) -> HP at the start of the battle (above 10: the 'sethp' event; the map and battle panels
# show it, the attack budget stays 10, see content.boss_max_hp).  An existing 'sethp' of the boss is raised,
# otherwise a turn-1 event is added.
BOSS_HP = {
    # 2026-12-25: all bigger (the user: the party reaches the last tier by S19)
    (24, VORN): 16, (25, LEVIATHAN): 18, (26, BALDAROV): 18, (28, GRAVEK): 20, (30, CRANE): 20,
    (31, CALAIS): 22, (33, BALDAROV): 24, (34, HADRIAN): 24, (35, ASHWYRM): 28, (36, LICH): 28,
    (37, CALAIS): 32, (38, PALE): 32, (39, GRAVEK): 28, (40, PALE): 36, (40, CHAOS): 44,
}
# extra (AT, DF) of a boss and his group in battle while he lives (saga/veteran.py), on top of the veterancy;
# the finale's DF stays near what the party's blades can still break (docs/balance.md)
BOSS_STAT = {k: (3, 3) if k[0] <= 34 else (3, 2) if k[0] <= 39 else (3, 1) if k[1] == PALE else (3, 0)
             for k in BOSS_HP}


def _boss_hp():
    for spec in SCEN:
        n = spec['n']
        want = {c: hp for (k, c), hp in BOSS_HP.items() if k == n}
        if not want: continue
        seen = set()
        for _, acts in spec['events']:
            for i, a in enumerate(acts):
                if a[0] == 'sethp' and a[1] in want:
                    acts[i] = ('sethp', a[1], want[a[1]]); seen.add(a[1])
        start = [(c, hp) for c, hp in want.items() if c not in seen]
        assert all(any(u[0] == c for u in spec['enemies']) for c, _ in start), n     # on the field from turn 1
        if start:
            spec['events'].append((('turn', 1), [('sethp', c, hp) for c, hp in start]))


_boss_hp()

import os as _os
if True:      # the redrawn maps' unit moves (saga/draftmoves.py, 2026-12-19)
    import draftmoves
    draftmoves.apply(SCEN)
