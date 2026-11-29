#!/usr/bin/env python3

from rich.prompt import IntPrompt, Prompt
from rich.traceback import install
from results import Results
import string
from typing import Dict


install(show_locals=True)


class RotateString:


    def get_input_value(self) -> str:
        input = Prompt.ask(
            f"\n[white]  [-] Enter the STRING data you want to convert"
        )
        return input


    def get_cipher_shift_value(self) -> int:
        # IntPrompt re-asks until it gets a whole number; Prompt.ask would
        # return a str, which cannot be used to slice the alphabet.
        n: int = IntPrompt.ask(
            "[white]  [-] Enter a numeric value for the shift you "
            "want to use"
        )
        return n


    def rotate(self, text: str, n: int) -> str:
        """Rotate the letters of text by n places (any integer is valid)."""
        # Reduce to 0-25 so shifts such as 29 or -30 work; with slicing alone
        # an |n| of 26 or more silently leaves the text unchanged.
        n %= 26
        lc = string.ascii_lowercase
        uc = string.ascii_uppercase
        trans = str.maketrans(
            lc + uc, lc[n:] + lc[:n] + uc[n:] + uc[:n]
        )
        return text.translate(trans)


    def rotate_string(self) -> None:
        input = self.get_input_value()
        n = self.get_cipher_shift_value()
        Results.print_rotation_results(results=self.rotate(input, n))


"""

VGhpcyBpcyBhIHRlc3Qgc3RyaW5nIHRoYXQgd2FzIGVuY29kZWQgaW4gQmFzZTY0Lg==

ASCII : mike spon

Rot13 : zvxr fcba

Base64 : bWlrZSBzcG9u

Binary : 01101101 01101001 01101011 01100101 00100000 01110011 01110000 01101111 01101110
         011011010110100101101011011001010010000001110011011100000110111101101110

Hex : 6D 69 6B 65 20 73 70 6F 6E

Dec : 109 105 107 101 32 115 112 111 110
      10910510710132115112111110

Oct : 155 151 153 145 40 163 160 157 156

Morse Code : -- .. -.- .  ... .--. --- -.

"""