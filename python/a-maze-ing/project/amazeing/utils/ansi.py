"""24-bit ANSI colours of the terminal drawing."""

Rgb = tuple[int, int, int]


class Ansi:
    """Colours of the drawing and the escape sequences that apply them.

    Attributes:
        RESET: Sequence that restores the terminal colours.
        CLEAR: Sequence that moves the cursor home, clears the screen and
            erases the scrollback: the three sequences of the clear
            command, with 3J last.
        WHITE: Background of the whole drawing.
        CHARCOAL: Wall colour, the first of the rotation.
        ORANGE: Wall colour.
        GREEN: Wall colour.
        BLUE: Wall colour, the last of the rotation.
        MAGENTA: Background of the entry.
        RED: Background of the exit.
        CYAN: Lines of the shortest path.
        GREY: Background of the "42", the first of its rotation.
        AMBER: Background of the "42".
        PURPLE: Background of the "42".
        TEAL: Background of the "42", the last of its rotation.
    """

    RESET = "\x1b[0m"
    # Some terminals, the one of VS Code included, keep the screen in the
    # scrollback on 2J; 3J erases it, so only one maze is ever left.
    CLEAR = "\x1b[H\x1b[2J\x1b[3J"
    WHITE: Rgb = (255, 255, 255)
    CHARCOAL: Rgb = (31, 41, 55)
    ORANGE: Rgb = (194, 65, 12)
    GREEN: Rgb = (21, 128, 61)
    BLUE: Rgb = (29, 78, 216)
    MAGENTA: Rgb = (217, 70, 239)
    RED: Rgb = (239, 68, 68)
    CYAN: Rgb = (34, 211, 238)
    GREY: Rgb = (156, 163, 175)
    AMBER: Rgb = (217, 119, 6)
    PURPLE: Rgb = (126, 34, 206)
    TEAL: Rgb = (13, 148, 136)

    @staticmethod
    def colours(text: Rgb, background: Rgb) -> str:
        """SGR sequence that sets the text and the background colour.

        Args:
            text: Colour of the characters.
            background: Colour behind the characters.

        Returns:
            The escape sequence.
        """
        return "\x1b[38;2;{};{};{};48;2;{};{};{}m".format(*text, *background)
