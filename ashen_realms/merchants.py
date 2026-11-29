"""Deterministic traveling merchant appearances and daily stock."""
import random

GOODS = ("Moonsteel blade", "Ranger's bow", "Ashguard mail", "Warden plate")


def merchant_for(seed, tick, region):
    """Return the caravan for this world day, or None outside its hours."""
    if region != "ashenwood":
        return None
    tick = max(0, int(tick))
    hour = (tick % 144) // 6
    if not 6 <= hour < 18:
        return None
    day = tick // 144 + 1
    rng = random.Random(int(seed) + day * 7919 + 431)
    if rng.random() >= 0.58:
        return None
    return {
        "id": f"cinder-caravan:{day}",
        "name": "The Cinder Caravan",
        "day": day,
        "stock": rng.sample(GOODS, k=2),
    }
