import random
from .entities import Enemy

ENEMIES = [
    ("Ashen wolf", 12, 5, 1, 9, 5, "w"),
    ("Grave robber", 16, 6, 2, 12, 8, "r"),
    ("Hollow knight", 24, 8, 3, 18, 14, "K"),
]

def random_enemy():
    return Enemy(*random.choice(ENEMIES))

def player_damage(player, enemy):
    return max(1, player.attack + random.randint(-2, 2) - enemy.defense)

def enemy_damage(player, enemy):
    return max(1, enemy.attack + random.randint(-1, 2) - player.defense)
