"""Hand-drawn pixel art for the new classes (replaces the flat procedural figures of pixelart.py).

Figures are drawn by hand as 16x16 templates whose characters are *materials with a tone*, not colours:
    #  outline (black)            .  transparent       o  hand (skin, drawn after the weapon)
    A a 1   armour  light / mid / dark        C c 2   cloth (tabard, robe, cape)
    H h 3   head (helmet, hood, hair)          S s     skin light / shadow
    L l     boots / leather                     X x     accent (trim, emblem, crown, gem)
    B b 4   beast body (horse, fur, scales)    M m     mane / wing / belly
    W w     weapon blade light / dark           g       grip / shaft (wood)
    E       eye / glow
A class = base figure + head + weapon (+ shield) + colour ramps (indices of palette line 0, as the original
unit sprites use: the combat scene shows them in true colours, the map tints them per side).
Units face left. Frames: walk1, walk2, attack, guard, fallen (+ a 16x8 weapon tile for the combat scene).
"""
import pixelart

# palette line 0: 1 888 grey, 2 444 dark grey, 3 26a tan, 4 026 brown, 5 ec4 light blue, 6 c40 blue, 7 0ae orange,
# 8 00c red, 9 4a0 green, 10 060 dark green, 11 e0e magenta, 12 606 purple, 13 600 dark blue, 14 black, 15 white
RAMP = {
    'steel': (15, 1, 2), 'iron': (1, 2, 14), 'gold': (7, 3, 4), 'blue': (5, 6, 13), 'red': (7, 8, 4),
    'crimson': (8, 4, 14), 'purple': (11, 12, 13), 'violet': (12, 13, 14), 'green': (9, 10, 14),
    'white': (15, 1, 2), 'bone': (15, 3, 4), 'brown': (3, 4, 14), 'black': (2, 14, 14), 'navy': (6, 13, 14),
    'skin': (3, 4, 4), 'pale': (1, 2, 2), 'ghoul': (1, 10, 2), 'sky': (15, 5, 6), 'orange': (7, 4, 14),
    'grey': (1, 2, 14), 'wood': (3, 4, 14), 'darkwood': (4, 14, 14), 'fire': (7, 8, 8), 'ice': (15, 5, 5),
    'teal': (5, 10, 13), 'magenta': (11, 12, 12), 'yellow': (7, 7, 3), 'shadow': (2, 14, 14),
}


def P(s, w=16, h=16):
    rows = [r.strip() for r in s.strip('\n').split('\n')]
    while len(rows) > h and set(rows[0]) == {'.'}: rows.pop(0)
    assert len(rows) == h and all(len(r) == w for r in rows), (w, h, [len(r) for r in rows], s)
    return [list(r) for r in rows]


def frames(block, n=5, w=16, h=16):
    """parse n frames drawn side by side, separated by one space"""
    rows = [r.strip() for r in block.strip('\n').split('\n') if r.strip()]
    while len(rows) > h and set(rows[0]) <= {'.', ' '}: rows.pop(0)
    assert len(rows) == h, (len(rows), block[:80])
    segs = [(r.split() + ['.' * w] * n)[:n] for r in rows]
    out = []
    for k in range(n):
        f = [list(sg[k].ljust(w, '.')[:w]) for sg in segs]
        assert all(len(r) == w for r in f), (k, [len(r) for r in f], block[:60])
        out.append(f)
    return out


