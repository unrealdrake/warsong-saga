"""Names of classes, characters, items and spells in Russian: a post-pass over the built ROM tables.
Each table holds 16-byte records (name padded with spaces + $FF); the English name is the key in ru_text.TR,
a name without a translation stays as it is. Widths: classes and characters 15, items 8, spells 12."""
import os, json
import text as T

CHAR_TABLE, N_CHARS = 0x2B33A, 79          # 16-byte records in the original ROM (not relocated)


def _table(r, addr, count, width, kind, seen):
    for k in range(count):
        a = addr + 16 * k
        raw = bytes(r.b[a:a + 16])
        en = raw.split(b'\xff')[0].decode('latin1').strip()
        if not en.strip('\x00'): continue
        seen.setdefault(en, kind)
        ru = T.TR.get(en)
        if ru is None:
            T.MISSING.add(en); continue
        s = T.clean(ru)
        if len(s) > width:
            raise ValueError(f'{kind} name {ru!r} longer than {width} ({en!r})')
        r.put(a, T.raw(s.ljust(width)) + b'\xff' + raw[width + 1:])


def apply(b):
    r = b.rom
    seen = {}
    _table(r, CHAR_TABLE, N_CHARS, 15, 'name:char', seen)
    _table(r, b.A_CLASS_NAMES, b.N_CLASS_NAMES, 15, 'name:class', seen)
    _table(r, b.A_ITEM_NAMES, b.N_ITEM_NAMES, 8, 'name:item', seen)
    _table(r, b.A_SPELL_NAMES, b.N_SPELL_NAMES, 12, 'name:spell', seen)
    for k, v in seen.items():
        T.SEEN.setdefault(k, v)
    if os.environ.get('SAGA_DUMP_NAMES'):
        json.dump(seen, open(os.environ['SAGA_DUMP_NAMES'], 'w'), ensure_ascii=False, indent=0)
