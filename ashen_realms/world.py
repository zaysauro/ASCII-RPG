import random
from .config import WIDTH, HEIGHT

REGION_NAMES = {"ashenwood": "ASHENWOOD", "blackfen": "THE BLACKFEN"}

def build_world(region="ashenwood"):
    grid = [["." for _ in range(WIDTH)] for _ in range(HEIGHT)]
    for x in range(WIDTH):
        grid[0][x] = grid[HEIGHT - 1][x] = "#"
    for y in range(HEIGHT):
        grid[y][0] = grid[y][WIDTH - 1] = "#"
    density = 0.17 if region == "ashenwood" else 0.23
    obstacle = "T" if region == "ashenwood" else "M"
    for y in range(2, HEIGHT - 2):
        for x in range(2, WIDTH - 2):
            if random.random() < density:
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
        for x in range(20, 34):
            grid[12][x] = "."
    return grid

def draw_world(grid, player):
    return "\n".join("".join("@" if (x, y) == (player.x, player.y) else tile
                             for x, tile in enumerate(row)) for y, row in enumerate(grid))

def can_walk(grid, x, y):
    return 0 <= y < len(grid) and 0 <= x < len(grid[0]) and grid[y][x] not in ("#", "T", "M")
