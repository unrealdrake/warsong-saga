"""Translation worksheet: python tools/ru_sheet.py FROM TO [spk.json]  - English texts with speaker names.
   python tools/ru_sheet.py --todo   - how many texts of every kind are still untranslated"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'saga'))
EN = json.load(open(os.path.join(ROOT, 'saga', 'rutr', 'en_index.json'), encoding='utf-8'))
SPK = json.load(open(os.path.join(ROOT, 'out', 'ru', 'spk.json'), encoding='utf-8')) if os.path.exists(os.path.join(ROOT, 'out', 'ru', 'spk.json')) else {}
rom = open(os.path.join(ROOT, 'rom', 'Warsong (USA).gen'), 'rb').read()
NAMES = {c: rom[0x2B33A + 16 * c:0x2B33A + 16 * c + 15].decode('latin1').strip() for c in range(79)}
NAMES.update({10: 'Odren', 23: 'PaleKing', 24: 'Vesna', 28: 'MaskedHerald', 29: 'Vorn', 33: 'Hadrian', 34: 'AbbotCrane', 35: 'Kord',
              36: 'Seraphine', 38: 'HollowGuard', 44: 'BoneCaptain', 45: 'GraveKnight', 46: 'AshWyrm', 49: 'Leviathan', 52: 'DreadKnight',
              60: 'Lich', 58: 'Oswin', 59: 'Kestrel'})


def spk(c):
    if c < 16: return 'grp%d' % c
    if 0x50 <= c < 0xA0: return NAMES.get(c - 0x50, 'ch%d' % (c - 0x50))
    if 0x100 <= c < 0x150: return NAMES.get(c - 0x100, 'ch%d' % (c - 0x100)) + '*'
    if 0x150 <= c < 0x1A0: return NAMES.get(c - 0x150, 'ch%d' % (c - 0x150)) + '**'
    if c == 0x1F4: return 'cur'
    if c & 0x2000: return 'E%d' % (c & 0xFF)
    return hex(c)


def done():
    import ru_text
    return ru_text.TR


if __name__ == '__main__':
    if sys.argv[1] == '--todo':
        tr = done(); import collections
        c = collections.Counter(); t = collections.Counter()
        for en, kind in EN:
            t[kind] += 1
            if en not in tr: c[kind] += 1
        print({k: f'{c[k]}/{t[k]}' for k in t})
    else:
        a, b = int(sys.argv[1]), int(sys.argv[2])
        tr = done()
        for i in range(a, min(b, len(EN))):
            en, kind = EN[i]
            sp = ','.join(spk(c) for c in SPK.get(en, [])) if kind == 'dialog' else kind
            mark = '*' if en in tr else ' '
            print(f'{i}{mark}[{sp}] {en}')
