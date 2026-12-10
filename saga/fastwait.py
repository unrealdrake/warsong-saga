"""Test builds only: game-logic turbo for saga/realrun.py.

The main loop ($46D4) runs one logic step, then waits for VBlank at $4816 (the VBlank handler only sets $FF8000).
With K = word $FF0EF2 >= 2 the wait is skipped K-1 times out of K, so K logic steps run per video frame (the
VDP updates after the wait still run every step). K = 0/1: the original timing. realrun.py sets K only while
the AI plays a phase; prep screens, dialogues and photographs run at normal speed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm68k import assemble

ORG = 0xF0000
SRC = '''
FW:     dc.w    $46fc,$2000
        move.l  d0,-(sp)
        move.w  $ffff0ef2.l,d0
        cmpi.w  #2,d0
        bcs.w   fw_w
        addq.w  #1,$ffff0ef0.l
        cmp.w   $ffff0ef0.l,d0
        bhi.w   fw_s
        clr.w   $ffff0ef0.l
fw_w:   move.l  (sp)+,d0
        clr.w   $ffff8000.l
fw_l:   addq.l  #1,$ae6e.w
        tst.w   $ffff8000.l
        beq.w   fw_l
        rts
fw_s:   move.l  (sp)+,d0
        addq.l  #1,$ae6e.w
        rts
'''


def apply(b):
    """build.py, SAGA_TURBO=1 (test builds only)"""
    r = b.rom
    a = r.alloc(0x50)
    code = assemble(SRC, a)
    if isinstance(code, tuple): code = code[0]
    assert len(code) <= 0x50, len(code)
    r.put(a, code)
    r.patch(0x4816, bytes.fromhex('4ef9') + a.to_bytes(4, 'big') + bytes.fromhex('4e714e71'),
            old=bytes.fromhex('46fc20004279ffff8000'), why='turbo: VBlank wait')


def patch(rom, org=0xF0000):
    """patch an already built ROM (bytearray) in place of a rebuild; checksum fixed"""
    code = assemble(SRC, org)
    if isinstance(code, tuple): code = code[0]
    assert all(x == 0xFF for x in rom[org:org + len(code)]), 'fastwait: ROM space not free'
    rom[org:org + len(code)] = code
    assert rom[0x4816:0x4820] == bytes.fromhex('46fc20004279ffff8000'), rom[0x4816:0x4820].hex()
    rom[0x4816:0x4820] = bytes.fromhex('4ef9') + org.to_bytes(4, 'big') + bytes.fromhex('4e714e71')
    s = sum(int.from_bytes(rom[i:i + 2], 'big') for i in range(0x200, len(rom), 2)) & 0xFFFF
    rom[0x18E:0x190] = s.to_bytes(2, 'big')
    return rom


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    open(dst, 'wb').write(patch(bytearray(open(src, 'rb').read())))
    print(dst)
