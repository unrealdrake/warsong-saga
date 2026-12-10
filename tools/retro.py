"""Minimal headless libretro frontend (ctypes) to run Warsong in a real Mega Drive emulator core.

    from retro import Retro
    r = Retro(core_dll, rom_path)
    r.run(60)                      # 60 frames, no buttons
    r.press('START')               # press + release
    r.shot('out/x.png')            # save current frame
    r.save('state.bin'); r.load('state.bin')

Buttons (Mega Drive pad as mapped by Genesis Plus GX): A, B, C, START, UP, DOWN, LEFT, RIGHT.
"""
import ctypes as C, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import write_png

# RetroPad ids; Genesis Plus GX maps RetroPad Y->A, B->B, A->C
BTN = {'B': 0, 'A': 1, 'SELECT': 2, 'START': 3, 'UP': 4, 'DOWN': 5, 'LEFT': 6, 'RIGHT': 7, 'C': 8}

ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
AUDIOB = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL = C.CFUNCTYPE(None)
INPUT = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)


class GameInfo(C.Structure):
    _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]


class Retro:
    def __init__(self, core, rom, fast=None):
        self.lib = C.CDLL(core)
        self.fast = bool(int(os.environ.get('RETRO_FAST', '0'))) if fast is None else fast
        self.opts = {b'genesis_plus_gx_frameskip': b'manual', b'genesis_plus_gx_frameskip_threshold': b'60'}
        self._abs = None
        self.fmt = 0
        self.frame = None
        self.pressed = set()
        self.sysdir = C.create_string_buffer(os.path.dirname(os.path.abspath(core)).encode())
        self._cbs = [ENV(self._env), VIDEO(self._video), AUDIO(lambda l, r: None),
                     AUDIOB(lambda d, n: n), POLL(lambda: None), INPUT(self._input)]
        L = self.lib
        L.retro_set_environment(self._cbs[0])
        L.retro_init()
        L.retro_set_video_refresh(self._cbs[1]); L.retro_set_audio_sample(self._cbs[2])
        L.retro_set_audio_sample_batch(self._cbs[3]); L.retro_set_input_poll(self._cbs[4])
        L.retro_set_input_state(self._cbs[5])
        data = open(rom, 'rb').read()
        self._rom = C.create_string_buffer(data, len(data))
        gi = GameInfo(os.path.abspath(rom).encode(), C.cast(self._rom, C.c_void_p), len(data), None)
        if not L.retro_load_game(C.byref(gi)):
            raise RuntimeError('core refused the ROM')
        L.retro_serialize_size.restype = C.c_size_t

    def _env(self, cmd, data):
        cmd &= 0xFFFF
        if cmd in (9, 31):                                   # system / save directory
            C.cast(data, C.POINTER(C.c_char_p))[0] = C.cast(self.sysdir, C.c_char_p).value
            return True
        if cmd == 10:                                        # SET_PIXEL_FORMAT
            self.fmt = C.cast(data, C.POINTER(C.c_int))[0]
            return True
        if cmd == 3:                                         # GET_CAN_DUPE
            C.cast(data, C.POINTER(C.c_bool))[0] = True
            return True
        if cmd == 15 and self.fast:                          # GET_VARIABLE: core options for the fast mode
            class Var(C.Structure):
                _fields_ = [('key', C.c_char_p), ('value', C.c_char_p)]
            v = C.cast(data, C.POINTER(Var))[0]
            val = self.opts.get(v.key)
            if val is None: return False
            C.cast(data, C.POINTER(Var))[0].value = val
            return True
        if cmd == 62 and self.fast:                          # SET_AUDIO_BUFFER_STATUS_CALLBACK
            if data:
                fp = C.cast(data, C.POINTER(C.c_void_p))[0]
                self._abs = C.CFUNCTYPE(None, C.c_bool, C.c_uint, C.c_bool)(fp) if fp else None
            return True
        if cmd == 17:                                        # GET_VARIABLE_UPDATE
            C.cast(data, C.POINTER(C.c_bool))[0] = False
            return True
        return False

    def _video(self, data, w, h, pitch):
        # keep only the pointer (the core's frame buffer is static); pixels() copies it when a shot is wanted
        if data:
            self._vptr = (data, w, h, pitch)

    @property
    def frame(self):
        v = getattr(self, '_vptr', None)
        if v is None: return None
        data, w, h, pitch = v
        return (C.string_at(data, pitch * h), w, h, pitch)

    @frame.setter
    def frame(self, value):
        pass

    def _input(self, port, device, index, id_):
        if port != 0 or device != 1:
            return 0
        if id_ == 256:                                       # bitmask query
            return sum(1 << BTN[b] for b in self.pressed)
        return int(any(BTN[b] == id_ for b in self.pressed))

    # --- control ---
    def run(self, frames, *buttons):
        self.pressed = set(buttons)
        abs_ = self._abs
        for _ in range(frames):
            if abs_: abs_(True, 0, True)                     # "audio buffer empty": the core skips rendering
            self.lib.retro_run()
        self.pressed = set()

    def press(self, *buttons, hold=4, after=20):
        self.run(hold, *buttons)
        self.run(after)

    def save(self, path):
        n = self.lib.retro_serialize_size()
        buf = C.create_string_buffer(n)
        assert self.lib.retro_serialize(buf, C.c_size_t(n))
        open(path, 'wb').write(buf.raw)

    def load(self, path):
        d = open(path, 'rb').read()
        buf = C.create_string_buffer(d, len(d))
        assert self.lib.retro_unserialize(buf, C.c_size_t(len(d)))

    def ram(self):
        """64 KB work RAM ($FF0000-$FFFFFF) via RETRO_MEMORY_SYSTEM_RAM."""
        self.lib.retro_get_memory_data.restype = C.c_void_p
        self.lib.retro_get_memory_size.restype = C.c_size_t
        p, n = self.lib.retro_get_memory_data(2), self.lib.retro_get_memory_size(2)
        raw = C.string_at(p, n)
        # Genesis Plus GX keeps 68k RAM byte-swapped in 16-bit words on little-endian hosts
        out = bytearray(n)
        out[0::2] = raw[1::2]; out[1::2] = raw[0::2]
        return bytes(out)

    def poke(self, addr, data):
        """write bytes to 68k RAM ($FFxxxx); the core keeps RAM byte-swapped per 16-bit word"""
        self.lib.retro_get_memory_data.restype = C.c_void_p
        p = self.lib.retro_get_memory_data(2)
        buf = (C.c_ubyte * 0x10000).from_address(p)
        for i, v in enumerate(data):
            buf[((addr + i) & 0xFFFF) ^ 1] = v

    def pokew(self, addr, v):
        self.poke(addr, bytes(((v >> 8) & 255, v & 255)))

    def pixels(self):
        raw, w, h, pitch = self.frame
        try:
            import numpy as np
        except ImportError:
            np = None
        if np is not None and self.fmt != 1:
            v = np.frombuffer(raw, dtype='<u2').reshape(h, pitch // 2)[:, :w].astype(np.uint32)
            if self.fmt == 2:
                r, g, b = (v >> 11) << 3, ((v >> 5) & 63) << 2, (v & 31) << 3
            else:
                r, g, b = ((v >> 10) & 31) << 3, ((v >> 5) & 31) << 3, (v & 31) << 3
            return w, h, np.dstack((r, g, b)).astype(np.uint8).tobytes()
        out = bytearray(w * h * 3)
        for y in range(h):
            row = raw[y * pitch:y * pitch + pitch]
            for x in range(w):
                if self.fmt == 1:
                    b, g, r = row[4 * x], row[4 * x + 1], row[4 * x + 2]
                else:
                    v = row[2 * x] | (row[2 * x + 1] << 8)
                    if self.fmt == 2:
                        r, g, b = (v >> 11) << 3, ((v >> 5) & 63) << 2, (v & 31) << 3
                    else:
                        r, g, b = ((v >> 10) & 31) << 3, ((v >> 5) & 31) << 3, (v & 31) << 3
                out[(y * w + x) * 3:(y * w + x) * 3 + 3] = bytes((r, g, b))
        return w, h, out

    def shot(self, path):
        if self._abs:                                        # make sure the frame on screen was rendered
            abs_ = self._abs; self._abs = None
            for _ in range(2): self.lib.retro_run()
            self._abs = abs_
        w, h, px = self.pixels()
        try:
            from PIL import Image
            Image.frombytes('RGB', (w, h), bytes(px)).save(path, compress_level=1)
        except ImportError:
            write_png(path, w, h, px)
