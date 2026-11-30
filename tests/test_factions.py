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
        self.assertEqual(shop_discount(player), 15)
        change_reputation(player, "cinderwatch", 100)
        self.assertEqual(shop_discount(player), 15)

    def test_legacy_save_migrates_all_reputation_and_contract_fields(self):
        player = Player.from_dict({"name": "Legacy", "faction_reputation": {"cinderwatch": "bad"}})
        self.assertEqual(player.faction_reputation, {"cinderwatch": 0, "ashwardens": 0, "fenfolk": 0})
        self.assertEqual(player.ashwood_kills, 0)
        self.assertFalse(player.wardens_quest_taken)
        self.assertFalse(player.wardens_quest_done)

    def test_contract_progress_survives_save_round_trip(self):
        player = Player(ashwood_kills=2, wardens_quest_taken=True)
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.ashwood_kills, 2)
        self.assertTrue(restored.wardens_quest_taken)

    def test_unknown_faction_is_rejected(self):
        player = Player()
        with self.assertRaises(ValueError):
            change_reputation(player, "unknown", 5)
        with self.assertRaises(ValueError):
            reputation_value(player, "unknown")


if __name__ == "__main__":
    unittest.main()
