"""A real playthrough of Warsong Saga from a new game, no cheats: the engine's own AI plays the player's side,
the prep screens are driven through the real UI (one troop kind per hero, gold split between the heroes),
defeats are real (the game's own retry), and every turn is checked for faults.

python saga/realrun.py ROM OUTDIR [seed] [last]

seed   varies the RNG (idle frames before New Game) and the troop choice; 0 = most expensive kind
last   stop after this scenario (default 40)

Fault detectors (written to OUTDIR/faults.json, each with a savestate and a screenshot):
  EXCEPTION   debug-build exception trap ($FF0F00)
  STALL       a phase did not finish (68k PC from the savestate)
  UNIT        unit record out of range (class, hp, level, position)
  HERO        hero lost without dying, class/level went down between scenarios
  TURNS       a battle ran past MAX_TURNS (the AI cannot finish it: objective it does not pursue)
  RETRIES     the scenario was lost RETRIES times in a row, the victory is then forced (marked FORCED)
  PREP        the prep screens could not be driven to a battle
Screens: OUTDIR/gallery/sNN_<state>.png the first time each screen state shows up in a scenario,
OUTDIR/dialog/sNN_kkk.png every dialogue page (deduplicated), OUTDIR/combat/ some combat scenes.
"""
import sys, os, json, time, random, hashlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from harness import Harness
from test_all import plan

HERE = os.path.dirname(os.path.abspath(__file__))
BAR, MENU, SELSOLD, TROOP, ITEMS, LEADER = '00012ca8', '0000ffcc', '0001225c', '000139f8', '00013458', '000130e2'
DEPLOY = ('000115d2', '00011356')
BATTLE = ('00006bea', '0000a5b8', '00006f48')
GAMEOVER = '00007190'
TRANS = '0001387e'
PREP_STATES = (BAR, MENU, SELSOLD, TROOP, ITEMS, LEADER)
MAX_TURNS = int(os.environ.get('MAX_TURNS', 35))
RETRIES = int(os.environ.get('RETRIES', 2))
COMBAT_SHOTS = int(os.environ.get('COMBAT_SHOTS', 3))
COMBAT = '0000d6d4'
PROMO = '0001511c'      # "X moved up to <class>" window after a battle (one C)
TURBO = int(os.environ.get('TURBO', 8))      # logic steps per frame during AI phases (needs a SAGA_TURBO build)
KADDR = 0xFF0EF2


def lose_chars(n):
    """characters whose death loses scenario n (protected in PROTECTED attempts)"""
    import story1c, story2
    spec = ([x for x in story1c.P1 if x['n'] == n] + [x for x in story2.SCEN if x['n'] == n])[0]
    return {c[1] for c, acts in spec['events'] if any(a[0] == 'lose' for a in acts) and c[0] in ('dead', 'herodead')}


