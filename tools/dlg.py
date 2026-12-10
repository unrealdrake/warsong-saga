"""Parse Warsong dialogue scripts (runner $15456). python tools/dlg.py ROM [addr]"""
import struct, sys, re

def scripts(d):
    out = {}
    for i in range(0, 0x40000, 2):
        if d[i:i+2] == b'\x21\xfc' and d[i+6:i+8] == b'\xe8\xce':
            a = struct.unpack('>I', d[i+2:i+6])[0]
            out.setdefault(a, []).append(i)
    return out

def parse(d, a):
    lines = []
    while True:
        if a & 1: a += 1
        sp = struct.unpack('>H', d[a:a+2])[0]; a += 2
        if sp & 0x8000: return lines, a
        t = []
        for k in range(2):
            s = bytearray()
            while d[a] != 0xff: s.append(d[a]); a += 1
            a += 1
            t.append(bytes(s))
        lines.append((sp, t[0], t[1]))

def txt(b):
    return ''.join(chr(c) if 0x20 <= c < 0x7f else '|' if c == 0x0d else '{%02x}' % c for c in b).replace('||', '/')

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    S = scripts(d)
    for a in sorted(S):
        ls, e = parse(d, a)
        print('== %x (refs %s) end %x' % (a, ','.join('%x' % r for r in S[a]), e))
        for sp, t1, t2 in ls:
            print('  %03x %s %s' % (sp, txt(t1), ('  ||2: ' + txt(t2)) if t2 else ''))
