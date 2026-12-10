import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from gfx import *
from PIL import Image, ImageDraw
CR = [0x000,0x09c,0x053,0x00c,0x00a,0x124,0x022,0x011,0x15b,0x05d,0x180,0x080,0x092,0x049,0x000,0x1ff]
PAL = [(((c)&7)*36, ((c>>3)&7)*36, ((c>>6)&7)*36) for c in CR]
PAL[0] = (255, 0, 255)
def tiles_img(g, cols=22, z=3):
    n = len(g)//32
    im = Image.new('RGB', (cols*8, ((n+cols-1)//cols)*8))
    for t in range(n):
        px = tile_px(g, t)
        for i, v in enumerate(px): im.putpixel(((t%cols)*8+i%8, (t//cols)*8+i//8), PAL[v])
    return im.resize((im.width*z, im.height*z), Image.NEAREST)
def frame(g, f, layout):
    im = Image.new('RGB', (16, 16))
    for k, (tx, ty) in enumerate(layout):
        px = tile_px(g, f*4+k)
        for i, v in enumerate(px): im.putpixel((tx*8+i%8, ty*8+i//8), PAL[v])
    return im
if __name__ == '__main__':
    out = Image.new('RGB', (22*8*3, 40*8*3), (30,30,30)); y = 0
    for res in map(int, sys.argv[1:]):
        g = decode_res(res); im = tiles_img(g)
        out.paste(im, (0, y)); y += im.height + 6
    out.crop((0,0,out.width,y)).save('out/spr.png')