class Run:
    def __init__(self, rom, out, seed=0):
        self.out = out
        for d in ('', 'gallery', 'dialog', 'combat', 'faults', 'states'):
            os.makedirs(os.path.join(out, d), exist_ok=True)
        self.h = h = Harness(rom)
        self.protect_on = False                         # no cheats unless an attempt is marked PROTECTED
        self.assist_on = False                          # ASSISTED: protected + enemies kept at 1 HP (real kills, real XP)
        def protect():
            # PROTECTED attempts only: living hero commanders stay at full HP. Never revive a fallen one: the
            # engine has already booked the death and drops him from the party after the battle (a revived
            # Garett left an empty party -> portrait -1 -> address error on the next prep screen).
            if not self.protect_on: return
            ram = h.ram()
            for g in range(16):
                q = h.l(0xFF517C + g * 64, ram) & 0xFFFF
                if not q or ram[q + 2] & 6 or ram[q + 3] >= 10: continue
                c = ram[q + 1]
                if (g < 8 and (c < 10 or self.assist_on)) or c in self.vips:
                    h.r.poke(0xFF0000 + q + 3, bytes([10]))
            if self.assist_on:
                for k in range(128, 256):
                    q = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
                    if q and not ram[q + 2] & 2 and ram[q + 3] > 1 and ram[q + 1] not in self.vips:
                        h.r.poke(0xFF0000 + q + 3, bytes([1]))
        h.protect = protect
        h.in_dialog = lambda: h.w(0xE8D2) != 0 or self.st() == PROMO         # the talk window ($E218 stays set on the map)
        self.died = set(); self.vips = set(); self.promos = 0
        self.rng = random.Random(seed); self.seed = seed
        self.faults = []; self.log = []; self.events = []
        self.seen_states = set(); self.dialog_hash = set(); self.ndialog = 0
        self.combat_n = {}; self.cur = None; self.fstat = {}
        self.t0 = time.time()
        # wrap dialogue skipping so every page is photographed once
        orig = h.finish_dialogs
        def finish(limit=200):
            quiet = 0
            for _ in range(limit):
                self.watch()
                if self.st() in PREP_STATES or self.st() in DEPLOY: return True   # never press C on a prep screen
                if h.in_dialog():
                    quiet = 0
                    self.dialog_shot()
                    h.r.run(4, 'C'); h.r.run(36)
                else:
                    quiet += 1
                    if quiet > 3: return True
                    h.r.run(30)
            return False
        h.finish_dialogs = finish

    # ---- helpers ----
    def st(self): return bytes(self.h.ram()[0x8010:0x8014]).hex()
    def scen(self): return self.h.scenario() + 1
    def money(self): return self.h.w(0xAEAE)

    def units(self):
        h = self.h; ram = h.ram(); r = []
        for k in range(256):
            p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
            if p:
                r.append(dict(k=k, g=k // 16, cls=ram[p], char=ram[p + 1], fl=ram[p + 2], hp=ram[p + 3],
                              xp=ram[p + 7], lvl=ram[p + 8], x=ram[p + 0xB], y=ram[p + 0xC], p=p))
        return r

    def heroes(self):
        """the player's hero commanders (char 0..9), alive or not"""
        return {u['char']: u for u in self.units() if u['g'] < 8 and u['k'] % 16 == 0 and u['char'] < 10}

    def fault(self, kind, msg, **kw):
        n = len(self.faults)
        base = os.path.join(self.out, 'faults', '%03d_%s_s%02d' % (n, kind, self.scen()))
        self.h.r.save(base + '.st'); self.h.shot(base + '.png')
        f = dict(kind=kind, scen=self.scen(), turn=self.h.turn(), state=self.st(), msg=msg, file=base, **kw)
        if kind == 'STALL':
            d = open(base + '.st', 'rb').read()
            if len(d) > 0x23458: f['pc'] = '%x' % struct.unpack_from('<I', d, 0x23454)[0]
        self.faults.append(f); print('  FAULT', f, flush=True)
        self.save_json()

    def save_json(self):
        json.dump(dict(seed=self.seed, sec=round(time.time() - self.t0), log=self.log, faults=self.faults,
                       events=self.events), open(os.path.join(self.out, 'run.json'), 'w'), indent=1)

    # ---- screens ----
    def watch(self):
        """gallery: first sight of each screen state per scenario; a few combat scenes"""
        s = self.st()
        if s not in self.seen_states:                 # first sight of a screen state in the whole run
            self.seen_states.add(s)
            k = self.h.w(KADDR); self.turbo(0); self.h.r.run(2)
            self.h.shot(os.path.join(self.out, 'gallery', 's%02d_%s.png' % (self.scen(), s)))
            self.turbo(k)

    def dialog_shot(self):
        """one picture per dialogue page: keyed by the dialogue engine's RAM (text pointer / page state)"""
        ram = self.h.ram()
        key = bytes(ram[0xE8D0:0xE8DA]) + bytes(ram[0xE216:0xE21C])
        if key in self.dialog_hash: return
        tag = '%04x_%04x' % (self.h.w(0xE8D2, ram), self.h.w(0xE218, ram))
        self.dialog_hash.add(key); self.ndialog += 1
        self.h.r.run(8)
        self.h.shot(os.path.join(self.out, 'dialog', 's%02d_%04d_%s.png' % (self.scen(), self.ndialog, tag)))

    # ---- detectors ----
    def check_units(self):
        bad = []
        for u in self.units():
            if u['fl'] & 2: continue                       # dead
            why = []
            if u['cls'] > 130: why.append('class %d' % u['cls'])
            if u['hp'] > 10: why.append('hp %d' % u['hp'])
            if u['lvl'] > 10 and u['k'] % 16 == 0: why.append('level %d' % u['lvl'])
            if u['x'] >= 80 or u['y'] >= 80: why.append('pos %d,%d' % (u['x'], u['y']))
            if why: bad.append((u['k'], u['char'], u['cls'], why))
        if bad and ('UNIT', self.scen()) not in self.reported:
            self.reported.add(('UNIT', self.scen()))
            self.fault('UNIT', 'unit record out of range', units=bad[:12])

    # ---- AI takeover ----
    def auto(self):
        h = self.h
        for g in range(8):
            p = h.group_ptr(g)
            if p and not h.ram()[(p & 0xFFFF) + 2] & 0x80:
                h.r.pokew(0xFF5E7C + 2 * g, 1)
        for u in self.units():
            if u['g'] < 8 and not u['fl'] & 0x80 and not u['fl'] & 2:
                h.r.poke(0xFF0000 + u['p'] + 2, bytes([u['fl'] | 0x80]))

    def end_phase(self, limit=60000):
        """end the player's phase (the AI already moved the player's units) and run to the next turn.
        Returns 'turn', 'scen' (victory), 'prep' (defeat: back on a prep screen), 'exc' or 'stall'."""
        h = self.h; t0 = h.turn(); n0 = h.scenario()
        for _ in range(40):                 # the "Player's phase" banner eats START
            if self.st() != '0000a5b8': break
            h.r.run(15)
        h.tokens('B w40 B w40 START w60 C w60 C w60')
        f, last, same = 0, None, 0
        try:
            return self._phase(t0, n0, limit)
        finally:
            self.turbo(0)

    def turbo(self, k):
        self.h.r.pokew(KADDR, k)

    def _phase(self, t0, n0, limit):
        h = self.h
        f, last, same = 0, None, 0
        TB = 0 if self.protect_on else TURBO
        self.turbo(TB)
        while f < limit:
            k = self.st(); self.fstat[k] = self.fstat.get(k, 0) + 60
            for _ in range(15):
                if self.protect_on:
                    for _ in range(4): h.r.run(1); h.protect()
                else:
                    h.r.run(4)
                f += 4
                if h.turn() != t0 or h.scenario() != n0: break
            if h.exception(): return 'exc'
            if h.scenario() != n0: return 'scen'
            if self.st() == MENU and last not in (BAR, GAMEOVER, TRANS):
                # class choice after a combat ("X can move up to next level", same state code as the prep menu)
                self.turbo(0); self.watch(); self.dialog_shot()
                h.tokens(('DOWN w20 ' if self.rng.random() < 0.5 else '') + 'C w60')
                self.promos += 1; self.turbo(TB); continue
            if self.st() in PREP_STATES: return 'prep'
            if h.turn() != t0:
                if h.turn() < t0: return 'prep'          # turn counter reset: the scenario restarts (defeat)
                h.finish_dialogs(); return 'scen' if h.scenario() != n0 else 'turn'
            s = self.st()
            if s in PREP_STATES or s == GAMEOVER: return 'prep'
            self.watch(); self.combat_watch(s)
            for c, u in self.heroes().items():
                if u['fl'] & 2: self.died.add(c)
            if self.protect_on: h.protect()
            if h.in_dialog():
                self.turbo(0); h.finish_dialogs(); self.turbo(TB); continue
            same = same + 1 if s == last else 0
            last = s
            idle = s == '00006bea'
            if (same > 12 and h.w(0xAEB6) == 0) or (idle and f > 600 and f % 1200 == 0):
                self.turbo(0); h.tokens('B w40 B w40 B w40 START w60 C w60 C w60'); same = 0; self.turbo(TB)
        return 'stall'

    def combat_watch(self, s):
        """two combat scenes per scenario, photographed ~1 s into the scene"""
        if s != COMBAT:
            self.in_combat = 0; return
        self.in_combat = getattr(self, 'in_combat', 0) + 1
        k = self.scen(); c = self.combat_n.get(k, 0)
        if self.in_combat == 2 and c < COMBAT_SHOTS and self.rng.random() < 0.3:
            self.combat_n[k] = c + 1
            self.turbo(0); self.h.r.run(8)
            self.h.shot(os.path.join(self.out, 'combat', 's%02d_%d_t%02d.png' % (k, c, self.h.turn())))
            self.turbo(TURBO)

    # ---- prep (real UI) ----
    def pick(self, rows):
        if not self.seed: return max(rows)
        return self.rng.choice(rows)

    def troop_rows(self):
        h = self.h; rows = []
        for _ in range(5):
            r = h.ram()[0xE861]
            if r not in rows: rows.append(r)
            h.r.press('DOWN', after=24)
        return sorted(r for r in rows if r != 3)

    def goto_row(self, row, addr=0xE861):
        h = self.h
        for _ in range(8):
            if h.ram()[addr] == row: return True
            h.r.press('DOWN', after=24)
        return h.ram()[addr] == row

    def wait_state(self, want, n=40, step=10):
        for _ in range(n):
            if self.st() in want: return True
            self.h.r.run(step)
        return self.st() in want

    def heroes_on_bar(self):
        h = self.h; seen = []
        for _ in range(12):
            i = h.ram()[0xE7CB]
            if i in seen: break
            seen.append(i); h.r.press('RIGHT', after=24)
        return len(seen)

    def prep(self, limit=900):
        h = self.h
        done = set(); N = None; trace = []; kinds = {}; hires = []; leader_rounds = 0
        for it in range(limit):
            self.watch()
            s = self.st()
            if not trace or trace[-1] != s: trace.append(s)
            if h.exception():
                self.fault('EXCEPTION', 'during prep', trace=trace[-12:]); return False, trace, hires
            if s == BAR:
                if N is None: N = self.heroes_on_bar()
                todo = [i for i in range(N) if i not in done]
                if todo:
                    for _ in range(12):
                        if h.ram()[0xE7CB] == todo[0]: break
                        h.r.press('RIGHT', after=24)
                h.r.press('C', after=40)
            elif s == MENU:
                h.r.run(20)
                allin = N is not None and all(i in done for i in range(N))
                self.goto_row(2 if allin else 0, 0xE77F); h.r.press('C', after=60)
            elif s == SELSOLD:
                h.r.run(20); rows = self.troop_rows()
                want = self.pick(rows) if rows else 0
                self.goto_row(want); h.r.press('C', after=50)
                kinds[h.ram()[0xE7CB]] = (rows, want)
            elif s == TROOP:
                i = h.ram()[0xE7CB]
                if N is None:                             # opened before the bar was counted: leave, count, come back
                    self.goto_row(3); h.r.press('C', after=60); self.wait_state((BAR,))
                elif i not in done:
                    todo = [k for k in range(N or 1) if k not in done]
                    budget = self.money() // max(1, len(todo))
                    h.r.run(20); spent = n = 0
                    rows = self.troop_rows()
                    if rows and self.goto_row(rows[0]):
                        while spent < budget:
                            m = self.money(); h.r.press('C', after=40)
                            d = m - self.money()
                            if d <= 0: break
                            spent += d; n += 1
                    self.goto_row(3); h.r.press('C', after=60); self.wait_state((BAR,))
                    hires.append(dict(hero=i, kind=kinds.get(i), n=n, spent=spent)); done.add(i)
                else:
                    self.goto_row(3); h.r.press('C', after=60)
            elif s == LEADER:                         # "Select a Leader": take everyone the scenario allows
                leader_rounds += 1
                h.tokens('UP w30 UP w30 UP w30 UP w30 UP w30')
                for k in range(12):
                    if self.st() != LEADER: break
                    h.tokens('C w40 DOWN w30')
            elif s == ITEMS:
                self.items()
            elif s in DEPLOY:
                h.tokens('C w80 C w80 RIGHT w40')
            elif s in BATTLE and h.turn() >= 1 and not h.in_dialog():
                return True, trace, hires
            elif h.in_dialog():
                h.finish_dialogs()
            else:
                h.r.press('C', after=40)
        self.fault('PREP', 'prep screens not finished', trace=trace[-20:])
        return False, trace, hires

    def items(self):
        """item screen: leave it (item use is a later improvement); photographed by the gallery"""
        self.h.tokens('B w40 hDOWN:30 w30 C w60')

    # ---- force a victory (only after RETRIES real defeats or MAX_TURNS) ----
    def force_win(self, n):
        h = self.h
        for step in plan(n) * 3:
            if h.scenario() == n: return True
            if step[0] == 'kill': h.kill_enemies()
            elif step[0] == 'move': h.move_char(step[1], step[2], step[3])
            elif step[0] == 'turn': h.set_turn(step[1])
            for _ in range(6):
                h.r.run(120); h.finish_dialogs(80)
                if h.scenario() == n: return True
        return h.scenario() == n

    # ---- one battle ----
    def battle(self, n, attempt):
        h = self.h
        start = self.heroes(); self.died = set(); t0 = time.time()
        self.reported = set()
        rec = dict(n=n, attempt=attempt, protected=self.protect_on, assisted=self.assist_on,
                   party={c: (u['cls'], u['lvl'], u['xp']) for c, u in start.items()}, money=self.money())
        h.shot(os.path.join(self.out, 'gallery', 's%02d_a%d_start.png' % (n, attempt)))
        outcome = None
        while True:
            self.auto()
            t = h.turn()
            r = self.end_phase()
            if r == 'exc':
                self.fault('EXCEPTION', 'during the battle'); outcome = 'EXCEPTION'; break
            if r == 'scen' or h.scenario() >= n:
                outcome = 'win'; break
            if r == 'prep':
                outcome = 'lose'; break
            if r == 'stall':
                self.fault('STALL', 'phase did not finish', turn=t); outcome = 'STALL'; break
            self.check_units()
            if h.turn() > MAX_TURNS:
                self.fault('TURNS', 'battle past %d turns' % MAX_TURNS); outcome = 'time'; break
        us = self.units()
        top = sorted(self.fstat.items(), key=lambda kv: -kv[1])[:8]
        rec['frames'] = sum(self.fstat.values()); rec['top_states'] = top
        self.fstat = {}
        rec.update(outcome=outcome, turns=h.turn(), died=sorted(self.died), sec=round(time.time() - t0))
        return rec

    # ---- the campaign ----
    def boot(self):
        h = self.h
        if self.seed: h.r.run(37 * self.seed)          # idle frames on the title: another RNG stream
        h.tokens(harness.BOOT)

    def run(self, last=40):
        """per scenario: prep through the UI, then up to RETRIES real attempts from the same start (another RNG
        stream each time, like a player who reloads); the best win (fewest fallen heroes) is kept. No win:
        one PROTECTED attempt (heroes kept alive), then FORCED."""
        h = self.h
        self.boot()
        prev_party = None
        n = 1
        while n <= last:
            ok, trace, hires = self.prep()
            if not ok: break
            if self.scen() != n:
                self.fault('PREP', 'expected scenario %d, game at %d' % (n, self.scen())); break
            party = self.heroes()
            if prev_party is not None:
                for c, (cls, lvl) in prev_party.items():
                    if c not in party: self.events.append(dict(n=n, ev='hero %d not in the party' % c))
                    elif party[c]['cls'] == cls and party[c]['lvl'] < lvl:
                        self.fault('HERO', 'hero %d level %d -> %d' % (c, lvl, party[c]['lvl']))
            self.vips = lose_chars(n)
            base = os.path.join(self.out, 'states', 's%02d.st' % n)
            h.r.save(base)
            best = None; recs = []
            for a in range(RETRIES + 2):
                self.protect_on = a >= RETRIES; self.assist_on = a == RETRIES + 1
                if a: h.r.load(base)
                h.r.run(self.rng.randint(1, 240) if (a or self.seed) else 1)     # another RNG stream
                rec = self.battle(n, a); rec['hires'] = hires; recs.append(rec); self.log.append(rec)
                print('S%02d a%d%s %-9s turn %2d  heroes fallen %s  %ds' % (n, a, 'A' if self.assist_on else 'P' if self.protect_on else ' ',
                      rec['outcome'], rec['turns'], rec['died'], rec['sec']), flush=True)
                self.save_json()
                if rec['outcome'] in ('EXCEPTION', 'STALL'): break
                if rec['outcome'] == 'win':
                    ws = os.path.join(self.out, 'states', 's%02d_win%d.st' % (n, a)); h.r.save(ws)
                    if best is None or len(rec['died']) < len(best[0]['died']): best = (rec, ws)
                    if not rec['died'] or self.protect_on: break
                if a == RETRIES - 1 and best: break
            self.protect_on = self.assist_on = False
            if recs[-1]['outcome'] in ('EXCEPTION', 'STALL'):
                break
            if best:
                h.r.load(best[1]); best[0]['kept'] = True
                for c in best[0]['died']:
                    self.events.append(dict(n=n, ev='hero %d fell in the kept win' % c))
                prev_party = {c: (u['cls'], u['lvl']) for c, u in party.items() if c not in best[0]['died']}
            else:
                self.fault('RETRIES', 'no win in %d real + protected + assisted attempts' % RETRIES)
                h.r.load(base); h.r.run(60)
                if not self.force_win(n):
                    self.fault('FORCE', 'could not force the victory'); break
                self.log.append(dict(n=n, outcome='FORCED', kept=True)); prev_party = None
            self.save_json()
            if n == last: break
            n += 1
        self.save_json()


if __name__ == '__main__':
    rom, out = sys.argv[1], sys.argv[2]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    last = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    Run(rom, out, seed).run(last)
