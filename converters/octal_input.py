#!/usr/bin/env python3

from results import Results
from rich.prompt import Prompt
from rich.traceback import install
from typing import Dict


install(show_locals=True)


class Octal:


    def _parse(self, input: str) -> list:
        """Split octal text into a list of integers.

        Numbers may be separated by spaces, commas or both, and may start
        with '0o'.

        Args:
            input (str): Text such as "155 151".

        Returns:
            list: The values as ints.

        Raises:
            ValueError: If the text is empty or any item contains a digit
                other than 0-7.

        Example:
            >>> Octal()._parse("155 0o151")
            [109, 105]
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
        """Convert space-separated octal numbers to binary.

        Each number becomes its own binary group, padded to at least 8 bits.

        Args:
            input (str): Octal numbers, for example "155 151".

        Returns:
            str: Space-separated binary groups (groups of eight).

        Raises:
            ValueError: If the input is empty or not valid octal.

        Example:
            >>> Octal().octal_to_binary("155 151")
            '01101101 01101001'
        """
        return " ".join(bin(n)[2:].zfill(8) for n in self._parse(input))


    def octal_to_decimal(self, input: str) -> str:
        """Convert space-separated octal numbers to decimal.

        Args:
            input (str): Octal numbers, for example "155 151".

        Returns:
            str: Space-separated decimal values.

        Raises:
            ValueError: If the input is empty or not valid octal.

        Example:
            >>> Octal().octal_to_decimal("155 151")
            '109 105'
        """
        return " ".join(str(n) for n in self._parse(input))


    def octal_to_hexadecimal(self, input: str) -> str:
        """Convert space-separated octal numbers to hexadecimal.

        Each value is shown as upper-case hex, padded to at least two digits.

        Args:
            input (str): Octal numbers, for example "155 151".

        Returns:
            str: Space-separated hex values.  The output is padded to two
                digits (e.g., '08', not just '8').

        Raises:
            ValueError: If the input is empty or not valid octal.

        Example:
            >>> Octal().octal_to_hexadecimal("155 151")
            '6D 69'
            >>> Octal().octal_to_hexadecimal("10")
            '08'
        """
        return " ".join(f"{n:02X}" for n in self._parse(input))


    def make_data_dict(self, input: str) -> Dict[str, str]:
        """Convert octal numbers to binary, decimal and hexadecimal.

        Args:
            input (str): Octal numbers entered by the user.

        Returns:
            dict: An ordered mapping with the keys 'Input Type', 'Input
                Value', 'binary', 'decimal', and 'hexadecimal'.

        Raises:
            ValueError: If the input is empty or not valid octal.

        Example:
            >>> Octal().make_data_dict("155 151")["decimal"]
            '109 105'
        """
        results = {}
        results["Input Type"] = "Octal"
        results["Input Value"] = f"{input}"
        results["binary"] = f"{self.octal_to_binary()}"
        results["decimal"] = f"{self.octal_to_decimal()}"
        results["hexadecimal"] = f"{self.octal_to_hexadecimal()}"
        return results


    def run_octal_convert(self) -> None:
        """Prompt for octal numbers, convert it and print the results.

        Interactive entry point called from the main menu.  A ValueError
        raised for bad input is not handled here; it propagates to
        Main.handle_selection, which prints a "Validation Error" message
        and returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter the OCTAL data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
