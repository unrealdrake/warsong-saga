import sys, re
a0, a1 = int(sys.argv[1], 16), int(sys.argv[2], 16)
for line in open('code.asm'):
    m = re.match(r'\s+([0-9a-f]{6})\s', line)
    if m:
        a = int(m.group(1), 16)
        if a0 <= a < a1: print(line.rstrip())
        elif a >= a1: break
