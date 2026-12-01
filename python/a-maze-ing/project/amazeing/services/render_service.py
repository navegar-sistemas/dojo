"""Box-drawing picture of a maze with 24-bit ANSI colours."""

from amazeing.domain.entities.view_state import ViewState
from amazeing.domain.value_objects.generated_maze import GeneratedMaze
from amazeing.utils.ansi import Ansi, Rgb
from amazeing.utils.box import Box
from mazegen.value_objects.direction import Direction

# Three columns of interior plus one of wall make a cell about as wide as
# its two lines are tall in a terminal font.
STEP = 4


class RenderService:
    """Turn a maze into lines of coloured box-drawing characters."""

    def render(self, maze: GeneratedMaze, state: ViewState) -> list[str]:
        """Draw the maze on 2 * height + 1 lines of 4 * width + 1 characters.

        The corner between cells sits on line 2j, column 4i; cell (x, y)
        fills line 2y + 1, columns 4x + 1 to 4x + 3. Every character starts
        as a space in the wall colour on white; the layers then write over
        that base, in order: walls, the "42", entry and exit, then the path.
        No layer writes where an earlier layer already wrote.

        Args:
            maze: Maze to draw.
            state: Path visibility, wall colour and "42" colour.

        Returns:
            One string per line, each ending with the reset.
        """
        height = len(maze.grid)
        width = len(maze.grid[0])
        lines = 2 * height + 1
        columns = STEP * width + 1
        chars = [[" "] * columns for _ in range(lines)]
        texts = [[state.wall_colour] * columns for _ in range(lines)]
        backs = [[Ansi.WHITE] * columns for _ in range(lines)]
        self._draw_walls(maze.grid, chars)
        self._fill_pattern(maze.pattern, backs, state.pattern_colour)
        for (x, y), colour in ((maze.entry, Ansi.MAGENTA),
                               (maze.exit, Ansi.RED)):
            for column in range(STEP * x + 1, STEP * x + STEP):
                backs[2 * y + 1][column] = colour
        if state.show_path:
            self._draw_path(maze.path(), chars, texts)
        return [self._join(row, text_row, back_row)
                for row, text_row, back_row in zip(chars, texts, backs)]

    def _draw_walls(self, grid: tuple[tuple[int, ...], ...],
                    chars: list[list[str]]) -> None:
        """Draw every closed wall, then pick each corner from its arms.

        Args:
            grid: Wall masks of the maze, one row per line of cells.
            chars: Characters of the drawing, changed in place.
        """
        for y, row in enumerate(grid):
            for x, walls in enumerate(row):
                left = STEP * x
                if walls & Direction.NORTH:
                    for column in range(left + 1, left + STEP):
                        chars[2 * y][column] = Box.HORIZONTAL
                if walls & Direction.SOUTH:
                    for column in range(left + 1, left + STEP):
                        chars[2 * y + 2][column] = Box.HORIZONTAL
                if walls & Direction.WEST:
                    chars[2 * y + 1][left] = Box.VERTICAL
                if walls & Direction.EAST:
                    chars[2 * y + 1][left + STEP] = Box.VERTICAL
        last_line = len(chars) - 1
        last_column = len(chars[0]) - 1
        for line in range(0, last_line + 1, 2):
            for column in range(0, last_column + 1, STEP):
                arms = 0
                if line > 0 and chars[line - 1][column] == Box.VERTICAL:
                    arms |= Direction.NORTH
                if (column < last_column
                        and chars[line][column + 1] == Box.HORIZONTAL):
                    arms |= Direction.EAST
                if (line < last_line
                        and chars[line + 1][column] == Box.VERTICAL):
                    arms |= Direction.SOUTH
                if column > 0 and chars[line][column - 1] == Box.HORIZONTAL:
                    arms |= Direction.WEST
                chars[line][column] = Box.glyph(arms)

    def _fill_pattern(self, pattern: frozenset[tuple[int, int]],
                      backs: list[list[Rgb]], colour: Rgb) -> None:
        """Paint the "42", walls between its cells included.

        Args:
            pattern: Cells of the "42".
            backs: Background colours of the drawing, changed in place.
            colour: Background colour of the "42".
        """
        for x, y in pattern:
            left = STEP * x
            for column in range(left + 1, left + STEP):
                backs[2 * y + 1][column] = colour
            if (x + 1, y) in pattern:
                backs[2 * y + 1][left + STEP] = colour
            if (x, y + 1) in pattern:
                for column in range(left + 1, left + STEP):
                    backs[2 * y + 2][column] = colour

    def _draw_path(self, path: list[tuple[int, int]],
                   chars: list[list[str]], texts: list[list[Rgb]]) -> None:
        """Draw the path as a cyan line through the centres of its cells.

        Args:
            path: Cells from entry to exit.
            chars: Characters of the drawing, changed in place.
            texts: Text colours of the drawing, changed in place.
        """
        for index, (x, y) in enumerate(path):
            arms = 0
            for neighbour in path[max(index - 1, 0):index + 2]:
                for side in Direction:
                    if (x + side.dx, y + side.dy) == neighbour:
                        arms |= side
            chars[2 * y + 1][STEP * x + 2] = Box.glyph(arms)
            texts[2 * y + 1][STEP * x + 2] = Ansi.CYAN
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            if y1 == y2:
                line = 2 * y1 + 1
                start = STEP * min(x1, x2) + 3
                for column in range(start, start + STEP - 1):
                    chars[line][column] = Box.HORIZONTAL
                    texts[line][column] = Ansi.CYAN
            else:
                line = 2 * min(y1, y2) + 2
                chars[line][STEP * x1 + 2] = Box.VERTICAL
                texts[line][STEP * x1 + 2] = Ansi.CYAN

    def _join(self, chars: list[str], texts: list[Rgb],
              backs: list[Rgb]) -> str:
        """Turn one line of the drawing into text with colour sequences.

        A sequence opens the line and comes back only where the pair of
        colours changes.

        Args:
            chars: Characters of the line.
            texts: Text colour of each character.
            backs: Background colour of each character.

        Returns:
            The line, ending with the reset.
        """
        parts: list[str] = []
        current: tuple[Rgb, Rgb] | None = None
        for char, text, back in zip(chars, texts, backs):
            if (text, back) != current:
                current = (text, back)
                parts.append(Ansi.colours(text, back))
            parts.append(char)
        return "".join(parts) + Ansi.RESET
