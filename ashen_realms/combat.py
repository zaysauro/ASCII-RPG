import random
from .entities import Enemy
from .items import item_data, equipment_enchantment_bonus, equipment_set_bonus

ENEMIES = {
    "ashenwood": [
        ("Ashen wolf", 12, 5, 1, 9, 5, "w", "aggressive"),
        ("Grave robber", 16, 6, 2, 12, 8, "r", "tactical"),
        ("Hollow knight", 24, 8, 3, 18, 14, "K", "guarded"),
    ],
    "blackfen": [
        ("Fen stalker", 20, 7, 2, 16, 11, "f", "aggressive"),
        ("Bog wraith", 25, 8, 3, 20, 15, "W", "caster"),
        ("Drowned sentinel", 32, 10, 4, 28, 22, "D", "guarded"),
    ],
}


def random_enemy(region="ashenwood"):
    return Enemy(*random.choice(ENEMIES.get(region, ENEMIES["ashenwood"])))


def equipment_crit_chance(player):
    weapon = item_data(player.weapon)
    chance = weapon.get("crit_chance", 0) + equipment_enchantment_bonus(player, "weapon", "crit_chance")
    set_bonus = equipment_set_bonus(player)
    chance += set_bonus.get("crit_chance", 0)
    name = player.weapon.lower()
    if player.class_name == "ranger" and "bow" in name:
        chance += 0.05
    elif player.class_name == "rogue" and ("blade" in name or "sabre" in name):
        chance += 0.05
    return min(0.5, chance)


def equipment_damage_reduction(player):
    reduction = item_data(player.armor).get("damage_reduction", 0)
    reduction += equipment_enchantment_bonus(player, "armor", "damage_reduction")
    reduction += equipment_set_bonus(player).get("damage_reduction", 0)
    if player.class_name == "warrior":
        reduction += 0.05
    return min(0.5, reduction)


def equipment_mp_resistance(player):
    resistance = item_data(player.armor).get("mp_resistance", 0)
    resistance += equipment_enchantment_bonus(player, "armor", "mp_resistance")
    resistance += equipment_set_bonus(player).get("mp_resistance", 0)
    if player.class_name == "mage":
        resistance += 0.20
    return min(0.75, resistance)


ELEMENTAL_PROFILES = {
    "ashen wolf": {"weak": ("flame",), "resist": ("frost",)},
    "grave robber": {"weak": ("storm",), "resist": ()},
    "hollow knight": {"weak": ("storm",), "resist": ("flame",)},
    "fen stalker": {"weak": ("frost",), "resist": ("venom",)},
    "bog wraith": {"weak": ("flame",), "resist": ("venom",)},
    "drowned sentinel": {"weak": ("storm",), "resist": ("frost",)},
    "ashen warden": {"weak": ("storm",), "resist": ("flame",)},
    "fen-crowned regent": {"weak": ("flame",), "resist": ("frost",)},
    "heartwood stag": {"weak": ("flame",), "resist": ("storm",)},
    "mirebound colossus": {"weak": ("storm",), "resist": ("frost",)},
}


def enemy_element_profile(enemy):
    name = enemy.name.lower()
    for known, profile in ELEMENTAL_PROFILES.items():
        if known in name:
            return profile
    return {"weak": (), "resist": ()}


def player_damage(player, enemy):
    damage = max(1, player.attack + equipment_set_bonus(player).get("attack", 0) + random.randint(-2, 2) - enemy.defense)
    element = player.equipment_enchantments.get(player.weapon)
    profile = enemy_element_profile(enemy)
    if element in ("flame", "frost", "storm", "venom"):
        if element in profile["weak"]:
            damage = max(1, int(damage * 1.5))
        elif element in profile["resist"]:
            damage = max(1, int(damage * 0.5))
    if random.random() < equipment_crit_chance(player):
        damage = max(1, int(damage * 1.5))
    if enemy.ai == "guarded" and random.random() < 0.25:
        damage = max(1, damage - 3)
    return damage


def enemy_damage(player, enemy):
    return max(1, enemy.attack + random.randint(-1, 2) - player.defense)


