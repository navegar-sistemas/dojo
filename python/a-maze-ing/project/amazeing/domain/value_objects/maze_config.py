"""Validated configuration of one run."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import TypeVar

from amazeing.errors import ConfigError
from amazeing.utils.value_parser import ValueParser
from mazegen.generator import MAX_SIZE, MIN_SIZE
from mazegen.services.carver import ALGORITHMS
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.pattern42 import Pattern42

MANDATORY_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
DEFAULT_ALGORITHM = "backtracker"

_T = TypeVar("_T")


@dataclass(frozen=True)
class MazeConfig:
    """Configuration that passed every rule of the configuration file.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        output_file: Path of the output file.
        perfect: True for a perfect maze, False for a Pac-Man board.
        seed: Seed of the random source; None when SEED is absent.
        algorithm: Algorithm of the perfect maze, one of ALGORITHMS;
            DEFAULT_ALGORITHM when ALGORITHM is absent.
        animation: True when the generation is animated; False when
            ANIMATION is absent.
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None
    algorithm: str
    animation: bool

    @classmethod
    def create(cls, raw: Mapping[str, str]) -> "MazeConfig":
        """Validate the raw values, stopping at the first broken rule.

        The generator checks the same rules, but checking them here lets
        the message name the key of the file instead of the parameter.

        Args:
            raw: Upper-case keys mapped to stripped values.

        Returns:
            The configuration.

        Raises:
            ConfigError: A rule is broken; the message has no file prefix.
        """
        missing = [key for key in MANDATORY_KEYS if key not in raw]
        if missing:
            raise ConfigError(
                "missing mandatory key(s): " + ", ".join(missing))
        width = _parse(raw, "WIDTH", ValueParser.to_int, "an integer")
        height = _parse(raw, "HEIGHT", ValueParser.to_int, "an integer")
        entry = _parse(raw, "ENTRY", ValueParser.to_coordinate,
                       "'x,y' with integers")
        exit = _parse(raw, "EXIT", ValueParser.to_coordinate,
                      "'x,y' with integers")
        output_file = raw["OUTPUT_FILE"]
        if not output_file:
            raise ConfigError("OUTPUT_FILE must not be empty")
        perfect = _parse(raw, "PERFECT", ValueParser.to_bool,
                         "True or False")
        seed = None
        if "SEED" in raw:
            seed = _parse(raw, "SEED", ValueParser.to_int, "an integer")
        algorithm = raw.get("ALGORITHM", DEFAULT_ALGORITHM).lower()
        if algorithm not in ALGORITHMS:
            raise ConfigError(
                f"ALGORITHM must be one of {', '.join(ALGORITHMS)}, "
                f"got '{raw['ALGORITHM']}'")
        animation = False
        if "ANIMATION" in raw:
            animation = _parse(raw, "ANIMATION", ValueParser.to_bool,
                               "True or False")
        for key, value in (("WIDTH", width), ("HEIGHT", height)):
            if not MIN_SIZE <= value <= MAX_SIZE:
                raise ConfigError(f"{key} must be between {MIN_SIZE} and "
                                  f"{MAX_SIZE}, got {value}")
        for key, (x, y) in (("ENTRY", entry), ("EXIT", exit)):
            if not (0 <= x < width and 0 <= y < height):
                raise ConfigError(
                    f"{key}={x},{y} is outside the maze "
                    f"(x in 0..{width - 1}, y in 0..{height - 1})")
        if entry == exit:
            raise ConfigError("ENTRY and EXIT must differ")
        if not perfect and (width - 1) * (height - 1) < 2:
            raise ConfigError(
                "PERFECT=False needs (WIDTH - 1) x (HEIGHT - 1) >= 2 for a "
                f"Pac-Man board, got {width}x{height}")
        pattern = Pattern42.for_size(width, height)
        for key, (x, y) in (("ENTRY", entry), ("EXIT", exit)):
            if Cell(x, y) in pattern:
                raise ConfigError(f'{key}={x},{y} lies on the "42" pattern')
        return cls(width, height, entry, exit, output_file, perfect, seed,
                   algorithm, animation)


def _parse(raw: Mapping[str, str], key: str, parser: Callable[[str], _T],
           expected: str) -> _T:
    """Convert one value and turn a parser error into a ConfigError.

    Args:
        raw: Upper-case keys mapped to stripped values.
        key: Key to convert.
        parser: ValueParser function for the type of the key.
        expected: Accepted format, as quoted in the message.

    Returns:
        The converted value.

    Raises:
        ConfigError: The value has the wrong format or too many digits.
    """
    value = raw[key]
    try:
        return parser(value)
    except OverflowError:
        raise ConfigError(
            f"{key} has more than {ValueParser.MAX_DIGITS} digits") from None
    except ValueError:
        raise ConfigError(f"{key} must be {expected}, got '{value}'") from None
