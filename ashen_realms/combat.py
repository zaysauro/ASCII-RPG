import random
from .entities import Enemy

ENEMIES = {
    "ashenwood": [
        ("Ashen wolf", 12, 5, 1, 9, 5, "w"),
        ("Grave robber", 16, 6, 2, 12, 8, "r"),
        ("Hollow knight", 24, 8, 3, 18, 14, "K"),
    ],
    "blackfen": [
        ("Fen stalker", 20, 7, 2, 16, 11, "f"),
        ("Bog wraith", 25, 8, 3, 20, 15, "W"),
        ("Drowned sentinel", 32, 10, 4, 28, 22, "D"),
    ],
}
def random_enemy(region="ashenwood"):
    return Enemy(*random.choice(ENEMIES.get(region, ENEMIES["ashenwood"])))
def player_damage(player, enemy):
    return max(1, player.attack + random.randint(-2, 2) - enemy.defense)
def enemy_damage(player, enemy):
    return max(1, enemy.attack + random.randint(-1, 2) - player.defense)
