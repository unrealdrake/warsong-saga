"""Foot soldiers and robed casters for the new classes, redrawn (2026-12-08).

The first hand-drawn bases (sprites2.INF / ROBE) were stiff: a flat torso band, a triangle robe with no arms and
featureless heads 7 px wide on a 15 px figure. These are drawn anew in the proportions of the original foot units:
a head with a face looking right, pauldrons and a tabard, a belt, a front arm that holds the weapon, a back arm with
the shield, legs that step, a robe with sleeves, sash and folded hem. Templates use the material/tone letters of
sprites2 (see its docstring) and face right, as every original sprite does (the engine mirrors the right army).
Frames: walk1, walk2, attack, guard, fallen. Weapons and shields are the sprites2 ones, stamped at the hand."""
from sprites2 import frames, P, stamp, find, WEAPONS, SHIELDS

# head: top-left of the 8x7 head; hand: (x, y, pose) of the weapon hand
INF = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
......#AAa#..... ......#AAa#..... .......#AAa#.... ................ ................
...###AAaCc###.. ...###AAaCc###.. ....###AAaCc#o#. ................ ................
..#AAa#CXc#Aa#.. ..#AAa#CXc#Aa#.. ...#AAa#CXc#a#.. ......#AAa#..... ................
..#Aa1#CXc#aAo#. ..#Aa1#CXc#aAo#. ...#Aa1#CXc#a#.. ...###AAaCc###.. ................
..#a11#CXc2#a#.. ..#a11#CXc2#a#.. ...#a11#CXc2#... ..#AAa#CXc#Aa#.. ................
...##LLXXxL##... ...##LLXXxL##... ....##LLXXxL##.. ..#Aa1#CXc#aAo#. ................
....#CCc#c22#... ....#CCc#c22#... ....#CCc##c2#... ...##LLXXxL##... .......#######..
....#Aa#.#a1#... ...#Aa#..#a1#... ...#Aa#...#a1#.. ...#CCc#c2#a1#.. .######AAaCXc2#.
...#Aa1#..#a1#.. ..#Aa1#...#a1#.. ..#Aa1#....#a1#. ..#Aa1####a1#... #a1#LLl#a1#Xx#Aa
...#LLl#..#Ll#.. ..#LLl#...#Ll#.. .#LLl#.....#Ll#. ..#LLl#..#Ll#... .####.####.#####
'''), head=[(4, 0), (4, 0), (5, 1), (4, 2), (0, 11)],
    hand=[(13, 9), (13, 9), (13, 7), (13, 11), None],
    pose=['up', 'up', 'raise', 'low', None],
    shield=[(0, 8), (0, 8), (1, 8), (1, 9), None])

ROBE = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
......#CCc#..... ......#CCc#..... ......#CCc#..... ................ ................
....##CCcXc###.. ....##CCcXc###.. ....##CCcXc#o#.. ................ ................
...#CCc#Xc2cco#. ...#CCc#Xc2cco#. ...#CCc#Xc2cc#.. ................ ................
...#Cc2#Xc2###.. ...#Cc2#Xc2###.. ...#Cc2#Xc2c#... ......#CCc#..... ................
...#Ccc#Xcc2#... ...#Ccc#Xcc2#... ...#Ccc#Xcc2#... ....##CCcXc###.. ................
...#CXXxxXx2#... ...#CXXxxXx2#... ...#CXXxxXx2#... ...#CCc#Xc2cco#. ................
...#CCc#Xc22#... ...#CCc#Xc22#... ..#CCc2#Xc22#... ...#CXXxxXx2##.. .....#########..
..#CCc2#Xcc22#.. ..#CCc2#Xc222#.. .#CCcc2#Xc222#.. ..#CCcc#Xcc22#.. ..###CCcXc22c#..
..#CCc22#Xc222#. .#CCc22#Xcc222#. #CCcc22#Xcc222#. .#CCcc22#Xc222#. ##ccc22#Xc22XXx#
..#XXXxx#Xxxxx#. .#XXXxx##Xxxxx#. #XXXxxx##Xxxxx#. .#XXXxxx#Xxxxx#. .##############.
'''), head=[(4, 0), (4, 0), (4, 0), (4, 3), (0, 11)],
    hand=[(14, 8), (14, 8), (13, 7), (14, 11), None],
    pose=['staff', 'staff', 'cast', 'staff', None],
    shield=[None] * 5)

