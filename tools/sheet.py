import sys; sys.path.insert(0,'tools')
from gfx import *
from render_map import find_ts
# sheet: rows = tilesets 1..9, 50 tiles each, 16px tiles scaled x2, gap
Z=2; T=16*Z; G=4; cols=50
Wd=cols*(T+G); Hd=9*(T+G)
img=bytearray(Wd*Hd*3)
for r,tid in enumerate(range(1,10)):
    d=find_ts(tid); gfx=decode_res(w(d+2))+decode_res(w(d+4)); pal=palette(0x23df4)
    for v in range(50):
        for ty in range(2):
            for tx in range(2):
                px=tile_px(gfx,v*4+ty*2+tx)
                for py in range(8):
                    for qx in range(8):
                        c=pal[px[py*8+qx]]
                        for zy in range(Z):
                            for zx in range(Z):
                                X=v*(T+G)+(tx*8+qx)*Z+zx; Y=r*(T+G)+(ty*8+py)*Z+zy
                                img[(Y*Wd+X)*3:(Y*Wd+X)*3+3]=bytes(c)
write_png('out/tiles.png',Wd,Hd,img)
for tid in range(1,10):
    print(tid, ' '.join('%d:%d'%(i,R[0x23fb2+0x32*(tid-1)+i]) for i in range(50)))
