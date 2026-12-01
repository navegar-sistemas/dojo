"""Animation of the generation in the terminal."""

import sys
import time
from collections.abc import Sequence

from amazeing.domain.entities.view_state import ViewState
from amazeing.domain.value_objects.generated_maze import GeneratedMaze
from amazeing.domain.value_objects.maze_config import MazeConfig
from amazeing.services.render_service import RenderService
from amazeing.utils.ansi import Ansi

# One frame every width * height // FRAMES wall changes, about 60 per maze
# (one per change below FRAMES cells), FRAME_DELAY seconds apart.
FRAMES = 60
FRAME_DELAY = 0.02


class Animation:
    """Redraw the maze while the generator changes its walls.

    An instance is the on_step listener of MazeGenerator.generate. It only
    reads the grid, so the final maze is the same with or without it.
    """

    def __init__(self, renderer: RenderService, state: ViewState,
                 config: MazeConfig,
                 pattern: frozenset[tuple[int, int]]) -> None:
        """Keep what every frame needs.

        Args:
            renderer: Service that draws a maze.
            state: Colours of the session.
            config: Validated configuration, for the size, entry and exit.
            pattern: (x, y) cells of the "42".
        """
        self._renderer = renderer
        self._state = state
        self._entry = config.entry
        self._exit = config.exit
        self._pattern = pattern
        self._every = max(1, config.width * config.height // FRAMES)
        self._steps = 0

    def __call__(self, grid: Sequence[Sequence[int]]) -> None:
        """Count one wall change and draw a frame every few changes.

        Args:
            grid: Grid being built, height rows of width wall masks.
        """
        self._steps += 1
        if self._steps % self._every:
            return
        frame = GeneratedMaze(tuple(tuple(row) for row in grid), self._entry,
                              self._exit, "", self._pattern)
        print(Ansi.CLEAR, end="")
        for line in self._renderer.render(frame, self._state):
            print(line)
        sys.stdout.flush()
        time.sleep(FRAME_DELAY)
