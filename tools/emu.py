"""Run Warsong's own 68000 routines headlessly (Unicorn) to verify ROM data and the combat formula.

Usage:  python tools/emu.py <rom.gen>            -> loads every scenario with the game's code and prints a summary
        python -c "from tools.emu import Emu"   -> use from tests
"""
import ctypes, struct, sys
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_PROT_ALL, UcError
from unicorn.m68k_const import *

SENTINEL = 0x000FFFF0          # return address; ROM area is mapped 1 MB so this is always valid
RAM = 0x10000


class Emu:
    def __init__(self, rom: bytes):
        self.rom = rom
        uc = self.uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)   # default model is ColdFire, which rejects 68000 code
        rom_size = max(0x100000, (len(rom) + 0xfff) & ~0xfff)
        uc.mem_map(0, rom_size, UC_PROT_ALL)
        uc.mem_write(0, bytes(rom))
        # 64 KB work RAM, visible both at $FF0000 and $FFFF0000 (24-bit bus mirror)
        self.ram = ctypes.create_string_buffer(RAM)
        uc.mem_map_ptr(0x00FF0000, RAM, UC_PROT_ALL, self.ram)
        uc.mem_map_ptr(0xFFFF0000, RAM, UC_PROT_ALL, self.ram)
        # I/O areas (Z80, controller, VDP) as scratch memory
        for base, size in ((0xA00000, 0x20000), (0xA10000, 0x10000), (0xC00000, 0x10000)):
            try:
                uc.mem_map(base, size, UC_PROT_ALL)
            except UcError:
                pass

    # --- memory helpers (RAM addresses given as 0xFFxxxx) ---
    def rd(self, a, n):
        return bytes(self.uc.mem_read(a, n))

    def w(self, a):
        return struct.unpack('>H', self.rd(a, 2))[0]

    def l(self, a):
        return struct.unpack('>I', self.rd(a, 4))[0]

    def setw(self, a, v):
        self.uc.mem_write(a, struct.pack('>H', v & 0xFFFF))

    def setl(self, a, v):
        self.uc.mem_write(a, struct.pack('>I', v & 0xFFFFFFFF))

    def call(self, addr, until=None, regs=None, limit=20_000_000):
        uc = self.uc
        sp = 0x00FFFE00
        if until is None:
            sp -= 4
            uc.mem_write(sp, struct.pack('>I', SENTINEL))
            until = SENTINEL
        uc.reg_write(UC_M68K_REG_SR, 0x2700)       # set SR first: switching to supervisor swaps A7
        uc.reg_write(UC_M68K_REG_A7, sp)
        for r, v in (regs or {}).items():
            uc.reg_write(r, v & 0xFFFFFFFF)
        uc.emu_start(addr, until, count=limit)
        return {n: uc.reg_read(r) for n, r in (('d0', UC_M68K_REG_D0), ('d1', UC_M68K_REG_D1), ('d2', UC_M68K_REG_D2), ('a0', UC_M68K_REG_A0))}

    # --- game-level helpers ---
    def new_game_tables(self):
        self.call(0xB51E)                      # ff3004 = initial classes, ff309e = initial exp/level

    def load_map(self, scen):
        self.setw(0xFFAEAC, scen)
        self.call(0x8C2A)                      # header + RLE decode into $FFB0E4 (64x64)
        W, H = self.w(0xFFB08A), self.w(0xFFB08C)
        buf = self.rd(0xFFB0E4, 64 * 64)
        return W, H, [[buf[y * 64 + x] for x in range(W)] for y in range(H)]

    def load_units(self, scen):
        self.setw(0xFFAEAC, scen)
        self.call(0x14762, until=0x14A3A)      # enemies (groups 8..15) + allies (groups 0..)
        return self.units()

    def units(self):
        out = []
        for g in range(16):
            for s in range(16):
                p = self.l(0xFF517C + (g * 16 + s) * 4)
                if p == 0:
                    continue
                u = self.rd(p & 0xFFFFFF, 13)
                out.append(dict(group=g, slot=s, cls=u[0], char=u[1], flags=u[2], hp=u[3], item=u[4], level=u[8], x=u[0xB], y=u[0xC]))
        return out

    def combat_roll(self, A, B, n=20000, seed=0x12345678):
        """Call the game's single-exchange routine ($ED54) n times. A/B: dict(at, df, ev, lvl)."""
        sv = self.setw
        sv(0xFFE3BE, A['at']); sv(0xFFE3EC, 0); sv(0xFFE3F0, 0); sv(0xFFE3EA, A['lvl'])
        sv(0xFFE3C0, A['df']); sv(0xFFE3EE, 0); sv(0xFFE3F2, 0); sv(0xFFE3C6, A['ev']); sv(0xFFE3C8, 0)
        sv(0xFFE406, B['at']); sv(0xFFE434, 0); sv(0xFFE438, 0); sv(0xFFE432, B['lvl'])
        sv(0xFFE408, B['df']); sv(0xFFE436, 0); sv(0xFFE43A, 0); sv(0xFFE40E, B['ev']); sv(0xFFE410, 0)
        self.setl(0xFFAE6E, seed)
        ab = ba = 0
        for _ in range(n):
            r = self.call(0xED54, regs={UC_M68K_REG_A6: 0xED30})   # a6 even -> d1 = B hits A, d2 = A hits B
            ba += r['d1'] & 0xFFFF != 0
            ab += r['d2'] & 0xFFFF != 0
        return ab / n, ba / n


if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read()
    for s in range(20):
        e = Emu(rom)
        e.new_game_tables()
        W, H, g = e.load_map(s)
        us = e.load_units(s)
        print(f'scen {s}: map {W}x{H}, units {len(us)}, commanders {[(u["char"], u["cls"], u["x"], u["y"]) for u in us if u["slot"] == 0]}')
