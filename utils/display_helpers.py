#!/usr/bin/env python3

"""Display helper functions for safe output formatting."""

from typing import Callable, Optional


def escape_for_display(text: str, max_length: Optional[int] = None) -> str:
    r"""Make text safe to show in a results table.

    Newlines, carriage returns and tabs are replaced with the visible
    sequences '\n', '\r' and '\t'.  Every other control character (code
    points below 32, and DEL / 127) is replaced with a '\xNN' escape so
    it cannot disturb the terminal.  Empty or None input is shown as
    '(empty)'.

    Args:
        text (str): The text to make printable.
        max_length (Optional[int]): If given, text longer than this is
            cut to that length and '...' is appended.  Defaults to None
            (no truncation), because the converted value is the whole
            point of the program.

    Returns:
        str: The display-safe text.

    Example:
        >>> escape_for_display("a\nb")
        'a\\nb'
        >>> escape_for_display("")
        '(empty)'
        >>> escape_for_display("x\x00")
        'x\\x00'
    """
    if text is None or text == "":
        return "(empty)"

    text = str(text)

    named = {"\n": "\\n", "\r": "\\r", "\t": "\\t"}
    out = []
    for ch in text:
        if ch in named:
            out.append(named[ch])
        elif ord(ch) < 32 or ord(ch) == 127:
            # Any other control character (NUL, ESC, BEL ...) becomes a
            # visible \xNN escape instead of reaching the terminal raw.
            out.append(f"\\x{ord(ch):02x}")
        else:
            out.append(ch)
    text = "".join(out)

    if max_length is not None and len(text) > max_length:
        text = text[:max_length] + "..."
    return text


def safe_convert(func: Callable[..., str], *args, **kwargs) -> str:
    """Run one conversion and report a failure as text instead of raising.

    Lets a results table show every conversion that can succeed even when
    another one cannot (for example binary data that is not valid UTF-8 text).

    Args:
        func (Callable[..., str]): The conversion function to call.
        *args: Positional arguments passed to 'func'.
        **kwargs: Keyword arguments passed to 'func'.

    Returns:
        str: 'str(func(...))' on success, or '"(not available: <reason>)"'
            if 'func' raised ValueError.  Other exception types are not
            caught.

    Example:
        >>> safe_convert(int, "42")
        '42'
        >>> safe_convert(int, "x")
        "(not available: invalid literal for int() with base 10: 'x')"
    """
    try:
        return str(func(*args, **kwargs))
    except ValueError as e:
        return f"(Not Available => {str(e)})"
