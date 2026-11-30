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
    "Regent mantle": {"kind": "armor", "attack": 0, "defense": 3, "price": 0, "rarity": "legendary", "max_mp": 6, "damage_reduction": 0.08, "mp_resistance": 0.15},
    "Heartwood Longbow": {"kind": "weapon", "attack": 7, "defense": 0, "price": 0, "rarity": "legendary", "crit_chance": 0.15},
    "Mirebound Bulwark": {"kind": "armor", "attack": 0, "defense": 7, "price": 0, "rarity": "legendary", "max_hp": 8, "damage_reduction": 0.10},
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


def equipment_upgrade_bonus(player, name, stat):
    data = item_data(name)
    if stat not in ("attack", "defense"):
        return 0
    applies = (stat == "attack" and data["kind"] == "weapon") or (stat == "defense" and data["kind"] == "armor")
    return player.equipment_upgrades.get(name, 0) if applies else 0


def apply_item_delta(player, old_name, new_name):
    """Swap one equipped item and apply only the difference in its bonuses."""
    old = item_data(old_name)
    new = item_data(new_name)
    for stat in ("attack", "defense", "max_hp", "max_mp"):
        old_value = int(old.get(stat, 0)) + equipment_upgrade_bonus(player, old_name, stat)
        new_value = int(new.get(stat, 0)) + equipment_upgrade_bonus(player, new_name, stat)
        if stat == "max_hp":
            old_value += 3 if player.equipment_enchantments.get(old_name) == "vital" else 0
            new_value += 3 if player.equipment_enchantments.get(new_name) == "vital" else 0
        delta = new_value - old_value
        if stat in ("max_hp", "max_mp"):
            current = "hp" if stat == "max_hp" else "mp"
            setattr(player, stat, max(1 if stat == "max_hp" else 0, getattr(player, stat) + delta))
            setattr(player, current, min(getattr(player, current), getattr(player, stat)))
        else:
            setattr(player, stat, getattr(player, stat) + delta)


def _owns_or_equips(player, name):
    return name in player.inventory or name in (player.weapon, player.armor)


def identify_item(player, name):
    if name not in player.unidentified_items or name not in player.inventory:
        return False, "That item does not need identification."
    if player.resources.get("crystal", 0) < 1 or player.resources.get("herbs", 0) < 1:
        return False, "Identification requires 1 crystal and 1 herb."
    player.resources["crystal"] -= 1
    player.resources["herbs"] -= 1
    player.unidentified_items.remove(name)
    return True, f"Identified: {name}."


def forge_upgrade(player, name):
    if name in player.unidentified_items:
        return False, "Identify this find before forging it."
    if not _owns_or_equips(player, name) or item_data(name)["kind"] not in ("weapon", "armor"):
        return False, "You do not own that piece of equipment."
    level = player.equipment_upgrades.get(name, 0)
    if level >= 3:
        return False, "This equipment has reached its maximum forge level."
    ore_cost = 2 + level * 2
    crystal_cost = 1 + level
    if player.resources.get("ore", 0) < ore_cost or player.resources.get("crystal", 0) < crystal_cost:
        return False, f"Forging requires {ore_cost} ore and {crystal_cost} crystal."
    player.resources["ore"] -= ore_cost
    player.resources["crystal"] -= crystal_cost
    player.equipment_upgrades[name] = level + 1
    if name == player.weapon:
        player.attack += 1
    elif name == player.armor:
        player.defense += 1
    return True, f"{name} forged to +{level + 1}."


ENCHANTMENTS = {
    "keen": {"name": "Keen", "description": "+5% critical chance"},
    "warded": {"name": "Warded", "description": "+5% damage resistance"},
    "arcane": {"name": "Arcane", "description": "+10% curse resistance"},
    "vital": {"name": "Vital", "description": "+3 max HP"},
    "flame": {"name": "Flame", "description": "Fire damage; strong against frostbound foes"},
    "frost": {"name": "Frost", "description": "Frost damage; strong against marsh stalkers"},
    "storm": {"name": "Storm", "description": "Lightning damage; strong against armored foes"},
    "venom": {"name": "Venom", "description": "Poison damage; effective against living creatures"},
}


def enchant_item(player, name):
    if name in player.unidentified_items:
        return False, "Identify this find before enchanting it."
    if not _owns_or_equips(player, name) or item_data(name)["kind"] not in ("weapon", "armor"):
        return False, "You do not own that piece of equipment."
    if name in player.equipment_enchantments:
        return False, "This equipment is already enchanted."
    if player.resources.get("crystal", 0) < 2 or player.resources.get("herbs", 0) < 1:
        return False, "Enchanting requires 2 crystals and 1 herb."
    player.resources["crystal"] -= 2
    player.resources["herbs"] -= 1
    affix = random.choice(list(ENCHANTMENTS))
    player.equipment_enchantments[name] = affix
    if affix == "vital" and name in (player.weapon, player.armor):
        player.max_hp += 3
        player.hp = min(player.max_hp, player.hp + 3)
    return True, f"{name} gained the {ENCHANTMENTS[affix]['name']} enchantment."


def equipment_enchantment_bonus(player, slot, key):
    name = getattr(player, slot)
    affix = player.equipment_enchantments.get(name)
    values = {
        "keen": {"crit_chance": 0.05},
        "warded": {"damage_reduction": 0.05},
        "arcane": {"mp_resistance": 0.10},
        "vital": {"max_hp": 3},
    }
    return values.get(affix, {}).get(key, 0)


EQUIPMENT_SETS = {
    "Frontier Scout": {
        "weapon": "Ashwood bow", "armor": "Fenweave vest",
        "description": "+1 DEF and +5% curse resistance",
        "defense": 1, "mp_resistance": 0.05,
    },
    "Ashen Warden": {
        "weapon": "Ashwarden greatsword", "armor": "Warden plate",
        "description": "+2 ATK and +5% damage resistance",
        "attack": 2, "damage_reduction": 0.05,
    },
    "Blackfen Regent": {
        "weapon": "Fenfang blade", "armor": "Regent mantle",
        "description": "+1 ATK and +1 DEF",
        "attack": 1, "defense": 1,
    },
}


def equipment_set_bonus(player):
    for name, data in EQUIPMENT_SETS.items():
        if player.weapon == data["weapon"] and player.armor == data["armor"]:
            return {"name": name, **data}
    return {}


def equip_item(player, name):
    """Equip an owned weapon or armor item, preserving current HP/MP deficits."""
    if name not in player.inventory:
        return False, "That item is not in your inventory."
    if name in player.unidentified_items:
        return False, "Identify this find at a workbench before equipping it."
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
    if "heartwood stag" in name:
        return "Heartwood Longbow"
    if "mirebound colossus" in name:
        return "Mirebound Bulwark"
    return None
