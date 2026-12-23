"""Call one routine of the built ROM in a 68000 emulator (unicorn) with given registers and memory."""
import ctypes
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_PROT_ALL
from unicorn import m68k_const as M

RAM, STACK, STOP = 0xFF0000, 0xFFF000, 0x3FFFF0
REGS = {f'{t}{i}': getattr(M, f'UC_M68K_REG_{t.upper()}{i}') for t in 'da' for i in range(8)}


class Machine:
    def __init__(self, rom):
        self.u = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(M.UC_CPU_M68K_M68000)      # the default model is a ColdFire
        self.u.mem_map(0, 0x400000)
        self.u.mem_write(0, bytes(rom))
        self.ram = ctypes.create_string_buffer(0x10000)     # one RAM, seen at $FF0000 and (short addresses,
        for base in (RAM, 0xFFFF0000):                      # sign-extended) at $FFFF0000, as on the console
            self.u.mem_map_ptr(base, 0x10000, UC_PROT_ALL, self.ram)

    def write(self, a, data):
        self.u.mem_write(a, bytes(data))

    def read(self, a, n):
        return bytes(self.u.mem_read(a, n))

    def call(self, addr, **regs):
        """returns {register: value} after the routine's rts"""
        sp = STACK - 4
        self.u.mem_write(sp, STOP.to_bytes(4, 'big'))
        self.u.reg_write(M.UC_M68K_REG_A7, sp)
        for k, v in regs.items():
            self.u.reg_write(REGS[k], v)
        self.u.emu_start(addr, STOP, count=2_000_000)
        if self.u.reg_read(M.UC_M68K_REG_PC) != STOP:
            raise AssertionError(f'routine ${addr:X} did not return')
        return {k: self.u.reg_read(v) for k, v in REGS.items()}