# ------------------------------------------------------------------ base figures
# head: top-left of the 10x7 head stamp per frame; hand: (x, y, pose) where the weapon is held
INF = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
..##AA#CCc#a##.. ..##AA#CCc#a##.. ...###AACcc##... ................ ................
.#AAAa#CCc#aA1#. .#AAAa#CCc#aA1#. ..#AAAAaCcc#a#.. ...###AACcc#.... ................
.#Aaa1#CXc#a11#. .#Aaa1#CXc#a11#. ..#Aaa1#CXc#a1#. ..#AAAa#CXc##... ................
.#a11#XXXx##o#.. .#a11#XXXx##o#.. ..#a11XXXx##1#.. .#Aaa1XXXx#a#... ................
..##LL#Ccc2##... ..##LL#Ccc2##... ...##LLCcc2##... .#a11#Ccc2#o#... ................
....#Aa##a1#.... ....#Aa##a1#.... ...#Aa###a1#.... ..###Aa#a1###... .....######.....
....#Aa##a1#.... ...#Aa#..#a1#... ..#Aa#..#a1#.... ...#Aa##a1Ll#... ..###AACcc2#####
...#LLl##Ll#.... ..#LL#....#Ll#.. .#LLl#..#Ll#.... ..#LLl####l##... .#AAa1CXc2#a1Ll#
...####.####.... ..####....####.. .####...####.... ..##########.... ..##XXXx####l##.
'''), head=[(3, 1), (3, 1), (4, 1), (2, 2), (0, 11)], hand=[(12, 10, 'up'), (12, 10, 'up'), (13, 9, 'raise'),
                                                           (12, 11, 'low'), None],
           shield=[(0, 7), (0, 7), (1, 7), (0, 8), None])

ROBE = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
...#CCC#Ccc2#... ...#CCC#Ccc2#... ...#CCCCcc2#.... ................ ................
..#CCcc#cXc2#o#. ..#CCcc#cXc2#o#. ..#CCcc#cXc#o#.. ................ ................
..#Ccc2#cXc22#.. ..#Ccc2#cXc22#.. ..#Ccc2#cXc22#.. ...#Css####o#... ................
..#CCcc#cXc2#... ..#CCcc#cXc2#... ..#CCcc#cXc2#... ..#CCcc#cXc2#... ................
..#CCcc2cXc2#... ..#CCcc2cXc22#.. ..#CCcc2cXc2#... .#CCcc2#cXc22#.. ................
..#CCcc2cXc22#.. .#CCcc2cXc222#.. .#CCcc2cXc22#... .#CCcc2cXc222#.. ................
.#CCcc22cXc222#. .#CCcc22cXc222#. .#CCcc22cXc22#.. #CCcc22cXc2222#. ....############
.#CCcc22cXc222#. #CCcc222cXc2222# #CCcc222cXc222#. #CCcc22cXc2222#. ...#CCcc2cXc22l#
.#XXXXxxxXxxxx#. #XXXXxxxxXxxxxx# #XXXXxxxxXxxxx#. #XXXXxxxXxxxxx#. ..#CCcc22cXxxxx#
..############.. ################ ###############. ###############. ..##############
'''), head=[(3, 2), (3, 2), (3, 2), (2, 4), (0, 11)], hand=[(13, 8, 'staff'), (13, 8, 'staff'), (12, 8, 'cast'),
                                                           (12, 9, 'staff'), None],
            shield=[None] * 5)

# ------------------------------------------------------------------ heads (10 x 7, facing left)
HEADS = {
    'helm': P('''
...#####..
..#HHHhh#.
.#HHHhhh3#
.#H###hh3#
.#HSo#hh3#
.##Hhhh33#
..#######.''', 10, 7),
    'sallet': P('''
..######..
.#HHHHhh#.
#HHHhhhh3#
#H###hhh3#
##SS#hhh3#
.#Ss#hh33#
..#######.''', 10, 7),
    'crown': P('''
..X.X.X...
..#XXXx#..
.#hhhhhh#.
.#SShhh3#.
.#S#Shh3#.
.##Ss#33#.
..#ss###..''', 10, 7),
    'hair': P('''
...####...
..#hhhh#..
.#hhhhhh#.
.#SShhh3#.
.#S#Shh3#.
.##Ss#33#.
..#ss###..''', 10, 7),
    'hood': P('''
...#####..
..#HHHhh#.
.#HHhhhh3#
.#H#SS#h3#
.#H#E#Sh3#
.#HH#ss33#
..#######.''', 10, 7),
    'horns': P('''
#X......X.
#XX####XX#
.#HHHhhh#.
.#H###h3#.
.#HSo#h3#.
.##Hhh33#.
..######..''', 10, 7),
    'halo': P('''
..XXXXx...
.x#####x..
.#hhhhhh#.
.#SShhh3#.
.#S#Shh3#.
.##Ss#33#.
..#ss###..''', 10, 7),
    'skull': P('''
...#####..
..#HHHhh#.
.#HHhhhh3#
.#E##Hh3#.
.#HH#hh3#.
.##H#H#3#.
..######..''', 10, 7),
    'mask': P('''
...#####..
..#HHHhh#.
.#HXXXhh3#
.#X#XXhh3#
.#XXXxhh3#
.#HXx#h33#
..#######.''', 10, 7),
    'feather': P('''
.......Xx.
..####Xx#.
.#HHHHhx#.
#HHH#hhh3#
#H#So#hh3#
##HHhhh33#
.#######..''', 10, 7),
}

