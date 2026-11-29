import unittest
from ashen_realms.entities import Player, Enemy
from ashen_realms.world import build_world, can_walk
from ashen_realms.combat import player_damage, enemy_damage
from ashen_realms.items import item_data, roll_loot
from ashen_realms.dungeons import CATACOMB_ROOMS, ASHEN_WARDEN

class CoreTests(unittest.TestCase):
    def test_player_levels_up(self):
        player = Player()
        self.assertTrue(player.gain_xp(20))
        self.assertEqual(player.level, 2)
        self.assertEqual(player.max_hp, 35)

    def test_world_has_landmarks(self):
        tiles = {tile for row in build_world("ashenwood") for tile in row}
        self.assertTrue({"V", "C", "S", ">"} <= tiles)

    def test_blackfen_has_return_gate_and_landmarks(self):
        world = build_world("blackfen")
        tiles = {tile for row in world for tile in row}
        self.assertTrue({"<", "R", "H"} <= tiles)
        self.assertTrue(can_walk(world, 2, 8))

    def test_region_gate_is_reachable(self):
        world = build_world("ashenwood")
        self.assertTrue(all(can_walk(world, x, 8) for x in range(20, 39)))

    def test_boundaries_are_blocked(self):
        self.assertFalse(can_walk(build_world(), 0, 0))

    def test_combat_damage_minimum(self):
        player = Player()
        enemy = Enemy("Rat", 1, 1, 99, 1, 1)
        self.assertGreaterEqual(player_damage(player, enemy), 1)
        self.assertGreaterEqual(enemy_damage(player, enemy), 1)

    def test_equipment_catalogue(self):
        self.assertEqual(item_data("Iron longsword")["attack"], 3)
        self.assertEqual(item_data("Ashguard mail")["defense"], 4)

    def test_old_save_defaults_are_migrated(self):
        old_save = {"name": "Old Wanderer", "hp": 20}
        player = Player.from_dict(old_save)
        self.assertEqual(player.region, "ashenwood")
        self.assertEqual(player.blackfen_kills, 0)
        self.assertEqual(player.inventory, [])

    def test_catacombs_have_two_chambers_and_a_boss(self):
        self.assertEqual(len(CATACOMB_ROOMS), 2)
        boss = ASHEN_WARDEN()
        self.assertEqual(boss.name, "ASHEN WARDEN")
        self.assertGreater(boss.hp, 0)
        self.assertEqual(boss.glyph, "W")

    def test_boss_factory_returns_fresh_instances(self):
        first, second = ASHEN_WARDEN(), ASHEN_WARDEN()
        first.hp = 1
        self.assertNotEqual(first.hp, second.hp)

if __name__ == "__main__":
    unittest.main()
