"""Position of a cell in the maze grid."""

from dataclasses import dataclass

from mazegen.value_objects.direction import Direction


@dataclass(frozen=True, slots=True)
class Cell:
    """Immutable grid position, origin at the top-left corner.

    Attributes:
        x: Column, from 0.
        y: Row, from 0.
    """

    x: int
    y: int

    def step(self, direction: Direction) -> "Cell":
        """Cell next to this one towards a side, without bounds checking.

        Args:
            direction: Side to move to.

        Returns:
            The neighbouring position; the Maze decides whether it exists.
        """
        return Cell(self.x + direction.dx, self.y + direction.dy)

    def as_tuple(self) -> tuple[int, int]:
        """Plain coordinates used outside the mazegen package.

        Returns:
            The pair (x, y).
        """
        return (self.x, self.y)
