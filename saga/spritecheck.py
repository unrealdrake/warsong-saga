"""Sprites on a scanline in the combat scene: the VDP shows at most 20 sprites and 320 sprite pixels on a line
(H40); past that the sprites later in the link order are dropped on that line (a fighter loses half his body).

    python saga/spritecheck.py ROM [classes...]        e.g. out/near_magic.gen 0-124

For each class: the near ROM's scenario (SAGA_NEAR build), Garett's group and the enemy group next to him both
turned into that class, the attack started, then every frame of the combat the VDP's sprite table (VRAM $F000, 8 bytes a sprite, linked - read from the core's
saved state, Genesis Plus GX keeps VRAM there byte-swapped in words) is read and each visible line counted.
Prints the worst line per class."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SAT = 0xF000
VRAM_AT = 0x12425        # VRAM inside the Genesis Plus GX state (found with the known flame tiles at FXV)
LIMIT_N, LIMIT_PX = 20, 320


def sat(r):
    """the 640-byte sprite table from VRAM, in VDP byte order"""
    import ctypes as C
    lib = r.lib
    lib.retro_serialize_size.restype = C.c_size_t
    n = lib.retro_serialize_size()
    if not hasattr(r, '_sbuf') or len(r._sbuf) != n: r._sbuf = C.create_string_buffer(n)
    lib.retro_serialize(r._sbuf, C.c_size_t(n))
    raw = C.string_at(C.addressof(r._sbuf) + VRAM_AT + SAT, 640)
    out = bytearray(640); out[0::2] = raw[1::2]; out[1::2] = raw[0::2]
    return out


def lines(t):
    """sprite count and pixel width per visible line (0-223) from the sprite table, in link order"""
    n = [0] * 224; px = [0] * 224
    i, seen = 0, set()
    while i not in seen and len(seen) < 80:
        seen.add(i)
        e = 8 * i
        y = ((t[e] << 8) | t[e + 1]) & 0x3FF
        size, link = t[e + 2], t[e + 3] & 0x7F
        h, w = ((size & 3) + 1) * 8, (((size >> 2) & 3) + 1) * 8
        top = y - 128
        for ly in range(max(0, top), min(224, top + h)):
            n[ly] += 1; px[ly] += w
        if link == 0: break
        i = link
    return n, px


FXT = range(0xF280 // 32, 0xFC20 // 32)       # our pop-up letters and effect tiles (mechanics.VRAM, FXV)


def dropped(t, skip_ours=False):
    """sprites the VDP drops (wholly or in part) on some line: [(line, tile, ours)], in link order; and the lines
    where one of our effects is shown"""
    out, fxl = [], set()
    n = [0] * 224; px = [0] * 224
    i, seen = 0, set()
    while i not in seen and len(seen) < 80:
        seen.add(i)
        e = 8 * i
        y = ((t[e] << 8) | t[e + 1]) & 0x3FF
        size, link = t[e + 2], t[e + 3] & 0x7F
        tile = ((t[e + 4] << 8) | t[e + 5]) & 0x7FF
        h, w = ((size & 3) + 1) * 8, (((size >> 2) & 3) + 1) * 8
        ours = tile in FXT
        for ly in range(max(0, y - 128), min(224, y - 128 + h)) if not (ours and skip_ours) else ():
            if ours: fxl.add(ly)
            n[ly] += 1
            if n[ly] > LIMIT_N or px[ly] + w > LIMIT_PX: out.append((ly, tile, ours))
            px[ly] += w
        if link == 0: break
        i = link
    return out, fxl


def worst(t):
    n, px = lines(t)
    ly = max(range(224), key=lambda l: (n[l] > LIMIT_N or px[l] > LIMIT_PX, n[l], px[l]))
    return n[ly], px[ly], ly


def run(rom, cls, frames=700, seq=os.environ.get("SEQ", "C,DOWN,C,DOWN,C,C")):
    from harness import Harness
    h = Harness(rom); h.start_scenario(23); h.r.run(300); h.finish_dialogs()
    ram = h.ram()
    g0 = h.group_ptr(0, ram) & 0xFFFF
    gx, gy = ram[g0 + 0xB], ram[g0 + 0xC]
    near = min((u for u in h.units() if u['g'] >= 8), key=lambda u: abs(u['x'] - gx) + abs(u['y'] - gy))
    for a in (g0, h.group_ptr(near['g'], ram) & 0xFFFF):
        h.r.poke(0xFF0000 + a, bytes([cls]))
    h.r.run(23)
    toks = seq.split(',')
    for t in toks[:-1]: h.tokens(t); h.r.run(40)
    h.tokens(toks[-1])
    best = (0, 0, 0, -1); bad = ours = crowd = 0
    for f in range(frames):
        h.r.run(1)
        t = sat(h.r)
        n, px, ly = worst(t)
        if n > LIMIT_N or px > LIMIT_PX: bad += 1
        if (n, px) > best[:2]: best = (n, px, ly, f)
        d, fxl = dropped(t)
        units = {(l, tl) for l, tl, o in d if not o}
        if units:                              # a fighter loses a part: because of our effects, or the crowd alone
            alone = {(l, tl) for l, tl, o in dropped(t, True)[0]}
            if units - alone: ours += 1
            else: crowd += 1
        if h.exception(): return cls, best, bad, (ours, crowd), 'EXC'
    return cls, best, bad, (ours, crowd), ''


if __name__ == '__main__':
    from multiprocessing import Pool
    rom = sys.argv[1]
    cl = []
    for a in sys.argv[2:] or ['0-124']:
        lo, _, hi = a.partition('-'); cl += list(range(int(lo), int(hi or lo) + 1))
    with Pool(int(os.environ.get('J', 6))) as p:
        res = p.starmap(run, [(rom, c) for c in cl])
    over = 0
    ours_n = 0
    for cls, (n, px, ly, f), bad, (ours, crowd), exc in res:
        flag = 'OURS' if ours else 'crowd' if crowd else 'ok'
        over += bool(bad); ours_n += bool(ours)
        print(f'class {cls:3d}: worst line {ly:3d} {n:2d} sprites {px:3d} px (frame {f}) {flag}: fighters cut in '
              f'{ours} frames with our effects, {crowd} by the crowd alone {exc}')
    print('classes over the limit:', over, 'of', len(res), '- fighters cut with our effects:', ours_n)
