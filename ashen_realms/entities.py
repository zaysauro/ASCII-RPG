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

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        allowed = cls.__dataclass_fields__.keys()
        values = {k: v for k, v in data.items() if k in allowed}
        # Backward-compatible defaults for saves created in v0.1.
        values.setdefault("region", "ashenwood")
        values.setdefault("inventory", [])
        values.setdefault("fen_herbs", 0)
        values.setdefault("blackfen_kills", 0)
        values.setdefault("herbs_quest_taken", False)
        values.setdefault("herbs_quest_done", False)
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
            messages.append(f"LEVEL UP! You reached level {self.level}.")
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
