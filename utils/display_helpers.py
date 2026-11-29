#!/usr/bin/env python3

"""Display helper functions for safe output formatting."""

from typing import Callable, Optional


def escape_for_display(text: str, max_length: Optional[int] = None) -> str:
    """Escape special characters for clean table display.

    Args:
        text: Text to escape
        max_length: Optional maximum length before truncation. No truncation
            is done by default, because the converted value is the whole
            point of the program.

    Returns:
        Safe-to-display string with control chars escaped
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
    """Run one conversion; report a failure as text instead of raising.

    Lets a results table show every conversion that *can* succeed even when
    one of them cannot (e.g. binary data that is not valid UTF-8 text).
    """
    try:
        return str(func(*args, **kwargs))
    except ValueError as err:
        return f"(Not Available => {err})"
