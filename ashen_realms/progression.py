"""Playable classes, skill trees and skill damage."""

CLASSES = {
    "warrior": {"name": "Warrior", "description": "Durable front-line fighter.", "starting_skill": "power_strike", "skills": ["power_strike", "shield_break", "quake"]},
    "ranger": {"name": "Ranger", "description": "Precise hunter and ranged specialist.", "starting_skill": "aimed_shot", "skills": ["aimed_shot", "poison_arrow", "piercing_volley"]},
    "mage": {"name": "Mage", "description": "Arcane caster with destructive spells.", "starting_skill": "firebolt", "skills": ["firebolt", "frost_lance", "inferno"]},
    "rogue": {"name": "Rogue", "description": "Agile striker who weakens enemies over time.", "starting_skill": "shadow_strike", "skills": ["shadow_strike", "crippling_cut", "venom_flurry"]},
}

SKILLS = {
    "power_strike": {"name": "Power Strike", "cost": 2, "power": 1.8, "level": 1},
    "shield_break": {"name": "Shield Break", "cost": 3, "power": 1.5, "level": 2, "effect": {"kind": "bleed", "damage": 2, "turns": 2}},
    "quake": {"name": "Quake", "cost": 5, "power": 2.3, "level": 4},
    "aimed_shot": {"name": "Aimed Shot", "cost": 2, "power": 1.8, "level": 1},
    "poison_arrow": {"name": "Poison Arrow", "cost": 3, "power": 1.2, "level": 2, "effect": {"kind": "poison", "damage": 3, "turns": 3}},
    "piercing_volley": {"name": "Piercing Volley", "cost": 5, "power": 2.2, "level": 4},
    "firebolt": {"name": "Firebolt", "cost": 2, "power": 1.7, "level": 1, "effect": {"kind": "burn", "damage": 3, "turns": 2}},
    "frost_lance": {"name": "Frost Lance", "cost": 3, "power": 1.5, "level": 2, "effect": {"kind": "frost", "damage": 1, "turns": 2}},
    "inferno": {"name": "Inferno", "cost": 5, "power": 2.4, "level": 4, "effect": {"kind": "burn", "damage": 5, "turns": 2}},
    "shadow_strike": {"name": "Shadow Strike", "cost": 2, "power": 1.7, "level": 1, "effect": {"kind": "bleed", "damage": 2, "turns": 2}},
    "crippling_cut": {"name": "Crippling Cut", "cost": 3, "power": 1.4, "level": 2, "effect": {"kind": "frost", "damage": 2, "turns": 2}},
    "venom_flurry": {"name": "Venom Flurry", "cost": 5, "power": 2.0, "level": 4, "effect": {"kind": "poison", "damage": 4, "turns": 3}},
}


def skill_damage(player, enemy, skill):
    damage = max(1, int(player.attack * skill["power"]) - enemy.defense)
    if player.class_name == "mage":
        damage += max(1, player.level // 2)
    return damage
