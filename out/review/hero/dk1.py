"""Death Knight 105 (Baldarov fallen, the Pale King's rider) v1 - part map first (sprite-sanity).
Side view facing right, the proportions of orig 10 (Knight): rider rows 0-12, horse head right, body rows 11-19,
two near legs. Horned helm, a black greatsword held upright, a torn crimson cloak, a dark warhorse in an iron
chanfron and a crimson caparison."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# o horns, h helm, n gorget, t torso (plate), a near arm, f fist, x cross-guard, w blade, K cloak,
# E ears, C chanfron (head armour), M mane, B horse body, P caparison, F far legs, L near legs, T tail, g ground
PARTS = [
    '.....o.....o..w.........',
    '.....o....o...w.........',
    '......ohhho...w.........',
    '......hhhhh...w.........',
    '......hhhhh...w...EE....',
    '.....Khhhhh...w...EMC...',
    '....KKKnnn....w..MMCCC..',
    '....KKttttt..xxx.MMCCCC.',
    '...KKKtttttaaaf.MMMMCCCC',
    '...KKKttttt.aff.MMMM.CCC',
    '...KKKKtttt....MMMM...CC',
    '...KKKPPPPPPPPPBBBB.....',
    '..T.KKPPPPPPPPPPBBB.....',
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
NAMES = {'o': 'horns', 'h': 'helm', 'n': 'gorget', 't': 'torso plate', 'a': 'near arm', 'f': 'fist', 'x': 'cross-guard',
         'w': 'blade', 'K': 'cloak', 'E': 'ears', 'C': 'chanfron', 'M': 'neck+mane', 'B': 'horse body', 'P': 'caparison',
         'F': 'far legs', 'L': 'near legs', 'T': 'tail', 'g': 'ground shadow'}
FLAT = {'o': 'w', 'h': 'l', 'n': 'd', 't': 'd', 'a': 'l', 'f': 'l', 'x': 'y', 'w': 'c', 'K': 'r', 'E': 'd', 'C': 'l',
        'M': 'k', 'B': 'd', 'P': 'r', 'F': 'n', 'L': 'd', 'T': 'k', 'g': 'n'}
if __name__ == '__main__':
    for r in PARTS: assert len(r) == 24, (r, len(r))
    print('ok')