# heads, 8x7, facing right: the face is on the right, the back of the head on the left
HEADS = {
    'helm': P('''
..####..
.#HHHh#.
#HHHhhh#
#Hh#####
#Hh#SS#.
#Hhh#s#.
.####...''', 8, 7),
    'sallet': P('''
..#####.
.#HHHhh#
#HHHhhh#
#Hhh####
.#Hh#SS#
.#Hh#s#.
..###...''', 8, 7),
    'crown': P('''
.X.X.X..
.#XXXx#.
#hhhh#S#
#hh#SSS#
#h3#SE##
.#3#ss#.
..####..''', 8, 7),
    'hair': P('''
..####..
.#hhhh#.
#hhh#SS#
#hh#SSS#
#h3#SE##
.#3#ss#.
..####..''', 8, 7),
    'hood': P('''
..####..
.#HHHh#.
#HHhh##.
#Hh#SS#.
#Hh#E##.
#Hhh#s#.
.#####..''', 8, 7),
    'horns': P('''
X......X
#X####X#
.#HHHh#.
#HHhhhh#
#Hh#####
#Hh#EE#.
.#####..''', 8, 7),
    'halo': P('''
.XXXXx..
x.####.x
.#hhh#S#
#hh#SSS#
#h3#SE##
.#3#ss#.
..####..''', 8, 7),
    'skull': P('''
..####..
.#HHHH#.
#HHHhhH#
#Hh#E#H#
#Hhh#hh#
.#H#H#H#
..####..''', 8, 7),
    'mask': P('''
..####..
.#HHHh#.
#HHhXXX#
#Hh#X#X#
#HhXXXx#
.#HhXx#.
..####..''', 8, 7),
    'feather': P('''
.Xx.....
#Xx####.
.#xHHh#.
#HHhhhh#
#Hh#####
#Hh#SS#.
.####...''', 8, 7),
}

FALLEN_HEAD = P('''
.####.
#HHhh#
#Hh#S#
#3hss#
.####.''', 6, 5)


FLIP = {'axe', 'bow', 'crossbow', 'scythe'}

WINGS = P('''
##.......
#MM##....
#mMMM##..
.#mmMMM#.
..#mMmMM#
...#mMmM#
....##mm#
......##.''', 9, 8)


def with_wings(fr, at=((0, 2), (0, 3), (1, 3), (0, 5), None)):
    """feathered wings on the back (the left), behind the body"""
    out = []
    for k, f in enumerate(fr):
        if at[k]:
            g = [['.'] * 16 for _ in range(16)]
            stamp(g, WINGS, *at[k])
            for y in range(16):
                for x in range(16):
                    if f[y][x] not in ('.',): g[y][x] = f[y][x] if not (f[y][x] == '#' and g[y][x] not in '.#') else g[y][x]
            f = g
        out.append(f)
    return out


WRAITH = frames('''
................ ................ ................ ................ ................
.....######..... ................ ......######.... ................ ................
....#MMMMmm#.... .....######..... .....#MMMMmm#... ................ ................
...#MMm####m#... ....#MMMMmm#.... ....#MMm####m#.. ................ ................
...#Mm#E#E#m#... ...#MMm####m#... ....#Mm#E#E#m#. .....######..... ................
...#Mm#####m#... ...#Mm#E#E#m#... ....#Mm#####m#. ....#MMMMmm#.... ................
..##CMmmmmmC##.. ...#Mm#####m#... ...##CMmmmmC###. ...#MMm####m#... ................
.#CCc#MMm#ccCC#. ..##CMmmmmmC##.. ..#CCc#MMm#cMMM# ...#Mm#E#E#m#... ................
.#Cc2#CCc#c2#M#. .#CCc#MMm#ccCC#. ..#Cc2#CCc#cc##M ..##CMmmmmmC##.. ................
.#Cc2#Ccc#c2#M#. .#Cc2#CCc#c2#M#. ..#Cc2#Ccc#c2#.# .#CCc#MMm#ccCC#. ................
..#Cc2#Cc2#c2#.. .#Cc2#Ccc#c2#M#. ..#Cc2#Cc2#c2#.. .#Cc2#CCc#c2MM#. ................
..#Cc2#Cc2#c22#. ..#Cc2#Cc2#c2#.. ...#Cc2#Cc2#c2#. #Cc2#Ccc#c22#M#. ................
..#c2#Cc22#c22#. ..#Cc2#Cc2#c22#. ...#c2#Cc22#c2#. #Cc2#Cc2#Cc22##. ....#########...
...#2#c2#2#2#2#. ..#c2#Cc22#c22#. ....#2#c2#2#2#. #c2#c2#Cc2#c22#. ..##CCccMm#c2##.
...#.#2#.#.#.#.. ...#2#c2#2#2#2#. ....#.#2#.#.#.. .#2#2#c2#2#2#2#. .#CCc22ccMm#c22#
.....#.#........ ...#.#2#.#.#.#.. ......#.#...... ..#.#.#.#.#.#.#. ..############..
''')


