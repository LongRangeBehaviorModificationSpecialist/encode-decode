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
        """Check that text contains only characters allowed in Morse input.

        The allowed characters are '.', '-', '/' (word separator) and
        space.  Empty or whitespace-only text is not valid.  The dots and
        dashes themselves are not checked against the Morse table.

        Args:
            input (str): The text to check.

        Returns:
            bool: True if the text is non-empty and uses only allowed
                characters.

        Example:
            >>> MorseCode().is_valid_morse(".... ..")
            True
            >>> MorseCode().is_valid_morse("abc")
            False
        """
        if not input or input.isspace():
            return False
        allowed_characters = {".", "-", " ", "/"}
        return set(input).issubset(allowed_characters)


    def encode_morse_code(self, input: str) -> str:
        """Convert text to Morse code.

        Lower-case input is accepted.  Supported characters are A-Z, 0-9
        and the punctuation in MORSE_CODE_DICT.  Any run of whitespace
        (spaces, tabs, newlines) is treated as one word break.

        Args:
            input (str): The text to encode.

        Returns:
            str: Morse code with one space between characters and two
                spaces between words.

        Raises:
            ValueError: If the text contains a character that has no Morse
                code.  The message lists the unsupported characters.

        Example:
            >>> MorseCode().encode_morse_code("SOS")
            '... --- ...'
            >>> MorseCode().encode_morse_code("HI THERE")
            '.... ..  - .... . .-. .'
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
        """Convert Morse code to text.

        One space separates characters.  Two or more spaces, or a '/',
        separate words. Leading and trailing spaces are ignored.

        Args:
            input (str): Morse code using '.', '-', '/' and spaces.

        Returns:
            str: The decoded text (upper-case letters).

        Raises:
            ValueError: If the input is empty, contains other characters,
                or contains a dot-dash sequence that is not in the Morse
                table (the message names it).

        Example:
            >>> MorseCode().decode_morse_code(".... ..  .-")
            'HI A'
            >>> MorseCode().decode_morse_code(".... .. / .-")
            'HI A'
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
        """Decode Morse code and package the result for display.

        Args:
            input (str): Morse code entered by the user.

        Returns:
            dict: An ordered mapping with the keys 'Input Type', 'Input
                Value', and 'Ascii'.

        Raises:
            ValueError: If the Morse code is invalid (see decode_morse_code).

        Example:
            >>> MorseCode().make_data_dict(".... ..")["Ascii"]
            'HI'
        """
        results = {}
        results["Input Type"] = "Morse Code"
        results["Input Value"] = f"{input}"
        results["Ascii"] = f"{self.decode_morse_code(input=input)}"
        return results


    def run_morse_code_convert(self):
        """Prompt for Morse code, convert it and print the results.

        Interactive entry point called from the main menu.  A ValueError
        raised for bad input is not handled here; it propagates to
        Main.handle_selection, which prints a "Validation Error" message
        and returns to the menu.

        Returns:
            None
        """
        input = Prompt.ask(
            f"[white]  [-] Enter the MORSE CODE data you want to convert"
        )
        results = self.make_data_dict(input=input)
        Results.print_results_table(results_dict=results)
