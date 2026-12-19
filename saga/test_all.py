"""Play every scenario in the real emulator core (debug build with an exception trap).

python saga/test_all.py out/dbg.gen [first last] [-j N]
For each scenario: new game -> jump -> deploy -> intro -> one full enemy phase -> force the victory
condition (kill / move into the goal area / set the turn) -> check that the game advanced to the next scenario.
Writes out/test/report.json and a screenshot per scenario.
"""
import os, sys, json, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def plan(n):
    """victory recipes derived from the scenario's own events"""
    import story1c, story2
    spec = ([s for s in story1c.P1 if s['n'] == n] + [s for s in story2.SCEN if s['n'] == n])[0]
    steps = []
    for cond, acts in spec['events']:
        if not any(a[0] == 'win' for a in acts):
            continue
        k = cond[0]
        if k in ('dead', 'alldead', 'left'): steps.append(('kill',))
        elif k == 'rect': steps.append(('move', 0, (cond[1] + cond[3]) // 2, (cond[2] + cond[4]) // 2))
        elif k == 'charrect': steps.append(('move', cond[1], (cond[2] + cond[4]) // 2, (cond[3] + cond[5]) // 2))
        elif k in ('turn', 'turnge'): steps.append(('turn', cond[1]))
    order = {'move': 0, 'turn': 1, 'kill': 2}
    return sorted(set(steps), key=lambda s: order[s[0]])


def run_one(rom, n, outdir):
    from harness import Harness
    res = dict(n=n, ok=False, notes=[])
    h = Harness(rom)
    # story heroes (also as guests: Tiberon S6, Calais S29, Lance S39) lose the game when they fall; the test player only
    # waits, so keep them alive like Garett (not the guests of S1: reviving them mid-combat stalls the enemy phase)
    h.protect_heroes = True
    h.protect_guests = n in (6, 29, 39)
    h.start_scenario(n)
    h.r.run(300)
    res['intro_done'] = h.finish_dialogs()
    res['intro_event'] = bool(h.w(0xE8D4) & 1)
    if h.scenario() != n - 1: res['notes'].append('wrong scenario %d' % h.scenario())
    h.shot(os.path.join(outdir, 's%02d_a.png' % n))
    ram = h.ram(); gp = h.l(0xFF311A, ram) & 0xFFFF      # test party is weak: make Garett a level 9 Bastion
    if gp and ram[gp + 1] == 0:
        h.r.poke(0xFF0000 + gp, bytes([97])); h.r.poke(0xFF0000 + gp + 8, bytes([9]))
    res['units'] = [(u['g'], u['char'], u['cls'], u['x'], u['y']) for u in h.units()]
    if h.exception(): res['notes'].append('exception after intro'); return res
    turns = int(os.environ.get('TURNS', '1'))
    for k in range(turns):
        res['phase'] = h.end_phase()
        if h.exception(): res['notes'].append('exception in enemy phase %d' % (k + 1)); return res
        if not res['phase'] and bytes(h.ram()[0x8010:0x8014]).hex() in ('000139f8', '000130e2'):
            res['lost'] = h.turn(); res['notes'].append('defeat on turn %d (lose condition; the test player only waits)' % h.turn())
            res['phase'] = True; break
        if h.scenario() != n - 1:
            res['notes'].append('scenario ended during turn %d (scenario now %d)' % (k + 1, h.scenario())); break
    h.shot(os.path.join(outdir, 's%02d_b.png' % n))
    if not res['phase']: res['notes'].append('enemy phase did not finish (turn %d)' % h.turn())
    if res.get('lost'):
        h.shot(os.path.join(outdir, 's%02d_c.png' % n)); return res
    for step in plan(n) * 3:
        if h.scenario() == n: break
        if step[0] == 'kill': h.kill_enemies()
        elif step[0] == 'move':
            ch = step[1]
            if not h.move_char(ch, step[2], step[3]): res['notes'].append('cannot move char %d' % ch)
        elif step[0] == 'turn': h.set_turn(step[1])
        for _ in range(6):
            h.r.run(120)
            h.finish_dialogs(80)
            if h.scenario() == n or h.exception(): break
        if h.exception(): res['notes'].append('exception during victory'); break
    res['spells'] = sorted(h.spells)
    res['ok'] = h.scenario() == n and not h.exception()
    if not res['ok'] and h.scenario() != n: res['notes'].append('no victory (scenario %d, turn %d)' % (h.scenario(), h.turn()))
    h.shot(os.path.join(outdir, 's%02d_c.png' % n))
    return res


if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]
    if args and args[0] == '--one':
        rom, n, outdir = args[1], int(args[2]), args[3]
        t = time.time()
        r = run_one(rom, n, outdir)
        r['sec'] = round(time.time() - t, 1)
        print('RESULT ' + json.dumps(r))
        sys.exit(0)
    jobs = 4
    if '-j' in args:
        i = args.index('-j'); jobs = int(args[i + 1]); del args[i:i + 2]
    rom = args[0] if args else os.path.join(HERE, '..', 'out', 'dbg.gen')
    lo, hi = (int(args[1]), int(args[2])) if len(args) > 2 else (1, 40)
    outdir = os.path.join(HERE, '..', 'out', 'test'); os.makedirs(outdir, exist_ok=True)
    todo, running, results = list(range(lo, hi + 1)), [], []
    while todo or running:
        while todo and len(running) < jobs:
            n = todo.pop(0)
            p = subprocess.Popen([sys.executable, __file__, '--one', rom, str(n), outdir], stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, errors="replace")
            running.append((n, p, time.time()))
        for item in list(running):
            n, p, t0 = item
            if p.poll() is not None:
                out = p.stdout.read()
                line = [l for l in out.splitlines() if l.startswith('RESULT ')]
                r = json.loads(line[0][7:]) if line else dict(n=n, ok=False, notes=['crashed: ' + out[-300:]])
                results.append(r); running.remove(item)
                print('%2d %s %s %s' % (n, 'PASS' if r['ok'] else ('LOST' if r.get('lost') else 'FAIL'), r.get('sec', ''), '; '.join(r['notes'])), flush=True)
            elif time.time() - t0 > 600:
                p.kill(); running.remove(item)
                results.append(dict(n=n, ok=False, notes=['timeout'])); print('%2d TIMEOUT' % n, flush=True)
        time.sleep(0.5)
    results.sort(key=lambda r: r['n'])
    json.dump(results, open(os.path.join(outdir, 'report.json'), 'w'), indent=1)
    print('passed %d/%d' % (sum(r['ok'] for r in results), len(results)))
    print('spells seen:', sorted(set(x for r in results for x in r.get('spells', []))))
