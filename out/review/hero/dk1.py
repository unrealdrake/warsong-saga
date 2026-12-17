"""Death Knight 105 (Baldarov fallen, the Pale King's rider) v1 - part map first (sprite-sanity).
Side view facing right, the proportions of orig 10 (Knight): rider rows 0-12, horse head right, body rows 11-19,
two near legs. Horned helm, a scythe (user, 2026-12-13: «коса») held upright, the blade curving forward over the horse's head, a torn crimson cloak, a dark warhorse in an iron
chanfron and a crimson caparison."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# o horns, h helm, n gorget, t torso (plate), a near arm, f fist, S scythe shaft, W scythe blade, K cloak,
# E ears, C chanfron (head armour), M mane, B horse body, P caparison, F far legs, L near legs, T tail, g ground
PARTS = [
    '.....o.....o..SWWWW.....',
    '.....o....o...S..WWWW...',
    '......ohhho...S....WWW..',
    '......hhhhh...S......WW.',
    '......hhhhh...S...EE..W.',
    '.....Khhhhh...S...EMC...',
    '....KKKnnn....S..MMCCC..',
    '....KKttttt...S..MMCCCC.',
    '...KKKtttttaaffMMMMMCCCC',
    '...KKKttttt..ff.MMMM.CCC',
    '...KKKKtttt...S.MMM...CC',
    '...KKKPPPPPPPPSBBBB.....',
    '..T.KKPPPPPPPPSPBBB.....',
    '.TT..BPPPPPPPPPPBBB.....',
    '.TT.BBPPPPPPPPPPBB......',
    'TTT.BBPPPPPPPPPPPB......',
    'TT..FBBPPPPPPPPPF.......',
    'T...FLL.........LLF.....',
    '....FLL.........LL.F....',
    '....FLL.........LL......',
    '.....LL..........LL.....',
    '.....LL..........LL.....',
    'ggg.gLLggggggggggLLggg..',
    '........................',
]
NAMES = {'o': 'horns', 'h': 'helm', 'n': 'gorget', 't': 'torso plate', 'a': 'near arm', 'f': 'fist', 'S': 'scythe shaft',
         'W': 'scythe blade', 'K': 'cloak', 'E': 'ears', 'C': 'chanfron', 'M': 'neck+mane', 'B': 'horse body', 'P': 'caparison',
         'F': 'far legs', 'L': 'near legs', 'T': 'tail', 'g': 'ground shadow'}
FLAT = {'o': 'w', 'h': 'l', 'n': 'd', 't': 'd', 'a': 'l', 'f': 'l', 'S': 'b', 'W': 'l', 'K': 'r', 'E': 'd', 'C': 'l',
        'M': 'k', 'B': 'd', 'P': 'r', 'F': 'n', 'L': 'd', 'T': 'k', 'g': 'n'}
if __name__ == '__main__':
    for r in PARTS: assert len(r) == 24, (r, len(r))
    print('ok')
