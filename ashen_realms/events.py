"""Seeded wilderness events with persistent one-time resolution."""
import random

EVENTS = (
    {"key": "supply_cache", "name": "Abandoned supply cache", "message": "You find a weatherproof cache beneath a fallen cart.", "gold": (3, 9), "resource": ("herbs", 1, 2)},
    {"key": "pilgrims", "name": "Ash pilgrims", "message": "A pair of ash pilgrims share a quiet blessing. Your spirit steadies.", "mp": 3},
    {"key": "scavengers", "name": "Scavenger remains", "message": "You discover the remains of a scavenger's pack.", "gold": (1, 5), "resource": ("wood", 1, 2)},
    {"key": "old_waystone", "name": "Forgotten waystone", "message": "A forgotten waystone hums beneath your hand. Its warmth closes your wounds.", "hp": 8},
)

RARE_EVENTS = (
    {"key": "starfall", "name": "The Starfall Scar", "message": "A shard of fallen starlight lies embedded in the black earth.", "gold": (8, 14), "resource": ("crystal", 2, 3), "rarity": "rare"},
    {"key": "sealed_coffer", "name": "The Sealed King's Coffer", "message": "Beneath a cairn, you uncover a royal coffer untouched by the ash.", "gold": (18, 26), "resource": ("ore", 2, 3), "rarity": "rare"},
    {"key": "heartwood_champion", "name": "The Heartwood Stag", "message": "A crown of ember-lit branches parts the dead trees. The ancient guardian has found you.", "rarity": "rare", "boss": {"name": "Heartwood Stag", "hp": 58, "attack": 11, "defense": 4, "xp": 55, "gold": 35, "glyph": "H", "ai": "guarded"}},
    {"key": "mire_colossus", "name": "The Mirebound Colossus", "message": "The marsh floor ruptures. A drowned giant rises, dragging chains of black iron.", "rarity": "rare", "boss": {"name": "Mirebound Colossus", "hp": 76, "attack": 13, "defense": 5, "xp": 75, "gold": 48, "glyph": "M", "ai": "caster"}},
    {"key": "spirit_well", "name": "The Spirit Well", "message": "Pale fire dances above an ancient well. Its waters restore what the road has taken.", "hp": 14, "mp": 6, "resource": ("crystal", 1, 2), "rarity": "rare"},
)


def event_for(seed, tick, region):
    """Return the same possible event for each 3-hour world-time window."""
    slot = max(0, int(tick)) // 18
    region_offset = 0 if region == "ashenwood" else 15401
    rng = random.Random(int(seed) + slot * 65537 + region_offset)
    roll = rng.random()
    if roll < 0.045:
        event = dict(rng.choice(RARE_EVENTS))
    elif roll < 0.365:
        event = dict(rng.choice(EVENTS))
    else:
        return None
    event["id"] = f"{region}:{slot}:{event['key']}"
    return event


def resolve_event(player, event):
    """Apply an event reward and return a concise result message."""
    rewards = []
    if "gold" in event:
        amount = sum(event["gold"]) // 2
        player.gold += amount
        rewards.append(f"{amount} gold")
    if "resource" in event:
        resource, low, high = event["resource"]
        amount = low if low == high else low + (high - low) // 2
        player.resources[resource] = player.resources.get(resource, 0) + amount
        rewards.append(f"{amount} {resource}")
    if "mp" in event:
        restored = min(event["mp"], player.max_mp - player.mp)
        player.mp += restored
        if restored:
            rewards.append(f"{restored} MP")
    if "hp" in event:
        restored = min(event["hp"], player.max_hp - player.hp)
        player.hp += restored
        if restored:
            rewards.append(f"{restored} HP")
    suffix = " Rewards: " + ", ".join(rewards) + "." if rewards else " You are already at full strength."
    return event["message"] + suffix
