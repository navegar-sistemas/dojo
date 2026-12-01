"""Public facade of the package: MazeGenerator."""

import random

from mazegen.entities.maze import Maze, StepListener
from mazegen.errors import MazeError
from mazegen.services.braider import Braider
from mazegen.services.carver import ALGORITHMS, Carver
from mazegen.services.solver import Solver
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.pattern42 import Pattern42

MIN_SIZE = 1
MAX_SIZE = 100


def _is_int(value: object) -> bool:
    """Tell whether the value is an int that is not a bool.

    Args:
        value: Any value passed by the caller.

    Returns:
        True for int values; False for bool, which is a subclass of int.
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _is_point(value: object) -> bool:
    """Tell whether the value is an (x, y) tuple of two ints.

    Args:
        value: Any value passed by the caller.

    Returns:
        True for a tuple of exactly two ints.
    """
    return (isinstance(value, tuple) and len(value) == 2
            and all(_is_int(item) for item in value))


class MazeGenerator:
    """Generate perfect mazes or Pac-Man boards with a "42" in the middle.

    Attributes:
        grid: height rows of width wall masks after generate(); empty
            before it.
        solution: Shortest path from entry to exit after generate(), one
            letter N, E, S or W per step; empty before it.
        pattern: (x, y) cells of the "42"; empty when it does not fit.
    """

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int] = (0, 0),
                 exit: tuple[int, int] | None = None, perfect: bool = False,
                 seed: int | None = None,
                 algorithm: str = "backtracker") -> None:
        """Validate the parameters and prepare the single random source.

        Args:
            width: Number of columns, MIN_SIZE to MAX_SIZE.
            height: Number of rows, MIN_SIZE to MAX_SIZE.
            entry: Entry cell as (x, y).
            exit: Exit cell as (x, y); None means the bottom-right cell.
            perfect: True for a perfect maze, False for a Pac-Man board.
            seed: Seed of the random source; None for a fresh one.
            algorithm: Algorithm of the perfect maze, one of ALGORITHMS.

        Raises:
            MazeError: A parameter has the wrong type or an impossible
                value; the message names it.
        """
        for name, value in (("width", width), ("height", height)):
            if not _is_int(value):
                raise MazeError(f"{name} must be an integer, got {value!r}")
            if not MIN_SIZE <= value <= MAX_SIZE:
                raise MazeError(f"{name} must be between {MIN_SIZE} and "
                                f"{MAX_SIZE}, got {value}")
        if exit is None:
            exit = (width - 1, height - 1)
        for name, point in (("entry", entry), ("exit", exit)):
            if not _is_point(point):
                raise MazeError(f"{name} must be a tuple of two integers, "
                                f"got {point!r}")
        for name, (x, y) in (("entry", entry), ("exit", exit)):
            if not (0 <= x < width and 0 <= y < height):
                raise MazeError(f"{name} ({x}, {y}) is outside the maze")
        if entry == exit:
            raise MazeError("entry and exit must differ")
        if not isinstance(perfect, bool):
            raise MazeError(f"perfect must be True or False, got {perfect!r}")
        if seed is not None and not _is_int(seed):
            raise MazeError(f"seed must be an integer or None, got {seed!r}")
        if algorithm not in ALGORITHMS:
            raise MazeError(f"algorithm must be one of {', '.join(ALGORITHMS)}"
                            f", got {algorithm!r}")
        if not perfect and (width - 1) * (height - 1) < 2:
            raise MazeError(
                "perfect=False needs (width - 1) x (height - 1) >= 2 for a "
                f"Pac-Man board, got {width}x{height}")
        pattern42 = Pattern42.for_size(width, height)
        for name, (x, y) in (("entry", entry), ("exit", exit)):
            if Cell(x, y) in pattern42:
                raise MazeError(f'{name} ({x}, {y}) lies on the "42" pattern')
        self._width = width
        self._height = height
        self._entry = Cell(*entry)
        self._exit = Cell(*exit)
        self._perfect = perfect
        self._algorithm = algorithm
        self._pattern42 = pattern42
        self._rng = random.Random(seed)
        self.grid: list[list[int]] = []
        self.solution = ""
        self.pattern: set[tuple[int, int]] = {
            cell.as_tuple() for cell in pattern42.cells
        }

    def generate(self, on_step: StepListener | None = None) -> None:
        """Build a new maze and fill grid and solution.

        Every call draws from the same random source, so a seed repeats
        the whole sequence of mazes.

        Args:
            on_step: Called after every wall change with the grid being
                built, height rows of width wall masks, to be read and not
                changed, during the call only; None for no call. The maze
                comes out the same with or without it.

        Raises:
            MazeError: on_step is neither None nor callable, or an internal
                invariant broke, a bug.
        """
        if on_step is not None and not callable(on_step):
            raise MazeError(f"on_step must be None or callable, "
                            f"got {on_step!r}")
        maze = Maze(self._width, self._height, self._pattern42, on_step)
        Carver().carve(maze, self._entry, self._rng, self._algorithm)
        if not self._perfect:
            Braider().braid(maze, self._rng)
        self.solution = Solver().shortest_path(maze, self._entry, self._exit)
        self.grid = maze.rows()
