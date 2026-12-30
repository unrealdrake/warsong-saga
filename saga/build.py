"""Build "Warsong Saga" (40 scenarios) from the original Warsong (USA) ROM.

    python saga/build.py [rom/Warsong (USA).gen] [out/Warsong Saga.gen]
"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from romlib import Rom
from events import EventBuilder
import text as T

NSCEN = 40
ORIG_N = 20

# per-scenario tables of the original game: (name, address, entry size, code sites holding the address)
TABLES = {
    'map':      (0x23E96, 4, [0x8C30]),
    'tileset':  (0x23EE6, 2, [0x8C58]),
    'cfg288':   (0x00288, 2, [0x77C0]),
    'music':    (0x2F330, 4, [0xCD88]),
    'deployP':  (0x312A2, 4, [0x1104E]),
    'deployN':  (0x3127A, 2, [0x11054]),
    'maxdep':   (0x31ACC, 1, [0x11910, 0x12E72, 0x1319E, 0x18F06]),
    'enemyP':   (0x31BF2, 4, [0x14768, 0x18F6E, 0x198C6]),
    'enemyN':   (0x31C42, 2, [0x1476E, 0x14AAC, 0x18F74, 0x198CC]),
    'allyP':    (0x32D86, 4, [0x148A2, 0x14CB2, 0x1985E]),
    'allyN':    (0x32DD6, 2, [0x148A8, 0x14CB8, 0x19864]),
    'pos2p':    (0x32FA2, 4, [0x14DEA]),
    'events':   (0x33198, 4, [0x33156]),
    'objective': (0x3A956, 4, [0x10CBE, 0x18E62]),
    'title':    (0x39C48, 4, [0x18E20]),
    'narration': (0x39EFA, 4, [0x18E4A]),
    'ai16':     (0x3ADAE, 16, [0x1A3E0]),
    'waypts':   (0x3AEEE, 4, [0x1A9AA]),
    'aimode':   (0x3AF7A, 4, [0x1BAD6]),
}
# indexed by (scenario-1): reward shown after a victory / hero joining at the start
TABLES_M1 = {
    'money':    (0x39AD2, 2, [0x191F8, 0x1963C]),
    'join':     (0x39A82, 4, [0x19716]),
}
REINF = (0x32A3E, 0x32A8E, 13, [0x14456], [0x1445C])


def rd_table(rom, addr, size, n):
    return [bytes(rom.orig[addr + size * i: addr + size * (i + 1)]) for i in range(n)]


class Builder:
    def __init__(self, src):
        self.rom = Rom(open(src, 'rb').read())
        self.ev = EventBuilder(self.rom)
        self.SCEN_INFO = []
        r = self.rom
        # current per-scenario table contents (bytes per entry), extended to 40 later
        self.t = {k: rd_table(r, a, s, ORIG_N) for k, (a, s, _) in TABLES.items()}
        self.tm = {k: rd_table(r, a, s, ORIG_N) for k, (a, s, _) in TABLES_M1.items()}
        self.reinf_ptr = [r.o32(REINF[0] + 4 * g) for g in range(REINF[2])]
        self.reinf_cnt = [r.o16(REINF[1] + 2 * g) for g in range(REINF[2])]

    # ---- code patches that make 40 scenarios + record-driven enemy classes possible ----
    def patch_code(self):
        r = self.rom
        r.patch(0x7090, b'\x00\x28', b'\x00\x14', 'last scenario -> ending (40)')
        r.patch(0x19758, b'\x00\x28', b'\x00\x14', 'last scenario check (40)')
        r.patch(0x147EE, bytes.fromhex('32290002'), bytes.fromhex('32361000'), 'enemy class from record')
        r.patch(0x1453A, bytes.fromhex('32290002'), bytes.fromhex('32362000'), 'reinforcement class from record')
        r.patch(0x1990C, bytes.fromhex('30290002'), bytes.fromhex('30332000'), 'prep screen enemy class from record')

        import battle_hp
        import map_hp
        battle_hp.apply(r)
        map_hp.apply(r)

    def relocate_tables(self):
        r = self.rom
        for k, (a, s, sites) in TABLES.items():
            ent = self.t[k]
            assert len(ent) == NSCEN, (k, len(ent))
            new = r.add(b''.join(ent))
            r.repoint(sites, a, new, k)
        for k, (a, s, sites) in TABLES_M1.items():
            ent = self.tm[k] + [bytes(s)] * (NSCEN + 1 - len(self.tm[k]))
            new = r.add(b''.join(ent))
            r.repoint(sites, a, new, k)
        n = len(self.reinf_ptr)
        pa = r.add(b''.join(p.to_bytes(4, 'big') for p in self.reinf_ptr))
        ca = r.add(b''.join(c.to_bytes(2, 'big') for c in self.reinf_cnt))
        r.repoint(REINF[3], REINF[0], pa, 'reinf ptrs')
        r.repoint(REINF[4], REINF[1], ca, 'reinf counts')

    def finish(self, out):
        data = self.rom.finish()
        open(out, 'wb').write(data)
        return data


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'rom', 'Warsong (USA).gen')
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'out', 'Warsong Saga.gen')
    b = Builder(src)
    b.patch_code()
    import campaign
    campaign.apply(b)
    import xpcatch
    xpcatch.apply(b)
    import ru_font
    ru_font.apply(b)                              # Cyrillic glyphs + char table (the translations: saga/rutr, text.py)
    import ru_names
    ru_names.apply(b)
    import unitwin
    unitwin.apply(b)                              # unit window: real class / stats / aura of enemies and allies
    import castnote
    castnote.apply(b)                             # AI casts: the panel names the caster and the spell
    import ru_ui, ru_tall
    ru_ui.apply(b)                                # plain ASCII UI strings of the original ROM, in place
    ru_ui.apply_credits(b)
    ru_tall.apply(b)                              # tall 8x16 font (resource 126) + menu tile blocks
    import ru_plates
    ru_plates.apply(b)                            # labels drawn as pictures (plates, GAMEOVER, status line)
    import veteran
    veteran.apply(b)
    unitwin.stats(b)                              # AT / DF of the windows with the hidden bonuses
    import map_hp
    map_hp.outline_labels(b)                      # map HP digits with a dark rim
    map_hp.status_icons(b.rom)                    # Z over the sleeping, ? over the confused
    import hints
    hints.apply(b)                                # battle forecast, item descriptions, goal window, staff roll
    b.RES.finish()
    import lint
    b.LINT = lint.check(b) + lint.check_reach(b) + lint.check_deploy(b) + lint.check_text(b) + lint.check_enemy_terrain(b)
    with open(os.path.join(HERE, '..', 'out', 'balance.txt'), 'w') as f:
        f.write('scen  original  target  before  after  ceiling  magic  events  fatal  +veterans' + chr(10))
        for row in b.BALANCE: f.write('%4d  %8s  %6s  %6s  %5s  %7s  %5s  %6s  %5s  %9s' % row + chr(10))
    for msg in b.LINT:
        print('LINT', msg)
    if os.environ.get('SAGA_DEBUG'):
        from asm68k import assemble
        a = b.rom.alloc(0x40)
        code, _ = assemble('''
            dc.w $46fc,$2700
            movem.l d0-d7/a0-a7,$ff0f00.l
            move.l (sp),$ff0f40.l
            move.l 4(sp),$ff0f44.l
            move.l 8(sp),$ff0f48.l
            move.l 12(sp),$ff0f4c.l
        lp: bra.w lp''', a)
        b.rom.put(a, code)
        for v in range(2, 12):
            b.rom.w32(4 * v, a)
    if os.environ.get('SAGA_TURBO'):      # test build: game-logic turbo for saga/realrun.py ($FF0EF2 = steps/frame)
        import fastwait
        fastwait.apply(b)
    first = int(os.environ.get('SAGA_FIRST', '0'))
    if first:      # test build: scenario `first` is played first
        for k in b.t:
            b.t[k][0], b.t[k][first - 1] = b.t[k][first - 1], b.t[k][0]
    b.relocate_tables()
    hints.goal_window(b)                          # two ways to win (scenario 2) get room
    if os.environ.get('SAGA_PREVIEW'):
        import preview; preview.run(b)
    if os.environ.get('SAGA_DUMP_TEXT'):          # worksheets for the translators: every English text the build met
        import json
        with open(os.environ['SAGA_DUMP_TEXT'], 'w', encoding='utf-8') as f:
            json.dump([[k, v, T.SPK.get(k, [])] for k, v in T.SEEN.items()], f, ensure_ascii=False, indent=0)
    if T.MISSING: print(f'RU: {len(T.MISSING)} texts without a translation (English is shown)')
    data = b.finish(out)
    print(f'{out}: {len(data) >> 10} KB, extension used up to {b.rom.ptr:#x}')


if __name__ == '__main__':
    main()
