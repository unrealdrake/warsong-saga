"""Ash Wyrm 108 v11 - pose after the DCSS fire dragon tile (CC0): sitting up, far wing raised behind, horned head
to the right with open jaws, belly plates down the chest, heavy haunch, tail curling at the left. Redrawn by hand."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'....kk...kk.....k..k....',
'...kldk.kldk...kl.kl....',
'..kldbk.kdlk..kllkllk...',
'..kdbbk..kdk.kdllllldk..',
'.kldbrbk..k.kdllldlllkk.',
'.kdbbrbk...kdddlkrlddlk.',
'.kdbrbbk..kdddddkkddddlk',
'.kdbbrbk.kddlbbkrwkwkwk.',
'.kdbrbbk.kdlbrbkrrrrrk..',
'.kdbbbk.kddlbrbkdddddk..',
'..kdbk.kddlbbrbkkkkkk...',
'..kkk.kdddlbrbkdldk.....',
'....kkdlddlbbbkdlldk....',
'...kdlllddlbrbkkdlddk...',
'..kdllddddkbbbkkkdldk...',
'.kdldddkddkbrkk.kllk....',
'kdlddkdddddkbk..kkk.....',
'kdldkddddddkkk..........',
'kdkkdddkdddddk..........',
'.kk.kdddkkkddk..kddk....',
'..k.kdlk...kdk.kdlldk...',
'...kdlk....kdlkkdlddk...',
'...klkl...klklkllklk....',
'........................',
]
for r in S: assert len(r) == 24, r
NUM = grid(S, 24)
