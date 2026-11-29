"""Regression tests for the bugs found in the original code.

Run from the project root:   python -m unittest discover -s tests -v
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from converters.ascii_input import Ascii
from converters.base64_input import Base64
from converters.binary_input import Binary
from converters.decimal_input import DecimalInteger, DecimalString
from converters.hex_input import Hexadecimal
from converters.morse_code import MorseCode
from converters.octal_input import Octal
from converters.rotate_string import RotateString
from results import Results
from ui.config import AppConfig, get_exit_message, get_main_menu_text
from utils.display_helpers import escape_for_display
from main import Main


class TestEveryMenuHandlerRuns(unittest.TestCase):
    """Original: options 2-9 all crashed on valid input."""

    CASES = {
        "ascii.run_ascii_convert": ["Hello"],
        "base64.run_base64_convert": ["SGVsbG8="],
        "binary.run_binary_convert": ["01001000 01101001"],
        "dec_int.run_dec_int_convert": ["255"],
        "dec_str.run_dec_str_convert": ["72 101 108"],
        "hexadecimal.run_hex_convert": ["48656c6c6f"],
        "octal.run_octal_convert": ["155 151"],
        "rot_str.rotate_string": ["abc", "3"],
        "morse_code.run_morse_code_convert": [".... .."],
    }

    def test_handlers(self):
        app = Main()
        for name, answers in self.CASES.items():
            with self.subTest(handler=name):
                handler = app._get_handler_by_name(name)
                self.assertIsNotNone(handler)
                with mock.patch("rich.prompt.Prompt.ask",
                                side_effect=list(answers)), \
                    mock.patch("rich.prompt.IntPrompt.ask", side_effect=[int(answers[-1])] if name.startswith("rot") else []), \
                    mock.patch("results.c.print"):
                    handler()  # must not raise


class TestMain(unittest.TestCase):

    def test_help_is_handled(self):
        app = Main()
        with mock.patch("main.c.print") as p:
            self.assertTrue(app.handle_selection("h"))
            self.assertTrue(app.handle_selection("?"))
        printed = " ".join(str(a) for call in p.call_args_list for a in call.args)
        self.assertNotIn("Unknown choice", printed)

    def test_exit_message_is_a_string_not_none(self):
        self.assertIsInstance(get_exit_message(AppConfig()), str)

    def test_quit(self):
        app = Main()
        with mock.patch("main.c.print"):
            self.assertFalse(app.handle_selection(" Q "))

    def test_menu_sorts_numerically(self):
        cfg = AppConfig()
        cfg.menu_items["10"] = cfg.menu_items["9"]
        lines = get_main_menu_text(cfg)
        self.assertTrue(lines[-1].startswith("[white][10]"))


class TestResults(unittest.TestCase):

    def test_table_without_validation_key(self):
        Results.print_results_table({"Input Type": "x", "Input Value": "y", "a": "b"})

    def test_markup_in_input_does_not_break_table(self):
        with mock.patch("results.c.print"):
            Results.print_results_table(
                {"Input Type": "x", "Input Value": "[/oops]", "a": "[bold]z"}
            )

    def test_escape_control_chars(self):
        self.assertEqual(escape_for_display("a\x1b[2Jb\x00"), "a\\x1b[2Jb\\x00")
        self.assertEqual(escape_for_display(""), "(empty)")


class TestAscii(unittest.TestCase):

    def test_char_without_morse_does_not_crash(self):
        r = Ascii().make_data_dict("a#b")
        self.assertTrue(r["Validation OK"])
        self.assertEqual(r["Base64"], "YSNi")
        self.assertIn("not available", r["Morse code"])

    def test_del_is_rejected(self):
        self.assertFalse(Ascii().validate_ascii_input("a\x7fb")[0])


class TestBase64(unittest.TestCase):

    def test_missing_padding(self):
        self.assertEqual(Base64().base64_to_ascii("SGVsbG8"), "Hello")

    def test_garbage_rejected(self):
        with self.assertRaises(ValueError):
            Base64().base64_to_ascii("!!!!")

    def test_multibyte_uses_real_bytes(self):
        b = Base64()
        self.assertEqual(b.base64_to_binary("w6k="), "11000011 10101001")
        self.assertEqual(b.base64_to_decimal("4oKs"), "226 130 172")

    def test_binary_data_still_gives_other_rows(self):
        r = Base64().make_data_dict("/w==")
        self.assertEqual(r["hexadecimal"], "FF")
        self.assertIn("not available", r["ascii"])

    def test_morse_is_of_decoded_text(self):
        self.assertEqual(Base64().make_data_dict("SGk=")["morse code"], ".... ..")


class TestBinary(unittest.TestCase):

    def test_grouped_input_accepted(self):
        b = Binary()
        self.assertEqual(b.binary_to_ascii("01001000 01101001"), "Hi")
        self.assertEqual(b.binary_to_base64("01001000 01101001"), "SGk=")
        self.assertEqual(b.binary_to_hexadecimal("01001000 01101001"), "48 69")

    def test_leading_zero_bytes_kept(self):
        self.assertEqual(Binary().binary_to_hexadecimal("0000000001000001"), "00 41")

    def test_utf8_not_mojibake(self):
        self.assertEqual(Binary().binary_to_ascii("11000011 10101001"), "é")

    def test_bad_input_clear_error(self):
        with self.assertRaises(ValueError):
            Binary().make_data_dict("0102")


class TestDecimal(unittest.TestCase):

    def test_decimal_integer(self):
        r = DecimalInteger().make_data_dict("1,255")
        self.assertEqual(r["binary"], "10011100111")
        self.assertEqual(r["hexadecimal"], "0x 04 E7")

    def test_negative_hex(self):
        self.assertEqual(DecimalInteger().decimal_to_hexadecimal(-5), "-0x 05")

    def test_non_number(self):
        with self.assertRaises(ValueError):
            DecimalInteger().make_data_dict("abc")

    def test_string_ascii_and_base64(self):
        r = DecimalString().make_data_dict("72 105")
        self.assertEqual((r["ascii"], r["base64"]), ("Hi", "SGk="))

    def test_non_byte_value_only_affects_base64(self):
        r = DecimalString().make_data_dict("8364")
        self.assertEqual(r["ascii"], "€")
        self.assertIn("not available", r["base64"])

    def test_bad_values(self):
        for bad in ("abc", "", "-1 5"):
            with self.subTest(bad=bad):
                try:
                    r = DecimalString().make_data_dict(bad)
                except ValueError:
                    continue
                self.assertIn("not available", r["ascii"])


class TestHex(unittest.TestCase):

    def test_binary_field_works(self):
        self.assertEqual(Hexadecimal().hex_to_binary("48"), "01001000")

    def test_per_byte_0x_prefix(self):
        self.assertEqual(Hexadecimal().hex_to_ascii("0x48 0x69"), "Hi")

    def test_full_table(self):
        r = Hexadecimal().make_data_dict("48656c6c6f")
        self.assertEqual(r["ascii"], "Hello")
        self.assertEqual(r["binary"], "01001000 01100101 01101100 01101100 01101111")

    def test_invalid_utf8_is_reported_not_crashing(self):
        r = Hexadecimal().make_data_dict("ff")
        self.assertIn("not available", r["ascii"])
        self.assertEqual(r["Decimal (signed)"], "-1")
        self.assertEqual(r["Decimal (unsigned)"], "255")

    def test_bad_hex_raises_valueerror(self):
        for bad in ("zz", "", "  "):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Hexadecimal().make_data_dict(bad)

    def test_odd_length_gives_number_only(self):
        r = Hexadecimal().make_data_dict("abc")
        self.assertIn("not available", r["binary"])
        self.assertEqual(r["Decimal (unsigned)"], "2,748")


class TestMorse(unittest.TestCase):

    def setUp(self):
        self.m = MorseCode()

    def test_round_trip(self):
        self.assertEqual(self.m.decode_morse_code(self.m.encode_morse_code("HI THERE")), "HI THERE")

    def test_leading_space(self):
        self.assertEqual(self.m.decode_morse_code(" .... .."), "HI")

    def test_many_spaces_between_words(self):
        self.assertEqual(self.m.decode_morse_code(".... ..     .-"), "HI A")

    def test_slash_word_separator(self):
        self.assertEqual(self.m.decode_morse_code(".... .. / .-"), "HI A")

    def test_unknown_sequence_clear_error(self):
        with self.assertRaises(ValueError) as cm:
            self.m.decode_morse_code("........")
        self.assertIn("........", str(cm.exception))

    def test_invalid_chars_raise_not_return_none(self):
        with self.assertRaises(ValueError):
            self.m.decode_morse_code("abc")

    def test_unsupported_char_encode(self):
        with self.assertRaises(ValueError):
            self.m.encode_morse_code("50%")

    def test_tabs_and_newlines_become_word_breaks(self):
        self.assertEqual(self.m.encode_morse_code("A\tB\nC"), ".-  -...  -.-.")


class TestOctal(unittest.TestCase):

    def test_make_data_dict(self):
        r = Octal().make_data_dict("155 151")
        self.assertEqual(r["binary"], "01101101 01101001")
        self.assertEqual(r["decimal"], "109 105")
        self.assertEqual(r["hexadecimal"], "6D 69")

    def test_hex_is_padded(self):
        self.assertEqual(Octal().octal_to_hexadecimal("10"), "08")

    def test_bad_digit(self):
        with self.assertRaises(ValueError):
            Octal().make_data_dict("9")


class TestRotate(unittest.TestCase):

    def test_basic(self):
        self.assertEqual(RotateString().rotate("Abc xyz!", 3), "Def abc!")

    def test_large_and_negative_shifts(self):
        r = RotateString()
        self.assertEqual(r.rotate("abc", 29), "def")
        self.assertEqual(r.rotate("abc", -30), "wxy")
        self.assertEqual(r.rotate("abc", 26), "abc")


if __name__ == "__main__":
    unittest.main()
