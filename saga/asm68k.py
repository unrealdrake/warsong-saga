"""Tiny two-pass 68000 assembler for the subset of instructions the Saga patches need.

    from asm68k import assemble
    code, labels = assemble(src, org=0x80000, sym={'FOO': 0x1234})

Syntax (Motorola-ish):  label:  op.size  src,dst   ; comment
  EA: d0 a0 (a0) (a0)+ -(a0) 4(a0) 4(a0,d1.w) $1234.w $123456.l / label (=abs.l) #imm
  Branches (bra/bsr/bcc/dbra) always use 16-bit displacement.
  Directives: dc.b/dc.w/dc.l values..., even, align N.
Numbers: $hex, 0x.., decimal, -n, symbols, simple a+b / a-b expressions.
"""
import re

REGS = {**{f'd{i}': ('d', i) for i in range(8)}, **{f'a{i}': ('a', i) for i in range(8)}, 'sp': ('a', 7)}
CC = {'t': 0, 'f': 1, 'hi': 2, 'ls': 3, 'cc': 4, 'hs': 4, 'cs': 5, 'lo': 5, 'ne': 6, 'eq': 7,
      'vc': 8, 'vs': 9, 'pl': 10, 'mi': 11, 'ge': 12, 'lt': 13, 'gt': 14, 'le': 15}
SZ = {'b': 0, 'w': 1, 'l': 2}


class AsmError(Exception):
    pass