# ------------------------------------------------------------------ weapons: 'o' marks the hand
WEAPONS = {
    'sword': {'up': P('''
...#.
..#W#
..#w#
..#W#
..#w#
.#xXx
..#o#''', 5, 7), 'raise': P('''
....##
...#W#
..#Ww#
.#Ww#.
#xX#..
.#o#..''', 6, 6), 'low': P('''
.#o#
#xXx
.#W#
.#w#
..#.''', 4, 5)},
    'greatsword': {'up': P('''
..#..
.#W#.
.#Ww#
.#Ww#
.#Ww#
.#Ww#
#xXXx
.#g#.
.#o#.''', 5, 9), 'raise': P('''
.....##
....#W#
...#Ww#
..#Ww#.
.#Ww#..
#xX#...
.#o#...''', 7, 7), 'low': P('''
.#o#
#xXx
.#W#
.#W#
.#w#
..#.''', 4, 6)},
    'spear': {'up': P('''
..#
.#W
#Ww
.#g
.#g
.#g
.#g
.#g
.#o''', 3, 9), 'raise': P('''
...##
..#W#
..#w#
..#g.
..#g.
..#g.
..#o.''', 5, 7), 'low': P('''
#o#
#g#
#g#
#g#''', 3, 4)},
    'pike': {'up': P('''
..#
.#W
#Ww
.#w
.#g
.#g
.#g
.#g
.#g
.#g
.#o''', 3, 11), 'raise': P('''
...##
..#W#
..#w#
..#w.
..#g.
..#g.
..#g.
..#g.
..#g.
..#o.''', 5, 10), 'low': P('''
#o#
#g#
#g#
#g#
#g#''', 3, 5)},       # UI-07: the Pikeman's weapon, longer than the spear
    'axe': {'up': P('''
.###.
#WWw#
#Ww##
#w#g#
.##g#
...g#
...o#''', 5, 7), 'raise': P('''
.###..
#WWw#.
#Ww#g#
.##.g#
....o#''', 6, 5), 'low': P('''
#o#.
#g##
#gWw
.#w#''', 4, 4)},
    'staff': {'staff': P('''
.###.
#XEx#
.#X#.
.#g#.
.#g#.
.#g#.
.#o#.''', 5, 7), 'cast': P('''
.###.
#XEx#
.#X#.
.#g#.
.#o#.''', 5, 5)},
    'orb': {'staff': P('''
.###.
#XEX#
#EXx#
.###.
.#o#.''', 5, 5), 'cast': P('''
.###.
#XEX#
#EXx#
.###.
.#o#.''', 5, 5)},
    'harp': {'staff': P('''
.###.
#X..#
#X.X#
#XX.#
.#o#.''', 5, 5), 'cast': P('''
.###.
#X..#
#X.X#
#XX.#
.#o#.''', 5, 5)},
    'scythe': {'staff': P('''
####.
WWWw#
#..#g
...#g
...#g
...#g
...#o''', 5, 7), 'cast': P('''
####.
WWWw#
#..#g
...#o''', 5, 4)},
    'bow': {'up': P('''
.#.
#g#
#.g
#.#
#.g
#g#
#o#''', 3, 7), 'raise': P('''
.##..
#g.#.
#..g#
#WWo#
#..g#
#g.#.
.##..''', 5, 7), 'low': P('''
#o#
#.g
#g#''', 3, 3)},
    'crossbow': {'up': P('''
.#.
#g#
#g#
#o#''', 3, 4), 'raise': P('''
..#.
.#g#
#Wgo
.#g#
..#.''', 4, 5), 'low': P('''
#o#
#g#''', 3, 2)},
}
SHIELDS = {
    'kite': P('''
.####.
#XXXx#
#XAAx#
#XAax#
#XXXx#
.#Xx#.
..##..''', 6, 7),
    'round': P('''
.####.
#AXXa#
#XAAx#
#XAax#
#AXxa#
.####.''', 6, 6),
    'tower': P('''
#####.
#AAa1#
#AXX1#
#AXx1#
#AaX1#
#Aa11#
#####.''', 6, 7),
}


def stamp(dst, src, x0, y0, keep_outline=False):
    for y, row in enumerate(src):
        for x, ch in enumerate(row):
            X, Y = x0 + x, y0 + y
            if ch != '.' and 0 <= X < 16 and 0 <= Y < 16:
                if keep_outline and ch == '#' and dst[Y][X] not in ('.', '#'):
                    continue
                dst[Y][X] = ch


FALLEN_HEAD = P('''
.####.
#HHhh#
#SHh3#
#s#h3#
.####.''', 6, 5)


def find(src, ch):
    for y, row in enumerate(src):
        for x, c in enumerate(row):
            if c == ch: return x, y
    return None


