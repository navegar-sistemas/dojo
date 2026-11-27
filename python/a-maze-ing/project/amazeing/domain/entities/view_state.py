"""State of the display that survives regenerations."""

from amazeing.utils.ansi import Ansi, Rgb

PALETTE = (Ansi.CHARCOAL, Ansi.ORANGE, Ansi.GREEN, Ansi.BLUE)


class ViewState:
    """Whether the shortest path shows and which colour the walls have.

    Attributes:
        show_path: True when the shortest path is drawn.
        colour_index: Position of the wall colour in PALETTE.
    """

    def __init__(self) -> None:
        """Start with the path hidden and charcoal walls."""
        self.show_path = False
        self.colour_index = 0

    def toggle_path(self) -> None:
        """Show the path when hidden and hide it when shown."""
        self.show_path = not self.show_path

    def next_colour(self) -> None:
        """Move to the next wall colour, back to charcoal after blue."""
        self.colour_index = (self.colour_index + 1) % len(PALETTE)

    @property
    def wall_colour(self) -> Rgb:
        """Colour of the walls.

        Returns:
            The current colour of PALETTE.
        """
        return PALETTE[self.colour_index]
