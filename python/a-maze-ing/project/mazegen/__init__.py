"""Generate random mazes with a "42" drawn by fully closed cells.

The package exposes one class, MazeGenerator, and one exception,
MazeError. Install it with:

    pip install mazegen-1.0.0-py3-none-any.whl

MazeGenerator(width, height, entry=(0, 0), exit=None, perfect=False,
seed=None, algorithm="backtracker") takes:

    width (int, required): number of columns, 1 to 100, e.g. 20.
    height (int, required): number of rows, 1 to 100, e.g. 15.
    entry (tuple[int, int], default (0, 0)): entry cell as (x, y),
        where x is the column and y is the row, e.g. (0, 0).
    exit (tuple[int, int] | None, default None): exit cell as (x, y),
        e.g. (19, 14); None means the bottom-right cell.
    perfect (bool, default False): True builds a perfect maze, with
        exactly one path between any two cells; False builds a
        Pac-Man board, with at least two loops and no dead end besides
        the cells walled in by the "42"; e.g. True.
    seed (int | None, default None): seed of the random source, e.g. 42;
        the same seed gives the same sequence of mazes; None gives a
        different one on every run.
    algorithm (str, default "backtracker"): algorithm that carves the
        perfect maze, "backtracker", "kruskal" or "prim"; the Pac-Man
        board starts from that perfect maze; e.g. "prim".

The constructor raises MazeError when a parameter has the wrong type
(width, height or seed not an int, entry or exit not a tuple of two
ints, perfect not a bool) or an impossible value: width or height
outside 1..100, entry or exit outside the grid or on the "42", entry
equal to exit, perfect=False with (width - 1) * (height - 1) < 2, or
an algorithm other than the three above. The message names the
parameter.

Each call to generate(on_step=None) builds a new maze and fills:

    grid (list[list[int]]): height rows of width integers; grid[y][x]
        holds the closed walls of cell (x, y) as bits N=1, E=2, S=4,
        W=8, so 15 is a fully closed cell. The output file writes each
        value as one hexadecimal digit.
    solution (str): the shortest path from entry to exit, one letter
        N, E, S or W per step.

on_step, None or a callable, is called after every wall change with
the grid being built, in the same format as grid, to be read and not
changed, during the call only; it serves to animate the generation and
the maze comes out the same with or without it. Anything else raises
MazeError.

pattern (set[tuple[int, int]]) holds the (x, y) cells of the "42" from
the constructor on. It is empty when the maze is narrower than 9 or
shorter than 7 cells and the "42" does not fit; the maze is generated
without it.

Example:
    from mazegen import MazeGenerator

    gen = MazeGenerator(width=20, height=15, seed=42, algorithm="prim")
    gen.generate()
    walls = gen.grid[0][0]
    print("north wall of (0, 0) closed:", bool(walls & 1))
    print(len(gen.pattern), "cells draw the 42")
    print(gen.solution)
"""

from mazegen.errors import MazeError
from mazegen.generator import MazeGenerator

__all__ = ["MazeGenerator", "MazeError"]
