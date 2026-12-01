"""Algorithms that carve the perfect maze: a spanning tree of the cells."""

import random

from mazegen.entities.maze import Maze
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction

ALGORITHMS = ("backtracker", "kruskal", "prim")


class Carver:
    """Carve a spanning tree of the cells outside the "42"."""

    def carve(self, maze: Maze, start: Cell, rng: random.Random,
              algorithm: str = "backtracker") -> None:
        """Run one of the ALGORITHMS on a fresh maze.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
            algorithm: Name from ALGORITHMS.
        """
        if algorithm == "kruskal":
            self._kruskal(maze, rng)
        elif algorithm == "prim":
            self._prim(maze, start, rng)
        else:
            self._backtracker(maze, start, rng)

    def _backtracker(self, maze: Maze, start: Cell,
                     rng: random.Random) -> None:
        """Run a randomised depth-first search with an explicit stack.

        CPython stops recursion at about 1000 frames; a 100x100 maze needs
        up to 10 000, so the stack lives in a list.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
        """
        visited: set[Cell] = {start}
        stack: list[Cell] = [start]
        while stack:
            current = stack[-1]
            options: list[Direction] = []
            for side in Direction:
                nxt = maze.neighbour(current, side)
                if nxt is not None and nxt not in visited:
                    options.append(side)
            if not options:
                stack.pop()
                continue
            side = rng.choice(options)
            maze.open_wall(current, side)
            nxt = current.step(side)
            visited.add(nxt)
            stack.append(nxt)

    def _kruskal(self, maze: Maze, rng: random.Random) -> None:
        """Open the inner walls in random order when they join two trees.

        Every cell starts as a tree of its own; a wall between two cells
        of the same tree would close a cycle and stays closed.

        Args:
            maze: Fresh maze with every wall closed.
            rng: The single random source of the generator.
        """
        parent: dict[Cell, Cell] = {cell: cell for cell in maze.cells()}
        walls: list[tuple[Cell, Direction]] = [
            (cell, side)
            for cell in maze.cells()
            for side in (Direction.EAST, Direction.SOUTH)
            if maze.neighbour(cell, side) is not None
        ]
        rng.shuffle(walls)
        for cell, side in walls:
            root = self._root(parent, cell)
            other = self._root(parent, cell.step(side))
            if root != other:
                parent[root] = other
                maze.open_wall(cell, side)

    @staticmethod
    def _root(parent: dict[Cell, Cell], cell: Cell) -> Cell:
        """Representative of the tree of a cell.

        Args:
            parent: Parent of every cell; a root is its own parent.
            cell: Cell whose tree is looked up.

        Returns:
            The root of the tree.
        """
        while parent[cell] != cell:
            # Path halving keeps the chains short on a 100x100 grid.
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    def _prim(self, maze: Maze, start: Cell, rng: random.Random) -> None:
        """Grow one tree from the start through random frontier walls.

        The frontier holds every side of the cells already in the tree; a
        side that faces the border, the "42" or a cell already in the tree
        is dropped when drawn.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
        """
        visited: set[Cell] = {start}
        frontier: list[tuple[Cell, Direction]] = [
            (start, side) for side in Direction
        ]
        while frontier:
            cell, side = frontier.pop(rng.randrange(len(frontier)))
            nxt = maze.neighbour(cell, side)
            if nxt is None or nxt in visited:
                continue
            maze.open_wall(cell, side)
            visited.add(nxt)
            frontier.extend((nxt, other) for other in Direction)
