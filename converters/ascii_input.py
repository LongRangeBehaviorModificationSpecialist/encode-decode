#!/usr/bin/env python3

import base64
import codecs
from rich.console import Console
from rich.prompt import Prompt
from rich.traceback import install
from typing import Dict, Tuple

from results import Results
from converters.morse_code import MorseCode
from utils.display_helpers import safe_convert


c = Console()
install(show_locals=True)


class Ascii:

    # Control characters other than tab/newline/return, plus DEL (127)
    CONTROL_CHARS = (
        set(chr(i) for i in range(32) if chr(i) not in '\t\n\r') | {chr(127)}
    )

    def __init__(self):
        """Create the converter and its Morse-code helper.

        Attributes:
            morse_code (MorseCode): Used to build the Morse code row of the
                results.
        """
        self.morse_code = MorseCode()


    def validate_ascii_input(self, input: str) -> Tuple[bool, str]:
        r"""Check that a string is plain 7-bit ASCII text.

        Accepts letters, digits, punctuation, space, tab, newline and
        carriage return.  Rejects empty strings, non-string values,
        characters above code point 127, and control characters (code
        points 0-31 other than tab, newline and carriage return, plus
        DEL / 127).

        Args:
            input (str): The text to check.

        Returns:
            Tuple[bool, str]: '(True, "")' if the text is valid.  Otherwise
            '(False, message)', where the message describes the first three
            problems found (position and character) and ends with '...' if
            there are more.

        Example:
            >>> Ascii().validate_ascii_input("Hello")
            (True, '')
            >>> Ascii().validate_ascii_input("")
            (False, 'Input cannot be empty')
            >>> Ascii().validate_ascii_input("caf\xe9")[0]
            False
        """
        if not isinstance(input, str):
            return False, "Input must be a string"

        if not input:
            return False, "Input cannot be empty"

        issues = []
        for pos, char in enumerate(input):
            code = ord(char)

            if code > 127:
                issues.append(
                    f"Position {pos} => Non-ASCII '{char}' (U+{code:04X})"
                )
            elif char in self.CONTROL_CHARS:
                issues.append(
                    f"Position {pos} => Control character (ord={code})"
                )

        if issues:
            return False, "; ".join(issues[:3]) + ("..." if len(issues) > 3 else "")

        return True, ""


    def sanitize_input(self, input: str, mode: str = "strict") -> str:
        r"""Clean text so that it contains only ASCII, according to 'mode'.

        This method is not currently called by the program.  Tab, newline
        and carriage return are always kept.  Note that DEL (127) is treated
        as printable here.

        Args:
            input (str): The text to sanitise.
            mode (str): 'strict' (default) raises ValueError on the first
                control or non-ASCII character.  'replace' swaps each
                offending character for '?'.  'remove' deletes them.

        Returns:
            str: The sanitised text.

        Raises:
            ValueError: In strict mode, when a control or non-ASCII character
                is found.

        Example:
            >>> Ascii().sanitize_input("caf\xe9", mode="replace")
            'caf?'
            >>> Ascii().sanitize_input("caf\xe9", mode="remove")
            'caf'
        """
        sanitized = []

        for char in input:
            code = ord(char)

            # Valid ASCII
            if code <= 127:
                # Printable or safe whitespace
                if code >= 32 or char in '\t\n\r':
                    sanitized.append(char)
                elif mode == "remove":
                    # Skip control chars
                    continue
                elif mode == "replace":
                    # Replace control chars
                    sanitized.append("?")
                # Strict mode
                else:
                    raise ValueError(
                        f"Control character at position => ord({code})"
                    )
            # Non-ASCII characters
            else:
                if mode == "remove":
                    continue
                elif mode == "replace":
                    sanitized.append("?")
                else:
                    raise ValueError(f"Non-ASCII character => '{char}'")
        return ''.join(sanitized)


    def ascii_to_base64(self, input: str) -> str:
        """Encode ASCII text as Base64.

        Args:
            input (str): ASCII text (checked with validate_ascii_input).

        Returns:
            str: The Base64 text, with '=' padding where needed.

        Raises:
            ValueError: If the input is empty or is not plain ASCII.

        Example:
            >>> Ascii().ascii_to_base64("Hello")
            'SGVsbG8='
        """
        is_valid, error_msg = self.validate_ascii_input(input)
        if not is_valid:
            raise ValueError(error_msg)
        return base64.b64encode(
            input.encode("ascii", errors="ignore")
        ).decode()


    def ascii_to_base32(self, input: str) -> str:
        """Encode ASCII text as Base32.

        Args:
            input (str): ASCII text (checked with validate_ascii_input).

        Returns:
            str: The Base32 text, with '=' padding where needed.

        Raises:
            ValueError: If the input is empty or is not plain ASCII.

        Example:
            >>> Ascii().ascii_to_base32("Hello")
            'JBSWY3DP'
        """
        is_valid, error_msg = self.validate_ascii_input(input)
        if not is_valid:
            raise ValueError(error_msg)
        return base64.b32encode(
            input.encode("ascii", errors="ignore")
        ).decode("ascii")


    def ascii_to_binary(self, input: str) -> str:
        """Convert ASCII text to binary, one 8-bit group per character.

        Args:
            input (str): ASCII text (checked with validate_ascii_input).

        Returns:
            str: Space-separated 8-bit binary groups.

        Raises:
            ValueError: If the input is empty or is not plain ASCII.

        Example:
            >>> Ascii().ascii_to_binary("Hi")
            '01001000 01101001'
        """
        is_valid, error_msg = self.validate_ascii_input(input)
        if not is_valid:
            raise ValueError(error_msg)
        return " ".join(bin(ord(c))[2:].zfill(8) for c in input)


    def ascii_to_decimal(self, input: str) -> str:
        """Convert ASCII text to the decimal code of each character.

        Args:
            input (str): ASCII text (checked with validate_ascii_input).

        Returns:
            str: Space-separated decimal character codes.

        Raises:
            ValueError: If the input is empty or is not plain ASCII.

        Example:
            >>> Ascii().ascii_to_decimal("Hi")
            '72 105'
        """
        is_valid, error_msg = self.validate_ascii_input(input)
        if not is_valid:
            raise ValueError(error_msg)
        return " ".join(str(ord(i)) for i in input)


    def ascii_to_hexadecimal(self, input: str) -> str:
        """Convert ASCII text to hexadecimal (two digits per character).

        Args:
            input (str): ASCII text (checked with validate_ascii_input).

        Returns:
            str: Space-separated upper-case hex bytes.

        Raises:
            ValueError: If the input is empty or is not plain ASCII.

        Example:
            >>> Ascii().ascii_to_hexadecimal("Hi")
            '48 69'
        """
        is_valid, error_msg = self.validate_ascii_input(input)
        if not is_valid:
            raise ValueError(error_msg)
        spaced = " ".join(f"{ord(c):02X}" for c in input)
        not_spaced =  "".join(f"{ord(c):02X}" for c in input)
        return spaced, not_spaced


    def ascii_to_rot13(self, input: str) -> str:
        """Apply the ROT13 substitution cipher to ASCII text.

        Letters are rotated 13 places and keep their case; digits,
        punctuation and whitespace are unchanged.  Applying the function
        twice returns the original text.

        Args:
            input (str): ASCII text (checked with validate_ascii_input).

        Returns:
            str: The ROT13 text.

        Raises:
            ValueError: If the input is empty or is not plain ASCII.

        Example:
            >>> Ascii().ascii_to_rot13("Hello")
            'Uryyb'
        """
        is_valid, error_msg = self.validate_ascii_input(input)
        if not is_valid:
            raise ValueError(error_msg)
        return codecs.encode(input, "rot_13")


    def make_data_dict(self, input: str) -> Dict[str, str]:
        """Convert ASCII text to every supported format.

        Args:
            input (str): The text entered by the user.

        Returns:
            Dict[str, str]: An ordered mapping with the keys 'Input Type',
            'Input Value' and 'Validation OK'.  On success it also has
            'Base64', 'Base32', 'Binary', 'Decimal', 'Hexadecimal',
            'Rot13', and 'Morse code'.

            If validation fails, 'Validation OK' is False, an 'error' key
            holds the message, and no conversions are included.  Morse code
            is converted separately: if the text has a character with no
            Morse equivalent (for example '#'), only that row reads '(not
            available: ...)' and the other rows are unaffected.

        Example:
            >>> Ascii().make_data_dict("Hi")["Hexadecimal"]
            '48 69'
            >>> Ascii().make_data_dict("Hi")["Morse code"]
            '.... ..'
        """
        results = {}
        results["Input Type"] = "Ascii"
        results["Input Value"] = f"{input}"
        results["Validation OK"] = True
        try:
            results["Base64"] = f"{self.ascii_to_base64(input=input)}"
            results["Base32"] = f"{self.ascii_to_base32(input=input)}"
            results["Binary"] = f"{self.ascii_to_binary(input=input)}"
            results["Decimal"] = f"{self.ascii_to_decimal(input=input)}"
            results["Hexadecimal (spaced)"] = (
                f"{self.ascii_to_hexadecimal(input=input)[0]}"
            )
            results["Hexadecimal (not spaced)"] = (
                f"{self.ascii_to_hexadecimal(input=input)[1]}"
            )
            results["Rot13"] = f"{self.ascii_to_rot13(input=input)}"
        except ValueError as e:
            results["Validation OK"] = False
            results["error"] = str(e)
            return results

        # Morse has no code for every ASCII character (e.g. '#', '%', '*'),
        # so a failure here must not discard the conversions above.
        results["Morse code"] = safe_convert(
            self.morse_code.encode_morse_code, input=input
        )
        return results


    def run_ascii_convert(self):
        """Prompt for ASCII text, convert it and print the results table.

        Interactive entry point called from the main menu.  make_data_dict
        reports validation problems inside the table, so the ValueError
        handler here is a safety net: it prints the error with a hint
        and returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter the ASCII data you want to convert"
        )
        try:
            results = self.make_data_dict(input=input)
            Results.print_results_table(results_dict=results)
        except ValueError as err:
            c.print(f"[bright_red]Validation Error => {err}")
            c.print(
                "[dim]Tip: Try simpler characters like letters and numbers."
            )
