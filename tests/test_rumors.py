import unittest

from ashen_realms.npcs import rumor_for


class RumorTests(unittest.TestCase):
    def test_rumor_is_stable_for_the_entire_in_game_day(self):
        first = rumor_for(912, 36, "ashenwood")
        later = rumor_for(912, 140, "ashenwood")
        self.assertEqual(first, later)
        self.assertEqual(first["day"], 1)

    def test_rumor_changes_with_the_day_or_seed(self):
        day_one = rumor_for(912, 36, "ashenwood")
        day_two = rumor_for(912, 180, "ashenwood")
        other_seed = rumor_for(913, 36, "ashenwood")
        self.assertNotEqual(day_one["id"], day_two["id"])
        self.assertNotEqual(day_one, other_seed)

    def test_regions_have_distinct_rumor_pools(self):
        ash = rumor_for(912, 36, "ashenwood")
        fen = rumor_for(912, 36, "blackfen")
        self.assertEqual(ash["region"], "ashenwood")
        self.assertEqual(fen["region"], "blackfen")
        self.assertNotEqual(ash["title"], fen["title"])

    def test_rumor_contains_readable_story(self):
        rumor = rumor_for(1, 0, "blackfen")
        self.assertTrue(rumor["title"])
        self.assertGreater(len(rumor["text"]), 30)
        self.assertIn("blackfen:1:", rumor["id"])

    def test_unknown_region_is_rejected(self):
        with self.assertRaises(ValueError):
            rumor_for(1, 0, "unknown")


if __name__ == "__main__":
    unittest.main()
