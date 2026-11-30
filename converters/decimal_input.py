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
        """Turn the text typed by the user into an integer.

        Commas (thousands separators) and surrounding whitespace are removed
        first. A leading '+' or '-' is accepted.

        Args:
            input (str): Text such as "1,234" or "-255".

        Returns:
            int: The parsed value.

        Raises:
            ValueError: If the text is not a whole decimal number.

        Example:
            >>> DecimalInteger().format_input("1,234")
            1234
        """
        cleaned = input.replace(",", "").strip()
        try:
            return int(cleaned)
        except ValueError:
            raise ValueError(
                f"'{input}' is not a whole decimal number."
            ) from None


    def decimal_to_binary(self, input: str) -> str:
        """Convert an integer to a binary string.

        Negative numbers are shown as a minus sign followed by the binary
        magnitude (not as two's complement).

        Args:
            input (int): The number to convert.

        Returns:
            str: The binary digits, with no prefix.

        Example:
            >>> DecimalInteger().decimal_to_binary(5)
            '101'
            >>> DecimalInteger().decimal_to_binary(-5)
            '-101'
        """
        return "{0:b}".format(input)


    def decimal_to_hexadecimal(self, input: int) -> str:
        """Convert an integer to hexadecimal, grouped in byte pairs.

        The digits are padded to an even length and split into two-digit
        pairs.  The result starts with '0x' and a negative number is
        prefixed with '-'.

        Args:
            input (int): The number to convert.

        Returns:
            str: For example "0x 04 E7".

        Example:
            >>> DecimalInteger().decimal_to_hexadecimal(255)
            '0x FF'
            >>> DecimalInteger().decimal_to_hexadecimal(1255)
            '0x 04 E7'
            >>> DecimalInteger().decimal_to_hexadecimal(-5)
            '-0x 05'
        """
        sign = "-" if input < 0 else ""
        hex_str = f"{abs(input):x}"
        if len(hex_str) % 2 != 0:
            hex_str = "0" + hex_str
        pairs = [hex_str[i : i + 2] for i in range(0, len(hex_str), 2)]
        return f"{sign}0x " + " ".join(pairs).upper()


    def decimal_to_octal(self, input: str) -> str:
        """Convert an integer to an octal string.

        Args:
            input (int): The number to convert.

        Returns:
            str: The octal digits with a '0o' prefix (and a leading '-'
                for negative numbers).

        Example:
            >>> DecimalInteger().decimal_to_octal(8)
            '0o10'
        """
        return oct(input)


    def make_data_dict(self, input: str) -> Dict[str, str]:
        """Convert a decimal integer to binary, hexadecimal and octal.

        Args:
            input (str): The number as typed by the user (commas allowed).

        Returns:
            dict: An ordered mapping with the keys 'Input Type', 'Input
                Value', 'binary', 'hexadecimal', and 'octal'.

        Raises:
            ValueError: If the input is not a whole decimal number.

        Example:
            >>> DecimalInteger().make_data_dict("255")["octal"]
            '0o377'
        """
        value = self.format_input(input)
        results = {}
        results["Input Type"] = "Decimal (integer)"
        results["Input Value"] = f"{input}"
        results["binary"] = f"{self.decimal_to_binary(input=value)}"
        results["hexadecimal"] = f"{self.decimal_to_hexadecimal(input=value)}"
        results["octal"] = f"{self.decimal_to_octal(input=value)}"
        return results


    def run_dec_int_convert(self) -> None:
        """Prompt for a decimal integer, convert it and print the results.

        Interactive entry point called from the main menu.  A ValueError
        raised for bad input is not handled here; it propagates to
        Main.handle_selection, which prints a "Validation Error" message
        and returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter the DECIMAL (INTEGER) data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)


class DecimalString:


    def _parse(self, input: str) -> list:
        """Split text into a list of integers.

        Numbers may be separated by spaces, commas or both.

        Args:
            input (str): Text such as "72 101, 108".

        Returns:
            list: The values as ints.

        Raises:
            ValueError: If the text is empty or any item is not a whole
                number.

        Example:
            >>> DecimalString()._parse("72 101, 108")
            [72, 101, 108]
        """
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
        """Convert space-separated character codes to a string.

        Args:
            input (str): Decimal character codes, for example "72 105".

        Returns:
            str: The characters, one per code.

        Raises:
            ValueError: If the input is empty, not numeric, or a code is
                outside 0-1114111 (the Unicode range).

        Example:
            >>> DecimalString().decimal_to_ascii("72 105")
            'Hi'
        """
        numbers = self._parse(input)
        for n in numbers:
            if not 0 <= n <= 0x10FFFF:
                raise ValueError(
                    f"{n} is not a valid character code (0 - 1114111)."
                )
        return "".join(chr(n) for n in numbers)


    def decimal_to_base64(self, input: str) -> str:
        """Convert space-separated byte values to Base64.

        Args:
            input (str): Decimal byte values, for example "72 105".

        Returns:
            str: The Base64 encoding of those bytes.

        Raises:
            ValueError: If the input is empty, not numeric, or a value is
                outside 0-255.

        Example:
            >>> DecimalString().decimal_to_base64("72 105")
            'SGk='
        """
        numbers = self._parse(input)
        for n in numbers:
            if not 0 <= n <= 255:
                raise ValueError(
                    f"{n} is not a byte value (0 - 255), so it cannot be "
                    "Base64 encoded."
                )
        return base64.b64encode(bytes(numbers)).decode("utf-8")


    def make_data_dict(self, input: str) -> Dict[str, str]:
        """Convert space-separated decimal codes to text and Base64.

        The input is validated once first.  The two conversions have
        different limits (for example 8364 is a valid character but not a
        byte), so each is produced separately and a failure only affects
        its own row, which then reads '(not available: ...)'.

        Args:
            input (str): Decimal codes entered by the user.

        Returns:
            dict: An ordered mapping with the keys 'Input Type', 'Input
                Value', 'ascii', and 'base64'.

        Raises:
            ValueError: If the input is empty or not numeric.

        Example:
            >>> DecimalString().make_data_dict("72 105")["base64"]
            'SGk='
        """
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
        """Prompt for space-separated decimal values, convert it and print
        the results.

        Interactive entry point called from the main menu.  A ValueError
        raised for bad input is not handled here; it propagates to
        Main.handle_selection, which prints a "Validation Error" message
        and returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter the DECIMAL (STRING) data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
