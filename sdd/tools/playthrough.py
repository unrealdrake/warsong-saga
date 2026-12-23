"""CAM-01: one continuous game S1 -> S40 in the real emulator core, no scenario jumps.

    python sdd/tools/playthrough.py [--rom X] [--last 40]

Each scenario: intro -> two real turns (allies, enemies, combat) -> a forced victory (the winning condition of the
scenario's own events is met by hand) -> result, save, briefing -> preparation, hiring, deployment -> the next one.
The heroes are kept alive, including the engine's count of living units of their groups: a hero whose group is
empty at a victory leaves the army for good ($196A6), which a test with revived commanders must not trigger.
Writes out/sdd/playthrough/ (log, saved states, screenshots).  Exit code 0 only if scenario 40 was won.
"""
import argparse, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'saga'))              # tooling only: the emulator driver
import harness
from sdd.build import campaign

OUT = os.path.join(ROOT, 'out', 'sdd', 'playthrough')
HIRE_SCREEN, LEADER_MENU, ITEM_SCREEN = '000139f8', '000130e2', '00013458'
LIVING = 0xFF5E9C                                           # word per group: living units


class Game(harness.Harness):
    def protect(self):
        super().protect()
        ram = self.ram()
        for g in range(8):
            p = self.l(0xFF517C + 64 * g, ram) & 0xFFFF
            if p and ram[p + 1] < 10 and not ram[p + 2] & 0x80 and self.w(LIVING + 2 * g, ram) == 0:
                self.r.pokew(LIVING + 2 * g, 1)

    def state(self):
        return bytes(self.ram()[0x8010:0x8014]).hex()

    def party(self):
        return {h: self.w(0x3004 + 2 * h) for h in range(10) if self.w(0x3004 + 2 * h) != 0xFFFF}


def plan(n):
    """how to win scenario n, read from its events"""
    steps = []
    for (kind, _, *p), ops in campaign.content()['scenarios'][n - 1]['events']:
        if not any(op[0] == 'win' for op in ops): continue
        name = campaign.CONDITIONS[kind]
        if name in ('char_dead', 'all_dead', 'enemies_left'): steps.append((2, 'kill'))
        elif name == 'hero_in': steps.append((0, 'move', 0, (p[0] + p[2]) // 2, (p[1] + p[3]) // 2))
        elif name == 'char_in': steps.append((0, 'move', p[0], (p[1] + p[3]) // 2, (p[2] + p[4]) // 2))
        elif name in ('turn', 'turn_from', 'turn_alive'): steps.append((1, 'turn', p[0]))
    return [s[1:] for s in sorted(set(steps))]


def prepare(h):
    """preparation screen: hire for the first hero, START, place every hero, END"""
    h.tokens('C w40 C w40 C w40 DOWN w20 DOWN w20 DOWN w20 C w120 START w60 hUP:10 w30 C w300')
    for _ in range(12):
        h.tokens('C w80 C w80 RIGHT w40')
        if h.state() not in ('000115d2', '00011356'): break


def to_preparation(h):
    """from the victory to the next hire screen"""
    for _ in range(60):
        h.tokens('C w30'); h.r.run(60)
        if h.state() == LEADER_MENU:                        # take everyone the scenario allows
            h.tokens('UP w30 UP w30 UP w30 UP w30 UP w30')
            for _ in range(10):
                if h.state() != LEADER_MENU: break
                h.tokens('C w40 DOWN w30')
            for _ in range(30):
                if h.state() == HIRE_SCREEN: break
                h.tokens('B w40 hDOWN:30 w30 C w60' if h.state() == ITEM_SCREEN else 'C w60')
        if h.state() == HIRE_SCREEN: return True
        if h.exception(): break
    return False


def play(h, n):
    """-> list of problems (empty: won, ready for the next one)"""
    notes = []
    h.r.run(300); h.finish_dialogs()
    if h.scenario() != n - 1:
        return [f'the game is at scenario {h.scenario() + 1}']
    h.r.save(os.path.join(OUT, f's{n:02d}.st'))
    h.shot(os.path.join(OUT, f'b{n:02d}.png'))
    for k in range(2):
        if not h.end_phase(): notes.append(f'turn {k + 1} did not come back')
        if h.exception(): return notes + ['CPU EXCEPTION']
        if h.scenario() != n - 1: break
    if h.scenario() == n - 1 and h.state() in (HIRE_SCREEN, LEADER_MENU):
        return notes + ['defeat during the two turns']
    for step in plan(n) * 3:
        if h.scenario() == n: break
        if step[0] == 'kill': h.kill_enemies()
        elif step[0] == 'move': h.move_char(*step[1:])
        else: h.set_turn(step[1])
        for _ in range(6):
            h.r.run(120); h.finish_dialogs(80)
            if h.scenario() == n or h.exception(): break
    if h.exception(): return notes + ['CPU EXCEPTION']
    if h.scenario() != n: return notes + ['no victory']
    if n == campaign.SCENARIOS: return notes
    if not to_preparation(h): return notes + [f'no preparation screen (state {h.state()})']
    h.r.run(60); h.shot(os.path.join(OUT, f'p{n + 1:02d}.png'))
    prepare(h)
    return notes + (['CPU EXCEPTION'] if h.exception() else [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rom')
    ap.add_argument('--last', type=int, default=campaign.SCENARIOS)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if not args.rom:
        from sdd.tests import emu
        args.rom = emu.rom_path()
    h = Game(args.rom)
    h.protect_heroes = True
    h.tokens(harness.BOOT); h.tokens(harness.HIRE_DEPLOY)
    won, fatal = 0, ('no victory', 'CPU EXCEPTION', 'the game is at', 'no preparation', 'defeat')
    with open(os.path.join(OUT, 'log.txt'), 'w') as log:
        for n in range(1, args.last + 1):
            t = time.time()
            party = h.party()
            notes = play(h, n)
            stop = any(x.startswith(fatal) for x in notes)
            line = f'{n:2} {"FAIL" if stop else "won"} party {party} {"; ".join(notes)} ({time.time() - t:.0f} s)'
            print(line, flush=True); print(line, file=log, flush=True)
            if stop: break
            won = n
    print(f'won {won} of {args.last}')
    sys.exit(0 if won == args.last else 1)


if __name__ == '__main__':
    main()
