"""Let the game's own AI play the player's side (player groups flagged as computer-controlled allies)."""
import sys, os
sys.path.insert(0, 'saga')
from harness import Harness


def all_units(h):
    ram = h.ram(); r = []
    for k in range(256):
        p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
        if p: r.append(dict(k=k, g=k // 16, cls=ram[p], char=ram[p + 1], fl=ram[p + 2], hp=ram[p + 3], x=ram[p + 0xB], y=ram[p + 0xC], p=p))
    return r


def take_over(h):
    for u in all_units(h):
        if u['g'] < 8 and not u['fl'] & 0x80:
            h.r.pokew(0xFF5E7C + 2 * u['g'], 1)        # the side of an AI ally (3 = monsters, hostile to all)
            h.r.poke(0xFF0000 + u['p'] + 2, bytes([u['fl'] | 0x80]))


if __name__ == '__main__':
    rom, n = sys.argv[1], int(sys.argv[2])
    h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
    before = {(u['g'], u['k']): (u['x'], u['y']) for u in all_units(h) if u['g'] < 8}
    take_over(h)
    for t in range(3):
        ok = h.end_phase()
        after = {(u['g'], u['k']): (u['x'], u['y']) for u in all_units(h) if u['g'] < 8}
        moved = sum(1 for k in before if k in after and after[k] != before[k])
        print('turn', h.turn(), 'ok', ok, 'player units moved', moved, 'of', len(before), 'scen', h.scenario())
        before = after
        take_over(h)
