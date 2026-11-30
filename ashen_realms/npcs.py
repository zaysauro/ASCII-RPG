"""Time-based NPC routines for the living world of Ashen Realms."""
from .environment import world_time

NPC_SCHEDULES = {
    "keeper": {
        "name": "Cinderwatch Keeper",
        "hours": (6, 22),
        "activities": (
            (6, 10, "lighting the settlement lanterns"),
            (10, 17, "keeping the market and settlement records"),
            (17, 22, "watching the last fires before closing the gate"),
        ),
        "greetings": {
            "morning": "The keeper rubs sleep from his eyes. 'The day is young, but the catacombs never rest.'",
            "day": "The keeper studies a weathered ledger. 'Every road brings another warning.'",
            "evening": "The keeper lowers his voice. 'Be quick. The old stones stir after dark.'",
        },
        "away": "The keeper has retired behind the locked shutters. He will return after dawn.",
    },
    "ranger": {
        "name": "Ashenwood Ranger",
        "hours": (5, 20),
        "activities": (
            (5, 11, "scouting the eastern treeline"),
            (11, 17, "watching the road to the Blackfen"),
            (17, 20, "returning from the evening patrol"),
        ),
        "greetings": {
            "morning": "The ranger checks fresh tracks. 'Something crossed the road before sunrise.'",
            "day": "The ranger watches the treeline. 'Keep your distance from the drowned sentinels.'",
            "evening": "The ranger tightens a weathered cloak. 'The fen grows bold when the light fades.'",
        },
        "away": "The ranger is beyond the treeline on a night patrol. No answer comes from the watch post.",
    },
    "herbalist": {
        "name": "Blackfen Herbalist",
        "hours": (6, 19),
        "activities": (
            (6, 11, "gathering dew-soaked herbs"),
            (11, 16, "sorting remedies beneath a canvas awning"),
            (16, 19, "sealing the day's gathered plants"),
        ),
        "greetings": {
            "morning": "The herbalist sorts fresh leaves. 'The marsh gives its best before noon.'",
            "day": "The herbalist crushes a dark root. 'Even poison has a use, if you know the measure.'",
            "evening": "The herbalist ties the last bundles. 'The paths are no place for gathering after dusk.'",
        },
        "away": "The herbalist has returned to a shelter deeper in the fen. The gathering station is empty.",
    },
}


def npc_schedule(npc, tick):
    """Return a deterministic activity snapshot for an NPC at a world tick."""
    if npc not in NPC_SCHEDULES:
        raise ValueError("Unknown NPC: " + str(npc))
    data = NPC_SCHEDULES[npc]
    time = world_time(tick)
    hour = time["hour"]
    start, end = data["hours"]
    activity = next(
        (label for begin, finish, label in data["activities"] if begin <= hour < finish),
        "resting",
    )
    available = start <= hour < end
    if time["period"] == "Morning":
        greeting_key = "morning"
    elif time["period"] == "Day":
        greeting_key = "day"
    else:
        greeting_key = "evening"
    return {
        "id": npc,
        "name": data["name"],
        "day": time["day"],
        "hour": hour,
        "available": available,
        "activity": activity if available else "resting",
        "greeting": data["greetings"][greeting_key] if available else data["away"],
        "away": data["away"],
    }
