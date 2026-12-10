"""Print lines of the linear disassembly between two addresses: python tools/da.py START [END|+N]"""
import sys, bisect, os
L = os.path.join(os.path.dirname(__file__), '..', 'rom', 'Warsong (USA).gen.lin.asm')
s = int(sys.argv[1], 16)
e = s + int(sys.argv[2][1:], 16) if len(sys.argv) > 2 and sys.argv[2].startswith('+') else int(sys.argv[2], 16) if len(sys.argv) > 2 else s + 0x80
for ln in open(L):
    t = ln[2:8]
    try: a = int(t, 16)
    except ValueError: continue
    if a >= e: break
    if a >= s: print(ln.rstrip())
