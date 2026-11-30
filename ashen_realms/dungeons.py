"""Seeded room generation and encounters for the Sunken Sepulchre."""

import random

from .entities import Enemy


CATACOMB_ROOMS = (
    {"name": "THE DROWNED GALLERY", "description": "Water drips from a ceiling lost in darkness."},
    {"name": "THE BONE CHAPEL", "description": "A thousand names are carved into the pale stone."},
)


_ROOM_TEMPLATES = {
    "battle": (
        ("THE SABLE OSSUARY", "A heap of armor shifts. Something inside it is breathing."),
        ("THE BROKEN PROCESSION", "Stone mourners turn their cracked faces toward you."),
        ("THE ASHEN VESTIBULE", "Black dust rises from the floor in the shape of hands."),
    ),
    "cache": (
        ("THE TITHING VAULT", "A rusted coffer rests beneath a collapsed offering shelf."),
        ("THE SEALED NICHE", "A burial niche has been forced open from the inside."),
    ),
    "trap": (
        ("THE NEEDLE PASSAGE", "Hair-thin wires cross the corridor above a carpet of dust."),
        ("THE SINKING FLOOR", "The flagstones sag over a hollow full of sharpened bone."),
    ),
    "lore": (
        ("THE NAMELESS WALL", "A wall of names ends abruptly at a freshly carved mark."),
        ("THE LAST LANTERN", "A cold lantern burns with a flame that gives no light."),
    ),
}


def generate_sepulchre(seed):
    """Return a reproducible five-room route with a fixed entrance and boss chamber."""
    rng = random.Random(f"sunken-sepulchre:{int(seed)}")
    middle_types = ["battle", "battle", "cache", "trap", "lore"]
    rng.shuffle(middle_types)
    rooms = [{
        "id": "entrance",
        "kind": "entrance",
        "name": "THE DROWNED GALLERY",
        "description": "Water drips from a ceiling lost in darkness.",
        "glyph": "E",
    }]
    for index, kind in enumerate(middle_types, 1):
        name, description = rng.choice(_ROOM_TEMPLATES[kind])
        room = {
            "id": f"chamber-{index}",
            "kind": kind,
            "name": name,
            "description": description,
            "glyph": {"battle": "!", "cache": "$", "trap": "^", "lore": "?"}[kind],
        }
        if kind == "cache":
            room["gold"] = rng.randint(12, 24)
            room["potions"] = 1 if rng.random() < 0.45 else 0
        elif kind == "trap":
            room["damage"] = rng.randint(3, 7)
        rooms.append(room)
    rooms.append({
        "id": "boss",
        "kind": "boss",
        "name": "THE BONE CHAPEL",
        "description": "A throne of fused bone stirs beneath a crown of black iron.",
        "glyph": "W",
    })
    return rooms


def render_sepulchre_map(rooms):
    """Render the generated route as a compact, readable terminal map."""
    width, height = 9, 5
    room_width, gap = 9, 3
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


def ASHEN_WARDEN():
    """Create a fresh boss instance for each dungeon run."""
    return Enemy(
        name="ASHEN WARDEN",
        hp=28,
        attack=7,
        defense=1,
        xp=55,
        gold=45,
        glyph="W",
    )
