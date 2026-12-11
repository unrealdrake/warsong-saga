import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image
import giant7base
# Revenant 104 giant v7: turned 3/4 like the Hierophant. The far (left) shoulder is small, darker and tucked
# behind the chest; the chest shows a shaded side plane and a lit front plane with the seam and gem moved right;
# the helm shows its side (rivet, ear guard) and a face plane with the visor and red eye on the right;
# the near pauldron is the biggest shape, closer to the staff.
W, H = 48, 80
G = [list(r) for r in giant7base.S]
def over(x, y, rows):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ' ' and 0 <= x + i < W and 0 <= y + j < H: G[y + j][x + i] = c
# far pauldron: small, turned away (no white), partly behind the chest
over(9, 24, ['   kkkkkk  ',
             ' kkllllldkk',
             'kllllllldddk',
             'klllllllddk',
             'kdlllllddddk',
             'kyyyyyyybbk',
             ' kllllldddk',
             ' kddddddddk',
             '  kyyyyybk ',
             '   kkkkkk  '])
over(10, 21, [' l', 'ld', 'ldk'])
# chest: shaded side plane on the left, lit front plane, gem and seam on the right third, ribs as soft grey lines
over(17, 28, ['kyyyyyyyyyyyyyyk',
              'kddkllllllkrkddk',
              'kddklllllkrwrkdk',
              'kddkllllllkrkddk',
              'kddklllllllldddk',
              'kddkldddddllddk',
              'kddklllllllldddk',
              'kddklddddlllddk',
              'kddklllllllldddk',
              'kddkldddllllddk',
              'kddklllllllldddk',
              'kddkllllllllddk',
              ' kdklllllllldddk',
              ' kdkllllllllddk',
              ' kdklllllllldk',
              ' kdklllllllddk',
              ' kdklllllllddk'])
# helm: lit side plane, a white crest ridge on the edge, the face plane with the visor slit and the red eye
over(17, 8, ['   kkkkkkkkk     ',
             '  kwwwwwwwwwlkk  ',
             ' kwwlllllllwlddk ',
             'kwwllllllllwlldk ',
             'kwlllllllllwlldk ',
             'kwlllllllllwlldk ',
             'klllllllllllwldk ',
             'klllllllllllwddk ',
             'kyyyyyyyyyyyyybk ',
             'kllllllllllkllldk',
             'kllllllllllkkkkkk',
             'kdlllllllllkrwrrk',
             'kdllllllllllkkkkk',
             'kddlllllllllkdldk',
             ' kddllllllllkldk ',
             ' kddllllllllkdldk',
             '  kddlllllllkddk ',
             '   kkddddddddkk  '])
# near pauldron: the biggest shape, with two bone spikes
over(35, 17, ['  w ',
              ' wl ',
              ' wld',
              'kwld',
              'kwldk'])
over(24, 22, ['    kkkkkkkkk    ',
              '  kkwwwwwwlllkk  ',
              ' kwwwllllllllldk ',
              'kwwlllllllllllldk',
              'kwllllllllllllldk',
              'kllllllllllllldddk',
              'klllllllllllllddk',
              'kdllllllllllldddk',
              'kyyyyyyyyyyyyyybk',
              ' kwwlllllllllldddk',
              ' kdddddddddddddddk',
              '  kwllllllllllddk ',
              '  kddddddddddddk  ',
              '   kyyyyyyyyyybk  ',
              '    kkkkkkkkkkk   '])
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    im = Image.new('RGB', (W * Z + 40 + W * 2, H * Z + 20), (74, 110, 60))
    paste(im, f, 10, 10, Z); paste(im, f, W * Z + 30, 10, 2)
    im.save(ROOT + '/out/review/hero/giant7.png')
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant7_battle.png')
