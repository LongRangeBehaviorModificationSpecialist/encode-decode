#!/usr/bin/env python3

from rich import box
from rich.console import Console
from rich.markup import escape
from rich.table import Table
from rich.text import Text
from rich.traceback import install

from utils.display_helpers import escape_for_display


# Make the console object
c = Console()
install(show_locals=True)


class Results:


    @staticmethod
    def print_rotation_results(results: str) -> None:
        """Print the output of the string-rotation (Caesar cipher) option.

        Prints a blue heading followed by the rotated text in khaki.  The
        text is passed through 'rich.markup.escape' so a character such as
        '[' in the result is shown literally instead of being read as Rich
        markup.

        Args:
            results (str): The rotated string to display.

        Returns:
            None
        """
        return c.print(
            "\n  [bold blue]String Rotation Results\n"
            "  -----------------------\n"
            f"  [bold khaki3]{escape(results)}\n"
        )


    @staticmethod
    def print_results_table(results_dict: dict) -> None:
        """Print a conversion result as a Rich table.

        The first rows come from the metadata keys of 'results_dict':
        "Input Type" (upper-cased), "Input Value" and, if present,
        "Validation OK" (green when truthy, red otherwise).  Every other key
        becomes a row with the key in the Field column and its value in the
        Value column.  Values go through escape_for_display (control characters
        become visible escapes, empty values show (empty)) and Rich markup
        in them is escaped, so user input is always shown literally.

        Args:
            results_dict (dict): Ordered mapping built by a converter's
                'make_data_dict'.  "Input Type" and "Input Value" are
                expected (they default to "Unknown" and an empty value if
                missing); "Validation OK" is optional.  All other entries
                are shown in insertion order.

        Returns:
            None
        """
        table = Table(
            box=box.ROUNDED,
            title="\nConversion Results",
            show_lines=True,
        )

        table.add_column(
            Text("Field", justify="left"),
            style="gray78",
        )

        table.add_column(
            Text("Value", justify="left"),
            style="gold1",
            ratio=2,
            no_wrap=False,
        )

        # User-supplied text is escaped so that something like "[/x]" in the
        # input is shown literally instead of being parsed as Rich markup.
        input_type = escape(str(results_dict.get("Input Type", "Unknown")))
        table.add_row("[orange3]Input Type", f"[orange3]{input_type.upper()}")

        input_value = escape(
            escape_for_display(str(results_dict.get("Input Value", "")))
        )
        table.add_row("[green3]Input Value", f"[green3]{input_value}")

        # Not every converter reports validation status
        if "Validation OK" in results_dict:
            ok = results_dict["Validation OK"]
            colour = "green3" if ok else "red1"
            table.add_row(f"[{colour}]Validation OK", f"[{colour}]{ok}")

        for key, value in results_dict.items():
            # Skip internal metadata fields that were already added above
            if key in ["Input Type", "Input Value", "Validation OK"]:
                continue

            display_value = escape(escape_for_display(str(value)))
            table.add_row(escape(str(key)), display_value)

        c.print(table)
