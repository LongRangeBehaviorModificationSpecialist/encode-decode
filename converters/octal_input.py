#!/usr/bin/env python3

from results import Results
from rich.prompt import Prompt
from rich.traceback import install
from typing import Dict


install(show_locals=True)


class Octal:


    def _parse(self, input: str) -> list:
        """Split the octal text into integers; raise ValueError if bad.

        Accepts numbers separated by spaces or commas; a leading "0o" is
        allowed.
        """
        tokens = input.replace(",", " ").split()
        if not tokens:
            raise ValueError("Input can not be empty.")
        values = []
        for token in tokens:
            digits = token[2:] if token.lower().startswith("0o") else token
            if not digits or any(ch not in "01234567" for ch in digits):
                raise ValueError(
                    f"'{token}' is not a valid octal number (digits 0-7 only)."
                )
            values.append(int(digits, 8))
        return values


    def octal_to_binary(self, input: str) -> str:
        """Converts an octal string to binary.

        Args:
            input: A string of octal numbers.

        Returns:
            The binary equivalent of the octal numbers.
        """
        # zfill(8) ensures at least 8-bit padding
        return " ".join(bin(n)[2:].zfill(8) for n in self._parse(input))


    def octal_to_decimal(self, input: str) -> str:
        """Converts an octal string to a decimal integer.

        Args:
            input: A string of octal numbers.

        Returns:
            The decimal equivalent of the octal numbers.
        """
        return " ".join(str(n) for n in self._parse(input))


    def octal_to_hexadecimal(self, input: str) -> str:
        """Converts an octal string to hexadecimal.

        Args:
            input: A string of octal numbers.

        Returns:
            The hexadecimal representation of the octal numbers.
        """
        # Pad to two digits so it matches the other converters (08, not 8)
        return " ".join(f"{n:02X}" for n in self._parse(input))


    def make_data_dict(self, input: str) -> Dict[str, str]:
        results = {}
        results["Input Type"] = "Octal"
        results["Input Value"] = f"{input}"
        results["binary"] = f"{self.octal_to_binary()}"
        results["decimal"] = f"{self.octal_to_decimal()}"
        results["hexadecimal"] = f"{self.octal_to_hexadecimal()}"
        return results


    def run_octal_convert(self) -> None:
        input = Prompt.ask(
            f"\n[white]  [-] Enter the OCTAL data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
