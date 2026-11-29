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
    # Preserves the original function's name and docstring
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
        self.morse_code = MorseCode()


    def hex_to_big_endian(self, input: str) -> str:
        """Reinterpret a little-endian hex value as big-endian.

        Reverses the byte order (pairs of hex digits). An odd digit count
        is padded with a leading zero, which does not change the value,
        since it must represent whole bytes to have an endianness at all.
        """
        hex_str = self.clean_hex_input(input)
        if len(hex_str) % 2 != 0:
            hex_str = "0" + hex_str
        raw = bytes.fromhex(hex_str)
        return raw[::-1].hex()


    def clean_hex_input(self, input: str) -> str:
        """Normalise and validate hex text; return just the hex digits.

        Accepts "48656c6c6f", "48 65 6C", "0x48 0x65", "48:65:6c" and
        "0x48656c6c6f".

        Raises:
            ValueError for anything else.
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
                "Not valid hexadecimal. Unexpected: "
                + " ".join(repr(ch) for ch in bad)
            )
        return hex_str


    def _to_bytes(self, input: str) -> bytes:
        hex_str = self.clean_hex_input(input)
        if len(hex_str) % 2 != 0:
            raise ValueError(
                "Hex input needs an even number of digits (2 per byte)."
            )
        return bytes.fromhex(hex_str)


    @handle_exceptions
    def hex_to_ascii(self, input: str) -> str:
        """Converts a hexadecimal string to its representation in ascii
        characters.
        """
        try:
            return self._to_bytes(input).decode("utf-8")
        except UnicodeDecodeError as err:
            raise ValueError("Data is not valid UTF-8 text.") from err


    @handle_exceptions
    def hex_to_base64(self, input: str) -> str:
        """Converts a hexadecimal string to its base64 representation."""
        return base64.b64encode(self._to_bytes(input)).decode("utf-8")


    @handle_exceptions
    def hex_to_base32(self, input: str) -> str:
        """Converts a hexadecimal string to its base32 representation."""
        return base64.b32encode(self._to_bytes(input)).decode("utf-8")


    @handle_exceptions
    def hex_to_binary(self, input: str) -> str:
        """Converts a hexadecimal string to its binary representation."""
        return " ".join(f"{b:08b}" for b in self._to_bytes(input))


    @handle_exceptions
    def hex_to_decimal(self, input: str) -> str:
        """Converts a hex string to signed and unsigned representations.

        Args:
            hex_str (str): Hex string (e.g. 'FFFF', '0xFF').

        Returns:
            dict: Contains 'signed' and 'unsigned' representations.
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
        """Converts the text a hex string decodes to into morse code."""
        return self.morse_code.encode_morse_code(
            input=self.hex_to_ascii(input)
        )


    @handle_exceptions
    def make_data_dict(self, input: str) -> Dict[str, str]:
        # Validate once; raises ValueError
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
