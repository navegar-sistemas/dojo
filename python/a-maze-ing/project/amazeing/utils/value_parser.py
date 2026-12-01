"""Strict parsers for the values of the configuration file."""

import re

_INTEGER = re.compile(r"[+-]?[0-9]+")


class ValueParser:
    """Convert configuration text into integers, booleans and coordinates.

    Attributes:
        MAX_DIGITS: Most digits accepted in an integer, leading zeros
            included.
    """

    # CPython refuses int() above 4300 digits; 18 digits hold every size
    # and every seed below 10**18.
    MAX_DIGITS = 18

    @staticmethod
    def to_int(value: str) -> int:
        """Parse an ASCII integer with an optional sign.

        Args:
            value: Text such as "20", "-3" or "+007".

        Returns:
            The integer.

        Raises:
            ValueError: The text is not [+-]?[0-9]+.
            OverflowError: The text has more than MAX_DIGITS digits.
        """
        if not _INTEGER.fullmatch(value):
            raise ValueError(value)
        if len(value.lstrip("+-")) > ValueParser.MAX_DIGITS:
            raise OverflowError(value)
        return int(value)

    @staticmethod
    def to_bool(value: str) -> bool:
        """Parse true or false in any case.

        Args:
            value: Text such as "True" or "false".

        Returns:
            The boolean.

        Raises:
            ValueError: The text is neither true nor false.
        """
        lowered = value.lower()
        if lowered == "true":
            return True
        if lowered == "false":
            return False
        raise ValueError(value)

    @staticmethod
    def to_coordinate(value: str) -> tuple[int, int]:
        """Parse "x,y" with two integers and no spaces.

        Args:
            value: Text such as "0,0" or "19,14".

        Returns:
            The pair (x, y).

        Raises:
            ValueError: The text is not two integers separated by a comma.
            OverflowError: One of the integers has more than MAX_DIGITS
                digits.
        """
        parts = value.split(",")
        if len(parts) != 2:
            raise ValueError(value)
        return (ValueParser.to_int(parts[0]), ValueParser.to_int(parts[1]))
