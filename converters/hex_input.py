#!/usr/bin/env python3

import base64
import re
import string
from typing import Dict
import functools
from rich.prompt import Prompt
from rich.traceback import install
from results import Results
from converters.morse_code import MorseCode
from utils.display_helpers import safe_convert


install(show_locals=True)


def handle_exceptions(func):
    """Defining the error handling decorator."""
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        try:
            return func(self, *args, **kwargs)
        except AttributeError as e:
            return f"{e}"
        except TypeError as e:
            return (
                f"[Error Handled] {hex_str} caused a TypeError in "
                f"'{func.__name__}' => {e}."
            )
        except ValueError as e:
            hex_str = args[0] if args else "Unknown Input"
            return (
                f"[Error Handled] {hex_str} caused a ValueError in "
                f"'{func.__name__}' => {e}."
            )
        except UnicodeDecodeError:
            return (
                f"Error: This hex sequence ({hex_str}) contains binary data "
                "that cannot be read as text."
            )
        except Exception as e:
            return f"[Error Handled] An unexpected error occurred => {e}"
    return wrapper


class Hexadecimal:


    def __init__(self) -> None:
        """Create the converter and its Morse-code helper.

        Attributes:
            morse_code (MorseCode): Used by hex_to_morse_code.
        """
        self.morse_code = MorseCode()


    def hex_to_big_endian(self, input: str) -> str:
        """Reinterpret a little-endian hex value as big-endian.

        Reverses the byte order (pairs of hex digits).  An odd digit count
        is padded with a leading zero, which does not change the value,
        since it must represent whole bytes to have an endianness at all.
        """
        hex_str = self.clean_hex_input(input)
        if len(hex_str) % 2 != 0:
            hex_str = "0" + hex_str
        raw = bytes.fromhex(hex_str)
        return raw[::-1].hex()


    def clean_hex_input(self, input: str) -> str:
        """Normalise and validate hexadecimal text, returning just the
        digits.

        Accepted layouts include "48656c6c6f", "48 65 6C", "0x48
        0x65" and "48:65:6c".  Every '0x' prefix, all whitespace, commas
        and colons are removed, and the digits are lower-cased.

        Args:
            input (str): The hex text entered by the user.

        Returns:
            str: Lower-case hex digits only.

        Raises:
            ValueError: If nothing is left after cleaning, or a character
                is not a hex digit.

        Example:
            >>> Hexadecimal().clean_hex_input("0x48 0x65 6C")
            '48656c'
        """
        hex_str = input.strip().lower()
        # 'x' is not a hex digit, so every "0x" is a prefix (also per byte)
        hex_str = hex_str.replace("0x", "")
        hex_str = re.sub(r"[\s,:]+", "", hex_str)
        if not hex_str:
            raise ValueError("Input can not be empty.")
        bad = sorted({ch for ch in hex_str if ch not in string.hexdigits})
        if bad:
            raise ValueError(
                "Not valid hexadecimal.  Unexpected: "
                + " ".join(repr(ch) for ch in bad)
            )
        return hex_str


    def _to_bytes(self, input: str) -> bytes:
        """Clean hex text and return the bytes it represents.

        Args:
            input (str): Hex text (see clean_hex_input for accepted layouts).

        Returns:
            bytes: The decoded bytes.

        Raises:
            ValueError: If the text is invalid or has an odd number of digits
                (two digits are needed per byte).

        Example:
            >>> Hexadecimal()._to_bytes("48 69")
            b'Hi'
        """
        hex_str = self.clean_hex_input(input)
        if len(hex_str) % 2 != 0:
            raise ValueError(
                "Hex input needs an even number of digits (2 per byte)."
            )
        return bytes.fromhex(hex_str)


    @handle_exceptions
    def hex_to_ascii(self, input: str) -> str:
        """Convert hex text to a string (the bytes are read as UTF-8).

        Args:
            input (str): Hex text.

        Returns:
            str: The decoded text.

        Raises:
            ValueError: If the hex is invalid, or the bytes are not valid
                UTF-8 text.

        Example:
            >>> Hexadecimal().hex_to_ascii("48656c6c6f")
            'Hello'
        """
        try:
            return self._to_bytes(input).decode("utf-8")
        except UnicodeDecodeError as err:
            raise ValueError("Data is not valid UTF-8 text.") from err


    @handle_exceptions
    def hex_to_base64(self, input: str) -> str:
        """Convert hex text to Base64.

        Args:
            input (str): Hex text.

        Returns:
            str: The Base64 encoding of the bytes.

        Raises:
            ValueError: If the hex is invalid.

        Example:
            >>> Hexadecimal().hex_to_base64("48656c6c6f")
            'SGVsbG8='
        """
        return base64.b64encode(self._to_bytes(input)).decode("utf-8")


    @handle_exceptions
    def hex_to_base32(self, input: str) -> str:
        """Converts a hexadecimal string to its base32 representation."""
        return base64.b32encode(self._to_bytes(input)).decode("utf-8")


    @handle_exceptions
    def hex_to_binary(self, input: str) -> str:
        """Convert hex text to binary, one 8-bit group per byte.

        Args:
            input (str): Hex text.

        Returns:
            str: Space-separated 8-bit binary groups.

        Raises:
            ValueError: If the hex is invalid.

        Example:
            >>> Hexadecimal().hex_to_binary("48")
            '01001000'
        """
        return " ".join(f"{b:08b}" for b in self._to_bytes(input))


    @handle_exceptions
    def hex_to_decimal(self, input: str) -> str:
        """Convert hex text to signed and unsigned decimal numbers.

        The whole hex string is read as one number.  The signed value uses
        two's complement with a width of four bits per hex digit entered,
        so "FF" is -1 but "00FF" is 255.  Odd-length hex is allowed here.

        Args:
            input (str): Hex text, for example "FFFF" or "0xFF".

        Returns:
            dict: '{"Decimal (signed)": str, "Decimal (unsigned)": str}',
                both formatted with thousands separators.

        Raises:
            ValueError: If the hex text is invalid.

        Example:
            >>> Hexadecimal().hex_to_decimal("FF")
            {'Decimal (signed)': '-1', 'Decimal (unsigned)': '255'}
        """
        hex_str = self.clean_hex_input(input)

        unsigned_value = int(hex_str, 16)
        bit_length = len(hex_str) * 4
        signed_value = unsigned_value

        if unsigned_value >= 2 ** (bit_length - 1):
            signed_value -= 2 ** bit_length

        decimal_results = {
            "Decimal (signed)": f"{signed_value:,}",
            "Decimal (unsigned)": f"{unsigned_value:,}"
        }

        return decimal_results


    @handle_exceptions
    def hex_to_morse_code(self, input: str) -> str:
        """Convert the text that a hex string decodes to into Morse code.

        Args:
            input (str): Hex text.

        Returns:
            str: Morse code (one space between characters, two between
                words).

        Raises:
            ValueError: If the hex is invalid, is not UTF-8 text, or
                contains a character that has no Morse code.

        Example:
            >>> Hexadecimal().hex_to_morse_code("4869")
            '.... ..'
        """
        return self.morse_code.encode_morse_code(
            input=self.hex_to_ascii(input)
        )


    @handle_exceptions
    def make_data_dict(self, input: str) -> Dict[str, str]:
        """Convert hex text to every supported format.

        The input is validated once first. The 'ascii', 'base64' and
        'binary' rows are produced separately, so odd-length or non-text
        hex still shows the decimal rows, and a failing row reads '(not
        available: ...)'.

        Args:
            input (str): Hex text entered by the user.

        Returns:
            dict: An ordered mapping with the keys 'Input Type', 'Input
                Value', 'ascii', 'base64', 'binary', 'Decimal
                (signed)', and 'Decimal (unsigned)'.

        Raises:
            ValueError: If the input is empty or contains non-hex characters.

        Example:
            >>> Hexadecimal().make_data_dict("48656c6c6f")["ascii"]
            'Hello'
        """
        self.clean_hex_input(input)
        results = {}
        results["Input Type"] = "Hexadecimal"
        results["Input Value"] = f"{input}"
        # Per-field guards: odd-length or non-text hex can still be shown
        # as a number even though it cannot be shown as bytes or text.
        results["ascii"] = safe_convert(self.hex_to_ascii, input)
        results["base64"] = safe_convert(self.hex_to_base64, input)
        results["base32"] = safe_convert(self.hex_to_base32, input)
        results["binary"] = safe_convert(self.hex_to_binary, input)

        for key, value in self.hex_to_decimal(input).items():
            results[f"{key}"] = f"{value}"

        return results


    @handle_exceptions
    def run_hex_convert(self) -> None:
        """Prompt for hexadecimal text, convert it and print the results.

        Interactive entry point called from the main menu.  A ValueError
        raised for bad input is not handled here; it propagates to
        Main.handle_selection, which prints a "Validation Error" message
        and returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter the HEX data you want to convert"
        )
        endianness = Prompt.ask(
            "[white]  [-] How should the value be read ([BE] Big Endian "
            "or [LE] Little Endian)?",
            choices=["be", "le"],
            default="be",
        )
        if endianness == "le".strip().lower():
            input = self.hex_to_big_endian(input)
        results = self.make_data_dict(input=input.upper())
        Results.print_results_table(results_dict=results)
