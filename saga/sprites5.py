"""Foot figures for the new classes, drawn a third time (2026-12-09) to the proportions of the original unit sprites.

The user called the sprites4 figures childish next to the originals, and they were: a small head on a long body,
a lot of empty frame and flat colour. The original foot units are drawn big-headed: the head is 10 px wide and 7-8 px
tall (half the figure), the shield is carried in front of the chest, the weapon arm is raised above the shoulder,
black lines separate every part (pauldron / chest / belt / skirt / legs), every material has three tones and the
metal gets a white glint. These bases follow that, in new drawings (no original pixels are used):

* INF: an armoured soldier, pauldron, chest plate with a tabard strip, belt with buckle, mail skirt, greaves, boots.
* ROBE: a caster in a long robe with wide sleeves, a sash, an embroidered front panel and a folded hem.
Heads are 10x8: hair, crown, halo, helm (nasal guard), sallet (visor slit), plumed helm, horned helm, hood, skull,
mask. Weapons are the sprites2 ones stamped at the hand; shields are redrawn bigger, with a boss or an emblem.
Templates use the material/tone letters of sprites2 (see its docstring), plus 'W' as the white glint on metal, and
face right like every original sprite. Frames: walk1, walk2, attack, guard, fallen."""
from sprites2 import frames, P, stamp, find, WEAPONS

INF = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
.##AAa#CCc##a#.. .##AAa#CCc##a#.. .##AAa#CCc#a#... ................ ................
#AWa1#CXc#Aa#... #AWa1#CXc#Aa#... #AWa1#CXc#Aa##.. ................ ................
#Aa1#ACXc#a1#... #Aa1#ACXc#a1#... #Aa1#ACXc#Aaa1#. .##AAa#CCc#a#... ................
.#1#AACXcc##.... .#1#AACXcc##.... .#1#AACXcc####.. #AWa1#CXc#Aa#... ...#####........
.##AaCCXcc2#.... .##AaCCXcc2#.... .##AaCCXcc2#.... #Aa1#ACXc#a1#... ..#HHHhh####....
..#XxXXxXXx#.... ..#XxXXxXXx#.... ..#XxXXxXXx#.... .#XxXXxXXxx#.... .#HHh#SSs#AAa##.
..#a1#.#Aa1#.... ..#a1a#Aa1#..... .#a1#..#Aa1#.... .#a1##Aa#a1#.... .#Hh3#sE#Aa1#XC#
.#AW1#.#AW1#.... .#AW1##AW1#..... #AW1#..#AW1#.... #AW1#.#AW1##... ..###XxXXx1a1LLl
#LLLl#.#LLLl#... .#LLl##LLLl#.... #LLl#..#LLLl#... #LLl#.#LLLl#... ...############.
'''), head=[(2, 0), (2, 0), (2, 0), (2, 3), (1, 11)],
    hand=[(12, 6), (12, 6), (14, 9), (12, 10), None],
    pose=['up', 'up', 'raise', 'up', None],
    shield=[(2, 7), (2, 7), (2, 7), (2, 10), None])

ROBE = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
..##CCc#XX#c#... ..##CCc#XX#c#... ..##CCc#XX#c#... ................ ................
.#CCCc2#Xx#Cc#.. .#CCCc2#Xx#Cc#.. .#CCCc2#Xx#Ccc#. ................ ................
.#CCc2#CCXc#c2#. .#CCc2#CCXc#c2#. .#CCc2#CCXc#cc2# ..##CCc#XX#c#... ................
.#Cc2#CCcXc#co#. .#Cc2#CCcXc#co#. .#Cc2#CCcXc####. .#CCCc2#Xx#Cc#.. ....#####.......
.#c2#XxXXxXx##.. .#c2#XxXXxXx##.. .#c2#XxXXxXx#... .#CCc2#CCXc#c2#. ...#HHHhh#####..
.#Cc#CCcXc2#c#.. .#Cc#CCcXc2#c#.. .#Cc#CCcXc2#c#.. .#c2#XxXXxXxco#. ..#HHh#SSs#CCc##
#CCc2#CcXc2#c2#. .#Cc2#CcXc2#c2#. #CCc2#CcXc2#c2#. #CCc2#CcXc2#c2#. ..#Hh3#sE#Ccc2XC
#CCc2#CcXc22#c2# #CCc2#CcXc2#c22# #CCc2#CcXc22#c2# #CCc2#CcXc22#c2# ...#XxXXxc22xXxC
#XXxx#XXxXx#Xxx# #XXx#XXxXxx#Xxx# #XXxx#XXxXx#Xxx# #XXxx#XXxXx#Xxx# ...############.
'''), head=[(2, 0), (2, 0), (2, 0), (2, 3), (2, 11)],
    hand=[(13, 10), (13, 10), (15, 8), (13, 12), None],
    pose=['staff', 'staff', 'cast', 'staff', None],
    shield=[None] * 5)

# a rider on the map, as the original cavalry: the rider (big head, face shown) fills the left half and stands
# over the horse, the horse's head is clear of the face on the right. The horse body is the sprites4 one.
import sprites4 as _s4
RIDER = dict(_s4.RIDER, head=[(0, 0), (0, 0), (0, 0), (0, 0), None])