def split_ops(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


class Asm:
    def __init__(self, org, sym):
        self.org = org
        self.sym = dict(sym or {})
        self.labels = {}

    # ---------- expressions ----------
    def val(self, s, final):
        s = s.strip()
        toks = re.split(r'(?<=[^\s+\-*])\s*([+\-])\s*', s)
        total, sign = 0, 1
        for t in toks:
            if t == '+': sign = 1; continue
            if t == '-': sign = -1; continue
            total += sign * self.atom(t.strip(), final)
        return total

    def atom(self, t, final):
        neg = t.startswith('-')
        if neg: t = t[1:]
        if t.startswith('$'): v = int(t[1:], 16)
        elif t.lower().startswith('0x'): v = int(t, 16)
        elif re.fullmatch(r'\d+', t): v = int(t)
        elif t in self.labels: v = self.labels[t]
        elif t in self.sym: v = self.sym[t]
        elif not final: v = 0
        else: raise AsmError('unknown symbol ' + t)
        return -v if neg else v

    # ---------- effective addresses ----------
    def ea(self, s, size, final):
        """return (mode, reg, ext_words(list of (nbytes,value)))"""
        s = s.strip(); ls = s.lower()
        if ls in REGS:
            k, n = REGS[ls]
            return (0 if k == 'd' else 1, n, [])
        if s.startswith('#'):
            v = self.val(s[1:], final)
            return (7, 4, [(4 if size == 2 else 2, v & (0xFFFFFFFF if size == 2 else (0xFF if size == 0 else 0xFFFF)))])
        m = re.fullmatch(r'\((a[0-7]|sp)\)', ls)
        if m: return (2, REGS[m.group(1)][1], [])
        m = re.fullmatch(r'\((a[0-7]|sp)\)\+', ls)
        if m: return (3, REGS[m.group(1)][1], [])
        m = re.fullmatch(r'-\((a[0-7]|sp)\)', ls)
        if m: return (4, REGS[m.group(1)][1], [])
        m = re.fullmatch(r'(.*)\((a[0-7]|sp|pc)\s*,\s*([da][0-7])(\.[wl])?\)', s, re.I)
        if m:
            d = self.val(m.group(1) or '0', final) if m.group(1).strip() else 0
            xk, xn = REGS[m.group(3).lower()]
            ext = ((1 if xk == 'a' else 0) << 15) | (xn << 12) | ((1 if (m.group(4) or '').lower() == '.l' else 0) << 11) | (d & 0xFF)
            if m.group(2).lower() == 'pc': raise AsmError('pc-index unsupported')
            return (6, REGS[m.group(2).lower()][1], [(2, ext)])
        m = re.fullmatch(r'(.*)\((a[0-7]|sp)\)', s, re.I)
        if m:
            d = self.val(m.group(1), final)
            return (5, REGS[m.group(2).lower()][1], [(2, d & 0xFFFF)])
        m = re.fullmatch(r'(.*)\.w', s, re.I)
        if m:
            return (7, 0, [(2, self.val(m.group(1), final) & 0xFFFF)])
        m = re.fullmatch(r'(.*)\.l', s, re.I)
        v = self.val(m.group(1) if m else s, final)
        return (7, 1, [(4, v & 0xFFFFFFFF)])

    # ---------- encoding ----------
    def enc(self, op, args, pc, final):
        out = []
        W = lambda v: out.append((2, v & 0xFFFF))
        def E(ext):
            out.extend(ext)
        base, _, size = op.partition('.')
        base = base.lower(); size = size.lower() or 'w'
        sz = SZ.get(size, 1)
        A = split_ops(args) if args else []

        def ea(i, s=sz):
            return self.ea(A[i], s, final)

        if base in ('dc',):
            for a in A:
                if a.startswith('"'):
                    for ch in a[1:-1]: out.append((1, ord(ch)))
                    continue
                v = self.val(a, final)
                out.append(({'b': 1, 'w': 2, 'l': 4}[size], v & {'b': 0xFF, 'w': 0xFFFF, 'l': 0xFFFFFFFF}[size]))
            return out
        if base == 'rts': W(0x4E75); return out
        if base == 'nop': W(0x4E71); return out
        if base == 'move' or base == 'movea':
            m1, r1, x1 = ea(0); m2, r2, x2 = ea(1)
            code = {0: 0x1000, 1: 0x3000, 2: 0x2000}[sz]
            W(code | (r2 << 9) | (m2 << 6) | (m1 << 3) | r1); E(x1); E(x2); return out
        if base == 'moveq':
            v = self.val(A[0][1:], final); _, r, _ = ea(1)
            W(0x7000 | (r << 9) | (v & 0xFF)); return out
        if base == 'lea':
            m, r, x = ea(0, 2); _, an, _ = ea(1)
            W(0x41C0 | (an << 9) | (m << 3) | r); E(x); return out
        if base == 'pea':
            m, r, x = ea(0, 2); W(0x4840 | (m << 3) | r); E(x); return out
        if base in ('jsr', 'jmp'):
            m, r, x = ea(0, 2); W((0x4E80 if base == 'jsr' else 0x4EC0) | (m << 3) | r); E(x); return out
        if base in ('clr', 'tst', 'neg', 'not'):
            m, r, x = ea(0); code = {'clr': 0x4200, 'tst': 0x4A00, 'neg': 0x4400, 'not': 0x4600}[base]
            W(code | (sz << 6) | (m << 3) | r); E(x); return out
        if base == 'ext':
            _, r, _ = ea(0); W((0x4880 if sz == 1 else 0x48C0) | r); return out
        if base == 'exg':
            (k1, n1), (k2, n2) = REGS[A[0].lower()], REGS[A[1].lower()]
            if k1 == k2: W(0xC100 | (n1 << 9) | (0x40 if k1 == 'd' else 0x48) | n2)
            else:
                if k1 == 'a': (k1, n1), (k2, n2) = (k2, n2), (k1, n1)
                W(0xC188 | (n1 << 9) | n2)
            return out
        if base == 'swap':
            _, r, _ = ea(0); W(0x4840 | r); return out
        if base in ('addq', 'subq'):
            v = self.val(A[0][1:], final) & 7; m, r, x = ea(1)
            W((0x5000 if base == 'addq' else 0x5100) | (v << 9) | (sz << 6) | (m << 3) | r); E(x); return out
        if base in ('addi', 'subi', 'cmpi', 'andi', 'ori', 'eori'):
            code = {'ori': 0x0000, 'andi': 0x0200, 'subi': 0x0400, 'addi': 0x0600, 'eori': 0x0A00, 'cmpi': 0x0C00}[base]
            m0, r0, imm = ea(0); m, r, x = ea(1)
            W(code | (sz << 6) | (m << 3) | r); E(imm); E(x); return out
        if base in ('add', 'sub', 'cmp', 'and', 'or', 'adda', 'suba', 'cmpa'):
            m2, r2, x2 = ea(1)
            if base in ('adda', 'suba', 'cmpa') or m2 == 1:
                code = {'add': 0xD0C0, 'adda': 0xD0C0, 'sub': 0x90C0, 'suba': 0x90C0, 'cmp': 0xB0C0, 'cmpa': 0xB0C0}[base]
                m, r, x = ea(0)
                W(code | (r2 << 9) | ((1 if sz == 2 else 0) << 8) | (m << 3) | r); E(x); return out
            code = {'add': 0xD000, 'sub': 0x9000, 'cmp': 0xB000, 'and': 0xC000, 'or': 0x8000}[base]
            if m2 == 0:
                m, r, x = ea(0)
                W(code | (r2 << 9) | (sz << 6) | (m << 3) | r); E(x); return out
            m1, r1, _ = ea(0)
            assert m1 == 0 and base != 'cmp'
            W(code | (r1 << 9) | ((4 + sz) << 6) | (m2 << 3) | r2); E(x2); return out
        if base == 'eor':                       # eor.size Dn,<ea>
            _, dn, _ = ea(0); m, r, x = ea(1)
            W(0xB100 | (dn << 9) | (sz << 6) | (m << 3) | r); E(x); return out
        if base in ('mulu', 'muls', 'divu', 'divs'):
            m, r, x = ea(0, 1); _, dn, _ = ea(1)
            code = {'mulu': 0xC0C0, 'muls': 0xC1C0, 'divu': 0x80C0, 'divs': 0x81C0}[base]
            W(code | (dn << 9) | (m << 3) | r); E(x); return out
        if base in ('lsl', 'lsr', 'asl', 'asr'):
            typ = {'asr': (0, 0), 'asl': (0, 1), 'lsr': (1, 0), 'lsl': (1, 1)}[base]
            _, dn, _ = ea(1)
            if A[0].startswith('#'):
                c = self.val(A[0][1:], final) & 7
                W(0xE000 | (c << 9) | (typ[1] << 8) | (sz << 6) | (typ[0] << 3) | dn)
            else:
                _, cr, _ = ea(0)
                W(0xE000 | (cr << 9) | (typ[1] << 8) | (sz << 6) | 0x20 | (typ[0] << 3) | dn)
            return out
        if base in ('btst', 'bset', 'bclr', 'bchg'):
            t = {'btst': 0, 'bchg': 1, 'bclr': 2, 'bset': 3}[base]
            m, r, x = ea(1, 0)
            if A[0].startswith('#'):
                W(0x0800 | (t << 6) | (m << 3) | r); W(self.val(A[0][1:], final) & 0xFF); E(x)
            else:
                _, dn, _ = ea(0)
                W(0x0100 | (dn << 9) | (t << 6) | (m << 3) | r); E(x)
            return out
        if base == 'movem':
            if A[0].lower().startswith(('d', 'a')) and not A[0].startswith('('):
                regs, dst, todst = A[0], A[1], True
            else:
                regs, dst, todst = A[1], A[0], False
            mask = 0
            for part in regs.lower().split('/'):
                if '-' in part:
                    a, b = part.split('-'); ka, na = REGS[a]; kb, nb = REGS[b]
                    for i in range((0 if ka == 'd' else 8) + na, (0 if kb == 'd' else 8) + nb + 1): mask |= 1 << i
                else:
                    k, n = REGS[part]; mask |= 1 << ((0 if k == 'd' else 8) + n)
            m, r, x = self.ea(dst, 2, final)
            if m == 4:   # predecrement: reversed mask
                mask = int('{:016b}'.format(mask)[::-1], 2)
            W(0x4880 | ((0 if todst else 1) << 10) | ((1 if sz == 2 else 0) << 6) | (m << 3) | r); W(mask); E(x)
            return out
        if base == 'dbra' or base == 'dbf':
            _, dn, _ = ea(0); tgt = self.val(A[1], final)
            W(0x51C8 | dn); W(tgt - (pc + 2)); return out
        if base in ('bra', 'bsr') or base[1:] in CC and base[0] == 'b':
            tgt = self.val(A[0], final)
            cond = 0 if base == 'bra' else 1 if base == 'bsr' else CC[base[1:]]
            disp = tgt - (pc + 2)
            if final and not -32768 <= disp < 32768: raise AsmError('branch too far')
            W(0x6000 | (cond << 8)); W(disp); return out
        raise AsmError('unsupported ' + op)

    def run(self, src):
        lines = []
        for raw in src.splitlines():
            line = raw.split(';')[0].rstrip()
            if not line.strip(): continue
            lab = None
            m = re.match(r'^\s*([A-Za-z_.][\w.]*):(.*)$', line)
            if m:
                lab, line = m.group(1), m.group(2)
            parts = line.strip().split(None, 1)
            lines.append((lab, parts[0] if parts else None, parts[1] if len(parts) > 1 else ''))
        for final in (False, True):
            pc = self.org; code = bytearray()
            for lab, op, args in lines:
                if lab:
                    if not final: self.labels[lab] = pc
                    elif self.labels[lab] != pc: raise AsmError('phase error at ' + lab)
                if not op: continue
                if op == 'even':
                    if pc & 1: code.append(0); pc += 1
                    continue
                if op == 'align':
                    n = self.val(args, final)
                    while pc % n: code.append(0); pc += 1
                    continue
                for nb, v in self.enc(op, args, pc, final):
                    code += v.to_bytes(nb, 'big'); pc += nb
            if not final: continue
        return bytes(code), dict(self.labels)


def assemble(src, org, sym=None):
    a = Asm(org, sym)
    return a.run(src)


if __name__ == '__main__':
    from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_000
    src = '''
start: movem.l d1-d7/a0-a6,-(sp)
    move.l 60(sp),a0
    move.w (a0)+,d0
    cmpi.w #$1,$aeb2.w
    beq.w start
    move.w 2(a1),d1
    lea $ff517c.l,a2
    move.l (a2,d1.w),a3
    btst #1,2(a3)
    bset d1,d2
    move.w d1,$ffffe8d4.l
    move.l #$15456,d0
    jsr $485e.l
    addq.w #1,$aec8.w
    lsl.w #6,d3
    movem.l (sp)+,d1-d7/a0-a6
    dbra d7,start
    add.w (a3,d0.w),d5
    cmp.b $c(a2),d3
    rts
'''
    code, labs = assemble(src, 0x80000)
    md = Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_000)
    for i in md.disasm(code, 0x80000):
        print('%06x %-8s %s' % (i.address, i.mnemonic, i.op_str))
