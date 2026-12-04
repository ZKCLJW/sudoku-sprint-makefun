"""Fast 9x9 Sudoku batch solver.

Reads the single case file in /input (one line N, then N lines of 81
digits, 0 = empty) and writes the N solved grids, one 81-digit line
each, to /output/<same id>.out. Pure Python 3.13 standard library,
deterministic: the same input always produces the same bytes.

Method: bitmask constraint propagation (naked singles) plus
minimum-remaining-values backtracking. Each empty cell keeps a 9-bit
candidate mask; assigning a cell clears its digit from its 20 peers
(row, column, 3x3 box), and a peer reduced to one candidate is
assigned in turn. Branching copies the (small) state, so a failed
branch leaves no trace.
"""

import os
import sys

FULL = 0x1FF


def _peers():
    peers = []
    for i in range(81):
        r, c = divmod(i, 9)
        br, bc = (r // 3) * 3, (c // 3) * 3
        s = set()
        for k in range(9):
            s.add(r * 9 + k)
            s.add(k * 9 + c)
            s.add((br + k // 3) * 9 + bc + k % 3)
        s.discard(i)
        peers.append(tuple(s))
    return tuple(peers)


PEERS = _peers()


def _propagate(g, cand, r, c, b, stack):
    """Propagate assignments in stack; False if a cell runs out.

    r/c/b are row/column/box digit masks, used for an O(1) conflict
    check: a peer assigned earlier in this sweep may already hold the
    digit a cell is reduced to, while its digit has not been removed
    from the cell's mask yet (it is still queued).
    """
    while stack:
        cell = stack.pop()
        bit = 1 << (g[cell] - 1)
        for p in PEERS[cell]:
            pc = cand[p]
            if pc and pc & bit:
                pc &= ~bit
                cand[p] = pc
                if not pc:
                    return False
                if pc & (pc - 1) == 0:
                    d = pc.bit_length()
                    pr = p // 9
                    pcol = p % 9
                    pbox = (pr // 3) * 3 + pcol // 3
                    if (r[pr] | c[pcol] | b[pbox]) & (1 << (d - 1)):
                        return False
                    g[p] = d
                    cand[p] = 0
                    r[pr] |= 1 << (d - 1)
                    c[pcol] |= 1 << (d - 1)
                    b[pbox] |= 1 << (d - 1)
                    stack.append(p)
    return True


def _units():
    units = []
    for i in range(9):
        units.append((tuple(i * 9 + k for k in range(9)), 0, i))  # row i
        units.append((tuple(k * 9 + i for k in range(9)), 1, i))  # col i
    for br in range(3):
        for bc in range(3):
            idx = br * 3 + bc
            units.append((tuple((br * 3 + dr) * 9 + bc * 3 + dc
                                for dr in range(3) for dc in range(3)),
                          2, idx))  # box idx
    return tuple(units)


UNITS = _units()


def _hidden_pass(g, cand, r, c, b, stack):
    """One hidden-single pass: a digit with one possible cell in a unit.

    Assigns what it finds (mask-checked) and pushes the cells for
    propagation. Returns None on contradiction, else whether it
    assigned anything.
    """
    found_any = False
    for cells, kind, idx in UNITS:
        arr = r if kind == 0 else (c if kind == 1 else b)
        for d in range(9):
            bit = 1 << d
            if arr[idx] & bit:
                continue  # digit already placed in this unit
            found = -1
            count = 0
            for cell in cells:
                if cand[cell] & bit:
                    count += 1
                    found = cell
                    if count > 1:
                        break
            if count == 1:
                pr = found // 9
                pcol = found % 9
                pbox = (pr // 3) * 3 + pcol // 3
                if (r[pr] | c[pcol] | b[pbox]) & bit:
                    return None
                g[found] = d + 1
                cand[found] = 0
                r[pr] |= bit
                c[pcol] |= bit
                b[pbox] |= bit
                stack.append(found)
                found_any = True
    return found_any


def _deduce(g, cand, r, c, b, stack):
    """Naked + hidden singles to a fixpoint. False on contradiction."""
    while True:
        if not _propagate(g, cand, r, c, b, stack):
            return False
        stack = []
        found = _hidden_pass(g, cand, r, c, b, stack)
        if found is None:
            return False
        if not found:
            return True


def _solve(g, cand, r, c, b, stack):
    """Search in place on copies; True on success (g holds solution).

    Nodes use naked-single propagation only (cheap); the hidden-single
    deduction runs once per grid in solve_grid, before the search.
    """
    if not _propagate(g, cand, r, c, b, stack):
        return False
    best = -1
    best_cand = 0
    best_n = 10
    for i in range(81):
        cc = cand[i]
        if cc:
            n = cc.bit_count()
            if n < best_n:
                best_n = n
                best = i
                best_cand = cc
                if n == 2:
                    break
    if best < 0:
        return True
    m = best_cand
    while m:
        bit = m & -m
        m ^= bit
        g2 = list(g)
        c2 = list(cand)
        r2 = list(r)
        c2b = list(c)
        b2 = list(b)
        g2[best] = bit.bit_length()
        c2[best] = 0
        br = best // 9
        bc = best % 9
        r2[br] |= bit
        c2b[bc] |= bit
        b2[(br // 3) * 3 + bc // 3] |= bit
        if _solve(g2, c2, r2, c2b, b2, [best]):
            g[:] = g2
            cand[:] = c2
            r[:] = r2
            c[:] = c2b
            b[:] = b2
            return True
    return False


def solve_grid(line):
    """Solve one 81-digit grid line; return the 81-digit solution."""
    g = [ord(ch) - 48 for ch in line]
    cand = [FULL] * 81
    r = [0] * 9
    c = [0] * 9
    b = [0] * 9
    stack = []
    for i, d in enumerate(g):
        if d:
            bit = 1 << (d - 1)
            r[i // 9] |= bit
            c[i % 9] |= bit
            b[(i // 27) * 3 + (i % 9) // 3] |= bit
            cand[i] = 0
            stack.append(i)
    # Full deduction (naked + hidden singles) once, before the search:
    # it shrinks the hard grids' trees, while search nodes stay cheap.
    if not _deduce(g, cand, r, c, b, stack):
        raise ValueError("contradictory grid")
    if not _solve(g, cand, r, c, b, []):
        raise ValueError("no solution for grid")
    return "".join(chr(48 + d) for d in g)


def solve_text(text):
    lines = text.splitlines()
    n = int(lines[0].strip())
    grids = lines[1:1 + n]
    if len(grids) != n:
        raise ValueError("expected %d grids, got %d" % (n, len(grids)))
    return "".join(solve_grid(line.strip()) + "\n" for line in grids)


def main(argv):
    if os.path.isdir("/input"):
        names = [name for name in os.listdir("/input")
                 if name.endswith(".in")]
        if len(names) != 1:
            raise SystemExit("expected exactly one .in file in /input")
        in_path = os.path.join("/input", names[0])
        out_name = names[0][:-3] + ".out"
        out_path = os.path.join("/output", out_name)
    elif len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        raise SystemExit("usage: main.py <input-file> <output-file>")
    with open(in_path, "r", encoding="ascii") as fh:
        text = fh.read()
    result = solve_text(text)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="ascii", newline="\n") as fh:
        fh.write(result)


if __name__ == "__main__":
    main(sys.argv)