# heads, 10x8, three-quarter view with the face and both eyes shown, as the originals; H/h/3 = the head material (hair, helmet, hood)
HEADS = {
    'hair': P('''
..######..
.#HHHHhh#.
#HHhHhhhh#
#Hhh#hhhh#
#h#SSSSs3#
#h#SE#SE##
.#3#SSs##.
..##sss#..''', 10, 8),
    'crown': P('''
.X.X.X.X..
.#XxXxXx#.
#HHhHhhhh#
#Hhh#hhhh#
#h#SSSSs3#
#h#SE#SE##
.#3#SSs##.
..##sss#..''', 10, 8),
    'halo': P('''
.XXXXXXx..
.########.
#HHhHhhhh#
#Hhh#hhhh#
#h#SSSSs3#
#h#SE#SE##
.#3#SSs##.
..##sss#..''', 10, 8),
    'helm': P('''
...####...
..#HWHh#..
.#HHHhhh#.
#HHhhhhhh#
#H########
#h#SE#SE##
.##sSSs3#.
..##sss#..''', 10, 8),
    'sallet': P('''
..######..
.#HWHHhh#.
#HHHhhhhh#
#HHhhhhhh#
#H#######3
#h#E#X#E##
.#3hhhh3#.
..######..''', 10, 8),
    'feather': P('''
...XXx....
..#Xx###..
.#HWHhhh#.
#HHhhhhhh#
#H########
#h#SE#SE##
.##sSSs3#.
..##sss#..''', 10, 8),
    'horns': P('''
X........X
#X######X#
.#HWHhhh#.
#HHhhhhhh#
#H########
#h#SE#SE##
.##sSSs3#.
..##sss#..''', 10, 8),
    'hood': P('''
...####...
..#HHHh#..
.#HHhhhh#.
#HH#####h#
#H#SSSSs##
#h#SE#SE##
#h3#sSs#3#
.###sss###''', 10, 8),
    'skull': P('''
..######..
.#HHHHHh#.
#HHHhhhhh#
#H##hh##h#
#H#E#h#E##
#Hhh#h#hh#
.#h#h#h#..
..#####...''', 10, 8),
    'mask': P('''
..######..
.#HHHHhh#.
#HHhhhhhh#
#HXXXXXXx#
#H#E#X#E##
#hXXXXXXx#
.#3#xxx#..
..#####...''', 10, 8),
}

FALLEN = P('''
.#####.
#HHHhh#
#Hh#Ss#
#h3#sE#
.#####.''', 7, 5)

SHIELDS = {
    'kite': P('''
.#####.
#XAWAx#
#AXXXa#
#AAXaa#
#AaXa1#
.#AXa#.
..#1#..
...#...''', 7, 8),
    'round': P('''
..###..
.#AXa#.
#AXWXa#
#XXEXx#
#AXXxa#
.#AXa#.
..###..''', 7, 7),
    'tower': P('''
######.
#AWAa1#
#AXXx1#
#AXEx1#
#AXXx1#
#AAa11#
#Aa111#
######.''', 7, 8),
}

FLIP = {'axe', 'bow', 'crossbow', 'scythe'}


def build(base, head='helm', weapon='sword', shield=None):
    out = []
    for k, f in enumerate(base['frames']):
        f = [row[:] for row in f]
        hb = base['head'][k]
        if head and hb:
            if k == 4:
                fh = [r[:] for r in FALLEN]
                if head == 'skull': fh = [[{'S': 'H', 's': 'h'}.get(c, c) for c in r] for r in fh]
                stamp(f, fh, hb[0], hb[1], keep_outline=True)
            else:
                stamp(f, HEADS[head], hb[0], hb[1], keep_outline=True)
        hand = base['hand'][k]
        if hand and weapon:
            w = WEAPONS[weapon]
            pose = base['pose'][k]
            art = w[pose] if pose in w else w[list(w)[0]]
            if weapon in FLIP: art = [r[::-1] for r in art]
            ax, ay = find(art, 'o')
            stamp(f, art, hand[0] - ax, hand[1] - ay)
            if 0 <= hand[0] < 16: f[hand[1]][hand[0]] = 'o'
        sh = base['shield'][k]
        if shield and sh:
            stamp(f, SHIELDS[shield], sh[0], sh[1])
        out.append(f)
    return out

# a wolf on the map, facing right, heavier than the sprites2_more one: ruff, a shaded flank, a raised tail
WOLF = frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ...........#..#. ................ ................
..........#..#.. ..........#..#.. ..........#M##M# ................ ................
.........#M##M#. .........#M##M#. .........#MBBbb# ................ ................
........#MBBBb#. ........#MBBBb#. ........#MBB#Eb# ................ ................
.......#MBB#Eb#. .......#MBB#Eb#. .......#MBBbbBB# ..........#..#.. ................
##....#MMBBbbBB# ##....#MMBBbbBB# ##....#MMBbb#W#W .........#M##M#. ................
#M#..#MMBbbb###. #M#..#MMBbbb###. #M#..#MMBbb4###. ........#MBBBb#. ................
.#M##MMBBbb4WW#. .#M##MMBBbb4WW#. .#M##MMBBbbb##.. ##....#MBB#Eb#.. ................
..#MBBBBBbbb##.. ..#MBBBBBbbb##.. ..#MBBBBBbbb4#.. #M#.##MMBbbbBBB# ..........#..#..
..#BBBBbbbbb4#.. ..#BBBBbbbbb4#.. ..#BBBBbbbbb4#.. .#M#MMBBBbbb###. ..#.....##M##M#.
..#Bbb4#bbBb4#.. ..#Bbb4#bbBb4#.. .#Bbb4##bbBb4#.. ..#MBBBBBbbb4#.. .#M#####MBBBbbb#
..#bb4##b4#b4#.. .#bb4#.#b4#b4#.. #bb4#..#b4##b#.. ..#BbbbbbbbBb4#. #MMBBBBBBBB#Eb#.
..#b4#.#b4#b4#.. #b4#...#b#.#b4#. #b4#...#b4#.#4#. .#Bb4#bb4#bb4##. #BBbbbbbbbbbbb4#
.#44#.#44##44#.. #44#...#44##44#. #44#...#44#.#4#. .#44##444##44#.. .##############.
''')
