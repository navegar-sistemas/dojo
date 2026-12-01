"""Reading of the configuration file."""

import os

from amazeing.domain.value_objects.maze_config import MazeConfig
from amazeing.errors import ConfigError


class FileConfigRepository:
    """Load a MazeConfig from a KEY=VALUE text file."""

    def load(self, path: str) -> MazeConfig:
        """Read the file, split it into keys and values and validate them.

        Args:
            path: Path of the configuration file, as typed by the user.

        Returns:
            The validated configuration.

        Raises:
            ConfigError: The file is missing, not a regular file,
                unreadable, not UTF-8, has a line outside KEY=VALUE, breaks
                a rule or is also the OUTPUT_FILE; the message names the
                file.
        """
        # A device such as /dev/zero would be read forever and a FIFO would
        # block; a directory gets the same message.
        if os.path.exists(path) and not os.path.isfile(path):
            raise ConfigError(
                f"configuration file is not a regular file: {path}")
        try:
            # utf-8-sig drops a leading BOM; text mode turns \r\n and \r
            # into line ends.
            with open(path, encoding="utf-8-sig") as file:
                lines = file.readlines()
        except FileNotFoundError:
            raise ConfigError(
                f"configuration file not found: {path}") from None
        except UnicodeDecodeError:
            raise ConfigError(
                f"configuration file is not valid UTF-8: {path}") from None
        except OSError as error:
            raise ConfigError(f"cannot read configuration file {path}: "
                              f"{error.strerror}") from None
        raw: dict[str, str] = {}
        for number, text in enumerate(lines, 1):
            line = text.strip()
            if not line or line.startswith("#"):
                continue
            key, sep, value = line.partition("=")
            if not sep or not key.strip():
                raise ConfigError(f"{path}, line {number}: expected "
                                  f"KEY=VALUE, got '{line}'")
            raw[key.strip().upper()] = value.strip()
        try:
            config = MazeConfig.create(raw)
        except ConfigError as error:
            raise ConfigError(f"{path}: {error}") from None
        if (os.path.exists(config.output_file)
                and os.path.samefile(config.output_file, path)):
            raise ConfigError(f"{path}: OUTPUT_FILE is the configuration "
                              f"file itself and would overwrite it")
        return config