def enemy_turn(player, enemy):
    if enemy.ai == "guarded" and random.random() < 0.25:
        return 0, f"{enemy.name} braces behind its guard."
    if enemy.ai == "tactical" and random.random() < 0.3:
        damage = enemy_damage(player, enemy) + 2
        return damage, f"{enemy.name} finds an opening and strikes for {damage}."
    if enemy.ai == "caster" and random.random() < 0.35:
        damage = enemy_damage(player, enemy) + 1
        return damage, f"{enemy.name} releases a curse for {damage} damage."
    damage = enemy_damage(player, enemy)
    return damage, f"{enemy.name} hits you for {damage}."

INTENT_LABELS = {
    "attack": "is watching for an opening",
    "lunge": "is preparing a lunging strike",
    "feint": "is shifting into a deceptive stance",
    "hex": "is gathering a mana-draining curse",
    "bash": "is winding up a shield bash",
    "heavy": "is raising its weapon for a crushing blow",
    "sweep": "is drawing the tide into a wide sweep",
    "surge": "is summoning a surge of black water",
    "gravebrand": "is tracing a burning rune in the air",
    "oathbreaker": "is bracing for an oathbreaker charge",
}


def enemy_intent(enemy):
    """Describe the next enemy action so the player can react before it resolves."""
    turn = getattr(enemy, "combat_turn", 0)
    name = enemy.name.lower()
    if "fen-crowned regent" in name:
        pattern = ("sweep", "hex", "surge")
        intent = pattern[turn % len(pattern)]
    elif "ashen warden" in name:
        pattern = ("gravebrand", "heavy", "hex")
        intent = pattern[turn % len(pattern)]
    elif "mired knight" in name:
        pattern = ("oathbreaker", "bash", "heavy")
        intent = pattern[turn % len(pattern)]
    elif enemy.ai == "caster":
        intent = "hex" if turn % 2 == 0 else "attack"
    elif enemy.ai == "tactical":
        intent = "feint" if turn % 2 == 0 else "attack"
    elif enemy.ai == "guarded":
        intent = "bash" if turn % 3 == 0 else "attack"
    else:
        intent = "lunge" if turn % 3 == 0 else "attack"
    return {"kind": intent, "label": INTENT_LABELS[intent], "special": intent != "attack"}


def resolve_enemy_intent(player, enemy, intent, guarding=False):
    """Resolve a previously telegraphed action. Returns HP damage, message and MP drain."""
    kind = intent["kind"] if isinstance(intent, dict) else str(intent)
    defense = player.defense + equipment_set_bonus(player).get("defense", 0)
    bonus = 0
    mp_drain = 0
    if kind in ("heavy", "sweep", "surge", "gravebrand", "oathbreaker"):
        bonus = 4
    elif kind == "lunge":
        bonus = 2
    elif kind == "feint":
        defense = max(0, defense - 2)
    elif kind == "hex":
        mp_drain = min(player.mp, 3)
    elif kind == "bash":
        bonus = 1
    raw = max(1, enemy.attack + random.randint(-1, 2) - defense + bonus)
    reduction = equipment_damage_reduction(player)
    raw = max(1, int(raw * (1 - reduction))) if raw > 0 else 0
    if kind == "hex":
        mp_drain = max(0, int(mp_drain * (1 - equipment_mp_resistance(player))))
    if guarding:
        raw = max(0, raw // 3)
        mp_drain = (mp_drain + 1) // 2
    player.mp = max(0, player.mp - mp_drain)
    damage = raw
    if kind == "attack":
        message = f"{enemy.name} hits you for {damage}."
    elif kind == "hex":
        message = f"{enemy.name} releases a draining hex for {damage} damage and {mp_drain} MP."
    else:
        message = f"{enemy.name} uses {kind.replace('_', ' ')} for {damage} damage."
    if guarding:
        message += " Your guard absorbs most of the impact."
    enemy.combat_turn = getattr(enemy, "combat_turn", 0) + 1
    return damage, message, mp_drain

