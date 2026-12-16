"""Drake 122 v2 (flying mercenary, small 16x16; user: the v1 drake 'не понравился'). A young red dragon in flight,
side view facing right: horned head with a gold horn and a white eye, a long neck, a gold belly, a membrane wing
with brown bones raised over the back, a tail curling down, clawed legs tucked under."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'.kkk............',
'krbbkk..........',
'krbbbrkk....kk..',
'.krbbrbrkk.kyyk.',
'.krrbkrbbbkbrrkk',
'..krbrkrbrkrwrrk',
'...kkrkkrbrrkkyk',
'.....kkrbrbk.kk.',
'....kbrrrryk....',
'..kkbrrrryyk....',
'.kbrbrkrryyk....',
'kbrkkbrrkyyk....',
'krk.kbrkkyk.....',
'kk..kyk.kyk.....',
'....kyk..kyk....',
'....kk...kk.....',
]
W1 = list(ST)
W2 = [
'................',
'................',
'............kk..',
'...........kyyk.',
'.kkkkk....kbrrkk',
'krbbbbrkkkrrwrrk',
'krrbbbbrrrrrkkyk',
'.kkrrbbrbrbk.kk.',
'...kkkrbbryk....',
'..kkbrrrryyk....',
'.kbrbrkrryyk....',
'kbrkkbrrkyyk....',
'krk.kbrkkyk.....',
'kk..kyk.kyk.....',
'....kyk..kyk....',
'....kk...kk.....',
]
ATK = [
'.kkk............',
'krbbkk..........',
'krbbbrkk...kk...',
'.krbbrbrkkkyyk..',
'.krrbkrbbbkrrkkk',
'..krbrkrbrrrwrrk',
'...kkrkkrbrrkkkk',
'.....kkrbrbkkwyk',
'....kbrrrrykkk..',
'..kkbrrrryyk....',
'.kbrbrkrryyk....',
'kbrkkbrrkyyk....',
'krk.kbrkkyk.....',
'kk..kyk.kyk.....',
'....kyk..kyk....',
'....kk...kk.....',
]
FALL = [
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'....kkkkk.......',
'...kbrrrbkk.....',
'..kbrrbbrrbkkkk.',
'kkkbrrrryyrkbrrk',
'krrkbrryyykrwrrk',
'.kkkkyykkyykkkyk',
'.....kk..kk.....',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'.....k.k........',
'...kkrykrk......',
'..krryyywyk.....',
'.krryywwwyk.....',
'..krryyyyk......',
'...kkrkrk.......',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
