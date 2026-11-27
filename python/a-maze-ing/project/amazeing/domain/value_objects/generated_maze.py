"""Immutable snapshot of one generation."""

from dataclasses import dataclass

from mazegen import MazeGenerator
from mazegen.value_objects.direction import Direction

_BY_LETTER = {side.letter: side for side in Direction}


@dataclass(frozen=True)
class GeneratedMaze:
    """What the output file stores and the screen draws for one maze.

    The file and the screen always start from the same snapshot, so they
    cannot disagree.

    Attributes:
        grid: height rows of width wall masks.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        solution: Shortest path from entry to exit, one letter per step.
        pattern: (x, y) cells of the "42"; empty when it does not fit.
    """

    grid: tuple[tuple[int, ...], ...]
    entry: tuple[int, int]
    exit: tuple[int, int]
    solution: str
    pattern: frozenset[tuple[int, int]]

    @classmethod
    def from_generator(cls, generator: MazeGenerator, entry: tuple[int, int],
                       exit: tuple[int, int]) -> "GeneratedMaze":
        """Copy the result of the last generate() call.

        Args:
            generator: Generator right after generate().
            entry: Entry cell as (x, y).
            exit: Exit cell as (x, y).

        Returns:
            The snapshot.
        """
        return cls(tuple(tuple(row) for row in generator.grid), entry, exit,
                   generator.solution, frozenset(generator.pattern))

    def path(self) -> list[tuple[int, int]]:
        """Cells of the shortest path, rebuilt from entry and solution.

        Returns:
            len(solution) + 1 cells, from entry to exit.
        """
        x, y = self.entry
        cells = [(x, y)]
        for letter in self.solution:
            side = _BY_LETTER[letter]
            x, y = x + side.dx, y + side.dy
            cells.append((x, y))
        return cells
