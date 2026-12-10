"""Render every scenario map with deploy slots (blue), allies (green), enemies (red), reinforcements (orange)."""
import os
from mapgen import render
from PIL import Image, ImageDraw


def run(b):
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'preview')
    os.makedirs(out, exist_ok=True)
    r = b.rom
    for info in b.SCEN_INFO:
        mi = info['mi']
        grid = [[mi.g[y * mi.W + x] & 0x7F for x in range(mi.W)] for y in range(mi.H)]
        ts = r.u16(0)  # placeholder
        n = info['n']
        ts = int.from_bytes(b.t['tileset'][n - 1], 'big')
        units = [(x, y, (60, 120, 255)) for x, y in info['dep']] + [(a[4], a[5], (60, 220, 60)) for a in info['allies']]
        units += [(e[4], e[5], (230, 40, 40)) for e in info['enemies']]
        for g in info['groups'].values():
            units += [(u[4], u[5], (255, 160, 0)) for u in b.REINF_LISTS[g]]
        render(r, ts, grid, os.path.join(out, 'p%02d.png' % n), units)
