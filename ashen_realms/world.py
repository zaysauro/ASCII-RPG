import random
from .config import WIDTH, HEIGHT

REGION_NAMES = {"ashenwood": "ASHENWOOD", "blackfen": "THE BLACKFEN"}


def build_world(region="ashenwood", seed=None):
    """Build a repeatable regional map when a world seed is supplied."""
    rng = random.Random(seed + (0 if region == "ashenwood" else 1)) if seed is not None else random
    grid = [["." for _ in range(WIDTH)] for _ in range(HEIGHT)]
    for x in range(WIDTH):
        grid[0][x] = grid[HEIGHT - 1][x] = "#"
    for y in range(HEIGHT):
        grid[y][0] = grid[y][WIDTH - 1] = "#"
    density = 0.17 if region == "ashenwood" else 0.23
    obstacle = "T" if region == "ashenwood" else "M"
    for y in range(2, HEIGHT - 2):
        for x in range(2, WIDTH - 2):
            if rng.random() < density:
                grid[y][x] = obstacle
    if region == "ashenwood":
        for x in range(20, 39):
            grid[8][x] = "."
        for x in range(20, 5, -1):
            grid[8][x] = "."
        for y in range(8, 3, -1):
            grid[y][6] = "."
        for y in range(8, 13):
            grid[y][20] = "."
        for x in range(20, 35):
            grid[12][x] = "."
        grid[4][5], grid[3][20], grid[12][34] = "V", "S", "C"
        grid[8][38] = ">"
    else:
        for x in range(2, 37):
            grid[8][x] = "."
        for y in range(3, 9):
            grid[y][20] = "."
        grid[8][2], grid[3][20], grid[12][33] = "<", "R", "H"
        for x in range(20, 35):
            grid[12][x] = "."
        grid[12][34] = "D"
    # Resource nodes are placed only on open ground, leaving all landmark paths intact.
    nodes = ("w", "o", "h", "c") if region == "blackfen" else ("w", "o", "h")
    weights = (0.30, 0.25, 0.40, 0.05) if region == "blackfen" else (0.48, 0.28, 0.24)
    for y in range(2, HEIGHT - 2):
        for x in range(2, WIDTH - 2):
            if grid[y][x] == "." and rng.random() < 0.035:
                grid[y][x] = rng.choices(nodes, weights=weights, k=1)[0]
    return grid


def reveal_area(explored, x, y, radius=5):
    """Return explored coordinate keys within a circular discovery radius."""
    known = set(explored)
    radius_sq = radius * radius
    for ty in range(max(0, y - radius), min(HEIGHT, y + radius + 1)):
        for tx in range(max(0, x - radius), min(WIDTH, x + radius + 1)):
            if (tx - x) ** 2 + (ty - y) ** 2 <= radius_sq:
                known.add(f"{tx},{ty}")
    return known


def draw_world(grid, player, explored=None, radius=5):
    if explored is None:
        return "\n".join("".join("@" if (x, y) == (player.x, player.y) else tile
                                 for x, tile in enumerate(row)) for y, row in enumerate(grid))
    visible = set()
    radius_sq = radius * radius
    for ty in range(max(0, player.y - radius), min(len(grid), player.y + radius + 1)):
        for tx in range(max(0, player.x - radius), min(len(grid[0]), player.x + radius + 1)):
            if (tx - player.x) ** 2 + (ty - player.y) ** 2 <= radius_sq:
                visible.add(f"{tx},{ty}")
    lines = []
    for y, row in enumerate(grid):
        chars = []
        for x, tile in enumerate(row):
            key = f"{x},{y}"
            if (x, y) == (player.x, player.y):
                chars.append("@")
            elif key not in explored:
                chars.append(" ")
            elif key not in visible:
                chars.append(tile.lower() if tile.isalpha() else tile)
            else:
                chars.append(tile)
        lines.append("".join(chars))
    return "\n".join(lines)


def can_walk(grid, x, y):
    return 0 <= y < len(grid) and 0 <= x < len(grid[0]) and grid[y][x] not in ("#", "T", "M")
