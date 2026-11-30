import unittest

from ashen_realms.entities import Player
from ashen_realms.factions import (
    change_reputation,
    reputation_value,
    shop_discount,
    standing_for,
)


class FactionTests(unittest.TestCase):
    def test_reputation_defaults_and_save_round_trip(self):
        player = Player()
        self.assertEqual(reputation_value(player, "cinderwatch"), 0)
        change_reputation(player, "fenfolk", 18)
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(reputation_value(restored, "fenfolk"), 18)
        self.assertEqual(reputation_value(restored, "ashwardens"), 0)

    def test_reputation_is_clamped(self):
        player = Player()
        value, delta = change_reputation(player, "cinderwatch", 150)
        self.assertEqual(value, 100)
        self.assertEqual(delta, 100)
        value, delta = change_reputation(player, "cinderwatch", -250)
        self.assertEqual(value, -100)
        self.assertEqual(delta, -200)

    def test_standing_thresholds(self):
        self.assertEqual(standing_for(0), "Neutral")
        self.assertEqual(standing_for(5), "Friendly")
        self.assertEqual(standing_for(25), "Trusted")
        self.assertEqual(standing_for(60), "Exalted")
        self.assertEqual(standing_for(-25), "Hostile")
        self.assertEqual(standing_for(-60), "Hunted")

    def test_market_discount_caps_at_fifteen_percent(self):
        player = Player()
        change_reputation(player, "cinderwatch", 90)
        self.assertEqual(shop_discount(player), 9)
        change_reputation(player, "cinderwatch", 100)
        self.assertEqual(shop_discount(player), 15)

    def test_unknown_faction_is_rejected(self):
        player = Player()
        with self.assertRaises(ValueError):
            change_reputation(player, "unknown", 5)
        with self.assertRaises(ValueError):
            reputation_value(player, "unknown")


if __name__ == "__main__":
    unittest.main()
