import random
from .entities import Enemy

ENEMIES = {
    "ashenwood": [
        ("Ashen wolf", 12, 5, 1, 9, 5, "w", "aggressive"),
        ("Grave robber", 16, 6, 2, 12, 8, "r", "tactical"),
        ("Hollow knight", 24, 8, 3, 18, 14, "K", "guarded"),
    ],
    "blackfen": [
        ("Fen stalker", 20, 7, 2, 16, 11, "f", "aggressive"),
        ("Bog wraith", 25, 8, 3, 20, 15, "W", "caster"),
        ("Drowned sentinel", 32, 10, 4, 28, 22, "D", "guarded"),
    ],
}


def random_enemy(region="ashenwood"):
    return Enemy(*random.choice(ENEMIES.get(region, ENEMIES["ashenwood"])))


def player_damage(player, enemy):
    damage = max(1, player.attack + random.randint(-2, 2) - enemy.defense)
    if enemy.ai == "guarded" and random.random() < 0.25:
        damage = max(1, damage - 3)
    return damage


def enemy_damage(player, enemy):
    return max(1, enemy.attack + random.randint(-1, 2) - player.defense)


def enemy_turn(player, enemy):
    if enemy.ai == "guarded" and random.random() < 0.25:
        return 0, f"{enemy.name} braces behind its guard."
    if enemy.ai == "tactical" and random.random() < 0.3:
        damage = enemy_damage(player, enemy) + 2
        return damage, f"{enemy.name} finds an opening and strikes for {damage}."
    if enemy.ai == "caster" and random.random() < 0.35:
        damage = enemy_damage(player, enemy) + 1
        return damage, f"{enemy.name} releases a curse for {damage} damage."
    damage = enemy_damage(player, enemy)
    return damage, f"{enemy.name} hits you for {damage}."
