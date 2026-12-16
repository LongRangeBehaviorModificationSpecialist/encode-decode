"""Application version and metadata management."""

# Single source of truth for version info
__version__ = "0.5.7"
__author__ = "mikes"
__last_updated__ = "29-Nov-2026"
__license__ = "MIT"
__description__ = "DATA CONVERTER & ENCODER Utility"


def get_version_info() -> dict:
    """Return the application metadata as a dictionary.

    Returns:
        dict: Keys 'version', 'author', 'last_updated', 'license', and
            'description', copied from the module-level constants.

    Example:
        >>> get_version_info()["version"] == __version__
        True
    """
    return {
        "version": __version__,
        "author": __author__,
        "last_updated": __last_updated__,
        "license": __license__,
        "description": __description__
    }


def get_version_string(short: bool = False) -> str:
    """Return a formatted version string.

    Args:
        short (bool): If True, return only the version number (for example
            '0.5.6').  If False (the default), return the full banner (for
            example: 'DATA CONVERTER v0.5.6').

    Returns:
        str: The formatted version string.

    Example:
        >>> get_version_string(short=True) == __version__
        True
        >>> get_version_string().startswith("DATA CONVERTER v")
        True
    """
    if short:
        return __version__
    return f"DATA CONVERTER v{__version__}"
