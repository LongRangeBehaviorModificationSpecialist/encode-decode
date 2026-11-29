#!/usr/bin/env python3

import base64
from rich.console import Console
from rich.prompt import Prompt
from rich.traceback import install
from results import Results
from typing import Dict
from utils.display_helpers import safe_convert


c = Console()
install(show_locals=True)


class DecimalInteger:


    def format_input(self, input: str) -> int:
        """Turn the text the user typed (e.g. "1,234") into an int."""
        cleaned = input.replace(",", "").strip()
        try:
            return int(cleaned)
        except ValueError:
            raise ValueError(
                f"'{input}' is not a whole decimal number."
            ) from None


    def decimal_to_binary(self, input: str) -> str:
        """Convert the decimal number to binary number."""
        return "{0:b}".format(input)


    def decimal_to_hexadecimal(self, input: int) -> str:
        """Convert the decimal number to hexadecimal number."""
        # Work on abs(): hex(-5)[2:] would give "x5" instead of "5".
        sign = "-" if input < 0 else ""
        hex_str = f"{abs(input):x}"
        if len(hex_str) % 2 != 0:
            hex_str = "0" + hex_str
        pairs = [hex_str[i : i + 2] for i in range(0, len(hex_str), 2)]
        return f"{sign}0x " + " ".join(pairs).upper()


    def decimal_to_octal(self, input: str) -> str:
        """Convert the decimal number to octal number."""
        return oct(input)


    def make_data_dict(self, input: str) -> Dict[str, str]:
        # The prompt returns text; convert it to an int before formatting.
        value = self.format_input(input)
        results = {}
        results["Input Type"] = "Decimal (integer)"
        results["Input Value"] = f"{input}"
        results["binary"] = f"{self.decimal_to_binary(input=value)}"
        results["hexadecimal"] = f"{self.decimal_to_hexadecimal(input=value)}"
        results["octal"] = f"{self.decimal_to_octal(input=value)}"
        return results


    def run_dec_int_convert(self) -> None:
        input = Prompt.ask(
            f"\n[white]  [-] Enter the DECIMAL (INTEGER) data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)


class DecimalString:


    def _parse(self, input: str) -> list:
        """Split "72 101, 108" into [72, 101, 108]; raise ValueError if bad."""
        tokens = input.replace(",", " ").split()
        if not tokens:
            raise ValueError("Input can not be empty.")
        try:
            return [int(t) for t in tokens]
        except ValueError:
            raise ValueError(
                "Please ensure the input only contains whole numbers "
                "separated by spaces."
            ) from None


    def decimal_to_ascii(self, input: str) -> str:
        numbers = self._parse(input)
        for n in numbers:
            if not 0 <= n <= 0x10FFFF:
                raise ValueError(
                    f"{n} is not a valid character code (0 - 1114111)."
                )
        return "".join(chr(n) for n in numbers)


    def decimal_to_base64(self, input: str) -> str:
        numbers = self._parse(input)
        for n in numbers:
            if not 0 <= n <= 255:
                raise ValueError(
                    f"{n} is not a byte value (0 - 255), so it cannot be "
                    "Base64 encoded."
                )
        return base64.b64encode(bytes(numbers)).decode("utf-8")


    def make_data_dict(self, input: str) -> Dict[str, str]:
        # Validate once; raises ValueError if invalid
        self._parse(input)
        results = {}
        results["Input Type"] = "Decimal (String)"
        results["Input Value"] = f"{input}"
        # Each conversion has its own limits (e.g. 8364 is a valid character
        # but not a byte), so one failing must not hide the other.
        results["ascii"] = safe_convert(self.decimal_to_ascii, input)
        results["base64"] = safe_convert(self.decimal_to_base64, input)
        return results


    def run_dec_str_convert(self) -> None:
        input = Prompt.ask(
            f"\n[white]  [-] Enter the DECIMAL (STRING) data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
