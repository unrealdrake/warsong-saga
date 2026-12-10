"""RAM-driven emulator test driver for Warsong Saga.

    h = Harness(rom)              # boots, starts a new game, jumps to scenario n, deploys
    h.start_scenario(n)
    h.finish_dialogs()
    h.end_phase()                 # player -> allies -> enemies -> player
    h.kill_enemies(); h.finish_dialogs()
    h.victory_reached()           # $AEAC advanced?
"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from retro import Retro

CORE = os.environ.get('WARSONG_CORE') or os.path.join(HERE, '..', 'tools', 'bin', 'genesis_plus_gx_libretro.dll')
BOOT = ("C w300 C w200 C w200 C w200 C w30 C w30 C w30 C w30 C w30 B w30 B w30 C w20 C w20 C w20 C w20 "
        "DOWN w20 C w120 RIGHT w30 C w20 C w20 C w20 START w200")
HIRE_DEPLOY = ("C w40 C w40 C w40 DOWN w20 DOWN w20 DOWN w20 C w120 START w60 hUP:10 w30 C w400 "
               "C w120 C w60 C w60 C w60 C w300 hRIGHT:8 w40 C w60 C w60 hRIGHT:8 w40 C w600")


class Harness:
    def __init__(self, rom, quiet=True):
        if quiet:
            fd = os.dup(2); os.dup2(os.open(os.devnull, os.O_WRONLY), 2)
        self.r = Retro(CORE, rom)
        if quiet:
            os.dup2(fd, 2)
        self.log = []
        self.spells = set()

    # ---- low level ----
    def ram(self): return self.r.ram()
    def w(self, a, ram=None):
        ram = ram or self.ram(); a &= 0xFFFF
        return (ram[a] << 8) | ram[a + 1]
    def l(self, a, ram=None):
        ram = ram or self.ram(); a &= 0xFFFF
        return int.from_bytes(ram[a:a + 4], 'big')

    def tokens(self, s):
        for tok in s.split():
            if tok.startswith('x'):
                k, t = tok[1:].split(':', 1)
                for _ in range(int(k)): self.tokens(t)
            elif tok.startswith('w'): self.r.run(int(tok[1:]))
            elif tok.startswith('h'):
                b, n = tok[1:].split(':'); self.r.run(int(n), b)
            elif tok.startswith('p'):
                a, v = tok[1:].split('='); self.r.pokew(int(a, 16), int(v, 16))
            else: self.r.press(tok)

    def exception(self):
        ram = self.ram()
        return any(ram[0x0F00:0x0F50])        # debug build: exception handler stores registers there

    def shot(self, path): self.r.shot(path)

    # ---- game level ----
    def start_scenario(self, n):
        self.tokens(BOOT)
        self.r.pokew(0xFFAEAC, n - 1)
        self.tokens(HIRE_DEPLOY)

    def in_dialog(self):
        ram = self.ram()
        return self.w(0xE8D2, ram) != 0 or self.w(0xE218, ram) != 0

    def finish_dialogs(self, limit=200):
        """press C until no dialogue is running (and stays so for a moment)"""
        quiet = 0
        for _ in range(limit):
            if self.in_dialog():
                quiet = 0
                self.r.run(4, 'C'); self.r.run(36)
            else:
                quiet += 1
                if quiet > 3: return True
                self.r.run(30)
        return False

    def group_ptr(self, g, ram=None):
        return self.l(0xFF517C + g * 64, ram)

    def units(self):
        ram = self.ram(); out = []
        for g in range(16):
            p = self.group_ptr(g, ram)
            if p:
                a = p & 0xFFFF
                out.append(dict(g=g, cls=ram[a], char=ram[a + 1], flags=ram[a + 2], hp=ram[a + 3], x=ram[a + 0xB], y=ram[a + 0xC]))
        return out

    def kill(self, pred):
        ram = self.ram()
        for g in range(8, 16):
            p = self.group_ptr(g, ram)
            if p:
                a = p & 0xFFFF
                if pred(ram[a + 1]):
                    self.r.poke(0xFF0000 + a + 2, bytes([ram[a + 2] | 2]))

    def kill_enemies(self): self.kill(lambda c: True)

    def move_char(self, char, x, y):
        ram = self.ram()
        for g in range(16):
            p = self.group_ptr(g, ram)
            if p and ram[(p & 0xFFFF) + 1] == char:
                a = p & 0xFFFF
                self.r.poke(0xFF0000 + a + 0xB, bytes([x, y]))
                return True
        return False

    def protect(self):
        """test helper: keep Garett alive and at full strength"""
        ram = self.ram()
        p = self.l(0xFF311A, ram) & 0xFFFF
        if p and ram[p + 1] == 0:
            self.r.poke(0xFF0000 + p + 2, bytes([ram[p + 2] & ~6 & 0xFF, 10]))
        if getattr(self, 'protect_heroes', False):       # every hero commander of the player
            for g in range(8):
                q = self.l(0xFF517C + g * 64, ram) & 0xFFFF
                if q and ram[q + 1] < 10 and (not ram[q + 2] & 0x80 or getattr(self, 'protect_guests', False)):
                    self.r.poke(0xFF0000 + q + 2, bytes([ram[q + 2] & ~6 & 0xFF, 10]))

    def set_turn(self, n): self.r.pokew(0xFFAEB2, n)
    def turn(self): return self.w(0xAEB2)
    def scenario(self): return self.w(0xAEAC)

    def end_phase(self, limit=30000):
        """end the player's phase and run allies/enemies until the player's turn comes back"""
        t0 = self.turn()
        for _ in range(40):         # the "Player's phase" banner ($a5b8) and the "Scenario n / Turn t" banner ($a4b0)
            if bytes(self.ram()[0x8010:0x8014]) not in (bytes.fromhex('0000a5b8'), bytes.fromhex('0000a4b0')): break
            self.r.run(15)          # eat START / C: wait until they are gone (S22 turn 2 ended up on the hire screen)
        self.tokens('B w40 B w40 START w60 C w60 C w60')
        f, last, same = 0, None, 0
        while f < limit:
            if getattr(self, 'checkpoint', None): self.r.save(self.checkpoint)   # debugging aid: state before each chunk
            for _ in range(15):
                self.r.run(4); f += 4
                self.protect()
                if self.turn() != t0:
                    self.finish_dialogs()
                    return True
                if self.exception(): return False
            self.spells.add(self.w(0xF120))
            if self.turn() != t0:
                self.finish_dialogs()
                return True
            if self.exception(): return False
            st = bytes(self.ram()[0x8010:0x8014])
            same = same + 1 if st == last else 0
            last = st
            idle = st == bytes.fromhex('00006bea')          # map cursor of the player's phase
            if (same > 12 and self.w(0xAEB6) == 0 and not self.in_dialog()) or (idle and f > 600 and f % 1200 == 0):
                # stuck in a player menu (C opened a command / target selection): back out and end the phase
                self.tokens('B w40 B w40 B w40 START w60 C w60 C w60'); same = 0
        return False
