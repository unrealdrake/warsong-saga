import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image
import giant7base
# Revenant 104 giant v8 (giant8.py; was v7): turned 3/4 like the Hierophant. The far (left) shoulder is small, darker and tucked
# behind the chest; the chest shows a shaded side plane and a lit front plane with the seam and gem moved right;
# the helm shows its side (rivet, ear guard) and a face plane with the visor and red eye on the right;
# the near pauldron is the biggest shape, closer to the staff.
W, H = 48, 80
G = [list(r) for r in giant7base.S]
OVER = set()      # pixels drawn by the hand overlays (helm, chest, pauldrons, spikes)
def over(x, y, rows):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ' ' and 0 <= x + i < W and 0 <= y + j < H: G[y + j][x + i] = c; OVER.add((x + i, y + j))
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
# chest: narrow side plane on the left, wide lit front plane facing us, the red gem below the pauldrons, soft ribs
over(17, 28, ['kyyyyyyyyyyyyyyk',
              'kdklllllllllllddk',
              'kdklllllllllllddk',
              'kdklllllllllllddk',
              'kdklllllllllllddk',
              'kdklddddlddddldk',
              'kdklllllllllllddk',
              'kdkllddddlddddlk',
              'kdklllllllllllddk',
              'kdkllllkkklllldk',
              'kdklllkrwrkllldk',
              'kdkllllkrklllldk',
              ' kklllllllllllddk',
              ' kkllllllllllldk',
              ' kklllllllllldk',
              ' kkllllllllllddk',
              ' kklllllllllldk'])
# helm turned toward us: a narrow side plane, a wide face with the crest on its centre line,
# a visor slit with both eyes glowing (the far one smaller), a T-slit and breathing holes below
over(17, 8, ['   kkkkkkkkkk    ',
             '  kwwwwwwwwwwkk  ',
             ' kwwlllllwlllldk ',
             'kwwllllllwlllldk ',
             'kwlllllllwlllldk ',
             'kwlllllllwllllddk',
             'kllllllllwllllddk',
             'klllllllllwlllddk',
             'kyyyyyyyyyyyyyybk',
             'kllllklllllllllkk',
             'kllllkkkkkkkkkkkk',
             'kdlllkkrrkkkkrwrk',
             'kdlllkkkkkkkkkkkk',
             'kddllkllllkllllk ',
             ' kdllklldlkldldk ',
             ' kddlkdkdlkdkdlk ',
             '  kddklllkklllk  ',
             '   kkddddddddk   '])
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
    im.save(ROOT + '/out/review/hero/giant8.png')
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant8_battle.png')
