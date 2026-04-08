from __future__ import annotations

import sys

import mazegen
import write_output
from terminal_colors import COLOR_SCHEMES


_ANSI_CLEAR_SCREEN = "\033[2J\033[H"


def _clear_screen_if_tty() -> None:
    if sys.stdout.isatty():
        print(_ANSI_CLEAR_SCREEN, end="", flush=True)


def _print_terminal_maze(
    maze: mazegen.MazeGenerator,
    *,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    path: list[tuple[int, int]] | None,
    wall_color: str,
    path_color: str,
    logo_color: str,
) -> None:
    try:
        print(
            mazegen.render_terminal(
                maze,
                entry=entry,
                exit_=exit_,
                path=path,
                use_color=True,
                wall_color=wall_color,
                path_color=path_color,
                logo_color=logo_color,
            ),
            flush=True,
        )
    except UnicodeEncodeError:
        print(
            mazegen.render_terminal(
                maze,
                entry=entry,
                exit_=exit_,
                path=path,
                wall_char="#",
                use_color=True,
                wall_color=wall_color,
                path_color=path_color,
                logo_color=logo_color,
            ),
            flush=True,
        )


def show_maze(
    maze: mazegen.MazeGenerator,
    title: str = "A-maze-ing",
    config: dict | None = None,
) -> None:
    entry = maze.entry
    exit_ = maze.exit_
    output_file: str | None = None

    if config is not None:
        entry = config.get("ENTRY", entry)
        exit_ = config.get("EXIT", exit_)
        output_file = config.get("OUTPUT_FILE")

    # Always generate OUTPUT_FILE at least once (when available).
    if output_file:
        write_output.write_output(maze, output_file)

    # Non-interactive (piped/redirected): print once and exit.
    if not sys.stdout.isatty():
        wall_color, path_color, logo_color = COLOR_SCHEMES[0]
        _print_terminal_maze(
            maze,
            entry=entry,
            exit_=exit_,
            path=None,
            wall_color=wall_color,
            path_color=path_color,
            logo_color=logo_color,
        )
        return

    show_path = False
    cached_path: list[tuple[int, int]] | None = None

    scheme_idx = 0

    while True:
        wall_color, path_color, logo_color = COLOR_SCHEMES[scheme_idx]

        path: list[tuple[int, int]] | None = None
        if show_path:
            if cached_path is None:
                cached_path = mazegen.path_from_directions(entry, maze.path)
            path = cached_path

        _clear_screen_if_tty()
        _print_terminal_maze(
            maze,
            entry=entry,
            exit_=exit_,
            path=path,
            wall_color=wall_color,
            path_color=path_color,
            logo_color=logo_color,
        )

        print(f"\n=== {title} ===")
        print("1. Re-generate a new maze")
        print("2. Show/Hide path from entry to exit")
        print("3. Rotate maze colors")
        print("4. Quit")

        try:
            choice = input("Choice? (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return

        if choice == "1":
            try:
                maze.generate()
                cached_path = None
                if output_file:
                    write_output.write_output(maze, output_file)
            except Exception as e:
                print(f"[!] Regenerate error: {e}")
            continue

        if choice == "2":
            show_path = not show_path
            if not show_path:
                cached_path = None
            continue

        if choice == "3":
            scheme_idx = (scheme_idx + 1) % len(COLOR_SCHEMES)
            continue

        if choice == "4":
            return

        print("[!] Invalid choice")
