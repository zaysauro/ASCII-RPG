"""Gathering and crafting rules for the frontier."""
import random

RESOURCE_TILES = {
    "w": {"name": "Ashwood", "resource": "wood", "amount": (1, 3)},
    "o": {"name": "Iron ore", "resource": "ore", "amount": (1, 2)},
    "h": {"name": "Fen herbs", "resource": "herbs", "amount": (1, 2)},
    "c": {"name": "Crystal shard", "resource": "crystal", "amount": (1, 1)},
}

RECIPES = {
    "ashwood_bow": {
        "name": "Ashwood bow",
        "cost": {"wood": 4, "herbs": 1},
        "kind": "weapon", "attack": 3, "defense": 0,
    },
    "fenweave_vest": {
        "name": "Fenweave vest",
        "cost": {"wood": 2, "herbs": 4},
        "kind": "armor", "attack": 0, "defense": 3,
    },
    "iron_edge": {
        "name": "Fen-forged blade",
        "cost": {"wood": 2, "ore": 5},
        "kind": "weapon", "attack": 5, "defense": 0,
    },
    "crystal_tonic": {
        "name": "Crystal tonic",
        "cost": {"herbs": 2, "crystal": 1},
        "kind": "consumable", "healing": 15,
    },
}


def harvest(tile, rng=None):
    """Return (resource key, amount) for a resource tile."""
    node = RESOURCE_TILES.get(tile)
    if not node:
        return None
    source = rng or random
    return node["resource"], source.randint(*node["amount"])


def craft(player, recipe_key):
    recipe = RECIPES.get(recipe_key)
    if recipe is None:
        return False, "Unknown recipe."
    if any(player.resources.get(key, 0) < amount for key, amount in recipe["cost"].items()):
        return False, "Not enough materials."
    if recipe["kind"] != "consumable" and (
        recipe["name"] in player.inventory or recipe["name"] in (player.weapon, player.armor)
    ):
        return False, "You already own this item."
    for key, amount in recipe["cost"].items():
        player.resources[key] = player.resources.get(key, 0) - amount
    if recipe["kind"] == "consumable":
        player.potions += 1
    else:
        player.inventory.append(recipe["name"])
    return True, "Crafted " + recipe["name"] + "."
