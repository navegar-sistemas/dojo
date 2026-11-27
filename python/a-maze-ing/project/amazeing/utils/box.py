"""Box-drawing characters chosen by the lines that leave their centre."""


class Box:
    """Heavy box-drawing characters indexed by their arms.

    An arm is a line from the centre of the character to one of its
    edges. The bit of each arm follows the wall bits of the output file:
    north 1, east 2, south 4 and west 8.

    Attributes:
        HORIZONTAL: Line from the west edge to the east edge.
        VERTICAL: Line from the north edge to the south edge.
    """

    HORIZONTAL = "━"
    VERTICAL = "┃"
    _BY_ARMS = " ╹╺┗╻┃┏┣╸┛━┻┓┫┳╋"

    @staticmethod
    def glyph(arms: int) -> str:
        """Character whose lines are exactly the given arms.

        Args:
            arms: Sum of the arm bits, 0 to 15.

        Returns:
            The character; a space when there is no arm.
        """
        return Box._BY_ARMS[arms]
