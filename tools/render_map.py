import sys; sys.path.insert(0,'tools')
from gfx import *
def find_ts(tid):
    a=0x23f10
    while w(a)!=tid: a+=18
    return a
def decode_map(s):
    p=l(0x23e96+4*s); o,W,H=w(p),w(p+2),w(p+4); p+=6; out=[]
    while len(out)<W*H:
        b=R[p]; p+=1
        if b==0xfe: out+=[R[p+1]]*R[p]; p+=2
        else: out.append(b)
    return o,W,H,out
def render(s,big=False,path=None):
    o,W,H,t=decode_map(s); d=find_ts(w(0x23ee6+2*s))
    A=decode_res(w(d+(6 if big else 2))); B=decode_res(w(d+(8 if big else 4)))
    gfx=A+B; pal=palette(0x23df4); n=3 if big else 2
    S=8*n; img=bytearray(W*S*H*S*3)
    for y in range(H):
        for x in range(W):
            v=t[y*W+x]&0x7f if o==1 else t[x*H+y]&0x7f
            for ty in range(n):
                for tx in range(n):
                    px=tile_px(gfx,v*n*n+ty*n+tx)
                    for py in range(8):
                        for pxx in range(8):
                            c=pal[px[py*8+pxx]]; X=x*S+tx*8+pxx; Y=y*S+ty*8+py
                            img[(Y*W*S+X)*3:(Y*W*S+X)*3+3]=bytes(c)
    write_png(path or 'out/map%02d.png'%s,W*S,H*S,img)
if __name__=='__main__':
    for s in map(int,sys.argv[1:]): render(s)
