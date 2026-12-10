"""Beasts at 16x16, round 14 (2026-12-09)."""
B = {}
# Moon Lord (approved style B): white wolf leaping, blue moon marks
B[123] = '''
.........k.k....
........kwkwk...
.......kwwwwlk..
.......kwwukwwk.
......kwwwwwwwwk
......kwwwwkwkwk
.....kuwwwkkrrk.
....kuuwwwkwkwk.
...kuuwwwwwkkk..
k.kuwwwwlwwwk...
lkkwwwwwlllwwk..
.kwwwwllkklkwwk.
..kwwllk..k.kwlk
..kwlkwk.....kk.
.kwlk.kwk.......
.kkkk.kkkk......
'''
# Dire Wolf: dark grey, head low and forward, hackles up, crouched to spring
B[124] = '''
................
................
...........k.k..
..........kdkdk.
..k.k.k..kddddk.
.kdkdkdkkdddrdk.
.kddddddkddddddk
kddddddddddkkkkk
kdlddddddddkwkw.
kdlddddddddkrrrk
kdllddddddkkwkwk
.kdlkkkdddlk.kk.
..kdlk.kddlk....
..kdlk..kdlk....
.kdlk....kdlk...
.kkkk....kkkk...
'''
# Dragon Lord: red dragon rearing, wings raised, jaws open with full teeth, claws
B[99] = '''
kk..............
krkk........kk..
kbrbkk.....kyrk.
kbbrrbkk..krrrrk
.kbbbrrbkkrryrrk
.krbbbrrbkrrrrrk
..krkbbrrkrkwkwk
..krkrbbrrrk....
...krkrbrrkkwkwk
....kkrryrkkkkk.
...krrryyrrk....
..krrryyyrkrk...
.krrkryyrrkrrbk.
krkkrrrrrrk.....
kk.krrkkkrrk....
..krrrbk.krrrbk.
'''
# Ash Wyrm: grey wyvern, one great ribbed wing raised, two legs, long jaw, ember cracks and eye
B[108] = '''
kk..............
kdkk............
kldlkk..........
kllddlkk........
.klllddlkk...kk.
.kdlllddlk..kdlk
..kdkllddk.kdddk
..kdkdlldkkddrdk
...kdkdldkdddddd
....kkdddddkkwkw
...kdddrddddk...
..kdddrrdddk....
.kddkdrddddk....
kddk.kddkddk....
kdk..kdk.kdk....
kk..kkkk.kkkk...
'''
# Tide Lord: sea serpent rearing out of the water, finned crest, open jaws, thick scaled body
B[98] = '''
.........k.k.k..
........kukukuk.
.......kvvvvvvvk
......kvvvwkvvvk
.....kuvvvvvvvvk
.....kuvvkwkwkwk
....kuvvk.......
....kuvvkkwkwkk.
....kuvvlkkkkk..
.....kuvvlk.....
......kuvvlk....
..kkk..kuvvlk...
.kuvvk..kuvvlk..
kuvvvvkkkuvvvlk.
kuvvllvvvvvvllk.
.kkkkkkkkkkkkkk.
'''
# Serpent: cobra, hood spread with eye marks, fangs, thick coils filling the ground
B[121] = '''
.......kkkkk....
......kGgggyk...
.....kGGggggGkk.
.....kGGgkwkwk.r
....kGGGgk....r.
...kGyGGgk......
..kGyyGGgk......
..kGyyGGgk......
...kGyGGgk......
....kGGgk.......
.....kGgk.......
..kkkkGggkkkk...
.kGGgggGGgggGk..
kGgyyyyGGgyyyGk.
kGGGgggGGGgggGGk
.kkkkkkkkkkkkkk.
'''

# round 15: Tide Lord / Dragon Lord are riders (orig 22/23), Moon Lord an upright werewolf (orig 49)
R = {}
R[98] = '''
kwk..kk...k.k.k.
.l..kllk.kukukuk
.l.kllllkkvvvvvk
.l.kllsskvvvwkvk
.lk.kssk.kvvvvvk
ksk.kvvk.kvkwkwk
.lkkvvvvkkvk....
.lkvvyvvkuvkwkwk
.lkvvvvvkuvvkkk.
.l.kbbbbkuvvk...
.l.kuvvvvvvlk...
.lkuvvvvvvvvlk..
.kuvvlkkuvvvvlk.
kuvvlk..kkuvvvlk
kuvvvlkkkuvvvvlk
.kkkkkkkkkkkkkk.
'''
D = B[99].strip('\n').split('\n')
RID = ['wk.kkk..', 'lkkyyyk.', 'l.kyysk.', 'l..kssk.', 'lkkyyyyk', 'kyykyyk.', 'lkyyyyk.', 'l.kbbk..', 'l.kbk...']
out = [list(r) for r in D]
for y, r in enumerate(RID):
    for x, c in enumerate(r):
        if c != '.': out[y][1 + x] = c
R[99] = '\n' + '\n'.join(''.join(r) for r in out) + '\n'
R[123] = '''
.......k.k......
......kwkwk.....
.....kwwwwwk....
.....kwwukwwk...
....kuwwwwwwwk..
...kuwwwwkwkwk..
..kuuwwwkkrrk...
.kuuwwwwwkwkk.k.
kuwwlwwwwwkkwkwk
kwwlwwwwlwwwwkk.
kwlkwwwwlkkkk...
kwk.kwwlwwk.....
.k..kwwk.kwk....
...kwwk..kwwk...
..kwlk....kwlk..
.kkkkk...kkkkk..
'''
B.update(R)

# round 16: riders reuse the approved mounted knight (Tide Lord trident on serpent, Dragon Lord lance on dragon); Serpent is a naga warrior
B[98] = '''
w.w........k.k..
kwk.......kukuk.
kwkuu.kkk.kvvvvk
klkuuklllkvvwkvk
klk..klkkkvvvvvk
klk.kkksskvkwkwk
kskkvvkllkvk....
klkkvuvllkvkwkwk
klkdkkkvvkvvkkk.
klkkvvkvvkuvvk..
klkvvvkvkkuvvk..
..kkkuvvvvvvlk..
.kuvvvvvllvvvlk.
kuvvlkkkkkuvvvlk
kuvvvlkkkuvvvvlk
.kkkkkkkkkkkkkk.
'''
B[99] = '''
.k.k..k.........
kwkrk.kr........
kwkyy.kkk..k.k..
kwkyykwww.kykyk.
kwk..kwkkkrrrrk.
kwk.kkksskrryrrk
kskkllkwwkrrrrrk
kwkklylwwkrrwkwk
kwkrkkkllkkrrrrk
kwkkllkllrkkkkk.
kwklllklkrrk....
..krrryyyrkrk...
.krrkryyrrkrrbk.
krkkrrrrrrk.....
kk.krrkkkrrk....
..krrrbk.krrrbk.
'''
B[121] = '''
...k.k..........
..kgkgkkk.....kk
..kggggggk...kwk
...kgGgrggk..kwk
...kGggggggk.kwk
....kGGkkkk.kwk.
..kkmmkgGkkmkwk.
.kgmmmkyyGkmkwk.
.kgkmkgyyGkkyk..
.kgk.kGyyGkgk...
.kgk.kGssGkk....
..k..kGsssGk....
..kkkkGGssGGkk..
.kGGGGkkGsssGGk.
kGggssGGGGGsssGk
.kkkkkkkkkkkkkk.
'''
