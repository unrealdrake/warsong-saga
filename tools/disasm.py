# Recursive-descent 68000 disassembler for the Warsong ROM (capstone based)
import sys, capstone, re
from capstone import m68k
R=open(sys.argv[1],'rb').read()
md=capstone.Cs(capstone.CS_ARCH_M68K, capstone.CS_MODE_M68K_000)
md.detail=True
def u32(a): return int.from_bytes(R[a:a+4],'big')
todo=set(); labels={}
for v in range(0,0x100,4):
    a=u32(v)
    if 0x200<=a<len(R): todo.add(a); labels.setdefault(a,'vec_%02x'%v)
for a in sys.argv[2:]: todo.add(int(a,16))
code={}; 
TERM={'rts','rte','rtr','jmp','bra'}
while todo:
    a=todo.pop()
    while a<len(R) and a not in code and a%2==0:
        try: ins=next(md.disasm(R[a:a+10],a,1))
        except StopIteration: break
        code[a]=ins
        mn=ins.mnemonic.split('.')[0]
        if mn in('jsr','bsr','jmp') or mn.startswith('b') or mn.startswith('db'):
            for op in ins.operands:
                t=None
                if op.type==m68k.M68K_OP_BR_DISP: t=a+2+op.br_disp.disp
                elif op.type==m68k.M68K_OP_MEM and op.address_mode in(m68k.M68K_AM_ABSOLUTE_DATA_LONG,m68k.M68K_AM_ABSOLUTE_DATA_SHORT): t=op.mem.address if hasattr(op.mem,'address') else None
                if t is None:
                    m=re.search(r'\$([0-9a-f]+)\.?[lw]?$',ins.op_str)
                    if m and mn in('jsr','jmp'): t=int(m.group(1),16)
                if t is not None and 0<=t<len(R):
                    todo.add(t); labels.setdefault(t,('sub_%x' if mn in('jsr','bsr') else 'loc_%x')%t)
        a+=ins.size
        if mn in TERM: break
out=open(sys.argv[1]+'.asm','w')
prev=None
for a in sorted(code):
    if prev is not None and a!=prev: out.write('\n')
    if a in labels: out.write('%s:\n'%labels[a])
    i=code[a]; out.write('  %06x  %-8s %s\n'%(a,i.mnemonic,i.op_str)); prev=a+i.size
print(len(code),'instructions')
