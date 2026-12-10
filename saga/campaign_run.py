"""One continuous game S1 -> S40 in the emulator (no scenario jumps): real transitions, saves, briefings,
hero joins / departures, items and the prep screen with the growing party.

python saga/campaign_run.py out/dbg.gen [last]
Each scenario: intro -> 2 real turns (allies, enemies, combat) -> forced victory -> result / save / briefing ->
prep (hire + deploy) -> next scenario. Writes out/test/campaign.json and a screenshot per prep screen.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from harness import Harness
from test_all import plan

rom = sys.argv[1]
last = int(sys.argv[2]) if len(sys.argv) > 2 else 40
out = 'out/test/campaign'; os.makedirs(out, exist_ok=True)
h = Harness(rom)
h.protect_heroes = True
st = lambda: bytes(h.ram()[0x8010:0x8014]).hex()
h.tokens(harness.BOOT); h.tokens(harness.HIRE_DEPLOY)
def prep_and_deploy():
    """prep screen: hire for the first hero, Start, then place every hero (who -> where -> next) and END"""
    h.tokens("C w40 C w40 C w40 DOWN w20 DOWN w20 DOWN w20 C w120 START w60 hUP:10 w30 C w300")
    for k in range(12):
        h.tokens('C w80 C w80 RIGHT w40')
        if st() not in ('000115d2', '00011356'): break


log = []


def heroes():
    """characters 0..9 present in the player's groups"""
    ram = h.ram(); r = []
    for g in range(8):
        p = h.group_ptr(g, ram)
        if p:
            a = p & 0xFFFF
            if ram[a + 1] < 10: r.append((ram[a + 1], ram[a], ram[a + 8]))
    return r


for n in range(1, last + 1):
    t0 = time.time()
    res = dict(n=n, notes=[])
    h.r.run(300); h.finish_dialogs()
    if h.scenario() != n - 1:
        res['notes'].append('expected scenario %d, game is at %d' % (n, h.scenario() + 1)); log.append(res); break
    res['party'] = heroes()
    h.r.save(os.path.join(out, 's%02d.st' % n))
    h.shot(os.path.join(out, 'b%02d.png' % n))
    for k in range(2):
        if not h.end_phase(): res['notes'].append('phase %d did not finish' % (k + 1))
        if h.exception(): break
        if h.scenario() != n - 1: break
    if h.exception(): res['notes'].append('EXCEPTION'); log.append(res); break
    if st() in ('000139f8', '000130e2') and h.scenario() == n - 1:
        res['notes'].append('defeat during the 2 test turns'); log.append(res); break
    for step in plan(n) * 3:
        if h.scenario() == n: break
        if step[0] == 'kill': h.kill_enemies()
        elif step[0] == 'move': h.move_char(step[1], step[2], step[3])
        elif step[0] == 'turn': h.set_turn(step[1])
        for _ in range(6):
            h.r.run(120); h.finish_dialogs(80)
            if h.scenario() == n or h.exception(): break
    if h.scenario() != n:
        res['notes'].append('no victory'); log.append(res); break
    if n == 40:
        res['ok'] = True; log.append(res); break
    # result screen, save menu, briefing -> prep (hire screen)
    for i in range(60):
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
        if h.exception(): break
    if st() != '000139f8':
        res['notes'].append('did not reach the prep screen (state %s)' % st()); log.append(res); break
    h.r.run(60); h.shot(os.path.join(out, 'p%02d.png' % (n + 1)))
    prep_and_deploy()
    res['ok'] = not h.exception()
    res['sec'] = round(time.time() - t0, 1)
    log.append(res)
    print(n, 'ok' if res['ok'] else 'FAIL', res['party'], '; '.join(res['notes']), flush=True)
json.dump(log, open('out/test/campaign.json', 'w'), indent=1)
print('reached scenario', log[-1]['n'], 'notes', log[-1]['notes'])
