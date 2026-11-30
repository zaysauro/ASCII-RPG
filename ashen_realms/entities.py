from dataclasses import dataclass, asdict, field

@dataclass
class Player:
    name: str = "Wanderer"
    x: int = 20
    y: int = 8
    region: str = "ashenwood"
    hp: int = 30
    max_hp: int = 30
    mp: int = 8
    max_mp: int = 8
    attack: int = 6
    defense: int = 2
    level: int = 1
    xp: int = 0
    gold: int = 12
    potions: int = 2
    weapon: str = "Rusty sword"
    armor: str = "Tattered coat"
    inventory: list = field(default_factory=list)
    quest_taken: bool = False
    relic_found: bool = False
    fen_herbs: int = 0
    blackfen_kills: int = 0
    herbs_quest_taken: bool = False
    herbs_quest_done: bool = False
    class_name: str = "warrior"
    skill_points: int = 0
    learned_skills: list = field(default_factory=lambda: ["power_strike"])
    world_seed: int = 0
    explored_tiles: dict = field(default_factory=dict)
    resources: dict = field(default_factory=lambda: {"wood": 0, "ore": 0, "herbs": 0, "crystal": 0})
    gathered_nodes: list = field(default_factory=list)
    world_tick: int = 0
    world_events_seen: list = field(default_factory=list)
    faction_reputation: dict = field(default_factory=lambda: {"cinderwatch": 0, "ashwardens": 0, "fenfolk": 0})
    ashwood_kills: int = 0
    wardens_quest_taken: bool = False
    wardens_quest_done: bool = False
    sepulchre_depth: int = 1
    sepulchre_room_index: int = 0
    relics_owned: list = field(default_factory=list)
    equipped_relic: str = ""
    equipment_upgrades: dict = field(default_factory=dict)
    equipment_enchantments: dict = field(default_factory=dict)
    unidentified_items: list = field(default_factory=list)
    bestiary: dict = field(default_factory=dict)
    reliquary_room_index: int = 0
    reliquary_key: bool = False
    reliquary_secret_found: bool = False
    reliquary_cleared: bool = False

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        allowed = cls.__dataclass_fields__.keys()
        values = {k: v for k, v in data.items() if k in allowed}
        defaults = {
            "region": "ashenwood", "inventory": [], "fen_herbs": 0,
            "blackfen_kills": 0, "herbs_quest_taken": False,
            "herbs_quest_done": False, "class_name": "warrior",
            "skill_points": 0, "learned_skills": ["power_strike"],
            "world_seed": 0, "explored_tiles": {},
            "resources": {"wood": 0, "ore": 0, "herbs": 0, "crystal": 0},
            "gathered_nodes": [], "world_tick": 0, "world_events_seen": [],
            "faction_reputation": {"cinderwatch": 0, "ashwardens": 0, "fenfolk": 0},
            "ashwood_kills": 0, "wardens_quest_taken": False, "wardens_quest_done": False,
            "sepulchre_depth": 1, "sepulchre_room_index": 0,
            "relics_owned": [], "equipped_relic": "",
            "equipment_upgrades": {}, "equipment_enchantments": {}, "unidentified_items": [], "bestiary": {},
            "reliquary_room_index": 0, "reliquary_key": False,
            "reliquary_secret_found": False, "reliquary_cleared": False,
        }
        for key, value in defaults.items():
            values.setdefault(key, value)
        if values["class_name"] not in ("warrior", "ranger", "mage", "rogue"):
            values["class_name"] = "warrior"
        if not isinstance(values["explored_tiles"], dict):
            values["explored_tiles"] = {}
        if not isinstance(values["resources"], dict):
            values["resources"] = {"wood": 0, "ore": 0, "herbs": 0, "crystal": 0}
        else:
            values["resources"] = {key: max(0, int(values["resources"].get(key, 0))) for key in ("wood", "ore", "herbs", "crystal")}
        if not isinstance(values["gathered_nodes"], list):
            values["gathered_nodes"] = []
        if not isinstance(values["world_events_seen"], list):
            values["world_events_seen"] = []
        if not isinstance(values["faction_reputation"], dict):
            values["faction_reputation"] = {"cinderwatch": 0, "ashwardens": 0, "fenfolk": 0}
        else:
            clean_reputation = {}
            for key in ("cinderwatch", "ashwardens", "fenfolk"):
                try:
                    clean_reputation[key] = max(-100, min(100, int(values["faction_reputation"].get(key, 0))))
                except (TypeError, ValueError):
                    clean_reputation[key] = 0
            values["faction_reputation"] = clean_reputation
        try:
            values["ashwood_kills"] = max(0, int(values.get("ashwood_kills", 0)))
        except (TypeError, ValueError):
            values["ashwood_kills"] = 0
        for key, default, minimum, maximum in (("sepulchre_depth", 1, 1, 3), ("sepulchre_room_index", 0, 0, 5)):
            try:
                values[key] = max(minimum, min(maximum, int(values.get(key, default))))
            except (TypeError, ValueError):
                values[key] = default
        if not isinstance(values["relics_owned"], list):
            values["relics_owned"] = []
        values["relics_owned"] = list(dict.fromkeys(
            item for item in values["relics_owned"]
            if item in ("emberheart", "fenwhisper", "warden_sigil", "mireglass_crown")
        ))
        if not isinstance(values["equipped_relic"], str) or values["equipped_relic"] not in values["relics_owned"]:
            values["equipped_relic"] = ""
        if not isinstance(values["equipment_upgrades"], dict):
            values["equipment_upgrades"] = {}
        else:
            clean_upgrades = {}
            for name, level in values["equipment_upgrades"].items():
                try:
                    clean_upgrades[name] = max(0, min(3, int(level)))
                except (TypeError, ValueError):
                    continue
            values["equipment_upgrades"] = clean_upgrades
        if not isinstance(values["equipment_enchantments"], dict):
            values["equipment_enchantments"] = {}
        else:
            values["equipment_enchantments"] = {
                name: enchant for name, enchant in values["equipment_enchantments"].items()
                if isinstance(name, str) and enchant in ("keen", "warded", "arcane", "vital", "flame", "frost", "storm", "venom")
            }
        if not isinstance(values["unidentified_items"], list):
            values["unidentified_items"] = []
        values["unidentified_items"] = list(dict.fromkeys(
            name for name in values["unidentified_items"] if isinstance(name, str)
        ))
        if not isinstance(values["bestiary"], dict):
            values["bestiary"] = {}
        else:
            clean_bestiary = {}
            for name, count in values["bestiary"].items():
                if isinstance(name, str):
                    try:
                        clean_bestiary[name] = max(0, int(count))
                    except (TypeError, ValueError):
                        continue
            values["bestiary"] = clean_bestiary
        try:
            values["reliquary_room_index"] = max(0, min(7, int(values.get("reliquary_room_index", 0))))
        except (TypeError, ValueError):
            values["reliquary_room_index"] = 0
        for key in ("reliquary_key", "reliquary_secret_found", "reliquary_cleared"):
            values[key] = bool(values.get(key, False))
        try:
            values["world_tick"] = max(0, int(values.get("world_tick", 0)))
        except (TypeError, ValueError):
            values["world_tick"] = 0
        return cls(**values)

    def gain_xp(self, amount):
        self.xp += amount
        messages = []
        while self.xp >= self.level * 20:
            self.xp -= self.level * 20
            self.level += 1
            self.max_hp += 5
            self.max_mp += 2
            self.attack += 2
            self.hp = self.max_hp
            self.mp = self.max_mp
            self.skill_points += 1
            messages.append(f"LEVEL UP! You reached level {self.level}.")
            messages.append("You gained 1 skill point.")
        return messages

@dataclass
class Enemy:
    name: str
    hp: int
    attack: int
    defense: int
    xp: int
    gold: int
    glyph: str = "m"
    ai: str = "aggressive"
    status_effects: list = field(default_factory=list)
