"""Use case that generates, stores and returns one maze."""

from amazeing.domain.value_objects.generated_maze import GeneratedMaze
from amazeing.domain.value_objects.maze_config import MazeConfig
from amazeing.use_cases.ports import MazeRepository
from mazegen import MazeGenerator
from mazegen.entities.maze import StepListener


class GenerateMaze:
    """One generation: generate, snapshot, store, return.

    The first maze and every regeneration go through execute, so the file
    always holds the maze that the screen shows next.
    """

    def __init__(self, generator: MazeGenerator, repository: MazeRepository,
                 config: MazeConfig,
                 on_step: StepListener | None = None) -> None:
        """Keep the collaborators of the use case.

        Args:
            generator: Generator built from the configuration.
            repository: Storage of the output file.
            config: Validated configuration.
            on_step: Listener of every wall change, such as the animation;
                None for no listener.
        """
        self._generator = generator
        self._repository = repository
        self._config = config
        self._on_step = on_step

    def execute(self) -> GeneratedMaze:
        """Generate a new maze and store it before anyone draws it.

        Returns:
            The stored maze.

        Raises:
            MazeError: The generator broke an internal invariant, a bug.
            OutputError: The output file cannot be written.
        """
        self._generator.generate(self._on_step)
        maze = GeneratedMaze.from_generator(
            self._generator, self._config.entry, self._config.exit)
        self._repository.save(self._config.output_file, maze)
        return maze
