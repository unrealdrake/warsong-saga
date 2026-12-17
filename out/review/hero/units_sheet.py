import sys, json; sys.path[:0]=['saga']
from pixelart import RGB0
from content import NEW_CLASSES
from PIL import Image, ImageDraw
d={int(k):v for k,v in json.load(open('saga/hero_art.json')).items()}
G=json.load(open('saga/giant104.json'))
Z=int(sys.argv[2]); BG=(24,40,24)
def draw(im,f,x,y,z):
    for j,r in enumerate(f):
        for i,v in enumerate(r):
            if v: im.paste(RGB0[v],(x+i*z,y+j*z,x+i*z+z,y+j*z+z))
order=[91,92,93,94,95,96,97,98,99,100,101,102,103,109, 104,105,106,107,108,110,111,112, 113,114,115,116,117,118,119,120,121,122,123,124]
cw=24*Z*3+16*Z+Z*10; ch=24*Z+16+Z*4
cols=3; rows=(len(order)+cols-1)//cols
o=Image.new('RGB',(cols*cw,rows*ch),(20,20,20)); dr=ImageDraw.Draw(o)
for n,c in enumerate(order):
    x0,y0=(n%cols)*cw,(n//cols)*ch
    o.paste(BG,(x0+2,y0+2,x0+cw-2,y0+24*Z+Z*2))
    v=d[c]; fr=v.get('big') or v['battle']; fr=fr[:3]
    sz=24 if 'big' in v else 16
    for i,f in enumerate(fr):
        draw(o,f,x0+Z*2+i*24*Z+(24-sz)*Z//2,y0+Z+(24-sz)*Z,Z)
    draw(o,v['small'][0],x0+Z*4+3*24*Z,y0+Z+8*Z,Z)
    dr.text((x0+4,y0+24*Z+Z*2+1),f'{c} {NEW_CLASSES[c][0]}',fill=(230,230,230))
o.save(sys.argv[1])
# giant
g=Image.new('RGB',(48*Z*2+Z*6,80*Z+Z*4),BG); draw(g,G['body'],Z*2,Z*2,Z); draw(g,G['raised'],48*Z+Z*4,Z*2,Z); g.save(sys.argv[1].replace('.png','_giant104.png'))
