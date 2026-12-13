"""Revenant 104 (v13, crowned): the 16x16 map frames walk1/walk2 - draft. As the giant in combat (mirrored):
staff with the skull on the left, flame in the raised hand on the right, horned helmet with the gold crown."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid, paste, M

BODY = [
    'www.w.k.k.w.p...',   # skull top, horn tips, crown prongs, flame tip
    'rwrkwykykywkpmp.',   # skull eyes, horns, crown prongs, flame
    'wkwkwyyyybwkmwm.',   # skull jaw, horns, crown band, flame core
    '.lk.klddddnk.km.',   # staff, helmet, flame base
    '.lk.kdrnrnk.kcuk',   # visor: red eyes either side of the nose guard; raised fist
    '.lk.kddnnnk..kd.',   # helmet chin; raised forearm
    '.lkkllkknnkkllkd',   # pauldrons (lit tops), gorget, arm
    '.lkldddklkdddldk',   # pauldron bodies, chest ridge
    'kcukuuukldkuuuk.',   # staff gauntlet, pauldron rims (blue, only here and nowhere else)
    'kunkdnkdlnknddk.',   # gauntlet, staff arm, breastplate, cloak under the far pauldron
    '.lknrkdldnkrnnk.',   # cloak (red lining inside), breastplate
    '.lknrkbyybkrnnk.',   # belt with gold buckle
    '.lknrkryrrkrnnk.',   # tabard: gold edge on the lit side
    '.lkdnkryrrknndk.',
    '.lkdnkryrrkndnk.',
    '.lkndkdkkdkdnnk.',   # boots under the tabard, cloak hem
]
W1 = BODY
W2 = BODY[:14] + ['.lkdnkdkkdknndk.', '.lkndk.kd.kdnnk.']   # the right boot lifted
SMALL = [grid(f, 16) for f in (W1, W2)]
# the 16x16 combat frames and the projectile stay what the class had (the giant fights with its own handler,
# saga/giant104.py); frozen from sprites2_classes before 104 joined hero_art.json
import json as _json
_REST = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giant13_map_rest.json')))
BATTLE, PROJ = _REST['battle'], _REST['proj']

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'spr'))
    import orig
    Z = 10
    refs = [orig.frames(orig.tiles(c))[0] for c in (37, 8, 54)]
    import json
    ha = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'saga', 'hero_art.json')))
    refs += [ha['92']['small'][0], ha['101']['small'][0]]
    im = Image.new('RGB', (2 * (16 * Z + 10) + 10, 16 * Z + 20 + 16 * 3 + 20), (60, 110, 60))
    for i, f in enumerate(SMALL): paste(im, f, 10 + i * (16 * Z + 10), 10, Z)
    for i, f in enumerate(SMALL + refs): paste(im, f, 10 + i * (16 * 3 + 8), 16 * Z + 25, 3)
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giant13_map.png'))
