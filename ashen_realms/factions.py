"""Faction reputation rules for the frontier."""
FACTIONS = {
    "cinderwatch": {"name": "Cinderwatch Compact", "description": "Settlers, traders and keepers of the last safe walls."},
    "ashwardens": {"name": "Ashenwood Wardens", "description": "Rangers who patrol the dead forest and its old roads."},
    "fenfolk": {"name": "Blackfen Kin", "description": "Herbalists, ferrymen and scavengers who endure the marsh."},
}
MIN_REPUTATION = -100
MAX_REPUTATION = 100


def reputation_value(player, faction):
    if faction not in FACTIONS:
        raise ValueError("Unknown faction: " + str(faction))
    reputations = getattr(player, "faction_reputation", {})
    if not isinstance(reputations, dict):
        return 0
    try:
        return max(MIN_REPUTATION, min(MAX_REPUTATION, int(reputations.get(faction, 0))))
    except (TypeError, ValueError):
        return 0


def change_reputation(player, faction, amount):
    """Apply a bounded reputation change and return (new value, actual delta)."""
    if faction not in FACTIONS:
        raise ValueError("Unknown faction: " + str(faction))
    before = reputation_value(player, faction)
    after = max(MIN_REPUTATION, min(MAX_REPUTATION, before + int(amount)))
    if not isinstance(getattr(player, "faction_reputation", None), dict):
        player.faction_reputation = {}
    player.faction_reputation[faction] = after
    return after, after - before


def standing_for(value):
    if value >= 60:
        return "Exalted"
    if value >= 25:
        return "Trusted"
    if value >= 5:
        return "Friendly"
    if value <= -60:
        return "Hunted"
    if value <= -25:
        return "Hostile"
    if value <= -5:
        return "Wary"
    return "Neutral"


def shop_discount(player, faction="cinderwatch"):
    """Return a percentage discount based on positive local reputation."""
    value = reputation_value(player, faction)
    return min(15, value // 5) if value > 0 else 0