def build(base, head='helm', weapon='sword', shield=None):
    out = []
    for k, f in enumerate(base['frames']):
        f = [row[:] for row in f]
        sh = base['shield'][k]
        hb = base['head'][k]
        if head and hb:
            if k == 4:
                fh = [r[:] for r in FALLEN_HEAD]
                if head in ('crown', 'hair', 'halo'): fh = [[{'H': 'h'}.get(c, c) for c in r] for r in fh]
                if head == 'skull': fh = [[{'S': 'H', 's': 'h'}.get(c, c) for c in r] for r in fh]
                stamp(f, fh, hb[0], hb[1], keep_outline=True)
            else:
                stamp(f, HEADS[head], hb[0], hb[1], keep_outline=True)
        hand = base['hand'][k]
        if hand and weapon:
            w = WEAPONS[weapon]
            pose = base['pose'][k]
            art = w[pose] if pose in w else w[list(w)[0]]
            if weapon in FLIP: art = [r[::-1] for r in art]      # drawn for left-facing figures: blade / belly forward
            ax, ay = find(art, 'o')
            stamp(f, art, hand[0] - ax, hand[1] - ay)
            f[hand[1]][hand[0]] = 'o'
        if shield and sh:
            stamp(f, SHIELDS[shield], sh[0], sh[1])
        out.append(f)
    return out


# riders on the map and the hire screen (the combat scene shows the 24x24 frames of sprites3): a horse with its head
# up and forward, a rider with a face, the weapon in the front hand
RIDER = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
...........##... ...........##... ...........##... ...........##... ................
...#AAa#..#BBb#. ...#AAa#..#BBb#. ...#AAa#.o#BBb#. ...#AAa#..#BBb#. ................
..#AAaCc#o#MBBB# ..#AAaCc#o#MBBB# ..#AAaCc#a#MBBB# ..#AAaCc#.#MBBB# ................
..#Aa#Cc1##MBb## ..#Aa#Cc1##MBb## ..#Aa#Cc1##MBb## ..#Aa#Cc1#o#MBb# ................
..#a1#Cc2##MBb#. ..#a1#Cc2##MBb#. ..#a1#Cc2##MBb#. ..#a1#Cc2##MBb#. ................
..#XLLccX#MBbb#. ..#XLLccX#MBbb#. ..#XLLccX#MBbb#. ..#XLLccX#MBbb#. .........##.....
#MBBBLlBBBBBbb#. #MBBBLlBBBBBbb#. #MBBBLlBBBBBbb#. #MBBBLlBBBBBbb#. ..#####.#AAa#...
#M#BBLlbbbbBb4#. #M#BBLlbbbbBb4#. #M#BBLlbbbbBb4#. #M#BBLlbbbbBb4#. .#MBBBB#CCc1###.
.#.#bbbbbbbBb4#. .#.#bbbbbbbBb4#. .#.#bbbbbbbBb4#. .#.#bbbbbbbBb4#. #MBbbbbbbbbbBB#B
...#b4#..#b#4#.. ..#b#4#...#b4#.. .#b#..4#..#b#4#. ...#b4#..#b#4#.. .##############.
...#L#L#..#L#L#. .#L#.#L#..#L#L#. #L#...#L#.#L#L#. ...#L#L#..#L#L#. ................
'''), head=[(1, 0), (1, 0), (1, 0), (1, 0), (6, 9)],
    hand=[(9, 7), (9, 7), (9, 6), (10, 8), None],
    pose=['up', 'up', 'raise', 'low', None],
    shield=[(0, 7), (0, 7), (0, 7), (0, 7), None])
