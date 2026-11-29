#!/usr/bin/env python3

import re
from typing import Dict

from rich.console import Console
from rich.prompt import Prompt
from rich.traceback import install

from results import Results


c = Console()
install(show_locals=True)


class MorseCode:
    """Python program to implement Morse Code Translator

        VARIABLE KEY
        "cipher"     → "stores the morse translated form of the english string"
        "decipher"   → "stores the english translated form of the morse string"
        "ciphertext" → "stores morse code of a single character"
        "i"          → "keeps count of the spaces between morse characters"
        "message"    → "stores the string to be encoded or decoded"
    """

    # Dictionary representing the morse code chart
    MORSE_CODE_DICT = {
        # Letters
        'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
        'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
        'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
        'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
        'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--',
        'Z': '--..',

        # Numbers
        '0': '-----', '1': '.----', '2': '..---', '3': '...--',
        '4': '....-', '5': '.....', '6': '-....', '7': '--...',
        '8': '---..', '9': '----.',

        # Punctuation
        ',': '--..--',
        '.': '.-.-.-',
        '?': '..--..',
        "'": '.----.',
        '!': '-.-.--',
        '/': '-..-.',
        '(': '-.--.',
        ')': '-.--.-',
        '&': '.-...',
        ':': '---...',
        ';': '-.-.-.',
        '=': '-...-',
        '+': '.-.-.',
        '-': '-....-',
        '_': '..--.-',
        '"': '.-..-.',
        '$': '...-..-',
        '@': '.--.-.',

        # Whitespace
        ' ': '/'
    }


    # Reverse lookup table (morse -> character), built once. The ' ' -> '/'
    # entry is left out: "/" is handled as a word separator when decoding.
    REVERSE_MORSE_DICT = {
        code: char for char, code in MORSE_CODE_DICT.items() if char != ' '
    }


    def is_valid_morse(self, input: str) -> str:
        """Validates that the input contains valid morse code characters."""
        if not input or input.isspace():
            return False
        allowed_characters = {".", "-", " ", "/"}
        return set(input).issubset(allowed_characters)


    def encode_morse_code(self, input: str) -> str:
        """Conversion from ascii text to Morse Code.

        Args:
            input: ascii text to encode

        Returns:
            str: Morse Code. One (1) space separates characters and two (2)
                spaces separate words.

        Raises:
            ValueError: if the text contains a character with no Morse code.
        """
        unsupported = sorted(
            {ch for ch in input.upper() if not ch.isspace()
            and ch not in self.MORSE_CODE_DICT}
        )
        if unsupported:
            raise ValueError(
                "No Morse code for: " + " ".join(repr(ch) for ch in unsupported)
            )

        # str.split() with no argument also absorbs tabs/newlines/multiple
        # spaces, so every word boundary is encoded the same way.
        words = input.upper().split()
        return "  ".join(
            " ".join(self.MORSE_CODE_DICT[ch] for ch in word)
            for word in words
        )


    def decode_morse_code(self, input: str) -> str:
        """Conversion from Morse Code value to ascii.

        Args:
            input: Morse code string to convert. One (1) space separates
                characters; two or more spaces, or a "/", separate words.

        Returns:
            str: ascii encoded string

        Raises:
            ValueError: for empty input, bad characters or an unknown code.
        """
        # Extra space added at the end to access the last morse code
        if not self.is_valid_morse(input):
            raise ValueError(
                "Morse code input must be non-empty and contain only "
                "'.', '-', '/' and spaces."
            )

        # Treat "/" as a word separator by turning it into a double space
        text = input.strip().replace("/", "  ")

        words = []
        for word in re.split(r" {2,}", text):
            letters = []
            for code in word.split():
                if code not in self.REVERSE_MORSE_DICT:
                    raise ValueError(f"Unrecognised Morse sequence: '{code}'")
                letters.append(self.REVERSE_MORSE_DICT[code])
            words.append("".join(letters))
        return " ".join(w for w in words if w)


    def make_data_dict(self, input: str) -> Dict[str, str]:
        results = {}
        results["Input Type"] = "Morse Code"
        results["Input Value"] = f"{input}"
        results["Ascii"] = f"{self.decode_morse_code(input=input)}"
        return results


    def run_morse_code_convert(self):
        input = Prompt.ask(
            f"[white]  [-] Enter the MORSE CODE data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
