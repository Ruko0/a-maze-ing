from __future__ import annotations

# ANSI 256-color foreground escapes.
# Each scheme is (wall_color, path_color, logo_color).
# Wall colors avoid near-black so walls are always visible.
# Logo and wall colors are always different.

RESET = "\033[0m"

COLOR_SCHEMES: list[tuple[str, str, str]] = [
    ("\033[38;5;250m", "\033[38;5;226m", "\033[38;5;196m"),  # light gray + yellow + red
    ("\033[38;5;81m",  "\033[38;5;220m", "\033[38;5;201m"),  # cyan + gold + magenta
    ("\033[38;5;75m",  "\033[38;5;118m", "\033[38;5;208m"),  # blue + green + orange
    ("\033[38;5;45m",  "\033[38;5;214m", "\033[38;5;129m"),  # bright cyan + orange + purple
]
