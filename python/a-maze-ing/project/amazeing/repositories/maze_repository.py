"""Writing of the output file."""

from amazeing.domain.value_objects.generated_maze import GeneratedMaze
from amazeing.errors import OutputError


class FileMazeRepository:
    """Store a maze in the hexadecimal format of the subject."""

    def save(self, path: str, maze: GeneratedMaze) -> None:
        """Write the maze, replacing the whole file.

        Args:
            path: OUTPUT_FILE of the configuration.
            maze: Maze to write.

        Raises:
            OutputError: The file cannot be written or the path is not a
                valid file name.
        """
        try:
            with open(path, "w", encoding="utf-8", newline="\n") as file:
                file.write(self.to_text(maze))
        except OSError as error:
            raise OutputError(f"cannot write output file '{path}': "
                              f"{error.strerror}") from None
        except ValueError as error:
            # open() refuses a path with a NUL character this way.
            raise OutputError(f"cannot write output file {path!r}: "
                              f"{error}") from None

    @staticmethod
    def to_text(maze: GeneratedMaze) -> str:
        """Build the content of the output file.

        Args:
            maze: Maze to serialise.

        Returns:
            One hexadecimal digit per cell, a blank line, the entry, the
            exit and the shortest path, every line ending in a newline.
        """
        ex, ey = maze.entry
        sx, sy = maze.exit
        lines = ["".join(format(cell, "x") for cell in row)
                 for row in maze.grid]
        lines += ["", f"{ex},{ey}", f"{sx},{sy}", maze.solution]
        return "\n".join(lines) + "\n"