def build(base, head='helm', weapon='sword', shield=None, face_right=False):
    out = []
    for k, f in enumerate(base['frames']):
        f = [row[:] for row in f]
        hb = base['head'][k]
        if head and hb:
            if k == 4:
                fh = [r[:] for r in FALLEN_HEAD]
                if head in ('crown', 'hair', 'halo'): fh = [[{'H': 'h', 'S': 'S'}.get(c, c) for c in r] for r in fh]
                if head in ('skull',): fh = [[{'S': 'H', 's': '#'}.get(c, c) for c in r] for r in fh]
                stamp(f, fh, hb[0], hb[1], keep_outline=True)
            else:
                art = HEADS[head]
                if face_right: art = [r[::-1] for r in art]
                stamp(f, art, hb[0], hb[1] - 1, keep_outline=True)
        hand = base['hand'][k]
        if hand and weapon:
            w = WEAPONS[weapon]
            pose = hand[2] if hand[2] in w else list(w)[0]
            art = w[pose]
            ax, ay = find(art, 'o')
            stamp(f, art, hand[0] - ax, hand[1] - ay)
        sh = base['shield'][k]
        if shield and sh:
            stamp(f, SHIELDS[shield], sh[0], sh[1])
        out.append(f)
    return out


# ------------------------------------------------------------------ colouring
TONE = {'A': ('armor', 0), 'a': ('armor', 1), '1': ('armor', 2), 'C': ('cloth', 0), 'c': ('cloth', 1), '2': ('cloth', 2),
        'H': ('head', 0), 'h': ('head', 1), '3': ('head', 2), 'S': ('skin', 0), 's': ('skin', 1), 'o': ('skin', 0),
        'L': ('boots', 0), 'l': ('boots', 1), 'X': ('accent', 0), 'x': ('accent', 1),
        'B': ('beast', 0), 'b': ('beast', 1), '4': ('beast', 2), 'M': ('mane', 0), 'm': ('mane', 1),
        'W': ('blade', 0), 'w': ('blade', 1), 'g': ('grip', 0), 'E': ('eye', 0)}
DEFAULT = dict(armor='steel', cloth='blue', head='steel', skin='skin', boots='brown', accent='gold', beast='brown',
               mane='black', blade='steel', grip='wood', eye='red')


def colour(rows, look):
    m = dict(DEFAULT, **look)
    out = []
    for r in rows:
        line = []
        for ch in r:
            if ch == '.': line.append(0)
            elif ch == '#': line.append(14)
            else:
                mat, t = TONE[ch]
                line.append(RAMP[m[mat]][t])
        out.append(line)
    return out


def preview(items, path, Z=6):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (5 * 17 * Z + 60, len(items) * 17 * Z + 10), (90, 110, 70))
    d = ImageDraw.Draw(im)
    for r, (name, fr, look) in enumerate(items):
        d.text((2, r * 17 * Z + 2), str(name), fill=(255, 255, 0))
        for f, rows in enumerate(fr):
            px = colour(rows, look)
            for y in range(16):
                for x in range(16):
                    if px[y][x]:
                        X0, Y0 = 50 + f * 17 * Z + x * Z, r * 17 * Z + y * Z
                        d.rectangle([X0, Y0, X0 + Z - 1, Y0 + Z - 1], fill=pixelart.RGB0[px[y][x]])
    im.save(path)


if __name__ == '__main__':
    import os
    from sprites2_more import RIDER, WOLF, WYRM, SERPENT, WRAITH, GHOUL
    items = [('rider', build(RIDER, 'helm', 'spear'), dict(cloth='red', beast='white', armor='steel')),
             ('wolf', build(WOLF, None, None), dict(beast='grey', mane='white', eye='red')),
             ('wyrm', build(WYRM, None, None), dict(beast='red', mane='orange', eye='yellow')),
             ('serp', build(SERPENT, None, None), dict(beast='teal', mane='sky', cloth='blue', eye='red')),
             ('wraith', build(WRAITH, None, None), dict(cloth='sky', mane='white', eye='red')),
             ('ghoul', build(GHOUL, None, None), dict(skin='ghoul', cloth='violet', boots='black', blade='bone', eye='red')),
             ('helm', build(INF, 'helm', 'sword', 'kite'), dict()),
             ('crown', build(INF, 'crown', 'greatsword'), dict(armor='gold', cloth='red', head='brown', accent='gold')),
             ('horns', build(INF, 'horns', 'axe', 'round'), dict(armor='iron', cloth='crimson', head='iron', accent='bone')),
             ('hood', build(ROBE, 'hood', 'staff'), dict(cloth='purple', head='purple', accent='gold', eye='yellow')),
             ('halo', build(ROBE, 'halo', 'harp'), dict(cloth='white', head='gold', accent='gold')),
             ('skull', build(ROBE, 'skull', 'scythe'), dict(cloth='black', head='bone', accent='violet', eye='red'))]
    preview(items, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'sprites2.png'))
