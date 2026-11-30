"""Equipment catalogue, passive bonuses and loot helpers."""
import random

ITEMS = {
    "Iron longsword": {"kind": "weapon", "attack": 3, "defense": 0, "price": 28, "rarity": "common"},
    "Moonsteel blade": {"kind": "weapon", "attack": 5, "defense": 0, "price": 65, "rarity": "rare", "crit_chance": 0.08},
    "Ranger's bow": {"kind": "weapon", "attack": 4, "defense": 0, "price": 45, "rarity": "uncommon", "crit_chance": 0.05},
    "Leather armor": {"kind": "armor", "attack": 0, "defense": 2, "price": 24, "rarity": "common"},
    "Ashguard mail": {"kind": "armor", "attack": 0, "defense": 4, "price": 58, "rarity": "rare", "damage_reduction": 0.05},
    "Warden plate": {"kind": "armor", "attack": 0, "defense": 6, "price": 90, "rarity": "epic", "damage_reduction": 0.08},
    "Ashwood bow": {"kind": "weapon", "attack": 3, "defense": 0, "price": 0, "rarity": "common"},
    "Fenweave vest": {"kind": "armor", "attack": 0, "defense": 3, "price": 0, "rarity": "uncommon", "mp_resistance": 0.25},
    "Fen-forged blade": {"kind": "weapon", "attack": 5, "defense": 0, "price": 0, "rarity": "rare", "crit_chance": 0.06},
    "Rusted sabre": {"kind": "weapon", "attack": 1, "defense": 0, "price": 12, "rarity": "common"},
    "Fenfang blade": {"kind": "weapon", "attack": 3, "defense": 1, "price": 0, "rarity": "rare", "crit_chance": 0.10},
    "Ashwarden greatsword": {"kind": "weapon", "attack": 5, "defense": -1, "price": 0, "rarity": "legendary", "crit_chance": 0.12},
    "Cinderstaff": {"kind": "weapon", "attack": 2, "defense": 0, "price": 0, "rarity": "epic", "max_mp": 3},
    "Patched hide": {"kind": "armor", "attack": 0, "defense": 1, "price": 10, "rarity": "common"},
    "Reedscale mail": {"kind": "armor", "attack": 0, "defense": 2, "price": 0, "rarity": "rare", "max_hp": 4, "damage_reduction": 0.04},
    "Warden plate (relic-forged)": {"kind": "armor", "attack": 0, "defense": 4, "price": 0, "rarity": "epic", "max_hp": 3, "damage_reduction": 0.06},
    "Regent mantle": {"kind": "armor", "attack": 0, "defense": 3, "price": 0, "rarity": "legendary", "max_mp": 6, "damage_reduction": 0.08, "mp_resistance": 0.15},
}
STARTING_GEAR = {
    "Rusty sword": {"kind": "weapon", "attack": 0, "defense": 0, "price": 0, "rarity": "common"},
    "Tattered coat": {"kind": "armor", "attack": 0, "defense": 0, "price": 0, "rarity": "common"},
}
RARITY_LABELS = {
    "common": "COMMON",
    "uncommon": "UNCOMMON",
    "rare": "RARE",
    "epic": "EPIC",
    "legendary": "LEGENDARY",
}


def item_data(name):
    return ITEMS.get(name, STARTING_GEAR.get(name, {"kind": "misc", "attack": 0, "defense": 0, "price": 0, "rarity": "common"}))


def apply_item_delta(player, old_name, new_name):
    """Swap one equipped item and apply only the difference in its bonuses."""
    old = item_data(old_name)
    new = item_data(new_name)
    for stat in ("attack", "defense", "max_hp", "max_mp"):
        delta = int(new.get(stat, 0)) - int(old.get(stat, 0))
        if stat in ("max_hp", "max_mp"):
            current = "hp" if stat == "max_hp" else "mp"
            setattr(player, stat, max(1 if stat == "max_hp" else 0, getattr(player, stat) + delta))
            setattr(player, current, min(getattr(player, current), getattr(player, stat)))
        else:
            setattr(player, stat, getattr(player, stat) + delta)


def equip_item(player, name):
    """Equip an owned weapon or armor item, preserving current HP/MP deficits."""
    if name not in player.inventory:
        return False, "That item is not in your inventory."
    data = item_data(name)
    if data["kind"] == "weapon":
        slot = "weapon"
    elif data["kind"] == "armor":
        slot = "armor"
    else:
        return False, "That item cannot be equipped."
    old_name = getattr(player, slot)
    apply_item_delta(player, old_name, name)
    setattr(player, slot, name)
    player.inventory.remove(name)
    if old_name not in ("Rusty sword", "Tattered coat") and old_name not in player.inventory:
        player.inventory.append(old_name)
    return True, "Equipped " + name + "."


def roll_loot():
    if random.random() > 0.38:
        return None
    pool = [
        "Iron longsword", "Leather armor", "Ranger's bow", "Ashguard mail",
        "Rusted sabre", "Patched hide", "Fenfang blade", "Reedscale mail",
        "Cinderstaff",
    ]
    weights = [18, 18, 15, 15, 10, 10, 6, 6, 2]
    return random.choices(pool, weights=weights, k=1)[0]


def boss_drop(enemy_name):
    """Return the signature reward for a named boss, if it has one."""
    name = enemy_name.lower()
    if "ashen warden" in name:
        return "Ashwarden greatsword"
    if "fen-crowned regent" in name:
        return "Regent mantle"
    return None
