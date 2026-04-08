from __future__ import annotations

from collections import deque


def _is_blocked(cell: dict) -> bool:
	return bool(cell.get("blocked") or cell.get("logo_wall"))


def find_path(
	maze: list[list[dict]],
	start: tuple[int, int],
	goal: tuple[int, int],
) -> list[tuple[int, int]] | None:
	"""Return a shortest path from start to goal (inclusive) or None.

	Maze cells are connected by missing walls in the per-cell "walls" dict.
	Cells marked "blocked" or "logo_wall" are treated as non-walkable.
	"""

	if not maze or not maze[0]:
		return None

	w = len(maze[0])
	h = len(maze)
	sx, sy = start
	gx, gy = goal

	if not (0 <= sx < w and 0 <= sy < h):
		return None
	if not (0 <= gx < w and 0 <= gy < h):
		return None

	if _is_blocked(maze[sy][sx]) or _is_blocked(maze[gy][gx]):
		return None

	q: deque[tuple[int, int]] = deque()
	q.append((sx, sy))
	parent: dict[tuple[int, int], tuple[int, int] | None] = {(sx, sy): None}

	def can_step(x: int, y: int, nx: int, ny: int) -> bool:
		if not (0 <= nx < w and 0 <= ny < h):
			return False
		if _is_blocked(maze[ny][nx]):
			return False

		cell = maze[y][x]
		ncell = maze[ny][nx]
		walls = cell.get("walls") or {"L": 1, "U": 1, "R": 1, "D": 1}
		nwalls = ncell.get("walls") or {"L": 1, "U": 1, "R": 1, "D": 1}

		if nx == x + 1 and ny == y:
			return walls.get("R", 1) == 0 and nwalls.get("L", 1) == 0
		if nx == x - 1 and ny == y:
			return walls.get("L", 1) == 0 and nwalls.get("R", 1) == 0
		if nx == x and ny == y + 1:
			return walls.get("D", 1) == 0 and nwalls.get("U", 1) == 0
		if nx == x and ny == y - 1:
			return walls.get("U", 1) == 0 and nwalls.get("D", 1) == 0
		return False

	while q:
		x, y = q.popleft()
		if (x, y) == (gx, gy):
			break

		for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
			if (nx, ny) in parent:
				continue
			if not can_step(x, y, nx, ny):
				continue
			parent[(nx, ny)] = (x, y)
			q.append((nx, ny))

	if (gx, gy) not in parent:
		return None

	path: list[tuple[int, int]] = []
	cur: tuple[int, int] | None = (gx, gy)
	while cur is not None:
		path.append(cur)
		cur = parent[cur]
	path.reverse()
	return path
