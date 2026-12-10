"""Warsong (Genesis) graphics decoder: resource table @0x3BA00, types 1 (nibble RLE) and 2 (bitplane/mask)."""
import sys, zlib, struct
R=open('rom/Warsong (USA).gen','rb').read()
w=lambda a:int.from_bytes(R[a:a+2],'big'); l=lambda a:int.from_bytes(R[a:a+4],'big')
def res_ptr(i): return l(0x3ba00+4*i)
def decode_res(i):
    p=res_ptr(i); t=w(p); p+=2
    return decode1(p) if t==1 else decode2(p)
def decode1(p):
    n=R[p]; d3=R[p+1]; p+=2
    if n==0: n=256
    if d3==0: return R[p:p+n*32]
    total=n*32; nib=[]; prev=0xff; i=0; out=[]
    def get():
        nonlocal i
        b=R[p+(i>>1)]; v=(b>>4) if i%2==0 else (b&15); i+=1; return v
    while len(out)<total*2:
        v=get()
        if v==prev:
            c=get(); out+= [prev]*(c+1)
        else:
            out.append(v); prev=v
    out=out[:total*2]
    return bytes((out[k]<<4)|out[k+1] for k in range(0,len(out),2))
def decode2(p):
    flag=R[p]; p+=1
    lut=None
    if flag&0x80:
        d0=R[p]; p+=1; lut=R[p:p+16]; p+=16
    else:
        d0=R[p]; p+=1
    off=w(p); p+=2
    raw=p+off; end=raw
    d4=d0-1; d5=d0 if d0==2 else d0^5; d5-=1
    out=bytearray(); m=p; r=raw
    while m<end:
        buf=bytearray()
        for _ in range(d5+1):
            b=R[m]; m+=1
            for bit in range(8):
                if b&(0x80>>bit): buf+=R[r:r+d4+1]; r+=d4+1
                else: buf+=bytes(d4+1)
        # planes at +0x18,+0x08,+0x10,+0x00 (msb..lsb)
        for row in range(8):
            px=[]
            for x in range(8):
                v=0
                for off2 in (0x18,0x08,0x10,0x00):
                    v=(v<<1)|((buf[off2+row]>>(7-x))&1)
                px.append(lut[v]&15 if lut else v)
            for x in range(0,8,2): out.append((px[x]<<4)|px[x+1])
    return bytes(out)
def palette(a):
    cols=[]
    for k in range(16):
        c=w(a+2*k); cols.append((((c>>1)&7)*36,((c>>5)&7)*36,((c>>9)&7)*36))
    return cols
def tile_px(data,t):
    b=data[t*32:t*32+32]; px=[]
    for byte in b: px+= [byte>>4, byte&15]
    return px
def write_png(path,W,H,rgb):
    raw=b''.join(b'\x00'+bytes(rgb[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
if __name__=='__main__':
    for i in (4,6,12,8,10,14,5,9):
        p=res_ptr(i); print(i,hex(p),'type',w(p),'bytes',len(decode_res(i)))
