#!/usr/bin/env python3

from rich.prompt import IntPrompt, Prompt
from rich.traceback import install
from results import Results
import string


install(show_locals=True)


class RotateString:


    def get_input_value(self) -> str:
        """Prompt the user for the text to rotate.

        Returns:
            str: The text exactly as typed.
        """
        input = Prompt.ask(
            f"\n[white]  [-] Enter the STRING data you want to convert"
        )
        return input


    def get_cipher_shift_value(self) -> int:
        """Prompt the user for the number of places to shift.

        IntPrompt keeps asking until a whole number is entered.  Negative
        numbers and numbers larger than 26 are allowed.

        Returns:
            int: The shift value.
        """
        n: int = IntPrompt.ask(
            "[white]  [-] Enter a numeric value for the shift you "
            "want to use"
        )
        return n


    def rotate(self, text: str, n: int) -> str:
        """Rotate the letters of a string by 'n' places (Caesar cipher).

        Upper- and lower-case letters keep their case; digits, punctuation
        and whitespace are unchanged.  The shift is reduced modulo 26, so
        any integer works (29 is the same as 3, and -3 is the same as 23).

        Args:
            text (str): The text to rotate.
            n (int): Places to shift each letter.  Positive values shift
                towards the end of the alphabet.

        Returns:
            str: The rotated text.

        Example:
            >>> RotateString().rotate("Abc xyz!", 3)
            'Def abc!'
            >>> RotateString().rotate("abc", 29)
            'def'
        """
        n %= 26
        lc = string.ascii_lowercase
        uc = string.ascii_uppercase
        trans = str.maketrans(
            lc + uc, lc[n:] + lc[:n] + uc[n:] + uc[:n]
        )
        return text.translate(trans)


    def rotate_string(self) -> None:
        """Prompt for text and a shift, then print the rotated text.

        Interactive entry point called from the main menu.  It asks for the
        text, then the shift, rotates the text with rotate and prints it
        with Results.print_rotation_results.

        Returns:
            None
        """
        input = self.get_input_value()
        n = self.get_cipher_shift_value()
        Results.print_rotation_results(results=self.rotate(input, n))
