"""Wilderness camping and recovery rules."""


def camp(player):
    """Spend supplies and rest for one in-game hour in the wilderness."""
    if player.resources.get("wood", 0) < 2:
        return False, "You need 2 wood to build a campfire."
    if player.hp >= player.max_hp and player.mp >= player.max_mp:
        return False, "You are already fully rested."

    player.resources["wood"] -= 2
    player.world_tick += 6
    healed = min(12, player.max_hp - player.hp)
    restored_mp = min(4, player.max_mp - player.mp)
    player.hp += healed
    player.mp += restored_mp
    gains = []
    if healed:
        gains.append(f"{healed} HP")
    if restored_mp:
        gains.append(f"{restored_mp} MP")
    return True, "You rest beside a small fire and recover " + " and ".join(gains) + "."
