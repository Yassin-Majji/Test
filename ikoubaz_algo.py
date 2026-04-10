import random
from typing import List, Tuple, Set, Dict, Optional
from collections import deque


# =========================
# DIRECTIONS (bitmask)
# =========================
DIRECTIONS = [
    (0, -1, 1 << 0, 1 << 2),  # N
    (1, 0, 1 << 1, 1 << 3),   # E
    (0, 1, 1 << 2, 1 << 0),   # S
    (-1, 0, 1 << 3, 1 << 1),  # W
]


# =========================
# MAZE OBJECT (FINAL)
# =========================
class Maze:
    def __init__(self, w: int, h: int):
        self.width = w
        self.height = h

        # 15 = all walls closed
        self.grid: List[List[int]] = [[15 for _ in range(w)] for _ in range(h)]

        self.entry: Tuple[int, int] = (0, 0)
        self.exit: Tuple[int, int] = (w - 1, h - 1)

        self.block_42: Set[Tuple[int, int]] = set()
        self.path: List[Tuple[int, int]] = []


# =========================
# 42 PATTERN
# =========================
def get_42_pattern(w: int, h: int) -> Set[Tuple[int, int]]:

    pattern = set()

    if w < 15 or h < 10:
        return pattern

    px = (w - 11) // 2
    py = (h - 7) // 2

    # "4"
    for y in range(py, py + 7):
        pattern.add((px, y))
        pattern.add((px + 4, y))

    for x in range(px, px + 5):
        pattern.add((x, py + 3))

    # "2"
    ox = px + 6

    for x in range(ox, ox + 5):
        pattern.add((x, py))
        pattern.add((x, py + 3))
        pattern.add((x, py + 6))

    pattern.update([
        (ox + 4, py + 1),
        (ox + 4, py + 2),
        (ox, py + 4),
        (ox, py + 5),
    ])

    return pattern


# =========================
# VALID CHECK
# =========================
def valid(x, y, w, h, blocked):
    return 0 <= x < w and 0 <= y < h and (x, y) not in blocked


# =========================
# DFS MAZE GENERATION
# =========================
def generate_maze(w, h, start, seed, blocked):

    if seed is not None:
        random.seed(seed)

    grid = [[15 for _ in range(w)] for _ in range(h)]
    visited = [[False for _ in range(w)] for _ in range(h)]

    # lock 42 cells
    for x, y in blocked:
        if 0 <= x < w and 0 <= y < h:
            visited[y][x] = True
            grid[y][x] = 15

    stack = [start]
    visited[start[1]][start[0]] = True

    while stack:

        x, y = stack[-1]

        neighbors = []
        dirs = DIRECTIONS[:]
        random.shuffle(dirs)

        for dx, dy, bit, opposite in dirs:

            nx, ny = x + dx, y + dy

            if not valid(nx, ny, w, h, blocked):
                continue

            if visited[ny][nx]:
                continue

            neighbors.append((nx, ny, bit, opposite))

        if neighbors:
            nx, ny, bit, opposite = random.choice(neighbors)

            # carve walls
            grid[y][x] &= ~bit
            grid[ny][nx] &= ~opposite

            visited[ny][nx] = True
            stack.append((nx, ny))

        else:
            stack.pop()

    return grid


# =========================
# BFS SHORTEST PATH
# =========================
def bfs(grid, start, end, blocked):

    q = deque([start])
    parent = {start: None}

    w, h = len(grid[0]), len(grid)

    def ok(x, y):
        return 0 <= x < w and 0 <= y < h and (x, y) not in blocked

    while q:

        x, y = q.popleft()

        if (x, y) == end:
            break

        for dx, dy, bit, _ in DIRECTIONS:

            if grid[y][x] & bit:
                continue

            nx, ny = x + dx, y + dy

            if (nx, ny) in parent:
                continue

            if not ok(nx, ny):
                continue

            parent[(nx, ny)] = (x, y)
            q.append((nx, ny))

    path = []
    cur = end

    while cur in parent:
        path.append(cur)
        cur = parent[cur]

    return path[::-1]


# =========================
# MAIN FUNCTION (RETURN OBJECT)
# =========================
def algo(config: Dict) -> Maze:

    w = config.get("WIDTH", 20)
    h = config.get("HEIGHT", 15)

    maze = Maze(w, h)

    maze.entry = config.get("ENTRY", (0, 0))
    maze.exit = config.get("EXIT", (w - 1, h - 1))
    seed = config.get("SEED", None)

    # 42 pattern
    maze.block_42 = get_42_pattern(w, h)

    # safety check
    if maze.entry in maze.block_42 or maze.exit in maze.block_42:
        raise ValueError("ENTRY/EXIT inside 42 pattern")

    # generate maze
    maze.grid = generate_maze(w, h, maze.entry, seed, maze.block_42)

    # enforce 42 walls
    for x, y in maze.block_42:
        if 0 <= x < w and 0 <= y < h:
            maze.grid[y][x] = 15

    # shortest path
    maze.path = bfs(maze.grid, maze.entry, maze.exit, maze.block_42)

    return maze