"""Equipment catalogue and loot helpers."""
import random

ITEMS = {
    "Iron longsword": {"kind": "weapon", "attack": 3, "defense": 0, "price": 28},
    "Moonsteel blade": {"kind": "weapon", "attack": 5, "defense": 0, "price": 65},
    "Ranger's bow": {"kind": "weapon", "attack": 4, "defense": 0, "price": 45},
    "Leather armor": {"kind": "armor", "attack": 0, "defense": 2, "price": 24},
    "Ashguard mail": {"kind": "armor", "attack": 0, "defense": 4, "price": 58},
    "Warden plate": {"kind": "armor", "attack": 0, "defense": 6, "price": 90},
    "Ashwood bow": {"kind": "weapon", "attack": 3, "defense": 0, "price": 0},
    "Fenweave vest": {"kind": "armor", "attack": 0, "defense": 3, "price": 0},
    "Fen-forged blade": {"kind": "weapon", "attack": 5, "defense": 0, "price": 0},
}
STARTING_GEAR = {
    "Rusty sword": {"kind": "weapon", "attack": 0, "defense": 0, "price": 0},
    "Tattered coat": {"kind": "armor", "attack": 0, "defense": 0, "price": 0},
}
def item_data(name):
    return ITEMS.get(name, STARTING_GEAR.get(name, {"kind": "misc", "attack": 0, "defense": 0, "price": 0}))
def roll_loot():
    if random.random() > 0.38:
        return None
    return random.choice(["Iron longsword", "Leather armor", "Ranger's bow", "Ashguard mail"])
