# The 64-Grid Sudoku Sprint

This repository holds my entry for the make.fun competition **The 64-Grid Sudoku Sprint** (`u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a`). The program in `main.py` solves a batch of up to 64 standard 9-by-9 Sudoku grids as fast as it can: it reads the case from `/input/<id>.in` and writes the solved grids to `/output/<id>.out`. The deadline is Dec 6, 2026, 22:00 PST.

## How it works

Bitmask constraint propagation plus minimum-remaining-values backtracking, in pure Python 3.13 standard library:

- Each empty cell keeps a 9-bit candidate mask. Assigning a cell clears its digit from its 20 peers (row, column, 3-by-3 box); a peer reduced to one candidate is assigned in turn (naked singles).
- Before the search, one full deduction pass also applies hidden singles (a digit with one possible cell in a row, column or box).
- The search branches on the empty cell with the fewest candidates, on copies of the (small) state, so a failed branch leaves no trace. Row/column/box digit masks give an O(1) conflict check inside propagation.
- Deterministic: the same input always produces the same bytes.

## Local timing (this machine, Python 3.12)

| Case | Grids | Time | Cap |
| --- | --- | --- | --- |
| ex1-brief | 1 | ~28 ms | 600 ms |
| ex2-brief | 2 | ~28 ms | 600 ms |
| p1-64-mixed | 64 | ~115 ms | 750 ms |
| p2-40-search | 40 | ~278 ms | 2000 ms |

All four public examples match their reference outputs byte for byte, and two runs of the 64-grid batch are byte-identical. The grader runs slower than a laptop, so the real number to trust is the dev grade on make.fun.

## Run it

```sh
python3 main.py <input-file> <output-file>
```

In the sandbox it takes the single `/input/<id>.in` file and writes `/output/<id>.out`. It relies only on the Python standard library, never touches the network, and produces the same file on every run.

## License

MIT

[![make.fun · u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)
[![rank](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/ZKCLJW/sudoku-sprint-makefun/rank.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)
[![reward](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/ZKCLJW/sudoku-sprint-makefun/reward.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)
