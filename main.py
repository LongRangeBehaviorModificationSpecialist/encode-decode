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
        """Resolve a "converter.method" handler name to a callable."""
        parts = handler_name.rsplit(".", 1)
        if len(parts) != 2:
            return None
        module_name, method_name = parts
        target = self._handlers.get(module_name)
        if target is None:
            return None
        return getattr(target, method_name, None)


    def display_main_menu(self) -> None:
        """Render the main menu using configuration."""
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
        """Show every menu option with its description."""
        c.print(f"\n[{self.config.title_color}]Help")
        for line in get_help_text(self.config):
            c.print(line)
        c.print()


    def handle_selection(self, selection: str) -> bool:
        """Process user's menu selection.

        Args:
            selection: The user's input

        Returns:
            True if program should continue, False if it should exit.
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
        """Ask user if they want to continue to main menu."""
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
        """Main application controller for the DATA CONVERTER utility.

        Orchestrates input/output operations and manages converter subsystems.
        Provides menu-driven interface for various encoding/decoding operations.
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
