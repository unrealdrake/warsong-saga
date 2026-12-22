"""External pixel-art linters over our sprites. See README.md. review({name: [frames of palette indices]}) -> findings"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'saga'))
from pixelart import RGB0
def review(sets):
    j = {str(n): [dict(w=len(f[0]), h=len(f), px=[(RGB0[v][0] << 16 | RGB0[v][1] << 8 | RGB0[v][2]) if v else -1 for r in f for v in r]) for f in fs] for n, fs in sets.items()}
    p = subprocess.run(['node', '--disable-warning=ExperimentalWarning', os.path.join(HERE, 'lint.mjs')], input=json.dumps(j), capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr)
    return json.loads(p.stdout)
def rate(res, frames):
    """findings per 100 opaque pixels"""
    n = sum(v != 0 for f in frames for r in f for v in r) / 100
    return {k: round(sum(len(r[k]) if isinstance(r[k], list) else r[k] for r in res) / n, 1) for k in res[0]}
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); L = '.ldsbcuyrgGmpnkw'
    d = {n: [[[L.index(v) if isinstance(v, str) else v for v in r] for r in f] for f in fs] for n, fs in d.items()}
    for n, r in review(d).items(): print(n, rate(r, d[n]))
