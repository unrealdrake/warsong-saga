"""fast RAM access for tools/retro.Retro (slicing byte swap) + harness import"""
import os, sys, ctypes as C
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'saga')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import retro
def _ram(self):
    self.lib.retro_get_memory_data.restype = C.c_void_p
    p = self.lib.retro_get_memory_data(2)
    raw = C.string_at(p, 0x10000)
    b = bytearray(0x10000); b[0::2] = raw[1::2]; b[1::2] = raw[0::2]
    return bytes(b)
retro.Retro.ram = _ram
import harness
