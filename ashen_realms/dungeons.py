"""Hand-authored encounters for the Sunken Sepulchre dungeon."""

from .entities import Enemy

CATACOMB_ROOMS = (
    {
        "name": "THE DROWNED GALLERY",
        "description": "Water drips from a ceiling lost in darkness.",
    },
    {
        "name": "THE BONE CHAPEL",
        "description": "A thousand names are carved into the pale stone.",
    },
)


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
