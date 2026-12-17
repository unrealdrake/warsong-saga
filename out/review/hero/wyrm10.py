"""Ash Wyrm 108 v10 - underlay: Dungeon Crawl Stone Soup tile mon/dragons/shadow_dragon.png (CC0), mirrored to face
right, scaled 32->24 and quantised to the game palette, then cleaned by hand."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
BASE = [
'ddkk.....kk.............',
'ddbdddk..bdk..dkdd......',
'.kbpdddkkkbkdkddkdk.....',
'..krrbddddbkkkdddddkd...',
'..brrbdkdlkdddlwlkdddd..',
'.kpbkdk...kdlldkkbdddk..',
'ddbpbdkk.kdddlkkbddkkdk.',
'.kprpkddkkddkddbrkdddkd.',
'..ppbkkddddkbbkkbrbkk...',
'..kbbbkkkddkdkkkkbbbddd.',
'..dkbkkkdddbbbkdk.kkbb..',
'.....kkkddkbbbkddk......',
'.....kdddkkbrkkkddk.....',
'...kddkddddbbk.kkldk....',
'..kdddkkkddddkk..ddd....',
'..ddkdddkkdkbddk.kd..k..',
'.kddkddddkkbbddddk..kd..',
'.kdkkddddkkbbddddk..dd..',
'.kdkkddddkkkkkdddkkddk..',
'.kkkdkkkkkkkkkdkkkdddk..',
'.kkkddkkkkkkdkkkkkkkk...',
'..kddddkkkkkkdddkkkk....',
'..dllkldk..kklkldd......',
'........................',
]
S = BASE
NUM = grid(S, 24)
