from dataclasses import dataclass, asdict

@dataclass
class Player:
    name: str = "Wanderer"
    x: int = 20
    y: int = 8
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
    quest_taken: bool = False
    relic_found: bool = False

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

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
