import unittest
from ashen_realms.entities import Player, Enemy
from ashen_realms.world import build_world, can_walk, draw_world, reveal_area
from ashen_realms.combat import player_damage, enemy_damage, enemy_intent, resolve_enemy_intent, equipment_crit_chance, equipment_damage_reduction, equipment_mp_resistance
from ashen_realms.items import item_data, roll_loot, equip_item, boss_drop, RARITY_LABELS, identify_item, forge_upgrade, enchant_item, equipment_set_bonus, equipment_enchantment_bonus
from ashen_realms.dungeons import CATACOMB_ROOMS, ASHEN_WARDEN, generate_sepulchre, render_sepulchre_map
from ashen_realms.blackfen_dungeon import generate_reliquary, render_reliquary_map, reliquary_enemy
from ashen_realms.progression import CLASSES, SKILLS, skill_damage
from ashen_realms.combat import enemy_turn
from ashen_realms.crafting import RECIPES, RESOURCE_TILES, craft, harvest
from ashen_realms.environment import world_time, weather_for
from ashen_realms.events import event_for, resolve_event
from ashen_realms.camping import camp
from ashen_realms.merchants import merchant_for
from ashen_realms.npcs import npc_schedule
from ashen_realms.relics import RELICS, equip_relic, unequip_relic


