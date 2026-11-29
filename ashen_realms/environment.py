"""Deterministic day/night and weather simulation."""
import random

WEATHER = {
    "clear": {"label": "Clear", "visibility": 6, "encounter": 0.0},
    "fog": {"label": "Dense fog", "visibility": 3, "encounter": 0.04},
    "rain": {"label": "Rain", "visibility": 5, "encounter": 0.02},
    "storm": {"label": "Thunderstorm", "visibility": 2, "encounter": 0.07},
}


def world_time(tick):
    """Convert action ticks into a 24-hour clock and a one-based day."""
    tick = max(0, int(tick))
    hour = (tick // 6) % 24
    day = tick // 144 + 1
    if 6 <= hour < 11:
        period = "Morning"
    elif 11 <= hour < 17:
        period = "Day"
    elif 17 <= hour < 21:
        period = "Dusk"
    else:
        period = "Night"
    return {"day": day, "hour": hour, "period": period, "clock": f"{hour:02d}:00"}


def weather_for(seed, tick, region):
    """Weather changes every six in-game hours and is reproducible from the save."""
    slot = max(0, int(tick)) // 36
    region_offset = 0 if region == "ashenwood" else 7919
    rng = random.Random(int(seed) + slot * 104729 + region_offset)
    weights = (0.52, 0.22, 0.19, 0.07) if region == "ashenwood" else (0.28, 0.34, 0.25, 0.13)
    key = rng.choices(tuple(WEATHER), weights=weights, k=1)[0]
    return {"key": key, **WEATHER[key]}
