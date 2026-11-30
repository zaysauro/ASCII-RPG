"""Seeded Blackfen Reliquary: keys, hidden chambers and a guardian."""
import random
from .entities import Enemy

def generate_reliquary(seed):
    """Build a deterministic expedition with a guaranteed key before its sealed gate."""
    rng = random.Random(f"blackfen-reliquary:{int(seed)}")
    battle_names = [
        ("THE SUNKEN PROCESSION", "Waterlogged figures rise in a line, their mouths full of reeds."),
        ("THE MIREBOUND HALL", "Something armored drags itself through the black water."),
    ]
    name, description = rng.choice(battle_names)
    return [
        {"id":"entrance","kind":"entrance","glyph":"E","name":"THE DROWNED THRESHOLD","description":"A stair descends beneath the fen. Cold water covers the first stones."},
        {"id":"sentinels","kind":"battle","glyph":"!","name":name,"description":description},
        {"id":"key-vault","kind":"key","glyph":"K","name":"THE KEEPER'S VAULT","description":"A bronze key rests in the palm of a stone corpse."},
        {"id":"secret-seam","kind":"secret","glyph":"?","name":"THE HOLLOW WALL","description":"A hairline seam runs behind a curtain of hanging roots."},
        {"id":"black-water","kind":"trap","glyph":"^","name":"THE BLACK WATER","description":"The floor gives way beneath a skin of stagnant water.","damage":rng.randint(4,8)},
        {"id":"mire-knight","kind":"miniboss","glyph":"M","name":"THE MIRED KNIGHT","description":"A drowned champion rises, still bound to its rusted oath."},
        {"id":"sealed-gate","kind":"locked","glyph":"L","name":"THE ROOT-BOUND GATE","description":"A black iron gate bears a keyhole shaped like a thorn."},
        {"id":"crown-chamber","kind":"boss","glyph":"C","name":"THE CROWN OF THE FEN","description":"A crown of green glass floats above a throne of drowned kings."},
    ]


def render_reliquary_map(rooms):
    """Render the expedition route as an ASCII chain of marked chambers."""
    room_width, gap, height = 9, 2, 5
    total_width = len(rooms) * room_width + (len(rooms) - 1) * gap
    canvas = [[" " for _ in range(total_width)] for _ in range(height)]
    for index, room in enumerate(rooms):
        left = index * (room_width + gap)
        for x in range(left, left + room_width):
            canvas[0][x] = canvas[height - 1][x] = "-"
        for y in range(1, height - 1):
            canvas[y][left] = canvas[y][left + room_width - 1] = "|"
        canvas[0][left] = canvas[0][left + room_width - 1] = "+"
        canvas[height - 1][left] = canvas[height - 1][left + room_width - 1] = "+"
        canvas[2][left + room_width // 2] = room["glyph"]
        if index < len(rooms) - 1:
            for x in range(left + room_width, left + room_width + gap):
                canvas[2][x] = "="
    return "\n".join("".join(row).rstrip() for row in canvas)

def reliquary_enemy(kind):
    """Return a fresh enemy tuned for the Blackfen Reliquary."""
    profiles = {
        "battle": ("DROWNED SENTINEL",18,5,1,18,12,"s"),
        "miniboss": ("MIRED KNIGHT",34,7,2,38,28,"M"),
        "boss": ("FEN-CROWNED REGENT",52,9,3,75,60,"C"),
    }
    if kind not in profiles:
        raise ValueError("Unknown Reliquary enemy: " + str(kind))
    name,hp,attack,defense,xp,gold,glyph = profiles[kind]
    ai = {"miniboss": "elite", "boss": "boss"}.get(kind, "tactical")
    return Enemy(name,hp,attack,defense,xp,gold,glyph=glyph,ai=ai)