class CoreTests(unittest.TestCase):
    def test_rare_wilderness_events_are_seeded_and_reward_materials(self):
        rare = None
        for tick in range(0, 18 * 2000, 18):
            candidate = event_for(912, tick, "ashenwood")
            if candidate and candidate.get("rarity") == "rare":
                rare = candidate
                break
        self.assertIsNotNone(rare)
        self.assertEqual(rare, event_for(912, tick, "ashenwood"))
        self.assertTrue(rare["id"].startswith("ashenwood:"))
        player = Player()
        message = resolve_event(player, rare)
        self.assertIn(rare["message"], message)
        self.assertGreater(player.gold, 12)
        self.assertGreater(player.resources.get("crystal", 0) + player.resources.get("ore", 0), 0)

    def test_regional_bosses_have_unique_legendary_rewards(self):
        heartwood = next(event for tick in range(0, 18 * 5000, 18)
                         for event in [event_for(912, tick, "ashenwood")]
                         if event and event.get("boss", {}).get("name") == "Heartwood Stag")
        colossus = next(event for tick in range(0, 18 * 5000, 18)
                        for event in [event_for(912, tick, "blackfen")]
                        if event and event.get("boss", {}).get("name") == "Mirebound Colossus")
        self.assertEqual(boss_drop(heartwood["boss"]["name"]), "Heartwood Longbow")
        self.assertEqual(boss_drop(colossus["boss"]["name"]), "Mirebound Bulwark")
        self.assertEqual(item_data("Heartwood Longbow")["rarity"], "legendary")
        self.assertEqual(item_data("Mirebound Bulwark")["defense"], 7)

    def test_player_levels_up(self):
        player = Player()
        self.assertTrue(player.gain_xp(20))
        self.assertEqual(player.level, 2)
        self.assertEqual(player.max_hp, 35)

    def test_world_has_landmarks(self):
        tiles = {tile for row in build_world("ashenwood", seed=42) for tile in row}
        self.assertTrue({"V", "C", "S", ">"} <= tiles)

    def test_blackfen_has_return_gate_and_landmarks(self):
        world = build_world("blackfen", seed=42)
        tiles = {tile for row in world for tile in row}
        self.assertTrue({"<", "R", "H", "D"} <= tiles)
        self.assertTrue(can_walk(world, 2, 8))
        self.assertTrue(can_walk(world, 34, 12))
        self.assertEqual(world[12][34], "D")

    def test_region_gate_is_reachable(self):
        world = build_world("ashenwood", seed=42)
        self.assertTrue(all(can_walk(world, x, 8) for x in range(20, 39)))

    def test_boundaries_are_blocked(self):
        self.assertFalse(can_walk(build_world(seed=42), 0, 0))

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

    def test_procedural_dungeon_is_deterministic(self):
        self.assertEqual(generate_sepulchre(912), generate_sepulchre(912))
        self.assertNotEqual(generate_sepulchre(912), generate_sepulchre(913))

    def test_procedural_dungeon_has_fixed_entrance_and_boss(self):
        rooms = generate_sepulchre(77)
        self.assertEqual(len(rooms), 7)
        self.assertEqual(rooms[0]["kind"], "entrance")
        self.assertEqual(rooms[-1]["kind"], "boss")
        self.assertEqual(generate_sepulchre(77, depth=1)[-1]["kind"], "stairs")
        self.assertEqual(generate_sepulchre(77, depth=2)[-1]["kind"], "stairs")
        self.assertEqual(sum(room["kind"] == "battle" for room in rooms), 2)

    def test_procedural_dungeon_contains_varied_encounters(self):
        kinds = {room["kind"] for room in generate_sepulchre(123)}
        self.assertTrue({"battle", "cache", "trap", "lore"} <= kinds)

    def test_rare_treasure_cache_is_seeded_and_rewards_unique_gear(self):
        layouts = [generate_sepulchre(seed, depth=2) for seed in range(100)]
        treasure_rooms = [room for rooms in layouts for room in rooms if room.get("treasure")]
        self.assertTrue(treasure_rooms)
        self.assertTrue(all(room["treasure_item"] == "Cinderstaff" for room in treasure_rooms))
        self.assertTrue(all(room["bonus_crystal"] in (1, 2) for room in treasure_rooms))
        self.assertTrue(all(generate_sepulchre(seed, depth=2) == generate_sepulchre(seed, depth=2) for seed in range(100)))

    def test_dungeon_depths_have_distinct_seeded_layouts(self):
        self.assertNotEqual(generate_sepulchre(44, depth=1), generate_sepulchre(44, depth=2))
        self.assertEqual(generate_sepulchre(44, depth=2), generate_sepulchre(44, depth=2))

    def test_legacy_save_gets_dungeon_progress_defaults(self):
        player = Player.from_dict({"name": "Old Wanderer"})
        self.assertEqual(player.sepulchre_depth, 1)
        self.assertEqual(player.sepulchre_room_index, 0)

    def test_dungeon_progress_is_clamped_when_loading_save(self):
        player = Player.from_dict({"sepulchre_depth": 99, "sepulchre_room_index": -8})
        self.assertEqual(player.sepulchre_depth, 3)
        self.assertEqual(player.sepulchre_room_index, 0)

    def test_dungeon_progress_survives_save_roundtrip(self):
        player = Player(sepulchre_depth=2, sepulchre_room_index=4)
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.sepulchre_depth, 2)
        self.assertEqual(restored.sepulchre_room_index, 4)

    def test_dungeon_map_displays_route_markers(self):
        rendered = render_sepulchre_map(generate_sepulchre(912))
        for marker in ("E", "!", "$", "^", "?", "W", "="):
            self.assertIn(marker, rendered)

    def test_four_classes_have_valid_starting_skills(self):
        self.assertEqual(set(CLASSES), {"warrior", "ranger", "mage", "rogue"})
        for profile in CLASSES.values():
            self.assertIn(profile["starting_skill"], profile["skills"])

    def test_level_up_grants_skill_point(self):
        player = Player()
        player.gain_xp(20)
        self.assertEqual(player.skill_points, 1)

    def test_legacy_save_gets_class_defaults(self):
        player = Player.from_dict({"name": "Legacy", "level": 3})
        self.assertEqual(player.class_name, "warrior")
        self.assertEqual(player.learned_skills, ["power_strike"])
        self.assertEqual(player.skill_points, 0)
        self.assertEqual(player.world_seed, 0)
        self.assertEqual(player.explored_tiles, {})

    def test_skill_damage_is_positive(self):
        player = Player()
        enemy = Enemy("Dummy", 20, 1, 99, 1, 1)
        self.assertGreaterEqual(skill_damage(player, enemy, SKILLS["power_strike"]), 1)

    def test_enemy_ai_archetypes_are_defined(self):
        for ai in ("aggressive", "guarded", "tactical", "caster"):
            damage, message = enemy_turn(Player(), Enemy("Test", 10, 3, 1, 1, 1, ai=ai))
            self.assertGreaterEqual(damage, 0)
            self.assertTrue(message)

    def test_world_generation_is_reproducible(self):
        self.assertEqual(build_world("ashenwood", seed=912), build_world("ashenwood", seed=912))
        self.assertNotEqual(build_world("ashenwood", seed=912), build_world("ashenwood", seed=913))

    def test_regions_use_distinct_seed_streams(self):
        self.assertNotEqual(build_world("ashenwood", seed=77), build_world("blackfen", seed=77))

    def test_exploration_reveals_only_nearby_tiles(self):
        explored = reveal_area(set(), 10, 8, radius=2)
        self.assertIn("10,8", explored)
        self.assertIn("12,8", explored)
        self.assertNotIn("13,8", explored)

    def test_map_hides_unknown_terrain_and_remembers_old_tiles(self):
        world = [["." for _ in range(9)] for _ in range(5)]
        player = Player(x=4, y=2)
        known = reveal_area(set(), 4, 2, radius=1)
        rendered = draw_world(world, player, known, radius=1)
        rows = rendered.splitlines()
        self.assertEqual(rows[0][0], " ")
        self.assertEqual(rows[2][4], "@")
        self.assertEqual(rows[2][3], ".")

    def test_exploration_survives_save_round_trip(self):
        player = Player(world_seed=1234, explored_tiles={"ashenwood": ["20,8", "21,8"]})
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.world_seed, 1234)
        self.assertEqual(restored.explored_tiles, player.explored_tiles)


    def test_resource_nodes_are_generated_deterministically(self):
        first = build_world("ashenwood", seed=505)
        second = build_world("ashenwood", seed=505)
        self.assertEqual(first, second)
        self.assertTrue(any(tile in RESOURCE_TILES for row in first for tile in row))
        fen = build_world("blackfen", seed=506)
        self.assertTrue(any(tile == "c" for row in fen for tile in row))

    def test_gathering_rewards_materials(self):
        result = harvest("w")
        self.assertEqual(result[0], "wood")
        self.assertIn(result[1], (1, 2, 3))
        self.assertIsNone(harvest("."))

    def test_crafting_consumes_materials_and_adds_equipment(self):
        player = Player(resources={"wood": 4, "ore": 0, "herbs": 1, "crystal": 0})
        success, message = craft(player, "ashwood_bow")
        self.assertTrue(success)
        self.assertIn("Ashwood bow", player.inventory)
        self.assertEqual(player.resources["wood"], 0)
        self.assertEqual(player.resources["herbs"], 0)

    def test_crafting_rejects_missing_materials_without_consuming(self):
        player = Player(resources={"wood": 3, "ore": 0, "herbs": 1, "crystal": 0})
        success, message = craft(player, "ashwood_bow")
        self.assertFalse(success)
        self.assertEqual(player.resources["wood"], 3)

    def test_crafting_consumable_adds_potion(self):
        player = Player(resources={"wood": 0, "ore": 0, "herbs": 2, "crystal": 1})
        before = player.potions
        success, _ = craft(player, "crystal_tonic")
        self.assertTrue(success)
        self.assertEqual(player.potions, before + 1)

    def test_gathering_inventory_survives_save_round_trip(self):
        player = Player(resources={"wood": 7, "ore": 2, "herbs": 4, "crystal": 1}, gathered_nodes=["ashenwood:3:4"])
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.resources, player.resources)
        self.assertEqual(restored.gathered_nodes, player.gathered_nodes)


    def test_legacy_save_gets_empty_material_bag(self):
        player = Player.from_dict({"name": "Before Crafting"})
        self.assertEqual(player.resources, {"wood": 0, "ore": 0, "herbs": 0, "crystal": 0})
        self.assertEqual(player.gathered_nodes, [])

    def test_crafting_duplicate_does_not_consume_materials(self):
        player = Player(resources={"wood": 4, "ore": 0, "herbs": 1, "crystal": 0}, inventory=["Ashwood bow"])
        before = dict(player.resources)
        success, _ = craft(player, "ashwood_bow")
        self.assertFalse(success)
        self.assertEqual(player.resources, before)

    def test_world_clock_advances_through_day_and_night(self):
        self.assertEqual(world_time(0)["clock"], "00:00")
        self.assertEqual(world_time(36)["period"], "Morning")
        self.assertEqual(world_time(66)["period"], "Day")
        self.assertEqual(world_time(108)["period"], "Dusk")
        self.assertEqual(world_time(126)["period"], "Night")
        self.assertEqual(world_time(144)["day"], 2)

    def test_weather_is_deterministic_and_region_aware(self):
        first = weather_for(123, 40, "ashenwood")
        self.assertEqual(first, weather_for(123, 40, "ashenwood"))
        self.assertIn(first["key"], ("clear", "fog", "rain", "storm"))
        fen = weather_for(123, 40, "blackfen")
        self.assertIn(fen["key"], ("clear", "fog", "rain", "storm"))

    def test_weather_uses_six_hour_forecast_windows(self):
        before_boundary = weather_for(77, 35, "ashenwood")
        at_boundary = weather_for(77, 36, "ashenwood")
        self.assertEqual(before_boundary, weather_for(77, 0, "ashenwood"))
        self.assertEqual(at_boundary, weather_for(77, 36, "ashenwood"))
        self.assertIn(at_boundary["visibility"], (2, 3, 5, 6))

    def test_world_clock_is_persisted_and_migrated(self):
        player = Player(world_tick=275)
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.world_tick, 275)
        legacy = Player.from_dict({"name": "Before the clock"})
        self.assertEqual(legacy.world_tick, 0)

    def test_wilderness_events_are_deterministic_per_time_window(self):
        first = event_for(991, 24, "ashenwood")
        second = event_for(991, 35, "ashenwood")
        self.assertEqual(first, second)
        if first is not None:
            self.assertEqual(first["id"], second["id"])

    def test_wilderness_event_rewards_are_applied(self):
        player = Player(hp=10, mp=2, gold=0, resources={"wood": 0, "ore": 0, "herbs": 0, "crystal": 0})
        message = resolve_event(player, {"message": "A cache waits.", "gold": (4, 8), "resource": ("herbs", 1, 3)})
        self.assertEqual(player.gold, 6)
        self.assertEqual(player.resources["herbs"], 2)
        self.assertIn("Rewards:", message)

    def test_camp_consumes_wood_advances_time_and_restores_resources(self):
        player = Player(hp=10, mp=2, resources={"wood": 3, "ore": 0, "herbs": 0, "crystal": 0})
        success, message = camp(player)
        self.assertTrue(success)
        self.assertEqual(player.resources["wood"], 1)
        self.assertEqual(player.world_tick, 6)
        self.assertEqual(player.hp, 22)
        self.assertEqual(player.mp, 6)
        self.assertIn("12 HP", message)

    def test_camp_rejects_missing_supplies_without_changing_state(self):
        player = Player(hp=10, mp=2, resources={"wood": 1, "ore": 0, "herbs": 0, "crystal": 0})
        before = player.to_dict()
        success, _ = camp(player)
        self.assertFalse(success)
        self.assertEqual(player.to_dict(), before)

    def test_camp_rejects_full_health_and_mana_without_consuming_wood(self):
        player = Player(resources={"wood": 5, "ore": 0, "herbs": 0, "crystal": 0})
        before = player.to_dict()
        success, _ = camp(player)
        self.assertFalse(success)
        self.assertEqual(player.to_dict(), before)

    def test_traveling_merchant_has_stable_daily_stock(self):
        merchant = next((merchant_for(seed, 42, "ashenwood") for seed in range(1000)
                         if merchant_for(seed, 42, "ashenwood") is not None), None)
        self.assertIsNotNone(merchant)
        self.assertEqual(merchant, merchant_for(next(seed for seed in range(1000)
                                                    if merchant_for(seed, 42, "ashenwood") is not None), 47, "ashenwood"))

    def test_traveling_merchant_only_visits_ashenwood_during_daylight(self):
        self.assertIsNone(merchant_for(991, 0, "ashenwood"))
        self.assertIsNone(merchant_for(991, 42, "blackfen"))

    def test_world_events_seen_survive_save_and_legacy_migration(self):
        player = Player(world_events_seen=["ashenwood:2:supply_cache"])
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.world_events_seen, player.world_events_seen)
        legacy = Player.from_dict({"name": "Old save"})
        self.assertEqual(legacy.world_events_seen, [])


    def test_keeper_follows_a_daily_schedule(self):
        night = npc_schedule("keeper", 0)
        morning = npc_schedule("keeper", 36)
        evening = npc_schedule("keeper", 108)
        self.assertFalse(night["available"])
        self.assertTrue(morning["available"])
        self.assertTrue(evening["available"])
        self.assertIn("lanterns", morning["activity"])
        self.assertNotEqual(morning["greeting"], evening["greeting"])

    def test_ranger_and_herbalist_have_distinct_hours(self):
        self.assertFalse(npc_schedule("ranger", 24)["available"])
        self.assertTrue(npc_schedule("ranger", 30)["available"])
        self.assertFalse(npc_schedule("ranger", 120)["available"])
        self.assertTrue(npc_schedule("herbalist", 108)["available"])
        self.assertFalse(npc_schedule("herbalist", 114)["available"])

    def test_npc_routines_are_deterministic_and_include_day(self):
        first = npc_schedule("herbalist", 300)
        self.assertEqual(first, npc_schedule("herbalist", 300))
        self.assertEqual(first["day"], 3)
        self.assertEqual(first["id"], "herbalist")

    def test_relic_catalogue_and_stat_bonuses(self):
        self.assertEqual(set(RELICS), {"emberheart", "fenwhisper", "warden_sigil", "mireglass_crown"})
        player = Player(relics_owned=["emberheart", "fenwhisper", "warden_sigil"])
        success, _ = equip_relic(player, "emberheart")
        self.assertTrue(success)
        self.assertEqual(player.max_hp, 36)
        self.assertEqual(player.hp, 30)
        equip_relic(player, "warden_sigil")
        self.assertEqual(player.max_hp, 30)
        self.assertEqual(player.attack, 8)
        self.assertEqual(player.defense, 4)
        unequip_relic(player)
        self.assertEqual(player.attack, 6)
        self.assertEqual(player.defense, 2)

    def test_relic_requires_ownership_and_save_migrates(self):
        player = Player()
        success, message = equip_relic(player, "fenwhisper")
        self.assertFalse(success)
        self.assertIn("do not possess", message)
        player.relics_owned = ["fenwhisper"]
        player.equipped_relic = "fenwhisper"
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.relics_owned, ["fenwhisper"])
        self.assertEqual(restored.equipped_relic, "fenwhisper")
        legacy = Player.from_dict({"name": "Legacy"})
        self.assertEqual(legacy.relics_owned, [])
        self.assertEqual(legacy.equipped_relic, "")

    def test_unknown_npc_schedule_is_rejected(self):
        with self.assertRaises(ValueError):
            npc_schedule("unknown", 36)



    def test_blackfen_reliquary_is_seeded_and_has_keyed_progression(self):
        first = generate_reliquary(884)
        self.assertEqual(first, generate_reliquary(884))
        self.assertNotEqual(first, generate_reliquary(885))
        kinds = [room["kind"] for room in first]
        self.assertEqual(kinds, ["entrance", "battle", "key", "secret", "trap", "miniboss", "locked", "boss"])
        self.assertLess(kinds.index("key"), kinds.index("locked"))
        route_map = render_reliquary_map(first)
        for glyph in ("E", "K", "?", "M", "L", "C"):
            self.assertIn(glyph, route_map)

    def test_reliquary_enemies_are_fresh_and_scaled(self):
        first = reliquary_enemy("miniboss")
        second = reliquary_enemy("miniboss")
        first.hp = 1
        self.assertNotEqual(first.hp, second.hp)
        self.assertGreater(reliquary_enemy("boss").hp, second.hp)
        with self.assertRaises(ValueError):
            reliquary_enemy("unknown")

    def test_reliquary_save_state_migrates_and_round_trips(self):
        player = Player(reliquary_room_index=5, reliquary_key=True, reliquary_secret_found=True)
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.reliquary_room_index, 5)
        self.assertTrue(restored.reliquary_key)
        self.assertTrue(restored.reliquary_secret_found)
        legacy = Player.from_dict({"name": "Before the Reliquary"})
        self.assertEqual(legacy.reliquary_room_index, 0)
        self.assertFalse(legacy.reliquary_key)
        self.assertFalse(legacy.reliquary_cleared)

    def test_mireglass_crown_relic_can_be_equipped(self):
        player = Player(relics_owned=["mireglass_crown"])
        success, _ = equip_relic(player, "mireglass_crown")
        self.assertTrue(success)
        self.assertEqual(player.attack, 7)
        self.assertEqual(player.defense, 3)
        self.assertEqual(player.max_mp, 10)


    def test_bosses_telegraph_distinct_special_attack_cycles(self):
        regent = Enemy("FEN-CROWNED REGENT", 52, 9, 3, 75, 60, ai="boss")
        warden = Enemy("ASHEN WARDEN", 49, 9, 1, 85, 65, ai="boss")
        knight = Enemy("MIRED KNIGHT", 34, 7, 2, 38, 28, ai="elite")
        self.assertEqual(
            [enemy_intent(regent)["kind"] for _ in range(1)],
            ["sweep"],
        )
        regent.combat_turn = 1
        self.assertEqual(enemy_intent(regent)["kind"], "hex")
        warden.combat_turn = 0
        self.assertEqual(enemy_intent(warden)["kind"], "gravebrand")
        knight.combat_turn = 0
        self.assertEqual(enemy_intent(knight)["kind"], "oathbreaker")

    def test_guard_reduces_telegraphed_damage_and_mana_drain(self):
        import random
        enemy = Enemy("FEN-CROWNED REGENT", 52, 12, 3, 75, 60, ai="boss")
        exposed = Player(mp=8, defense=0)
        guarded = Player(mp=8, defense=0)
        random.seed(991)
        exposed_damage, _, exposed_drain = resolve_enemy_intent(exposed, enemy, "hex", guarding=False)
        random.seed(991)
        guarded_damage, message, guarded_drain = resolve_enemy_intent(guarded, enemy, "hex", guarding=True)
        self.assertLess(guarded_damage, exposed_damage)
        self.assertLess(guarded_drain, exposed_drain)
        self.assertIn("guard absorbs", message)

    def test_enemy_intent_turn_counter_advances_after_resolution(self):
        enemy = Enemy("MIRED KNIGHT", 34, 7, 2, 38, 28, ai="elite")
        self.assertEqual(enemy_intent(enemy)["kind"], "oathbreaker")
        resolve_enemy_intent(Player(), enemy, "oathbreaker")
        self.assertEqual(enemy.combat_turn, 1)
        self.assertEqual(enemy_intent(enemy)["kind"], "bash")


    def test_equipment_rarity_catalogue_and_passive_metadata(self):
        self.assertEqual(item_data("Ashwarden greatsword")["rarity"], "legendary")
        self.assertEqual(item_data("Regent mantle")["max_mp"], 6)
        self.assertEqual(item_data("Moonsteel blade")["crit_chance"], 0.08)
        self.assertEqual(item_data("Ashguard mail")["damage_reduction"], 0.05)
        self.assertEqual(item_data("Fenweave vest")["mp_resistance"], 0.25)
        self.assertEqual(RARITY_LABELS["legendary"], "LEGENDARY")

    def test_equipping_and_swapping_weapon_preserves_old_gear(self):
        player = Player(inventory=["Moonsteel blade", "Fen-forged blade"])
        success, _ = equip_item(player, "Moonsteel blade")
        self.assertTrue(success)
        self.assertEqual(player.weapon, "Moonsteel blade")
        self.assertEqual(player.attack, 11)
        success, _ = equip_item(player, "Fen-forged blade")
        self.assertTrue(success)
        self.assertEqual(player.weapon, "Fen-forged blade")
        self.assertEqual(player.attack, 11)
        self.assertIn("Moonsteel blade", player.inventory)

    def test_armor_bonuses_change_max_hp_without_healing_missing_health(self):
        player = Player(hp=20, max_hp=30, inventory=["Reedscale mail"])
        success, _ = equip_item(player, "Reedscale mail")
        self.assertTrue(success)
        self.assertEqual(player.max_hp, 34)
        self.assertEqual(player.hp, 20)
        self.assertEqual(player.defense, 4)

    def test_equipment_state_round_trips_through_legacy_player_save(self):
        player = Player(inventory=["Regent mantle"])
        equip_item(player, "Regent mantle")
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.armor, "Regent mantle")
        self.assertEqual(restored.max_mp, 14)
        legacy = Player.from_dict({"name": "Legacy equipment"})
        self.assertEqual(legacy.weapon, "Rusty sword")
        self.assertEqual(legacy.armor, "Tattered coat")

    def test_weapon_critical_and_armor_resistance_passives_apply_in_combat(self):
        from unittest.mock import patch
        from ashen_realms.combat import resolve_enemy_intent
        player = Player(inventory=["Moonsteel blade"])
        equip_item(player, "Moonsteel blade")
        enemy = Enemy("Training shade", 20, 10, 0, 1, 1)
        with patch("ashen_realms.combat.random.random", return_value=0.0), patch("ashen_realms.combat.random.randint", return_value=0):
            critical = player_damage(player, enemy)
        self.assertGreaterEqual(critical, 16)

        armored = Player(inventory=["Ashguard mail"])
        equip_item(armored, "Ashguard mail")
        unarmored = Player()
        with patch("ashen_realms.combat.random.randint", return_value=0):
            raw_damage, _, _ = resolve_enemy_intent(unarmored, enemy, "attack")
        with patch("ashen_realms.combat.random.randint", return_value=0):
            reduced_damage, _, _ = resolve_enemy_intent(armored, enemy, "attack")
        self.assertLess(reduced_damage, raw_damage)

    def test_class_equipment_affinities_are_distinct_and_bounded(self):
        ranger = Player(class_name="ranger", weapon="Ranger's bow")
        rogue = Player(class_name="rogue", weapon="Fenfang blade")
        warrior = Player(class_name="warrior")
        mage = Player(class_name="mage")
        self.assertAlmostEqual(equipment_crit_chance(ranger), 0.10)
        self.assertAlmostEqual(equipment_crit_chance(rogue), 0.15)
        self.assertAlmostEqual(equipment_damage_reduction(warrior), 0.05)
        self.assertAlmostEqual(equipment_mp_resistance(mage), 0.20)

    def test_armor_curse_resistance_reduces_mana_drain(self):
        from unittest.mock import patch
        player = Player(mp=8, inventory=["Fenweave vest"])
        equip_item(player, "Fenweave vest")
        enemy = Enemy("Hexer", 10, 6, 0, 1, 1)
        with patch("ashen_realms.combat.random.randint", return_value=0):
            _, _, drained = resolve_enemy_intent(player, enemy, "hex")
        self.assertEqual(drained, 2)
        self.assertEqual(player.mp, 6)

    def test_field_loot_can_drop_the_new_rare_equipment(self):
        from unittest.mock import patch
        with patch("ashen_realms.items.random.random", return_value=0.0), patch("ashen_realms.items.random.choices", return_value=["Fenfang blade"]):
            self.assertEqual(roll_loot(), "Fenfang blade")

    def test_equipment_set_bonuses_require_both_matching_pieces(self):
        scout = Player(weapon="Ashwood bow", armor="Fenweave vest")
        warden = Player(weapon="Ashwarden greatsword", armor="Warden plate")
        partial = Player(weapon="Ashwood bow", armor="Tattered coat")
        self.assertEqual(equipment_set_bonus(scout)["name"], "Frontier Scout")
        self.assertEqual(equipment_set_bonus(warden)["attack"], 2)
        self.assertEqual(equipment_set_bonus(partial), {})

    def test_ashen_warden_set_bonuses_are_applied_in_combat(self):
        from ashen_realms.combat import equipment_damage_reduction
        player = Player(weapon="Ashwarden greatsword", armor="Warden plate", class_name="rogue")
        self.assertEqual(equipment_set_bonus(player)["attack"], 2)
        self.assertAlmostEqual(equipment_damage_reduction(player), 0.13)

    def test_forge_rejects_unidentified_and_caps_at_three(self):
        player = Player(
            inventory=["Fenfang blade"],
            unidentified_items=["Fenfang blade"],
            resources={"wood": 0, "ore": 20, "herbs": 0, "crystal": 10},
        )
        success, _ = forge_upgrade(player, "Fenfang blade")
        self.assertFalse(success)
        player.unidentified_items.clear()
        for expected in (1, 2, 3):
            success, _ = forge_upgrade(player, "Fenfang blade")
            self.assertTrue(success)
            self.assertEqual(player.equipment_upgrades["Fenfang blade"], expected)
        success, _ = forge_upgrade(player, "Fenfang blade")
        self.assertFalse(success)

    def test_forge_upgrades_equipped_gear_and_consumes_scaled_materials(self):
        player = Player(inventory=["Moonsteel blade"], resources={"wood": 0, "ore": 10, "herbs": 0, "crystal": 5})
        equip_item(player, "Moonsteel blade")
        self.assertEqual(player.attack, 11)
        success, _ = forge_upgrade(player, "Moonsteel blade")
        self.assertTrue(success)
        self.assertEqual(player.attack, 12)
        self.assertEqual(player.equipment_upgrades["Moonsteel blade"], 1)
        self.assertEqual(player.resources["ore"], 8)
        self.assertEqual(player.resources["crystal"], 4)

    def test_enchantment_affixes_apply_and_persist(self):
        from unittest.mock import patch
        player = Player(inventory=["Ashguard mail"], resources={"wood": 0, "ore": 0, "herbs": 3, "crystal": 4})
        equip_item(player, "Ashguard mail")
        with patch("ashen_realms.items.random.choice", return_value="warded"):
            success, _ = enchant_item(player, "Ashguard mail")
        self.assertTrue(success)
        self.assertAlmostEqual(equipment_enchantment_bonus(player, "armor", "damage_reduction"), 0.05)
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.equipment_enchantments["Ashguard mail"], "warded")

    def test_vital_enchantment_adds_hp_and_survives_equipment_swap(self):
        from unittest.mock import patch
        player = Player(inventory=["Leather armor", "Ashguard mail"], resources={"wood": 0, "ore": 0, "herbs": 2, "crystal": 3})
        with patch("ashen_realms.items.random.choice", return_value="vital"):
            success, _ = enchant_item(player, "Leather armor")
        self.assertTrue(success)
        equip_item(player, "Leather armor")
        self.assertEqual(player.max_hp, 33)
        success, _ = equip_item(player, "Ashguard mail")
        self.assertTrue(success)
        self.assertEqual(player.max_hp, 30)

    def test_identification_consumes_materials_and_blocks_unknown_equipment(self):
        player = Player(inventory=["Fenfang blade"], unidentified_items=["Fenfang blade"], resources={"wood": 0, "ore": 0, "herbs": 1, "crystal": 1})
        success, message = equip_item(player, "Fenfang blade")
        self.assertFalse(success)
        self.assertIn("Identify", message)
        success, _ = identify_item(player, "Fenfang blade")
        self.assertTrue(success)
        self.assertNotIn("Fenfang blade", player.unidentified_items)
        self.assertEqual(player.resources["crystal"], 0)
        self.assertTrue(equip_item(player, "Fenfang blade")[0])

    def test_equipment_progression_save_migration_and_validation(self):
        player = Player.from_dict({
            "equipment_upgrades": {"Moonsteel blade": 9, "bad": "invalid"},
            "equipment_enchantments": {"Moonsteel blade": "keen", "bad": "exploit"},
            "unidentified_items": ["Fenfang blade", "Fenfang blade", 12],
        })
        self.assertEqual(player.equipment_upgrades["Moonsteel blade"], 3)
        self.assertNotIn("bad", player.equipment_upgrades)
        self.assertEqual(player.equipment_enchantments, {"Moonsteel blade": "keen"})
        self.assertEqual(player.unidentified_items, ["Fenfang blade"])
        legacy = Player.from_dict({"name": "Old save"})
        self.assertEqual(legacy.equipment_upgrades, {})
        self.assertEqual(legacy.equipment_enchantments, {})
        self.assertEqual(legacy.unidentified_items, [])

    def test_elemental_weakness_and_resistance_modify_weapon_damage(self):
        from unittest.mock import patch
        player = Player(weapon="Rusty sword", equipment_enchantments={"Rusty sword": "flame"})
        wolf = Enemy("Ashen wolf", 20, 1, 0, 1, 1)
        knight = Enemy("Hollow knight", 20, 1, 0, 1, 1)
        with patch("ashen_realms.combat.random.randint", return_value=0), patch("ashen_realms.combat.random.random", return_value=1.0):
            weak_hit = player_damage(player, wolf)
            resisted_hit = player_damage(player, knight)
        self.assertEqual(weak_hit, 9)
        self.assertEqual(resisted_hit, 3)

    def test_elemental_enchantment_and_bestiary_migrate_and_persist(self):
        player = Player.from_dict({
            "equipment_enchantments": {"Rusty sword": "storm", "Bad item": "unknown"},
            "bestiary": {"Ashen wolf": "3", "Bog wraith": -2, "Bad": "invalid"},
        })
        self.assertEqual(player.equipment_enchantments, {"Rusty sword": "storm"})
        self.assertEqual(player.bestiary, {"Ashen wolf": 3, "Bog wraith": 0})
        restored = Player.from_dict(player.to_dict())
        self.assertEqual(restored.bestiary["Ashen wolf"], 3)
        self.assertEqual(Player.from_dict({"name": "Old save"}).bestiary, {})

    def test_bosses_have_unique_signature_equipment_drops(self):
        self.assertEqual(boss_drop("ASHEN WARDEN"), "Ashwarden greatsword")
        self.assertEqual(boss_drop("FEN-CROWNED REGENT"), "Regent mantle")
        self.assertIsNone(boss_drop("Fen stalker"))

if __name__ == "__main__":
    unittest.main()
