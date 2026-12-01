"""Braiding that turns a perfect maze into a Pac-Man board."""

import random

from mazegen.entities.maze import Maze
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction

MIN_LOOPS = 2


class Braider:
    """Open walls of a perfect maze until no real dead end is left.

    The result always has no real dead end, at least MIN_LOOPS cycles and
    no fully open 3x3 window, so the braider never fails.
    """

    def braid(self, maze: Maze, rng: random.Random) -> None:
        """Remove the dead ends, then add loops up to MIN_LOOPS.

        Args:
            maze: Carved perfect maze, changed in place.
            rng: The single random source of the generator.
        """
        self._remove_dead_ends(maze, rng)
        self._add_loops(maze, rng)

    def _remove_dead_ends(self, maze: Maze, rng: random.Random) -> None:
        """Open one wall of every real dead end, in random order.

        An opening that completes a fully open 3x3 window is kept, and the
        wall between the centre of the window and its north cell is closed
        instead. The dead end has two passages after the opening, so it is
        a corner of that window, and that wall never touches a corner. In
        a fully open window the centre has 4 passages and its north cell
        at least 3; after the closing they keep 3 and at least 2. No cell
        becomes a dead end and the window stays connected, so the maze
        does too.

        Args:
            maze: Maze changed in place.
            rng: The single random source of the generator.
        """
        dead_ends = maze.dead_ends()
        rng.shuffle(dead_ends)
        for cell in dead_ends:
            if len(maze.passages(cell)) != 1:
                # An earlier opening already linked this cell.
                continue
            maze.open_wall(cell, rng.choice(maze.closed_sides(cell)))
            corner = maze.find_open_3x3(cell)
            while corner is not None:
                centre = Cell(corner.x + 1, corner.y + 1)
                maze.close_wall(centre, Direction.NORTH)
                corner = maze.find_open_3x3(cell)

    def _add_loops(self, maze: Maze, rng: random.Random) -> None:
        """Open random inner walls until the maze has MIN_LOOPS cycles.

        No opening here can complete a 3x3 window: that needs 11 open
        inner walls in the window first, which already make 3 cycles, and
        the loop stops at MIN_LOOPS. Each opening links two connected cells
        and adds exactly one cycle.

        Args:
            maze: Maze changed in place.
            rng: The single random source of the generator.
        """
        walls: list[tuple[Cell, Direction]] = [
            (cell, side)
            for cell in maze.cells()
            for side in maze.closed_sides(cell)
            # East and South list every inner wall exactly once.
            if side in (Direction.EAST, Direction.SOUTH)
        ]
        rng.shuffle(walls)
        while maze.loop_count() < MIN_LOOPS:
            cell, side = walls.pop()
            maze.open_wall(cell, side)
