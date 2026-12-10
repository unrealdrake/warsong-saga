"""Balance probe: the game's AI fights for the player in every scenario with a party levelled and promoted
as expected at that point of the campaign.

python saga/ai_probe.py ROM first last [-j N]
Starts from the continuous-run savestates (out/test/campaign/sNN.st: the real party composition and troops),
sets the heroes' level / class tier for the scenario, hands the player's groups to the computer and plays up to
MAXT turns.  Reports: outcome (win / lose / time), turns, how much of each side is left.
The AI is a weak player that ignores objectives, so this finds the extremes: fights the AI wins in a few turns
(too easy) and fights where the expected party is wiped out early (too hard).
"""
import sys, os, json, struct, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MAXT = int(os.environ.get('MAXT', '20'))


def chain_table(rom):
    R = open(rom, 'rb').read()
    import content
    t = {c: struct.unpack('>hh', R[0x2C404 + 4 * c:0x2C408 + 4 * c]) for c in range(79)} if False else {}
    orig = open(os.path.join(HERE, '..', 'rom', 'Warsong (USA).gen'), 'rb').read()
    for c in range(79):
        t[c] = struct.unpack('>hh', orig[0x2C404 + 4 * c:0x2C408 + 4 * c])
    t.update(content.CLASS_CHANGE)
    return t


def expected(n):
    if n <= 20: return min(9, 2 + n // 3), (0 if n < 5 else 1 if n < 12 else 2)
    return min(9, 3 + (n - 20) // 3), 3


def run_one(rom, n):
    from harness import Harness
    h = Harness(rom)
    h.r.load('out/test/campaign/s%02d.st' % n)
    st = lambda: bytes(h.ram()[0x8010:0x8014]).hex()
    chg = chain_table(rom)
    lvl, tier = expected(n)
    ram = h.ram()
    party = []
    for g in range(8):
        p = h.group_ptr(g, ram) & 0xFFFF
        if not p or ram[p + 2] & 0x80 or ram[p + 1] >= 10: continue
        c = ram[p]
        for _ in range(tier):
            o = chg.get(c, (-1, -1))[0]
            if o is None or o < 0: break
            c = o
        h.r.poke(0xFF0000 + p, bytes([c])); h.r.poke(0xFF0000 + p + 8, bytes([lvl]))
        party.append((ram[p + 1], c, lvl))

    def side(player):
        ram = h.ram(); n_ = hp = 0
        for k in range(256):
            p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
            if p and ((k // 16) < 8) == player and not ram[p + 2] & 6:
                hp += ram[p + 3]; n_ += k % 16 == 0
        return n_, hp

    def auto():
        ram = h.ram()
        for k in range(256):
            p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
            if p and k // 16 < 8 and not ram[p + 2] & 0x80:
                h.r.pokew(0xFF5E7C + 2 * (k // 16), 1); h.r.poke(0xFF0000 + p + 2, bytes([ram[p + 2] | 0x80]))
    s0 = dict(player=side(True), enemy=side(False))
    auto()
    outcome, t = 'time', 0
    ram = h.ram(); last_alive = {ram[(h.group_ptr(g, ram) & 0xFFFF) + 1] for g in range(8) if h.group_ptr(g, ram)}
    for t in range(1, MAXT + 1):
        h.end_phase(limit=60000)
        if h.exception(): outcome = 'EXCEPTION'; break
        if h.scenario() == n: outcome = 'win'; break
        if st() in ('000139f8', '000130e2'): outcome = 'lose'; break
        auto()
        ram = h.ram()
        alive = {ram[(h.group_ptr(g, ram) & 0xFFFF) + 1] for g in range(8) if h.group_ptr(g, ram) and not ram[(h.group_ptr(g, ram) & 0xFFFF) + 2] & 6}
        last_alive = alive
    s1 = dict(player=side(True), enemy=side(False)) if outcome in ('time',) else None
    return dict(n=n, party=party, outcome=outcome, turns=t, start=s0, end=s1, alive_before_end=sorted(last_alive))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--one':
        print('RESULT ' + json.dumps(run_one(a[1], int(a[2])))); sys.exit()
    rom, first, last = a[0], int(a[1]), int(a[2])
    j = int(a[a.index('-j') + 1]) if '-j' in a else 4
    todo = [n for n in range(first, last + 1) if os.path.exists('out/test/campaign/s%02d.st' % n)]
    procs, res = {}, []
    while todo or procs:
        while todo and len(procs) < j:
            n = todo.pop(0)
            procs[n] = subprocess.Popen([sys.executable, __file__, '--one', rom, str(n)], stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, text=True)
        for n, p in list(procs.items()):
            if p.poll() is not None:
                line = [l for l in p.stdout.read().splitlines() if l.startswith('RESULT ')]
                r = json.loads(line[0][7:]) if line else dict(n=n, outcome='CRASH')
                res.append(r); del procs[n]
                print(n, r.get('outcome'), 'turn', r.get('turns'), 'start', r.get('start'), 'end', r.get('end'), flush=True)
        time.sleep(1)
    json.dump(sorted(res, key=lambda r: r['n']), open('out/test/ai_probe.json', 'w'), indent=1)
