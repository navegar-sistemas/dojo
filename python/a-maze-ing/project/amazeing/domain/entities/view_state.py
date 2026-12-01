"""State of the display that survives regenerations."""

from amazeing.utils.ansi import Ansi, Rgb

PALETTE = (Ansi.CHARCOAL, Ansi.ORANGE, Ansi.GREEN, Ansi.BLUE)
PATTERN_PALETTE = (Ansi.GREY, Ansi.AMBER, Ansi.PURPLE, Ansi.TEAL)


class ViewState:
    """Whether the shortest path shows and which colours are in use.

    Attributes:
        show_path: True when the shortest path is drawn.
        colour_index: Position of the wall colour in PALETTE.
        pattern_index: Position of the "42" colour in PATTERN_PALETTE.
    """

    def __init__(self) -> None:
        """Start with the path hidden, charcoal walls and a grey "42"."""
        self.show_path = False
        self.colour_index = 0
        self.pattern_index = 0

    def toggle_path(self) -> None:
        """Show the path when hidden and hide it when shown."""
        self.show_path = not self.show_path

    def next_colour(self) -> None:
        """Move to the next wall colour, back to charcoal after blue."""
        self.colour_index = (self.colour_index + 1) % len(PALETTE)

    def next_pattern_colour(self) -> None:
        """Move to the next "42" colour, back to grey after teal."""
        self.pattern_index = (self.pattern_index + 1) % len(PATTERN_PALETTE)

    @property
    def wall_colour(self) -> Rgb:
        """Colour of the walls.

        Returns:
            The current colour of PALETTE.
        """
        return PALETTE[self.colour_index]

    @property
    def pattern_colour(self) -> Rgb:
        """Background colour of the "42".

        Returns:
            The current colour of PATTERN_PALETTE.
        """
        return PATTERN_PALETTE[self.pattern_index]
