"""Pick, for cells that may hold any of a few interchangeable tiles (the three rock tiles a cave theme keeps, say),
the one whose edges the originals show beside the neighbours already there (R.right / R.down pairs), so a
hand-placed or repainted area still joins its surroundings the way the original maps do.  2026-12-17."""


def bad_pairs(R, grid, x, y, t):
    H, W = len(grid), len(grid[0])
    n = 0
    if x + 1 < W and grid[y][x + 1] not in R.right.get(t, ()): n += 1
    if x > 0 and t not in R.right.get(grid[y][x - 1], ()): n += 1
    if y + 1 < H and grid[y + 1][x] not in R.down.get(t, ()): n += 1
    if y > 0 and t not in R.down.get(grid[y - 1][x], ()): n += 1
    return n


def settle(R, grid, choices, cells, passes=3):
    """cells: (x, y) whose tile may be any of `choices`; a few passes of greedy improvement, ties keep the current"""
    for _ in range(passes):
        changed = 0
        for (x, y) in cells:
            cur = grid[y][x]
            best = min(choices, key=lambda t: (bad_pairs(R, grid, x, y, t), t != cur))
            if best != cur: grid[y][x] = best; changed += 1
        if not changed: break
