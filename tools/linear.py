import sys,capstone
R=open(sys.argv[1],'rb').read()
start=int(sys.argv[2],16) if len(sys.argv)>2 else 0x200
end=int(sys.argv[3],16) if len(sys.argv)>3 else len(R)
md=capstone.Cs(capstone.CS_ARCH_M68K, capstone.CS_MODE_M68K_000)
o=sys.argv[4] if len(sys.argv)>4 else sys.argv[1]+'.lin.asm'
out=sys.stdout if o=='-' else open(o,'w')
a=start
while a<end:
    try: i=next(md.disasm(R[a:a+10],a,1))
    except StopIteration:
        out.write('  %06x  dc.w     $%04x\n'%(a,int.from_bytes(R[a:a+2],'big'))); a+=2; continue
    out.write('  %06x  %-8s %s\n'%(a,i.mnemonic,i.op_str)); a+=i.size
