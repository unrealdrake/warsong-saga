import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image
import giant5
# Revenant 104 giant v6: v5 grid + hand-drawn overlays (helm, pauldrons with lames and spikes, breastplate),
# fewer black lines: plates are separated by light/dark steps, black only at part edges.
W, H = 48, 80
G = [list(r) for r in giant5.S]
def over(x, y, rows):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ' ' and 0 <= x + i < W and 0 <= y + j < H: G[y + j][x + i] = c
# breastplate (behind the pauldrons): dark steel, gold neck rim, red gem, ribs
over(17, 27, ['kyyyyyyyyyyyyyyk',
              'kldddddkrkddddddk',
              'klddddkrwrkdddddk',
              'klddddddkrkddddk',
              'kldkddddkddddkdk',
              'klddkdddkdddkddk',
              'kldddddkkkdddddk',
              'kldkddddkddddkdk',
              'klddkdddkdddkddk',
              'kldddddkkkdddddk',
              'kldkddddkddddkdk',
              'klddkdddkdddkddk',
              ' kldddddkddddddk',
              ' kldddddkdddddk',
              ' kldddddkdddddk',
              ' kldddddkdddddk',
              ' kldddddkdddddk'])
# back pauldron
over(7, 23, ['    kkkkkkk    ',
             '  kkwwwwlllkk  ',
             ' kwwwllllllldk ',
             'kwwlllllllllldk',
             'kwllllllllllldk',
             'klllllllllllddk',
             'kdllllllllldddk',
             'kyyyyyyyyyyybbk',
             ' kwwlllllllddk ',
             ' kdddddddddddk ',
             '  kwlllllllddk ',
             '  kddddddddddk ',
             '   kyyyyyyybk  ',
             '    kkkkkkkk   '])
# helm (between the pauldrons)
over(17, 8, ['  kkkkkkkkkk   ',
             ' kwwwwwwlllldk ',
             'kwwlllllwllllddk',
             'kwllllllwlllllddk',
             'kwllllllwllllldk',
             'klllllllwllllldk',
             'klllllllllllldk',
             'klllllllllllddk',
             'kyyyyyyyyyyyybk',
             'kllllkkkkkkkkkk',
             'klwllkkkkkkrrwk',
             'kldllkkkkkkkrkk',
             'kdlllldlllllddk',
             'kdlllldlkkdkddk',
             ' kdllldlllllddk',
             ' kdlllldkdkdddk',
             '  kdllldlllddk ',
             '   kkdddddddk  '])
# front pauldron with two bone spikes
over(28, 18, ['  w     w ',
              ' wl     lw',
              ' wld   dlw',
              'kwldk kdlk'])
over(24, 22, ['    kkkkkkkk    ',
              '  kkwwwwwlllkk   ',
              ' kwwwlllllllldk  ',
              'kwwllllllllllldk ',
              'kwlllllllllllldk ',
              'klllllllllllldddk',
              'klllllllllllldddk',
              'kdlllllllllldddk ',
              'kyyyyyyyyyyyyybk ',
              ' kwwllllllllldddk',
              ' kddddddddddddddk',
              '  kwlllllllllddk ',
              '  kdddddddddddk  ',
              '   kyyyyyyyyybk  ',
              '    kkkkkkkkkk   '])
# spike on the back pauldron
over(10, 20, [' w', 'wl', 'wld'])
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    im = Image.new('RGB', (W * Z + 40 + W * 2, H * Z + 20), (74, 110, 60))
    paste(im, f, 10, 10, Z); paste(im, f, W * Z + 30, 10, 2)
    im.save(ROOT + '/out/review/hero/giant6.png')
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant6_battle.png')
