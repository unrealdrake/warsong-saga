"""Check the Russian texts against the box limits without building the ROM: python tools/ru_check.py [--all]
dialog: 22x4 per box (T.boxes), narration 32x5, objective lines 28, title 34, epilogue body 24x6 / quote 21x2 (see ending.py)."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'saga'))
import text as T
import ru_font
EN = json.load(open(os.path.join(ROOT, 'saga', 'rutr', 'en_index.json'), encoding='utf-8'))
bad = 0
n = 0
for i, (en, kind) in enumerate(EN):
    keys = [k for k in T.TR if k == en or (isinstance(k, tuple) and k[1] == en)]
    for k in keys:
        ru = T.TR[k]
        n += 1
        try:
            if kind == 'dialog':
                T.boxes(ru)
                if T.hanging(ru): print(f'{i}: hanging last box: {ru}')
            elif kind == 'narration':
                T.wrap(ru, T.NAR_W, T.NAR_H, 'narration')
            elif kind == 'objective':
                if len(T.clean(ru)) > 28: raise ValueError('objective line %d > 28' % len(T.clean(ru)))
            elif kind == 'title':
                if len(T.clean(f'40. {ru.upper()}')) > 34: raise ValueError('title too long')
            elif kind == 'epilogue':
                if i == 18:
                    if len(T.clean(ru)) > 272: raise ValueError('monologue %d > 272' % len(T.clean(ru)))
                elif i == 17: T.wrap(ru, 20, 8, 'chaos')
                elif i in (1, 3, 5, 7, 9, 11, 13, 16): T.wrap(ru, 21, 2, 'quote')
                else: T.wrap(ru, 24, 6, 'epilogue')
            T.clean(ru)
            if any(c in ru for c in '`') : print(f'{i}: backtick in {ru}')
        except Exception as e:
            bad += 1
            print(f'{i}: {e}: {ru!r}')
print(f'{n} translations checked, {bad} errors')
