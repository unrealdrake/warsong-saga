"""The game's own AI plays the player's side through the campaign (balance probe).

python saga/ai_campaign.py out/dbg.gen first last [max_turns]
Starts from the continuous-run savestate of scenario `first` (out/test/campaign/sNN.st) or from the previous
scenario's AI result, lets the AI fight up to max_turns, then:
  win  -> next scenario (the party keeps its experience)
  lose -> recorded, the scenario is reloaded and the victory is forced so the campaign can go on
  time -> movement objectives (reach / escort) that the AI does not pursue: the goal is forced
The AI is a weak player (no objectives, no items, no spells chosen with intent), so "AI wins" means
"certainly winnable", and the turn count / losses show how hard the fight is.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from harness import Harness
from test_all import plan

rom, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
MAXT = int(sys.argv[4]) if len(sys.argv) > 4 else 20
out = 'out/test/ai'; os.makedirs(out, exist_ok=True)
h = Harness(rom)
st = lambda: bytes(h.ram()[0x8010:0x8014]).hex()


def units():
    ram = h.ram(); r = []
    for k in range(256):
        p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
        if p: r.append(dict(k=k, g=k // 16, cls=ram[p], char=ram[p + 1], fl=ram[p + 2], hp=ram[p + 3], lvl=ram[p + 8], p=p))
    return r


def auto():
    """hand the player's groups to the computer"""
    for g in range(8):
        p = h.group_ptr(g)
        if p and not h.ram()[(p & 0xFFFF) + 2] & 0x80:
            h.r.pokew(0xFF5E7C + 2 * g, 1)
    for u in units():
        if u['g'] < 8 and not u['fl'] & 0x80 and not u['fl'] & 2:
            h.r.poke(0xFF0000 + u['p'] + 2, bytes([u['fl'] | 0x80]))


def strength(side):
    us = [u for u in units() if (u['g'] < 8) == (side == 'player') and not u['fl'] & 6]
    return len([u for u in us if u['k'] % 16 == 0]), sum(u['hp'] for u in us)


def force_win(n):
    for step in plan(n) * 3:
        if h.scenario() == n: return True
        if step[0] == 'kill': h.kill_enemies()
        elif step[0] == 'move': h.move_char(step[1], step[2], step[3])
        elif step[0] == 'turn': h.set_turn(step[1])
        for _ in range(6):
            h.r.run(120); h.finish_dialogs(80)
            if h.scenario() == n: return True
    return h.scenario() == n


def to_next_battle(n):
    for i in range(80):
        h.tokens('C w30'); h.r.run(60)
        if st() == '000130e2':                 # "Select a Leader": take everyone the scenario allows
            h.tokens('UP w30 UP w30 UP w30 UP w30 UP w30')
            for k in range(10):
                if st() != '000130e2': break
                h.tokens('C w40 DOWN w30')
            for k in range(30):
                if st() == '000139f8': break
                if st() == '00013458': h.tokens('B w40 hDOWN:30 w30 C w60')     # item screen: leave by END
                else: h.tokens('C w60')
        if st() == '000139f8': break
    if st() != '000139f8': return False
    h.r.run(60); prep_and_deploy(); h.r.run(300); h.finish_dialogs()
    return h.scenario() == n


def prep_and_deploy():
    """prep screen: hire for the first hero, Start, then place every hero (who -> where -> next) and END"""
    h.tokens("C w40 C w40 C w40 DOWN w20 DOWN w20 DOWN w20 C w120 START w60 hUP:10 w30 C w300")
    for k in range(12):
        h.tokens('C w80 C w80 RIGHT w40')
        if st() not in ('000115d2', '00011356'): break


log = json.load(open('out/test/ai.json')) if os.path.exists('out/test/ai.json') and first > 1 else []
log = [r for r in log if r['n'] < first]
start = os.path.join(out, 's%02d.st' % first)
if not os.path.exists(start): start = 'out/test/campaign/s%02d.st' % first
h.r.load(start)
for n in range(first, last + 1):
    t0 = time.time()
    h.r.save(os.path.join(out, 's%02d.st' % n))
    res = dict(n=n, party=[(u['char'], u['cls'], u['lvl']) for u in units() if u['g'] < 8 and u['k'] % 16 == 0 and u['char'] < 10])
    res['start'] = dict(player=strength('player'), enemy=strength('enemy'))
    auto()
    outcome = 'time'
    for t in range(MAXT):
        h.end_phase(limit=60000)
        if h.exception(): outcome = 'EXCEPTION'; break
        if h.scenario() == n: outcome = 'win'; break
        if st() in ('000139f8', '000130e2'): outcome = 'lose'; break
        auto()
    res.update(outcome=outcome, turns=h.turn() if outcome != 'win' else t + 1,
               end=dict(player=strength('player'), enemy=strength('enemy')) if outcome != 'win' else None)
    if outcome == 'EXCEPTION':
        log.append(res); break
    if outcome != 'win':
        if outcome == 'lose':
            h.r.load(os.path.join(out, 's%02d.st' % n)); h.r.run(60)
        if not force_win(n):
            res['notes'] = 'could not force the victory'; log.append(res); break
    res['sec'] = round(time.time() - t0)
    log.append(res)
    print(n, outcome, 'turn', res['turns'], 'start', res['start'], 'end', res['end'], 'party', res['party'], flush=True)
    json.dump(log, open('out/test/ai.json', 'w'), indent=1)
    if n == 40 or not to_next_battle(n + 1):
        break
json.dump(log, open('out/test/ai.json', 'w'), indent=1)
