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
        """Validates that the input is a non-empty binary string.

        Spaces between groups (e.g. "01001000 01101001") are allowed.

        Returns the cleaned string: only 0 and 1, no spaces.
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
        """Validate the input and return it as raw bytes."""
        clean_binary = self._validate(input=input)
        return bytes(
            int(clean_binary[i : i + 8], 2)
            for i in range(0, len(clean_binary), 8)
        )


    def binary_to_ascii(self, input: str) -> str:
        """Converts binary string to ascii (UTF-8 text) representation."""
        try:
            return self._to_bytes(input).decode("utf-8")
        except UnicodeDecodeError as err:
            raise ValueError("data is not valid UTF-8 text.") from err


    def binary_to_base64(self, input: str) -> str:
        """Converts a binary string to base64 string."""
        return base64.b64encode(self._to_bytes(input)).decode("utf-8")


    def binary_to_base32(self, input: str) -> str:
        """Converts a binary string to base32 string."""
        return base64.b32encode(self._to_bytes(input)).decode("ascii")


    def binary_to_decimal_int(self, input: str) -> int:
        """Converts a binary string to a decimal integer (with commas)."""
        clean_binary = self._validate(input=input)
        return f"{int(clean_binary, 2):,}"


    def binary_to_decimal_char(self, input: str) -> str:
        """Converts each 8-bit byte chunk into its individual decimal
        value and returns them as a single space-seperated string.
        """
        return " ".join(str(b) for b in self._to_bytes(input))


    def binary_to_hexadecimal(self, input: str) -> str:
        """Converts a binary string to a hexadecimal string (per byte)."""
        # Formatting each byte keeps leading zero bytes ("00 41"), which
        # converting the whole string to one integer would lose.
        return " ".join(f"{b:02X}" for b in self._to_bytes(input))


    def binary_to_octal(self, input: str) -> str:
        """Converts a binary string to a octal string."""
        clean_binary = self._validate(input=input)
        return oct(int(clean_binary, 2))[2:]


    def make_data_dict(self, input: str) -> Dict[str, str]:
        # Validate once, up front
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
        input = Prompt.ask(
            f"\n[white]  [-] Enter the BINARY data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
