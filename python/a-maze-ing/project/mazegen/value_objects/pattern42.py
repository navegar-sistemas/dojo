"""Cells of the "42" drawn by fully closed cells in the middle of the maze."""

from dataclasses import dataclass

from mazegen.value_objects.cell import Cell

GLYPHS = ("X...XXX", "X.....X", "XXX.XXX", "..X.X..", "..X.XXX")
PATTERN_WIDTH = 7
PATTERN_HEIGHT = 5
MIN_WIDTH = 9
MIN_HEIGHT = 7


@dataclass(frozen=True)
class Pattern42:
    """Immutable set of the "42" cells for one grid size.

    Attributes:
        cells: Cells drawn by an "X" of GLYPHS; empty when the "42" does
            not fit in the grid.
    """

    cells: frozenset[Cell]

    @classmethod
    def for_size(cls, width: int, height: int) -> "Pattern42":
        """Centre the "42" in a grid, or leave it out when it does not fit.

        The minimum size keeps at least one corridor cell between the block
        and every border.

        Args:
            width: Number of columns of the grid.
            height: Number of rows of the grid.

        Returns:
            The pattern; empty below MIN_WIDTH x MIN_HEIGHT.
        """
        if width < MIN_WIDTH or height < MIN_HEIGHT:
            return cls(frozenset())
        x0 = (width - PATTERN_WIDTH) // 2
        y0 = (height - PATTERN_HEIGHT) // 2
        return cls(frozenset(
            Cell(x0 + dx, y0 + dy)
            for dy, row in enumerate(GLYPHS)
            for dx, char in enumerate(row)
            if char == "X"
        ))

    def __contains__(self, cell: object) -> bool:
        """Tell whether a cell belongs to the "42".

        Args:
            cell: Object to look up; only a Cell can belong.

        Returns:
            True for a Cell of the pattern.
        """
        return isinstance(cell, Cell) and cell in self.cells
