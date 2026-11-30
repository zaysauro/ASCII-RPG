"""Unique relic equipment and safe stat-bonus management."""

RELICS = {
    "emberheart": {"name": "Emberheart", "description": "+6 maximum HP", "attack": 0, "defense": 0, "max_hp": 6, "max_mp": 0},
    "fenwhisper": {"name": "Fenwhisper", "description": "+3 maximum MP and +1 defense", "attack": 0, "defense": 1, "max_hp": 0, "max_mp": 3},
    "warden_sigil": {"name": "Warden's Sigil", "description": "+2 attack and +2 defense", "attack": 2, "defense": 2, "max_hp": 0, "max_mp": 0},
    "mireglass_crown": {"name": "Mireglass Crown", "description": "+1 attack, +1 defense and +2 maximum MP", "attack": 1, "defense": 1, "max_hp": 0, "max_mp": 2},
}

def _apply(player, relic_id, direction):
    relic = RELICS[relic_id]
    player.attack += direction * relic["attack"]
    player.defense += direction * relic["defense"]
    player.max_hp = max(1, player.max_hp + direction * relic["max_hp"])
    player.max_mp = max(0, player.max_mp + direction * relic["max_mp"])
    player.hp = min(player.hp, player.max_hp)
    player.mp = min(player.mp, player.max_mp)

def equip_relic(player, relic_id):
    if relic_id not in RELICS:
        return False, "That relic is unknown."
    if relic_id not in player.relics_owned:
        return False, "You do not possess that relic."
    if player.equipped_relic == relic_id:
        return False, "That relic is already equipped."
    if player.equipped_relic in RELICS:
        _apply(player, player.equipped_relic, -1)
    _apply(player, relic_id, 1)
    player.equipped_relic = relic_id
    return True, "Equipped " + RELICS[relic_id]["name"] + "."

def unequip_relic(player):
    if player.equipped_relic not in RELICS:
        return False, "No relic is equipped."
    relic_id = player.equipped_relic
    _apply(player, relic_id, -1)
    player.equipped_relic = ""
    return True, "Unequipped " + RELICS[relic_id]["name"] + "."
