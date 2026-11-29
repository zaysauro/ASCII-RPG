import unittest
from ashen_realms.entities import Player, Enemy
from ashen_realms.world import build_world, can_walk
from ashen_realms.combat import player_damage, enemy_damage

class CoreTests(unittest.TestCase):
    def test_player_levels_up(self):
        player = Player()
        self.assertTrue(player.gain_xp(20))
        self.assertEqual(player.level, 2)
        self.assertEqual(player.max_hp, 35)

    def test_world_has_landmarks(self):
        tiles = {tile for row in build_world() for tile in row}
        self.assertTrue({"V", "C", "S"}.issubset(tiles))

    def test_boundaries_are_blocked(self):
        self.assertFalse(can_walk(build_world(), 0, 0))

    def test_combat_damage_minimum(self):
        player = Player()
        enemy = Enemy("Rat", 1, 1, 99, 1, 1)
        self.assertGreaterEqual(player_damage(player, enemy), 1)
        self.assertGreaterEqual(enemy_damage(player, enemy), 1)

if __name__ == "__main__":
    unittest.main()
