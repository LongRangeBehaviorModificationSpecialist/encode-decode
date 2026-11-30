#!/usr/bin/env python3

import base64
from rich.traceback import install
from rich.prompt import Prompt
from results import Results
from typing import Dict
from utils.display_helpers import safe_convert


install(show_locals=True)


class Binary:
    """Utility class for binary conversions."""

    def _validate(self, input: str) -> str:
        """Validate a binary string and return it with all whitespace
        removed.

        Groups separated by spaces ("01001000 01101001") are accepted.
        After the whitespace is removed, the text must be non-empty,
        contain only '0' and '1', and have a length that is a multiple
        of 8.

        Args:
            input (str): The binary text entered by the user.

        Returns:
            str: The cleaned string of '0' and '1' characters.

        Raises:
            TypeError: If the input is not a string.
            ValueError: If the input is empty, contains characters other
                than '0' and '1', or its length is not a multiple of 8.

        Example:
            >>> Binary()._validate("01001000 01101001")
            '0100100001101001'
        """
        if not isinstance(input, str):
            raise TypeError("Input must be a string.")
        # Remove all whitespace first, so grouped binary is accepted
        clean_binary = "".join(input.split())
        # Check for empty input value
        if not clean_binary:
            raise ValueError("Input can not be empty.")
        # Check to make sure the input consists of only 0 or 1
        if any (c not in "01" for c in clean_binary):
            raise ValueError("Binary input must be only '0' or '1'.")
        if len(clean_binary) % 8 != 0:
            raise ValueError(
                f"Invalid binary length ({len(clean_binary)} bits). The "
                "total number of bits must be evenly divisible by 8."
            )
        return clean_binary


    def _to_bytes(self, input: str) -> bytes:
        """Validate a binary string and return the bytes it represents.

        Args:
            input (str): Binary text (see _validate for the accepted format).

        Returns:
            bytes: One byte for each group of 8 bits.

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary()._to_bytes("01001000 01101001")
            b'Hi'
        """
        clean_binary = self._validate(input=input)
        return bytes(
            int(clean_binary[i : i + 8], 2)
            for i in range(0, len(clean_binary), 8)
        )


    def binary_to_ascii(self, input: str) -> str:
        """Convert binary text to a string (the bytes are read as UTF-8).

        Because UTF-8 is used, multi-byte characters decode correctly.

        Args:
            input (str): Binary text.

        Returns:
            str: The decoded text.

        Raises:
            ValueError: If the input is not valid binary text, or the
                bytes are not valid UTF-8 text.

        Example:
            >>> Binary().binary_to_ascii("01001000 01101001")
            'Hi'
        """
        try:
            return self._to_bytes(input).decode("utf-8")
        except UnicodeDecodeError as err:
            raise ValueError("data is not valid UTF-8 text.") from err


    def binary_to_base64(self, input: str) -> str:
        """Convert binary text to Base64.

        Args:
            input (str): Binary text.

        Returns:
            str: The Base64 encoding of the bytes.

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary().binary_to_base64("01001000 01101001")
            'SGk='
        """
        return base64.b64encode(self._to_bytes(input)).decode("utf-8")


    def binary_to_base32(self, input: str) -> str:
        """Convert binary text to Base32.

        Args:
            input (str): Binary text.

        Returns:
            str: The Base32 encoding of the bytes.

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary().binary_to_base32("01001000 01101001")
            'JBUQ===='
        """
        return base64.b32encode(self._to_bytes(input)).decode("ascii")


    def binary_to_decimal_int(self, input: str) -> str:
        """Convert binary text to one decimal integer, formatted with commas.

        The whole bit string is read as a single unsigned number, most
        significant bit first.

        Args:
            input (str): Binary text.

        Returns:
            str: The decimal value with thousands separators.

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary().binary_to_decimal_int("01001000 01101001")
            '18,537'
        """
        clean_binary = self._validate(input=input)
        return f"{int(clean_binary, 2):,}"


    def binary_to_decimal_char(self, input: str) -> str:
        """Convert each 8-bit group to its own decimal value.

        Args:
            input (str): Binary text.

        Returns:
            str: Space-separated decimal byte values (0-255).

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary().binary_to_decimal_char("01001000 01101001")
            '72 105'
        """
        return " ".join(str(b) for b in self._to_bytes(input))


    def binary_to_hexadecimal(self, input: str) -> str:
        """Convert binary text to hexadecimal, one two-digit value per byte.

        Each byte is formatted separately, so leading zero bytes are kept.

        Args:
            input (str): Binary text.

        Returns:
            str: Space-separated upper-case hex bytes.

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary().binary_to_hexadecimal("0000000001000001")
            '00 41'
        """
        return " ".join(f"{b:02X}" for b in self._to_bytes(input))


    def binary_to_octal(self, input: str) -> str:
        """Convert binary text to one octal number (no prefix).

        The whole bit string is read as a single unsigned number, so leading
        zeros are not preserved.

        Args:
            input (str): Binary text.

        Returns:
            str: The octal digits.

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary().binary_to_octal("01001000 01101001")
            '44151'
        """
        clean_binary = self._validate(input=input)
        return oct(int(clean_binary, 2))[2:]


    def make_data_dict(self, input: str) -> Dict[str, str]:
        """Convert binary text to every supported format.

        The input is validated once first, so invalid binary raises
        ValueError before anything is shown.  The 'ascii' row is produced
        separately: if the bytes are not UTF-8 text, only that row reads
        '(not available: ...)'.

        Args:
            input (str): Binary text entered by the user.

        Returns:
            dict: An ordered mapping with the keys 'Input Type', 'Input
                Value', 'ascii', 'base64', 'base32', 'decimal (int)',
                'decimal (char)', 'hexadecimal', and 'octal'.

        Raises:
            ValueError: If the input is not valid binary text.

        Example:
            >>> Binary().make_data_dict("01001000 01101001")["ascii"]
            'Hi'
        """
        self._validate(input=input)
        results = {}
        results["Input Type"] = "Binary"
        results["Input Value"] = f"{input}"
        results["ascii"] = safe_convert(self.binary_to_ascii, input)
        results["base64"] = f"{self.binary_to_base64(input=input)}"
        results["base32"] = f"{self.binary_to_base32(input=input)}"
        results["decimal (int)"] = f"{self.binary_to_decimal_int(input=input)}"
        results["decimal (char)"] = (
            f"{self.binary_to_decimal_char(input=input)}"
        )
        results["hexadecimal"] = f"{self.binary_to_hexadecimal(input=input)}"
        results["octal"] = f"{self.binary_to_octal(input=input)}"
        return results


    def run_binary_convert(self):
        """Prompt for binary text, convert it and print the results.

        Interactive entry point called from the main menu.  A ValueError
        raised for bad input is not handled here; it propagates to
        Main.handle_selection, which prints a "Validation Error" message
        and returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter the BINARY data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
