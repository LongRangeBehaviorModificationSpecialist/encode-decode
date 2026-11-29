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
        self.morse_code = MorseCode()


    def _decode(self, input: str) -> bytes:
        """Validate the Base64 text and return the raw bytes it encodes.

        Whitespace is ignored and missing "=" padding is added. Characters
        that are not part of the Base64 alphabet are rejected instead of
        being silently dropped (the b64decode default).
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
        """Convert base64 string to ascii (UTF-8 text) string."""
        try:
            return self._decode(input).decode("utf-8")
        except UnicodeDecodeError as err:
            raise ValueError("data is not valid UTF-8 text.") from err


    def base64_to_base32(self, input: str) -> str:
        """Convert a base64 string to a base32 string."""
        return base64.b32encode(self._decode(input)).decode("ascii")


    def base64_to_binary(self, input: str) -> str:
        """Convert base64 string to binary string (one group per byte)."""
        return " ".join(f"{b:08b}" for b in self._decode(input))


    def base64_to_decimal(self, input: str) -> str:
        """Convert base64 string to decimal string (one value per byte)."""
        return " ".join(str(b) for b in self._decode(input))


    def base64_to_morse_code(self, input: str) -> str:
        """Convert the text a base64 string decodes to into morse code."""
        return self.morse_code.encode_morse_code(
            input=self.base64_to_ascii(input)
        )


    def base64_to_hexadecimal(self, input: str) -> str:
        """Convert base64 string to hexadecimal string."""
        return " ".join(f"{b:02X}" for b in self._decode(input))


    def make_data_dict(self, input: str) -> Dict[str, str]:
        self._decode(input)  # Validate once; raises ValueError if invalid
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
        input = Prompt.ask(
            f"\n[white]  [-] Enter BASE64 the data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(self, results_dict=results)
