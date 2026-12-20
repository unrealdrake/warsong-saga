"""Enemy commanders of the monster kinds keep the portrait (and the name) of their own kind.

The portrait and the name of a commander come from his character id, and the monster characters 65..73 are the
original game's: 65 Basilisk, 66 Great Dragon, 67 Chaos, 68 Great Slime, 69 Queen Ant, 70 Were Wolf, 71 Kraken,
72 Gorgosaur, 73 Wyvern.  Scenarios reused them for other classes (a Great Slime led by the Queen Ant, a Kraken with a
Wyvern's face), so the user saw the wrong portrait.  fix(spec) gives every such commander the character of his class
(new classes get the closest relative); characters that events or roles mention are left alone.
2026-12-20.
"""
NATURAL = {65: 57, 66: 59, 67: 60, 68: 47, 69: 48, 70: 49, 71: 55, 72: 56, 73: 58}       # char -> class
CHAR_OF = {c: ch for ch, c in NATURAL.items()}
CHAR_OF.update({108: 66,        # Ash Wyrm: a dragon's face
                123: 70,        # Moon Lord: the wolf
                53: 63})        # Living Armor: character 63, the armour of S18


def _mentioned(spec):
    out = set()
    for cond, acts in spec.get('events', []):
        if len(cond) > 1 and isinstance(cond[1], int): out.add(cond[1])
        for a in acts:
            if a[0] in ('clear', 'remove', 'sethp', 'setclass', 'betray') and len(a) > 1 and isinstance(a[1], int): out.add(a[1])
    out.update(k for k in (spec.get('roles') or {}) if isinstance(k, int))
    return out


def fix(spec):
    """a copy of the spec whose monster commanders have the portrait of their class"""
    keep = _mentioned(spec)

    def one(u):
        ch, cls = u[0], u[1]
        if 65 <= ch <= 73 and ch not in keep and NATURAL.get(ch) != cls and cls in CHAR_OF:
            return (CHAR_OF[cls],) + tuple(u[1:])
        return u

    out = dict(spec)
    out['enemies'] = [one(u) for u in spec.get('enemies', [])]
    if spec.get('reinf'):
        out['reinf'] = {k: ([one(u) for u in g] if isinstance(g, list) else g) for k, g in spec['reinf'].items()}
    return out
