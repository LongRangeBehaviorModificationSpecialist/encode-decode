#!/usr/bin/env python3

import base64
import binascii
from rich.traceback import install
from rich.prompt import Prompt
from results import Results
from typing import Dict
from converters.morse_code import MorseCode
from utils.display_helpers import safe_convert


install(show_locals=True)


class Base64:

    def __init__(self) -> None:
        """Create the converter and its Morse-code helper.

        Attributes:
            morse_code (MorseCode): Used to build the morse code row of the
                results.
        """
        self.morse_code = MorseCode()


    def _decode(self, input: str) -> bytes:
        """Validate Base64 text and return the bytes it encodes.

        All whitespace is ignored and missing '=' padding is added.
        Characters outside the standard Base64 alphabet are rejected rather
        than silently discarded.  Every other method in this class decodes
        through this helper.

        Args:
            input (str): Base64 text.

        Returns:
            bytes: The decoded bytes.

        Raises:
            ValueError: If the input is empty or is not valid Base64.

        Example:
            >>> Base64()._decode("SGVsbG8")
            b'Hello'
        """
        cleaned = "".join(input.split())
        if not cleaned:
            raise ValueError("Input can not be empty.")
        cleaned += "=" * (-len(cleaned) % 4)
        try:
            return base64.b64decode(cleaned, validate=True)
        except binascii.Error as err:
            raise ValueError(f"Invalid Base64 input ({err}).") from err


    def base64_to_ascii(self, input: str) -> str:
        """Decode Base64 text to a string (the bytes are read as UTF-8).

        Args:
            input (str): Base64 text.

        Returns:
            str: The decoded text.

        Raises:
            ValueError: If the input is not valid Base64, or if the decoded
                bytes are not valid UTF-8 text (for example binary data).

        Example:
            >>> Base64().base64_to_ascii("SGVsbG8=")
            'Hello'
        """
        try:
            return self._decode(input).decode("utf-8")
        except UnicodeDecodeError as err:
            raise ValueError("data is not valid UTF-8 text.") from err


    def base64_to_base32(self, input: str) -> str:
        """Convert Base64 text to Base32 text.

        Args:
            input (str): Base64 text.

        Returns:
            str: The Base32 encoding of the same bytes.

        Raises:
            ValueError: If the input is not valid Base64.

        Example:
            >>> Base64().base64_to_base32("SGVsbG8=")
            'JBSWY3DP'
        """
        return base64.b32encode(self._decode(input)).decode("ascii")


    def base64_to_binary(self, input: str) -> str:
        """Convert Base64 text to binary, one 8-bit group per decoded byte.

        Args:
            input (str): Base64 text.

        Returns:
            str: Space-separated 8-bit binary groups.

        Raises:
            ValueError: If the input is not valid Base64.

        Example:
            >>> Base64().base64_to_binary("SGk=")
            '01001000 01101001'
        """
        return " ".join(f"{b:08b}" for b in self._decode(input))


    def base64_to_decimal(self, input: str) -> str:
        """Convert Base64 text to the decimal value of each decoded byte.

        Args:
            input (str): Base64 text.

        Returns:
            str: Space-separated decimal byte values (0-255).

        Raises:
            ValueError: If the input is not valid Base64.

        Example:
            >>> Base64().base64_to_decimal("SGk=")
            '72 105'
        """
        return " ".join(str(b) for b in self._decode(input))


    def base64_to_hexadecimal(self, input: str) -> str:
        """Convert Base64 text to hexadecimal, one two-digit value per decoded
        byte.

        Args:
            input (str): Base64 text.

        Returns:
            str: Space-separated upper-case hex bytes.

        Raises:
            ValueError: If the input is not valid Base64.

        Example:
            >>> Base64().base64_to_hexadecimal("SGk=")
            '48 69'
        """
        return " ".join(f"{b:02X}" for b in self._decode(input))


    def base64_to_morse_code(self, input: str) -> str:
        """Convert the text that a Base64 string decodes to into Morse
        code.

        Args:
            input (str): Base64 text.

        Returns:
            str: Morse code (one space between characters, two between
            words).

        Raises:
            ValueError: If the input is not valid Base64, is not UTF-8
                text, or contains a character that has no Morse code.

        Example:
            >>> Base64().base64_to_morse_code("SGk=")
            '.... ..'
        """
        return self.morse_code.encode_morse_code(
            input=self.base64_to_ascii(input)
        )



    def make_data_dict(self, input: str) -> Dict[str, str]:
        """Convert Base64 text to every supported format.

        The input is validated once first, so invalid Base64 raises
        ValueError before anything is shown.  The 'ascii' and
        'morse code' rows are produced separately: if the decoded data
        is not UTF-8 text, or has a character with no Morse code, only
        that row reads '(not available: ...)'.

        Args:
            input (str): Base64 text entered by the user.

        Returns:
            dict: An ordered mapping with the keys 'Input Type', 'Input
                Value', 'ascii', 'base32', 'binary', 'decimal',
                'hexadecimal', and 'morse code'.

        Raises:
            ValueError: If the input is empty or is not valid Base64.

        Example:
            >>> Base64().make_data_dict("SGk=")["hexadecimal"]
            '48 69'
        """
        self._decode(input)
        results = {}
        results["Input Type"] = "Base64"
        results["Input Value"] = f"{input}"
        results["ascii"] = safe_convert(self.base64_to_ascii, input)
        results["base32"] = f"{self.base64_to_base32(input=input)}"
        results["binary"] = f"{self.base64_to_binary(input=input)}"
        results["decimal"] = f"{self.base64_to_decimal(input=input)}"
        results["hexadecimal"] = f"{self.base64_to_hexadecimal(input=input)}"
        results["morse code"] = safe_convert(self.base64_to_morse_code, input)
        return results


    def run_base64_convert(self):
        """Prompt for Base64 text, convert it and print the results.

        Interactive entry point called from the main menu.  A ValueError
        raised for bad input is not handled here; it propagates to
        Main.handle_selection, which prints a "Validation Error" message and
        returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter BASE64 the data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(self, results_dict=results)
