"""python -m sdd.build [out.gen] - build the ROM from the original and the specs."""
import os, sys
from . import core

from . import classes, characters, fixes, items, magic, balance, russian, combat, campaign, ai
MODULES = [classes, characters, fixes, items, magic, balance, russian, combat, campaign, ai]   # milestone modules, applied in order: each has apply(build)


def build(modules=None):
    b = core.Build()
    for m in (MODULES if modules is None else modules):
        m.apply(b)
    return b


def main(argv):
    out = argv[1] if len(argv) > 1 else os.path.join(core.ROOT, 'out', 'sdd', 'Warsong Saga SDD.gen')
    b = build()
    rom = b.finish()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(rom)
    print(f'{out}: {len(rom) >> 10} KB, {len(b.patches)} patches, extension ${b.ptr:X}')


if __name__ == '__main__':
    main(sys.argv)
