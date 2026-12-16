#!/usr/bin/env python3

import sys
import traceback
from typing import Callable, Optional

from rich import box
from rich.console import Console
from rich.markup import escape
from rich.prompt import Prompt
from rich.table import Table
from rich.traceback import install

from converters.ascii_input import Ascii
from converters.base64_input import Base64
from converters.binary_input import Binary
from converters.decimal_input import DecimalInteger, DecimalString
from converters.hex_input import Hexadecimal
from converters.morse_code import MorseCode
from converters.octal_input import Octal
from converters.rotate_string import RotateString

from versions import (
    __version__,
    __author__,
    __last_updated__,
    get_version_string
)

from ui.config import (
    AppConfig,
    get_main_menu_text,
    get_help_text,
    get_exit_message,
)

from results import Results


# Make the console object
c = Console()
install(show_locals=True, console=c)


class Main:


    def __init__(self) -> None:
        """Initialise the application, its configuration and all converters.

        Loads the AppConfig, copies the version metadata from versions.py,
        creates one instance of every converter class, and builds the
        '_handlers' lookup that maps the handler prefix used in ui/config.py
        (for example 'hexadecimal' in 'hexadecimal.run_hex_convert') to
        the converter object that owns the method.

        Attributes:
            config (AppConfig): Menu items, colours, prompts and special
                actions.
            'ascii', 'base64', 'binary', 'dec_int', 'dec_str', 'hexadecimal',
            'octal', 'morse_code', and 'rot_str': One instance of each
                converter class.
            _handlers (dict): Handler prefix -> converter instance.
        """
        self.config = AppConfig()
        self._author = __author__
        self._version = __version__
        self._last_updated = __last_updated__
        self._version_banner = get_version_string(short=False)
        # Initialize subsystems
        self.ascii = Ascii()
        self.base64 = Base64()
        self.binary = Binary()
        self.dec_int = DecimalInteger()
        self.dec_str = DecimalString()
        self.hexadecimal = Hexadecimal()
        self.octal = Octal()
        self.morse_code = MorseCode()
        self.rot_str = RotateString()

        # Map handler names to actual method references
        self._handlers = {
            "ascii": self.ascii,
            "base64": self.base64,
            "binary": self.binary,
            "dec_int": self.dec_int,
            "dec_str": self.dec_str,
            "hexadecimal": self.hexadecimal,
            "octal": self.octal,
            "morse_code": self.morse_code,
            "rot_str": self.rot_str,
        }


    def _get_handler_by_name(self, handler_name: str) -> Optional[Callable]:
        """Resolve a 'converter.method' handler name to a callable.

        The name comes from MenuItem.handler_name in '\ui\config.py'.  It is
        split at the last dot into a converter key (looked up in
        self._handlers) and a method name (looked up on that converter).

        Args:
            handler_name (str): Handler name such as
                'binary.run_binary_convert'.

        Returns:
            Optional[Callable]: The bound method, or None if the name has
            no dot, the converter key is unknown, or the converter has no
            method with that name.

        Example:
            >>> Main()._get_handler_by_name("octal.run_octal_convert").__name__
            'run_octal_convert'
            >>> Main()._get_handler_by_name("nope.run") is None
            True
        """
        parts = handler_name.rsplit(".", 1)
        if len(parts) != 2:
            return None
        module_name, method_name = parts
        target = self._handlers.get(module_name)
        if target is None:
            return None
        return getattr(target, method_name, None)


    def display_main_menu(self) -> None:
        """Render the main menu as a Rich table.

        The table title shows the application name and version, the caption
        shows the author and last-updated date, and the rows are the prompt
        text followed by one line per menu item (see get_main_menu_text).
        The table is printed to the console.

        Returns:
            None
        """
        menu_table = Table(
            title=(
                f"[{self.config.title_color}]\n{self.config.app_name}, "
                f"v.{self._version}"
            ),
            box=box.HEAVY_HEAD,
            show_header=False,
            header_style=self.config.header_style,
            show_lines=False,
            pad_edge=True,
            padding=(0, 5, 0, 1),
            caption=(
                f"Written by: {self._author}  |  Last Updated: "
                f"{self._last_updated}"
            ),
            caption_justify=self.config.credits_justify,
            caption_style="grey58",
            expand=False,
        )

        menu_table.add_row(
            f"[{self.config.warning_color}]What type of encoding/decoding "
            "do you want to do?\n",
        )

        for line in get_main_menu_text(self.config):
            menu_table.add_row(line)

        menu_table.add_row()  # Blank line at end

        c.print(menu_table)


    def display_help(self) -> None:
        """Print every menu option together with its description.

        Shown when the user types '?', 'h', or 'H' at the main menu.  The
        text comes from get_help_text, so the help always matches the
        configured menu, and it also explains the Q (quit) and ? / H (help)
        commands.

        Returns:
            None
        """
        c.print(f"\n[{self.config.title_color}]Help")
        for line in get_help_text(self.config):
            c.print(line)
        c.print()


    def handle_selection(self, selection: str) -> bool:
        """Process one entry typed at the main menu.

        Steps:
            1. Normalise the text (strip whitespace, lower-case).
            2. 'q' prints the goodbye message and exits; '?' and 'h' show
                the help screen.
            3. Anything else is matched, case-insensitively, against the menu
                keys.  An unknown entry prints a warning and returns to the
                menu.
            4. The selected converter's handler is run.  A ValueError (bad
                user input) prints a 'Validation Error' message and returns
                to the menu without asking to continue.  Any other exception
                prints the error and its traceback and then falls through to
                step 5.
            5. After a successful run (or an unexpected error) the user is
                asked whether to return to the main menu.

        Args:
            selection (str): The raw text the user typed.

        Returns:
            bool: True if the program should keep running (show the menu
                again), False if it should exit.
        """
        normalized = selection.lower().strip()

        # Special actions (exit / help)
        action = self.config.special_actions.get(normalized)
        if action == "EXIT":
            c.print(get_exit_message(self.config))
            return False
        if action == "HELP":
            self.display_help()
            return True

        # Case-insensitive menu lookup
        item = next(
            (
                menu_item
                for key, menu_item in self.config.menu_items.items()
                if key.lower() == normalized
            ),
            None,
        )
        if item is None:
            c.print(
                f"[{self.config.warning_color}][red1] Unknown choice => "
                f"{escape(selection)}. Please enter a valid option, '?' for "
                "help or 'Q' to exit."
            )
            return True

        if not item.handler_name:
            c.print(
                f"[bright_yellow]No handler configured for '{item.label}'"
            )
            return True

        handler = self._get_handler_by_name(item.handler_name)
        if handler is None:
            c.print(f"[bright_red]Handler not found => {item.handler_name}")
            return True

        try:
            handler()
        except ValueError as err:
            c.print(f"[red1]Validation Error => {escape(str(err))}")
            c.print("[dim]Check the input format and try again.")
            # Back to the menu instead of exiting
            return True
        except Exception as err:
            c.print(
                f"[red1]Unexpected Error => {type(err).__name__}: "
                f"{escape(str(err))}"
            )
            c.print("[bright_yellow]Full traceback below:")
            # escape(): the traceback text can contain [brackets] that Rich
            # would otherwise try to parse as markup.
            c.print(escape(traceback.format_exc()))

        if not self._ask_continue():
            c.print(get_exit_message(self.config))
            return False
        return True


    def _ask_continue(self) -> bool:
        """Ask whether the user wants to return to the main menu.

        Prints an optional separator line, then prompts using the text,
        choices and default defined in AppConfig ('y' / 'n', default 'y').
        [Ctrl + C] or end-of-input at this prompt is treated as 'no'.

        Returns:
            bool: True if the user answered yes (or pressed Enter to accept
                the default); False if they answered no or interrupted the
                prompt.
        """
        if self.config.show_separator_line:
            c.print("\n\n[dim]" + "-" * 45)

        try:
            response = Prompt.ask(
                f"[{self.config.success_color}]"
                f"{self.config.continue_prompt_text}",
                choices=self.config.continue_prompt_choices,
                default=self.config.continue_prompt_default
            ).lower().strip()

            return response in ["y", "yes", ""]

        except (KeyboardInterrupt, EOFError):
            # Exit on interrupt during prompt
            return False


    def main(self) -> None:
        """Run the main menu loop until the user quits.

        Repeatedly shows the menu, reads a choice and passes it to
        handle_selection.  The loop ends when handle_selection returns False.
        [Ctrl + C] prints an interruption message and the goodbye text, then
        exits with status '0'.  End-of-input (EOF) prints a short message and
        exits with status '0'.

        Returns:
            None
        """
        while True:
            self.display_main_menu()

            try:
                selection = Prompt.ask(
                    f"\n[{self.config.warning_color}]  ENTER CHOICE"
                )

                if not self.handle_selection(selection):
                    break

            except KeyboardInterrupt:
                c.print(
                    f"\n\n[{self.config.warning_color}] => Program "
                    "interrupted by user..."
                )
                c.print(get_exit_message(self.config))
                sys.exit(0)
            except EOFError:
                c.print("\n[bright_red]EOF received. Exiting...")
                sys.exit(0)


if __name__ == "__main__":
    try:
        app = Main()
        app.main()
    except KeyboardInterrupt:
        c.print(
            "\n[bright_yellow] => Program interrupted by user. Exiting..."
        )
        sys.exit(0)
    except Exception as e:
        c.print(f"[bright_red]Unexpected error => {escape(str(e))}")
        sys.exit(1)
