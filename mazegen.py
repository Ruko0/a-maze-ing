from __future__ import annotations

from collections import deque
import random
from typing import Optional


NORTH: int = 1
EAST: int = 2
SOUTH: int = 4
WEST: int = 8

OPPOSITE: dict[int, int] = {
    NORTH: SOUTH,
    SOUTH: NORTH,
    EAST: WEST,
    WEST: EAST,
}

# (delta_row, delta_col)
MOVES: dict[int, tuple[int, int]] = {
    NORTH: (-1, 0),
    SOUTH: (1, 0),
    EAST: (0, 1),
    WEST: (0, -1),
}


FOUR = [
    "# #",
    "# #",
    "###",
    "  #",
    "  #",
]
TWO = [
    "###",
    "  #",
    "###",
    "#  ",
    "###",
]

DIGIT_W, DIGIT_H, GAP = 3, 5, 1
PATTERN_W = DIGIT_W + GAP + DIGIT_W  # 7
PATTERN_H = DIGIT_H                  # 5
MIN_WIDTH = PATTERN_W + 4            # 11
MIN_HEIGHT = PATTERN_H + 4           # 9


class MazeGenerator:
    """Generate a maze represented as a table of wall bitmasks (0..15)."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        perfect: bool,
        seed: Optional[int | str],
    ):
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_ = exit_
        self.perfect = perfect
        self.seed = seed
        self.rnd = random.Random(seed)
        self.table: list[list[int]] = [[15 for _ in range(width)] for _ in range(height)]
        self.path: str = ""
        self.logo_cells: set[tuple[int, int]] = set()

    # ------------------------------------------------------------------
    # Core carving helpers
    # ------------------------------------------------------------------

    def remove_wall(self, row: int, col: int, direction: int) -> None:
        """Remove the wall in `direction` from (row,col) and its opposite from the neighbour."""
        self.table[row][col] &= ~direction
        dr, dc = MOVES[direction]
        nrow, ncol = row + dr, col + dc
        self.table[nrow][ncol] &= ~OPPOSITE[direction]

    def check_pos(self, row: int, col: int) -> bool:
        return 0 <= row < self.height and 0 <= col < self.width

    def _is_logo(self, col: int, row: int) -> bool:
        return (col, row) in self.logo_cells

    def _dirs_from(self, row: int, col: int, visited: list[list[bool]]) -> list[tuple[int, int, int]]:
        res: list[tuple[int, int, int]] = []
        for d in (NORTH, EAST, SOUTH, WEST):
            dr, dc = MOVES[d]
            nrow, ncol = row + dr, col + dc
            if not self.check_pos(nrow, ncol):
                continue
            if visited[nrow][ncol]:
                continue
            if self._is_logo(ncol, nrow):
                continue
            res.append((d, nrow, ncol))
        return res

    def _dfs_from(self, start_row: int, start_col: int, visited: list[list[bool]]) -> None:
        visited[start_row][start_col] = True
        stack: list[tuple[int, int]] = [(start_row, start_col)]
        while stack:
            row, col = stack[-1]
            nbr = self._dirs_from(row, col, visited)
            if nbr:
                direction, nrow, ncol = self.rnd.choice(nbr)
                self.remove_wall(row, col, direction)
                visited[nrow][ncol] = True
                stack.append((nrow, ncol))
            else:
                stack.pop()

    def _carve_maze(self) -> None:
        visited = [[False for _ in range(self.width)] for _ in range(self.height)]

        # Treat logo cells as blocked.
        for col, row in self.logo_cells:
            if self.check_pos(row, col):
                visited[row][col] = True

        scol, srow = self.entry
        if self.check_pos(srow, scol) and not visited[srow][scol]:
            self._dfs_from(srow, scol, visited)

        # Carve any components isolated by the logo.
        for row in range(self.height):
            for col in range(self.width):
                if visited[row][col]:
                    continue
                if self._is_logo(col, row):
                    continue
                self._dfs_from(row, col, visited)

    # ------------------------------------------------------------------
    # Borders, logo, path
    # ------------------------------------------------------------------

    def hawtha(self) -> None:
        """Border the maze from 4 sides."""
        for row in range(self.height):
            self.table[row][0] |= WEST
            self.table[row][self.width - 1] |= EAST

        for col in range(self.width):
            self.table[0][col] |= NORTH
            self.table[self.height - 1][col] |= SOUTH

    def bfs(self) -> str:
        """Find a shortest path from entry to exit, returning a direction string."""
        visited = [[False for _ in range(self.width)] for _ in range(self.height)]
        scol, srow = self.entry
        visited[srow][scol] = True
        q: deque[tuple[int, int, str]] = deque([(srow, scol, "")])
        directions = {NORTH: "N", EAST: "E", SOUTH: "S", WEST: "W"}

        while q:
            row, col, sol = q.popleft()
            if (col, row) == self.exit_:
                return sol

            for d, label in directions.items():
                if self.table[row][col] & d != 0:
                    continue
                dr, dc = MOVES[d]
                nrow, ncol = row + dr, col + dc
                if not self.check_pos(nrow, ncol):
                    continue
                if visited[nrow][ncol]:
                    continue
                visited[nrow][ncol] = True
                q.append((nrow, ncol, sol + label))

        return ""

    def _forty_two_cells(self) -> set[tuple[int, int]]:
        """Return the set of (col,row) coordinates that form the '42' symbol."""
        sx = (self.width - PATTERN_W) // 2
        sy = (self.height - PATTERN_H) // 2

        coords: set[tuple[int, int]] = set()
        for row in range(DIGIT_H):
            for col in range(DIGIT_W):
                if FOUR[row][col] == "#":
                    coords.add((sx + col, sy + row))
                if TWO[row][col] == "#":
                    coords.add((sx + DIGIT_W + GAP + col, sy + row))
        return coords

    def _stamp_logo(self) -> None:
        """Stamp logo cells as fully walled and restore surrounding walls."""
        ecol, erow = self.entry
        xcol, xrow = self.exit_

        if (ecol, erow) in self.logo_cells or (xcol, xrow) in self.logo_cells:
            raise ValueError("WARNING the 42 pattern overlap entry or exit")

        for col, row in self.logo_cells:
            if not self.check_pos(row, col):
                continue
            self.table[row][col] = 0xF

        for col, row in self.logo_cells:
            if not self.check_pos(row, col):
                continue
            if self.check_pos(row - 1, col):
                self.table[row - 1][col] |= SOUTH
            if self.check_pos(row + 1, col):
                self.table[row + 1][col] |= NORTH
            if self.check_pos(row, col - 1):
                self.table[row][col - 1] |= EAST
            if self.check_pos(row, col + 1):
                self.table[row][col + 1] |= WEST

    def _make_imperfect(self) -> None:
        """Remove some extra walls to create loops (PERFECT=False)."""

        removed = False

        def can_touch(col: int, row: int) -> bool:
            return not self._is_logo(col, row)

        for row in range(self.height):
            for col in range(self.width):
                if not can_touch(col, row):
                    continue

                # East
                if col + 1 < self.width and can_touch(col + 1, row):
                    if (self.table[row][col] & EAST) and self.rnd.randint(0, 9) == 0:
                        self.remove_wall(row, col, EAST)
                        removed = True

                # South
                if row + 1 < self.height and can_touch(col, row + 1):
                    if (self.table[row][col] & SOUTH) and self.rnd.randint(0, 9) == 0:
                        self.remove_wall(row, col, SOUTH)
                        removed = True

        if removed:
            return

        # Ensure at least one wall is removed.
        for row in range(self.height):
            for col in range(self.width):
                if not can_touch(col, row):
                    continue
                if col + 1 < self.width and can_touch(col + 1, row) and (self.table[row][col] & EAST):
                    self.remove_wall(row, col, EAST)
                    return
                if row + 1 < self.height and can_touch(col, row + 1) and (self.table[row][col] & SOUTH):
                    self.remove_wall(row, col, SOUTH)
                    return

    # ------------------------------------------------------------------
    # Open-area constraint
    # ------------------------------------------------------------------

    def fix_open_area(self) -> None:
        """The subject requires no 3x3 fully-open area."""
        flag = True
        while flag:
            flag = False
            for row in range(self.height - 2):
                for col in range(self.width - 2):
                    if self.open_block(row, col):
                        self.table[row + 1][col + 1] |= SOUTH
                        self.table[row + 2][col + 1] |= NORTH
                        flag = True

    def open_block(self, row: int, col: int) -> bool:
        for r in range(3):
            for c in range(2):
                if self.table[row + r][col + c] & EAST != 0:
                    return False

        for r in range(2):
            for c in range(3):
                if self.table[row + r][col + c] & SOUTH != 0:
                    return False
        return True

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self) -> None:
        """Generate the maze and compute its shortest path."""
        if self.width < MIN_WIDTH or self.height < MIN_HEIGHT:
            raise ValueError(
                f"maze too small to fit '42' symbol — minimum size is {MIN_WIDTH}x{MIN_HEIGHT} "
                f"(got {self.width}x{self.height})"
            )

        self.rnd.seed(self.seed)
        self.table = [[15 for _ in range(self.width)] for _ in range(self.height)]
        self.path = ""
        self.logo_cells = self._forty_two_cells()

        self._carve_maze()

        if not self.perfect:
            self._make_imperfect()

        self.hawtha()
        self._stamp_logo()
        self.fix_open_area()
        self.path = self.bfs()


def path_from_directions(start: tuple[int, int], directions: str) -> list[tuple[int, int]] | None:
    """Convert a N/E/S/W direction string into a list of (col,row) cells (inclusive)."""
    if start is None:
        return None
    x, y = start
    out: list[tuple[int, int]] = [(x, y)]
    for ch in directions or "":
        if ch == "N":
            y -= 1
        elif ch == "S":
            y += 1
        elif ch == "E":
            x += 1
        elif ch == "W":
            x -= 1
        else:
            return None
        out.append((x, y))
    return out


def render_terminal(
    maze: MazeGenerator,
    *,
    entry: tuple[int, int] | None = None,
    exit_: tuple[int, int] | None = None,
    path: list[tuple[int, int]] | None = None,
    wall_char: str = "█",
    use_color: bool = False,
    wall_color: str = "",
    path_color: str = "",
    logo_color: str = "",
) -> str:
    """Render the maze in a thick-wall terminal style (like the root project)."""

    table = maze.table
    H = len(table)
    W = len(table[0]) if H else 0
    if W == 0:
        return ""

    if entry is None:
        entry = maze.entry
    if exit_ is None:
        exit_ = maze.exit_

    def is_logo(x: int, y: int) -> bool:
        return (x, y) in maze.logo_cells

    path_set = set(path) if path else set()
    h_edges: set[tuple[int, int]] = set()
    v_edges: set[tuple[int, int]] = set()
    if path and len(path) >= 2:
        for (x, y), (nx, ny) in zip(path, path[1:]):
            if nx == x + 1 and ny == y:
                h_edges.add((x, y))
            elif nx == x - 1 and ny == y:
                h_edges.add((nx, ny))
            elif nx == x and ny == y + 1:
                v_edges.add((x, y))
            elif nx == x and ny == y - 1:
                v_edges.add((nx, ny))

    reset = "\033[0m"

    def paint(text: str, color: str) -> str:
        if not use_color or not color:
            return text
        return f"{color}{text}{reset}"

    lines: list[str] = [paint(wall_char * (W * 4 + 1), wall_color)]

    for y in range(H):
        parts: list[str] = []
        last_mask: int | None = None

        for x in range(W):
            mask = table[y][x]
            last_mask = mask

            left_is_logo = is_logo(x - 1, y) if x > 0 else False
            cur_is_logo = is_logo(x, y)
            wall_is_logo = cur_is_logo or left_is_logo

            if mask & WEST:
                parts.append(paint(wall_char, logo_color if wall_is_logo else wall_color))
            else:
                if (x - 1, y) in h_edges:
                    parts.append(paint(wall_char, path_color))
                else:
                    parts.append(" ")

            if cur_is_logo:
                body = paint(wall_char * 3, logo_color)
            elif (x, y) == entry:
                if (x, y) in path_set:
                    body = paint(wall_char, path_color) + "S" + paint(wall_char, path_color)
                else:
                    body = " S "
            elif (x, y) == exit_:
                if (x, y) in path_set:
                    body = paint(wall_char, path_color) + "E" + paint(wall_char, path_color)
                else:
                    body = " E "
            elif (x, y) in path_set:
                body = paint(wall_char * 3, path_color)
            else:
                body = "   "
            parts.append(body)

        # Rightmost boundary uses EAST wall of the last cell
        if last_mask is None:
            parts.append(wall_char)
        else:
            right_is_logo = is_logo(W - 1, y)
            if last_mask & EAST:
                parts.append(paint(wall_char, logo_color if right_is_logo else wall_color))
            else:
                parts.append(" ")

        lines.append("".join(parts))

        # Bottom walls
        parts = []
        for x in range(W):
            mask = table[y][x]
            cell_is_logo = is_logo(x, y)
            below_is_logo = is_logo(x, y + 1) if y + 1 < H else False

            corner_logo = cell_is_logo
            if x > 0:
                corner_logo = corner_logo or is_logo(x - 1, y)
                if y + 1 < H:
                    corner_logo = corner_logo or is_logo(x - 1, y + 1)
            if y + 1 < H:
                corner_logo = corner_logo or below_is_logo

            parts.append(paint(wall_char, logo_color if corner_logo else wall_color))

            if mask & SOUTH:
                parts.append(paint(wall_char * 3, logo_color if (cell_is_logo or below_is_logo) else wall_color))
            else:
                if (x, y) in v_edges:
                    parts.append(paint(wall_char * 3, path_color))
                else:
                    parts.append(" " * 3)

        last_corner_logo = is_logo(W - 1, y)
        if y + 1 < H:
            last_corner_logo = last_corner_logo or is_logo(W - 1, y + 1)
        parts.append(paint(wall_char, logo_color if last_corner_logo else wall_color))
        lines.append("".join(parts))

    return "\n".join(lines)
