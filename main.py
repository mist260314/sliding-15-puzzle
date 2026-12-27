import sys

# Optimal 15-puzzle solver: IDA* with Manhattan distance + linear
# conflicts (minimum-vertex-cover form, admissible), both maintained
# incrementally.  Only the minimum number of slides is needed, so no
# path is reconstructed; the IDA* bound that first reaches the goal
# is the answer.

# MD[tile][pos]: Manhattan distance of tile at pos from its goal cell.
MD = [[0] * 16 for _ in range(16)]
for t in range(1, 16):
    gr, gc = divmod(t - 1, 4)
    row = MD[t]
    for p in range(16):
        r, c = divmod(p, 4)
        row[p] = abs(r - gr) + abs(c - gc)

# GOAL_ROW[tile], GOAL_COL[tile]
GOAL_ROW = [0] * 16
GOAL_COL = [0] * 16
for t in range(1, 16):
    GOAL_ROW[t], GOAL_COL[t] = divmod(t - 1, 4)

# NEIGHBORS[blank_pos]: positions a tile can slide from into the blank.
NEIGHBORS = []
for p in range(16):
    r, c = divmod(p, 4)
    ns = []
    if r > 0:
        ns.append(p - 4)
    if r < 3:
        ns.append(p + 4)
    if c > 0:
        ns.append(p - 1)
    if c < 3:
        ns.append(p + 1)
    NEIGHBORS.append(tuple(ns))
NEIGHBORS = tuple(NEIGHBORS)


def line_conflict(tiles):
    """2 * (minimum vertex cover of the conflict graph) for one line.

    tiles: goal-line coordinates (goal columns for a row, goal rows
    for a column) of the tiles that belong to this line, in the order
    they appear.  A pair is in conflict when their order is reversed
    relative to their goals.  At most 4 tiles, so brute force.
    """
    n = len(tiles)
    if n < 2:
        return 0
    edges = 0
    degree = [0, 0, 0, 0]
    for i in range(n):
        ti = tiles[i]
        for j in range(i + 1, n):
            if ti > tiles[j]:
                edges += 1
                degree[i] += 1
                degree[j] += 1
    if not edges:
        return 0
    # Minimum vertex cover on at most 4 vertices: 1 when one vertex
    # touches every conflict, 3 only for the complete graph K4,
    # otherwise 2.
    if max(degree) == edges:
        return 2
    if edges == 6:
        return 6
    return 4


def row_lc(board, r):
    base = r * 4
    tiles = []
    for c in range(4):
        t = board[base + c]
        if t and GOAL_ROW[t] == r:
            tiles.append(GOAL_COL[t])
    return line_conflict(tiles)


def col_lc(board, c):
    tiles = []
    for r in range(4):
        t = board[r * 4 + c]
        if t and GOAL_COL[t] == c:
            tiles.append(GOAL_ROW[t])
    return line_conflict(tiles)


def solvable(board):
    inv = 0
    tiles = [t for t in board if t]
    for i in range(15):
        ti = tiles[i]
        for j in range(i + 1, 15):
            if tiles[j] < ti:
                inv += 1
    blank_row_from_bottom = 4 - (board.index(0) // 4)
    return (inv + blank_row_from_bottom) % 2 == 1


def solve_board(board):
    if not solvable(board):
        return -1
    board = board[:]
    md0 = sum(MD[t][p] for p, t in enumerate(board) if t)
    rlc = [row_lc(board, r) for r in range(4)]
    clc = [col_lc(board, c) for c in range(4)]
    lc0 = sum(rlc) + sum(clc)
    blank0 = board.index(0)
    neighbors = NEIGHBORS
    md_table = MD
    # Transposition table for one IDA* iteration: board -> smallest g
    # at which it was reached.  Revisiting at the same or a larger g
    # cannot lead to a better solution (the one move this forbids is
    # undoing the previous slide, which only revisits an ancestor).
    tt = {}

    def dfs(blank, g, bound, prev, md, lc):
        """Return -1 when goal reached within bound, else the
        smallest f that exceeded bound in this subtree."""
        h = md + lc
        f = g + h
        if f > bound:
            return f
        if h == 0:
            return -1
        key = bytes(board)
        seen = tt.get(key)
        if seen is not None and seen <= g:
            return 1 << 30
        if len(tt) > 4000000:
            tt.clear()
        tt[key] = g
        # Children ordered by resulting Manhattan distance (cheap
        # proxy for f) so promising moves go first.
        children = []
        for src in neighbors[blank]:
            if src == prev:
                continue
            t = board[src]
            children.append((md_table[t][blank] - md_table[t][src], src, t))
        children.sort()
        next_bound = 1 << 30
        brow = blank // 4
        for dmd, src, t in children:
            # Apply move: tile t slides src -> blank.
            board[blank] = t
            board[src] = 0
            if src // 4 == brow:
                # Horizontal slide: row order unchanged; the two
                # columns' conflicts may change.
                c1, c2 = src % 4, blank % 4
                old1, old2 = clc[c1], clc[c2]
                new1 = col_lc(board, c1)
                new2 = col_lc(board, c2)
                clc[c1] = new1
                clc[c2] = new2
                res = dfs(src, g + 1, bound, blank, md + dmd,
                          lc + new1 + new2 - old1 - old2)
                clc[c1] = old1
                clc[c2] = old2
            else:
                # Vertical slide: column order unchanged; the two
                # rows' conflicts may change.
                r1, r2 = src // 4, brow
                old1, old2 = rlc[r1], rlc[r2]
                new1 = row_lc(board, r1)
                new2 = row_lc(board, r2)
                rlc[r1] = new1
                rlc[r2] = new2
                res = dfs(src, g + 1, bound, blank, md + dmd,
                          lc + new1 + new2 - old1 - old2)
                rlc[r1] = old1
                rlc[r2] = old2
            board[src] = t
            board[blank] = 0
            if res == -1:
                return -1
            if res < next_bound:
                next_bound = res
        return next_bound

    bound = md0 + lc0
    while True:
        tt.clear()
        res = dfs(blank0, 0, bound, -1, md0, lc0)
        if res == -1:
            return bound
        bound = res


def main():
    data = sys.stdin.buffer.read().split()
    nums = [int(x) for x in data]
    out = []
    for i in range(0, len(nums) - 15, 16):
        out.append(str(solve_board(nums[i:i + 16])))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
