"""Breadth-first search for the shortest path of a maze."""

from collections import deque

from mazegen.entities.maze import Maze
from mazegen.errors import MazeError
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction


class Solver:
    """Find the shortest path between two cells through the passages."""

    def shortest_path(self, maze: Maze, start: Cell, goal: Cell) -> str:
        """Search breadth-first, neighbours in the order N, E, S, W.

        A cell keeps the parent of its first discovery, so equal-length
        paths always resolve to the same letters.

        Args:
            maze: Carved maze.
            start: Entry cell.
            goal: Exit cell.

        Returns:
            One letter N, E, S or W per step from start to goal.

        Raises:
            MazeError: The goal is not reachable, which points to a bug.
        """
        parents: dict[Cell, tuple[Cell, Direction] | None] = {start: None}
        queue: deque[Cell] = deque([start])
        while queue:
            current = queue.popleft()
            if current == goal:
                break
            for side in maze.passages(current):
                nxt = current.step(side)
                if nxt not in parents:
                    parents[nxt] = (current, side)
                    queue.append(nxt)
        if goal not in parents:
            raise MazeError("internal: exit is not reachable from entry")
        letters: list[str] = []
        link = parents[goal]
        while link is not None:
            previous, side = link
            letters.append(side.letter)
            link = parents[previous]
        letters.reverse()
        return "".join(letters)
