import subprocess, sys, os, time
rom, turns, out, mode = sys.argv[1], sys.argv[2], sys.argv[3], (sys.argv[4] if len(sys.argv) > 4 else '')
scen = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else list(range(1, 41))
J = int(os.environ.get("J","6")); procs = {}
here = os.path.dirname(os.path.abspath(__file__))
while scen or procs:
    while scen and len(procs) < J:
        n = scen.pop(0)
        args = [sys.executable, os.path.join(here, 'observe.py'), rom, str(n), turns, out] + ([mode] if mode else [])
        procs[n] = (subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True), time.time())
    for n, (p, t0) in list(procs.items()):
        if p.poll() is not None:
            print(n, p.stdout.read().strip().splitlines()[-1:] , flush=True); del procs[n]
        elif time.time() - t0 > 900:
            p.kill(); print(n, 'TIMEOUT', flush=True); del procs[n]
    time.sleep(1)
