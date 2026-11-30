import json
import os
import random
from .config import TITLE, SAVE_PATH
from .entities import Player, Enemy
from .world import build_world, draw_world, can_walk, reveal_area, REGION_NAMES
from .combat import random_enemy, player_damage, enemy_intent, resolve_enemy_intent, equipment_crit_chance, equipment_damage_reduction, equipment_mp_resistance
from .progression import CLASSES, SKILLS, skill_damage
from .items import ITEMS, item_data, roll_loot, equip_item, boss_drop, RARITY_LABELS, ENCHANTMENTS, EQUIPMENT_SETS, equipment_set_bonus, identify_item, forge_upgrade, enchant_item
from .crafting import RESOURCE_TILES, RECIPES, harvest, craft
from .environment import world_time, weather_for
from .events import event_for, resolve_event
from .camping import camp
from .merchants import merchant_for
from .npcs import npc_schedule, rumor_for
from .factions import FACTIONS, change_reputation, reputation_value, standing_for, shop_discount
from .relics import RELICS, equip_relic, unequip_relic
from .blackfen_dungeon import generate_reliquary, render_reliquary_map, reliquary_enemy

HELP = """
W/A/S/D  Move       I  Inventory / equip (B: bestiary)
G        Gather     B  Workbench  K  Skills
Z        Camp / rest
Q        Quest      C  Character
L        Local rumor  F  Factions
H        Help       SAVE     Save game
X        Quit
Combat: A Attack  S Skill  P Potion  G Guard  R Run
"""

class Game:
    def __init__(self):
        self.player = Player()
        self.running = True
        self.loaded_save = False
        self.messages = [
            "The old kingdom is ash. Something still moves beneath it.",
            "The keeper of Cinderwatch speaks of a relic in the eastern catacombs.",
        ]
        self.load_if_present()
        if not self.player.world_seed:
            self.player.world_seed = random.randint(1, 999999)
        self.worlds = {
            "ashenwood": build_world("ashenwood", seed=self.player.world_seed),
            "blackfen": build_world("blackfen", seed=self.player.world_seed),
        }
        for node_key in self.player.gathered_nodes:
            try:
                region, x, y = node_key.split(":")
                x, y = int(x), int(y)
                if region in self.worlds and 0 <= y < len(self.worlds[region]) and 0 <= x < len(self.worlds[region][0]):
                    if self.worlds[region][y][x] in RESOURCE_TILES:
                        self.worlds[region][y][x] = "."
            except (ValueError, TypeError):
                continue

    def say(self, message):
        self.messages.append(message)
        self.messages = self.messages[-5:]

    def load_if_present(self):
        if os.path.exists(SAVE_PATH):
            answer = input("A save file was found. Load it? [y/N] ").strip().lower()
            if answer == "y":
                try:
                    with open(SAVE_PATH, encoding="utf-8") as f:
                        data = json.load(f)
                    self.player = Player.from_dict(data["player"])
                    self.loaded_save = True
                    if self.player.region not in ("ashenwood", "blackfen"):
                        self.player.region = "ashenwood"
                    self.say("Your journey continues.")
                except (OSError, ValueError, KeyError, TypeError):
                    self.say("Save file could not be loaded; a new journey begins.")

    def save(self, announce=True):
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump({"player": self.player.to_dict()}, f, indent=2)
        if announce:
            self.say("Game saved.")

    def header(self):
        p = self.player
        print("=" * 55)
        print(f" {TITLE:^51}")
        print(f" {REGION_NAMES[p.region]:^51}")
        print("=" * 55)
        print(f" {p.name:<17} LVL {p.level:<3} GOLD {p.gold:<6} XP {p.xp}/{p.level*20}")
        print(f" {p.class_name.upper():<8} HP [{p.hp:>2}/{p.max_hp:<2}]  MP [{p.mp:>2}/{p.max_mp:<2}]")
        time = world_time(p.world_tick)
        weather = weather_for(p.world_seed, p.world_tick, p.region)
        print(f" ATK {p.attack}  DEF {p.defense}  SKILL POINTS {p.skill_points}  SEED {p.world_seed}")
        print(f" DAY {time['day']}  {time['period']} {time['clock']}  WEATHER: {weather['label']}")
        print("-" * 55)

    def render(self):
        os.system("cls" if os.name == "nt" else "clear")
        self.header()
        known = set(self.player.explored_tiles.get(self.player.region, []))
        weather = weather_for(self.player.world_seed, self.player.world_tick, self.player.region)
        time = world_time(self.player.world_tick)
        radius = weather["visibility"]
        if time["period"] == "Night":
            radius = max(2, radius - 2)
        known = reveal_area(known, self.player.x, self.player.y, radius=radius)
        self.player.explored_tiles[self.player.region] = sorted(known)
        print(draw_world(self.worlds[self.player.region], self.player, known, radius=radius))
        print("-" * 55)
        print(" @ You V Village C Catacombs S Shrine D Blackfen Reliquary >/< Region gate")
        print(" R Ranger  H Herbalist  w Wood  o Ore  h Herbs  c Crystal")
        print(" T Trees  M Marsh  # Wall")
        print(" Blank = undiscovered  lowercase letters = remembered landmarks")
        print("-" * 55)
        for msg in self.messages[-4:]:
            print(" " + msg)
        print("-" * 55)
        print(" [WASD] Move [G] Gather [B] Craft [I] Inventory [K] Skills\n [Z] Camp / rest (2 wood)")
        print(" [Q] Quest [C] Character [L] Rumor [F] Factions [H] Help [SAVE] Save [X] Exit")

    def move(self, dx, dy):
        nx, ny = self.player.x + dx, self.player.y + dy
        grid = self.worlds[self.player.region]
        if not can_walk(grid, nx, ny):
            self.say("The terrain blocks your way.")
            return
        self.player.x, self.player.y = nx, ny
        self.player.world_tick += 1
        tile = grid[ny][nx]
        if tile == "V":
            self.village()
        elif tile == "C":
            self.catacombs()
        elif tile == "S":
            self.shrine()
        elif tile == ">":
            self.change_region("blackfen")
        elif tile == "<":
            self.change_region("ashenwood")
        elif tile == "R":
            self.ranger()
        elif tile == "H":
            self.herbalist()
        elif tile == "D":
            self.blackfen_reliquary()
        elif tile in RESOURCE_TILES:
            node = RESOURCE_TILES[tile]
            self.say(node["name"] + " deposit found. Press G to gather.")
        else:
            weather = weather_for(self.player.world_seed, self.player.world_tick, self.player.region)
            base_chance = 0.24 if self.player.region == "blackfen" else 0.19
            if random.random() < min(0.8, base_chance + weather["encounter"]):
                self.encounter()
            else:
                event = event_for(self.player.world_seed, self.player.world_tick, self.player.region)
                if event and event["id"] not in self.player.world_events_seen:
                    self.player.world_events_seen.append(event["id"])
                    if event.get("rarity") == "rare":
                        self.say("!!! RARE DISCOVERY: " + event["name"].upper() + " !!!")
                    if event.get("boss"):
                        self.say(event["message"])
                        self.encounter(force=True, enemy_override=Enemy(**event["boss"]))
                    else:
                        self.say(resolve_event(self.player, event))

    def change_region(self, region):
        self.player.region = region
        if region == "blackfen":
            self.player.x, self.player.y = 3, 8
            self.say("You cross into the Blackfen. The marsh exhales a poisonous mist.")
        else:
            self.player.x, self.player.y = 37, 8
            self.say("The dead trees of Ashenwood rise ahead. Cinderwatch lies west.")

    def village(self):
        self.say("CINDERWATCH — the last lantern-lit settlement.")
        caravan = merchant_for(self.player.world_seed, self.player.world_tick, self.player.region)
        while True:
            print("\nCINDERWATCH MARKET")
            print("1) Healing potion — 8 gold")
            print("2) Iron longsword — 28 gold")
            print("3) Leather armor — 24 gold")
            keeper = npc_schedule("keeper", self.player.world_tick)
            keeper_state = "available" if keeper["available"] else "away until morning"
            print("4) Speak to the keeper (" + keeper_state + ")")
            print("5) Visit the Cinder Caravan" if caravan else "5) No traveling merchant today")
            print("6) Hear a local rumor")
            print("Enter) Leave")
            choice = input("> ").strip().lower()
            if choice == "1":
                self.buy_potion()
            elif choice == "2":
                self.buy_item("Iron longsword")
            elif choice == "3":
                self.buy_item("Leather armor")
            elif choice == "4":
                self.keeper_dialogue()
            elif choice == "5" and caravan:
                self.traveling_merchant(caravan)
            elif choice == "6":
                self.regional_rumor()
            else:
                break

    def regional_rumor(self):
        rumor = rumor_for(self.player.world_seed, self.player.world_tick, self.player.region)
        print("\nRUMORS OF " + REGION_NAMES[self.player.region].upper() + " — DAY " + str(rumor["day"]))
        print("\n" + rumor["title"].upper())
        print(rumor["text"])
        input("\nPress Enter to continue...")

    def traveling_merchant(self, caravan):
        print("\n" + caravan["name"] + " — Day " + str(caravan["day"]))
        print("The merchant lays out two rare pieces beneath a soot-stained canvas.")
        for index, name in enumerate(caravan["stock"], 1):
            print(f"{index}) {name} — {ITEMS[name]['price']} gold")
        choice = input("Buy an item number, or Enter to leave: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(caravan["stock"]):
            self.buy_item(caravan["stock"][int(choice) - 1])

    def gather(self):
        p = self.player
        x, y = p.x, p.y
        tile = self.worlds[p.region][y][x]
        if tile not in RESOURCE_TILES:
            self.say("There is nothing here to gather.")
            return
        node_key = f"{p.region}:{x}:{y}"
        if node_key in p.gathered_nodes:
            self.say("This resource node has already been depleted.")
            return
        result = harvest(tile)
        if not result:
            self.say("This resource cannot be harvested.")
            return
        resource, amount = result
        p.resources[resource] = p.resources.get(resource, 0) + amount
        p.gathered_nodes.append(node_key)
        self.worlds[p.region][y][x] = "."
        p.world_tick += 1
        self.say(f"Gathered {amount} {resource}.")

    def rest(self):
        p = self.player
        tile = self.worlds[p.region][p.y][p.x]
        if tile != ".":
            self.say("You need open ground away from landmarks to make camp.")
            return
        success, message = camp(p)
        self.say(message)
        if not success:
            return
        weather = weather_for(p.world_seed, p.world_tick, p.region)
        ambush_chance = min(0.35, 0.08 + weather["encounter"] * 0.5)
        if random.random() < ambush_chance:
            self.say("Something has followed the glow of your campfire!")
            self.encounter()

    def crafting_menu(self):
        p = self.player
        if self.worlds[p.region][p.y][p.x] != "V":
            self.say("Crafting requires the Cinderwatch workbench (stand on V).")
            return
        print("\nCRAFTING BENCH")
        print("Materials: " + " | ".join(f"{key}: {p.resources.get(key, 0)}" for key in ("wood", "ore", "herbs", "crystal")))
        recipe_keys = list(RECIPES)
        for index, key in enumerate(recipe_keys, 1):
            recipe = RECIPES[key]
            costs = ", ".join(f"{amount} {material}" for material, amount in recipe["cost"].items())
            print(f"{index}) {recipe['name']} — {costs}")
        print("\nFORGE: F# upgrade | E# enchant | I# identify")
        owned_gear = [p.weapon, p.armor] + list(p.inventory)
        for index, name in enumerate(owned_gear, 1):
            level = p.equipment_upgrades.get(name, 0)
            enchant = p.equipment_enchantments.get(name)
            state = []
            if level:
                state.append(f"FORGE +{level}")
            if enchant:
                state.append(ENCHANTMENTS[enchant]["name"])
            marker = " [" + ", ".join(state) + "]" if state else ""
            print(f"  {index}) {name}{marker}")
        unidentified_gear = [name for name in p.inventory if name in p.unidentified_items]
        for index, name in enumerate(unidentified_gear, 1):
            print(f"  I{index}) Identify {name} — 1 crystal + 1 herb")
        choice = input("Craft #, F# forge, E# enchant, I# identify, or Enter: ").strip().lower()
        if choice.isdigit() and 1 <= int(choice) <= len(recipe_keys):
            success, message = craft(p, recipe_keys[int(choice) - 1])
            self.say(message)
        elif len(choice) > 1 and choice[0] in ("f", "e", "i") and choice[1:].isdigit():
            index = int(choice[1:]) - 1
            if choice[0] == "i":
                candidates = [name for name in p.inventory if name in p.unidentified_items]
                if 0 <= index < len(candidates):
                    success, message = identify_item(p, candidates[index])
                else:
                    success, message = False, "No unidentified item at that index."
            else:
                if 0 <= index < len(owned_gear):
                    action = forge_upgrade if choice[0] == "f" else enchant_item
                    success, message = action(p, owned_gear[index])
                else:
                    success, message = False, "No equipment at that index."
            self.say(message)
        input("Press Enter...")

    def buy_potion(self):
        if self.player.gold >= 8:
            self.player.gold -= 8
            self.player.potions += 1
            self.say("A red-glass potion is added to your pack.")
        else:
            self.say("You cannot afford that.")

    def buy_item(self, name):
        base_price = ITEMS[name]["price"]
        discount = shop_discount(self.player)
        price = max(1, base_price * (100 - discount) // 100)
        if name in self.player.inventory or self.player.weapon == name or self.player.armor == name:
            self.say("You already own this equipment.")
        elif self.player.gold < price:
            self.say("You cannot afford that.")
        else:
            self.player.gold -= price
            self.player.inventory.append(name)
            suffix = f" ({discount}% Cinderwatch reputation discount)" if discount else ""
            self.say(f"{name} added to your inventory{suffix}. Equip it from Inventory.")

    def factions(self):
        print("\nFACTIONS OF THE ASHEN FRONTIER")
        for key, faction in FACTIONS.items():
            value = reputation_value(self.player, key)
            print("\n" + faction["name"] + " — " + standing_for(value).upper())
            print(f"Reputation: {value:+d} / 100")
            print(faction["description"])
            if key == "cinderwatch" and value > 0:
                print(f"Market discount: {shop_discount(self.player, key)}%")
            elif value >= 25:
                print("Standing reward: trusted allies will offer better assistance in future updates.")
            elif value <= -25:
                print("Warning: this faction considers you a threat.")
        input("\nPress Enter to return...")

    def keeper_dialogue(self):
        schedule = npc_schedule("keeper", self.player.world_tick)
        if not schedule["available"]:
            self.say("KEEPER: " + schedule["away"])
            return
        self.say(schedule["greeting"])
        self.say(schedule["name"] + " is " + schedule["activity"] + ".")
        if self.player.relic_found:
            print("\nKEEPER: The Ashen Relic! You have returned a piece of our lost history.")
            input("Press Enter...")
            self.player.gold += 40
            for msg in self.player.gain_xp(30):
                self.say(msg)
            self.player.relic_found = False
            self.player.quest_taken = False
            value, delta = change_reputation(self.player, "cinderwatch", 20)
            self.say(f"Cinderwatch reputation +{delta} ({value}).")
            self.say("Quest completed: +40 gold and +30 XP.")
        elif not self.player.quest_taken:
            print("\nKEEPER: The catacombs have awakened. Find the Ashen Relic.")
            input("Press Enter...")
            self.player.quest_taken = True
            self.say("Quest accepted: The Ashen Relic.")
        else:
            self.say("KEEPER: The relic lies beneath the old stones, east of here.")

    def ranger(self):
        schedule = npc_schedule("ranger", self.player.world_tick)
        if not schedule["available"]:
            self.say("RANGER: " + schedule["away"])
            return
        self.say(schedule["greeting"])
        print("\nRANGER — " + schedule["activity"].upper())
        print("The dead forest is crawling with things that should have stayed buried.")
        if self.player.wardens_quest_done:
            self.say("RANGER: The eastern paths are quieter. The Wardens remember your service.")
        elif not self.player.wardens_quest_taken:
            print("Three creatures have been prowling the old patrol route.")
            answer = input("Hunt three Ashenwood creatures for the Wardens? [y/N] ").strip().lower()
            if answer == "y":
                self.player.wardens_quest_taken = True
                self.player.ashwood_kills = 0
                self.say("Contract accepted: The Old Patrol (defeat 3 Ashenwood enemies).")
        elif self.player.ashwood_kills >= 3:
            input("The patrol route is clear. Claim 35 gold and 25 XP. Press Enter...")
            self.player.gold += 35
            for msg in self.player.gain_xp(25):
                self.say(msg)
            self.player.wardens_quest_taken = False
            self.player.wardens_quest_done = True
            value, delta = change_reputation(self.player, "ashwardens", 20)
            self.say(f"Ashenwood Wardens reputation +{delta} ({value}).")
            self.say("Contract completed: +35 gold and +25 XP.")
        else:
            self.say(f"RANGER: The patrol needs help. {self.player.ashwood_kills}/3 creatures defeated.")
        input("Press Enter...")

    def herbalist(self):
        p = self.player
        schedule = npc_schedule("herbalist", p.world_tick)
        if not schedule["available"]:
            self.say("HERBALIST: " + schedule["away"])
            return
        self.say(schedule["greeting"])
        self.say(schedule["name"] + " is " + schedule["activity"] + ".")
        if p.herbs_quest_done:
            self.say("HERBALIST: The fen is quieter now. You have my thanks.")
        elif not p.herbs_quest_taken:
            print("\nHERBALIST: Three drowned sentinels have been stalking my gathering paths.")
            print("Slay three creatures in the Blackfen and I will pay you.")
            answer = input("Accept the hunt? [y/N] ").strip().lower()
            if answer == "y":
                p.herbs_quest_taken = True
                p.blackfen_kills = 0
                self.say("Side quest accepted: A Quieter Fen (defeat 3 Blackfen enemies).")
            else:
                self.say("The herbalist nods and returns to the marsh.")

        elif p.blackfen_kills >= 3:
            print("\nHERBALIST: You did it. The paths may be safe again.")
            input("Claim 50 gold and 40 XP. Press Enter...")
            p.gold += 50
            for msg in p.gain_xp(40):
                self.say(msg)
            p.herbs_quest_done = True
            p.herbs_quest_taken = False
            value, delta = change_reputation(p, "fenfolk", 20)
            self.say(f"Blackfen Kin reputation +{delta} ({value}).")
            self.say("Side quest completed: +50 gold and +40 XP.")
        else:
            self.say(f"HERBALIST: {p.blackfen_kills}/3 creatures defeated. Keep the fen at bay.")

    def shrine(self):
        self.player.hp = self.player.max_hp
        self.player.mp = self.player.max_mp
        self.say("The shrine warms. Your wounds close and your spirit returns.")

    def catacombs(self):
        if not self.player.quest_taken:
            self.say("A sealed arch. The village keeper may know how to open it.")
            return
        if self.player.relic_found:
            self.say("The empty plinth whispers in a language older than ash.")
            return

        from .dungeons import generate_sepulchre, render_sepulchre_map, ASHEN_WARDEN
        p = self.player
        p.sepulchre_depth = max(1, min(3, p.sepulchre_depth))
        self.say("THE SUNKEN SEPULCHRE — the stone seals behind you.")
        self.save(announce=False)

        while p.sepulchre_depth <= 3:
            depth = p.sepulchre_depth
            rooms = generate_sepulchre(p.world_seed, depth=depth)
            middle = rooms[1:-1]
            p.sepulchre_room_index = max(0, min(len(middle), p.sepulchre_room_index))
            self.say(f"DEPTH {depth}/3 — {rooms[0]['name']}")
            print("\n" + render_sepulchre_map(rooms))
            print("E Entrance  ! Battle  $ Cache  ^ Trap  ? Lore  > Stairs  W Warden")
            input("\nPress Enter to descend...")

            while p.sepulchre_room_index < len(middle):
                index = p.sepulchre_room_index
                room = middle[index]
                self.say(f"{room['name']}: {room['description']}")
                if room["kind"] == "battle":
                    if not self.encounter(force=True):
                        self.save(announce=False)
                        return
                elif room["kind"] == "cache":
                    p.gold += room["gold"] * depth
                    p.potions += room["potions"]
                    reward = f"The coffer yields {room['gold'] * depth} gold"
                    if room["potions"]:
                        reward += " and a healing potion"
                    if room.get("treasure"):
                        treasure_item = room["treasure_item"]
                        if treasure_item not in p.inventory and treasure_item not in (p.weapon, p.armor):
                            p.inventory.append(treasure_item)
                            reward += f"; a royal cache reveals {treasure_item}"
                        else:
                            p.resources["ore"] = p.resources.get("ore", 0) + 2
                            reward += "; the duplicate royal relic is exchanged for 2 ore"
                        crystals = room["bonus_crystal"]
                        p.resources["crystal"] = p.resources.get("crystal", 0) + crystals
                        reward += f" and {crystals} crystal"
                    relic_id = ("emberheart", "fenwhisper", "warden_sigil")[depth - 1]
                    if relic_id not in p.relics_owned:
                        p.relics_owned.append(relic_id)
                        reward += "; you discover " + RELICS[relic_id]["name"]
                    self.say(reward + ".")
                elif room["kind"] == "trap":
                    damage = min(room["damage"] + depth - 1, max(0, p.hp - 1))
                    p.hp -= damage
                    self.say(f"The trap snaps shut. You lose {damage} HP.")
                elif room["kind"] == "lore":
                    self.say("The inscription reads: 'Only ash remembers the shape of a king.'")
                p.sepulchre_room_index += 1
                self.save(announce=False)
                input("Press Enter to continue...")

            final_room = rooms[-1]
            self.say(f"{final_room['name']}: {final_room['description']}")
            if depth < 3:
                input("Press Enter to descend to the next depth...")
                p.sepulchre_depth += 1
                p.sepulchre_room_index = 0
                self.save(announce=False)
                continue

            self.say("THE ASHEN WARDEN rises.")
            if not self.encounter(force=True, enemy_override=ASHEN_WARDEN(depth=depth)):
                self.save(announce=False)
                return
            p.relic_found = True
            p.sepulchre_depth = 3
            p.sepulchre_room_index = len(middle)
            self.say("THE ASHEN RELIC is yours. Return to the keeper.")
            self.save(announce=False)
            return


    def blackfen_reliquary(self):
        """Run the separate Blackfen expedition with resumable room-level checkpoints."""
        p = self.player
        if p.region != "blackfen":
            self.say("The Reliquary entrance lies somewhere beneath the Blackfen.")
            return
        if p.reliquary_cleared:
            self.say("The Reliquary is silent. The Mireglass Crown remains yours.")
            return
        rooms = generate_reliquary(p.world_seed)
        self.say("THE BLACKFEN RELIQUARY — the drowned door closes behind you.")
        print("\n" + render_reliquary_map(rooms))
        print("E Entrance  ! Sentinel  K Thorn Key  ? Secret  ^ Trap  M Miniboss  L Locked Gate  C Regent")
        self.save(announce=False)
        while p.reliquary_room_index < len(rooms) - 1:
            room = rooms[p.reliquary_room_index]
            self.say(room["name"] + ": " + room["description"])
            if room["kind"] == "battle":
                if not self.encounter(force=True, enemy_override=reliquary_enemy("battle")):
                    self.save(announce=False)
                    return
            elif room["kind"] == "key":
                p.reliquary_key = True
                self.say("You take the Thorn Key. Its teeth move like tiny roots.")
            elif room["kind"] == "secret":
                answer = input("Search the hidden seam? [y/N] ").strip().lower()
                if answer == "y" and not p.reliquary_secret_found:
                    p.reliquary_secret_found = True
                    p.gold += 22
                    p.resources["crystal"] = p.resources.get("crystal", 0) + 1
                    self.say("A concealed reliquary yields 22 gold and 1 crystal.")
                else:
                    self.say("The roots close over the seam.")
            elif room["kind"] == "trap":
                damage = min(room["damage"], max(0, p.hp - 1))
                p.hp -= damage
                self.say("Black water lashes upward. You lose " + str(damage) + " HP.")
            elif room["kind"] == "miniboss":
                if not self.encounter(force=True, enemy_override=reliquary_enemy("miniboss")):
                    self.save(announce=False)
                    return
            elif room["kind"] == "locked":
                if not p.reliquary_key:
                    self.say("The Thorn Key is missing. The gate will not move.")
                    self.save(announce=False)
                    return
                p.reliquary_key = False
                self.say("The Thorn Key turns. The root-bound gate opens.")
            p.reliquary_room_index += 1
            self.save(announce=False)
            input("Press Enter to continue...")
        final_room = rooms[-1]
        self.say(final_room["name"] + ": " + final_room["description"])
        if not self.encounter(force=True, enemy_override=reliquary_enemy("boss")):
            self.save(announce=False)
            return
        p.reliquary_room_index = len(rooms) - 1
        p.reliquary_cleared = True
        if "mireglass_crown" not in p.relics_owned:
            p.relics_owned.append("mireglass_crown")
        self.say("The Mireglass Crown is yours. The Blackfen remembers your name.")
        self.save(announce=False)

    def encounter(self, force=False, enemy_override=None):
        enemy = enemy_override or random_enemy(self.player.region)
        self.say(f"A {enemy.name} emerges from the mist!")
        while enemy.hp > 0 and self.player.hp > 0:
            intent = enemy_intent(enemy)
            self.render()
            print(f"\nA {enemy.name} ({enemy.hp} HP) blocks your path.")
            print("INTENT: " + intent["label"] + (" [SPECIAL]" if intent["special"] else ""))
            print("[A] Attack  [S] Skill  [P] Potion  [G] Guard  [R] Run")
            action = input("> ").strip().lower()
            guarding = action == "g"
            if action == "a":
                damage = player_damage(self.player, enemy)
                enemy.hp -= damage
                self.say(f"You strike for {damage} damage.")
            elif action == "s":
                if not self.use_skill(enemy):
                    continue
            elif action == "p":
                if self.player.potions < 1:
                    self.say("You have no potions.")
                    continue
                if self.player.hp == self.player.max_hp:
                    self.say("You are already at full health.")
                    continue
                self.player.potions -= 1
                healed = min(15, self.player.max_hp - self.player.hp)
                self.player.hp += healed
                self.say(f"You recover {healed} HP.")
            elif guarding:
                self.say("You brace yourself and prepare to absorb the incoming attack.")
            elif action == "r" and not force:
                if random.random() < 0.65:
                    self.say("You escape into the fog.")
                    return
                self.say("You fail to escape!")
            else:
                self.say("Choose attack, skill, potion, guard or run.")
                continue
            if enemy.hp > 0:
                self.tick_enemy_effects(enemy)
                if enemy.hp <= 0:
                    break
                damage, message, _ = resolve_enemy_intent(self.player, enemy, intent, guarding=guarding)
                self.player.hp -= damage
                self.say(message)
        if self.player.hp <= 0:
            self.player.hp = max(1, self.player.max_hp // 2)
            self.player.gold = max(0, self.player.gold - 5)
            self.player.region = "ashenwood"
            self.player.x, self.player.y = 5, 4
            self.say("You fall. Cinderwatch's healer drags you back. 5 gold lost.")
            return False
        else:
            self.say(f"{enemy.name} is slain. +{enemy.xp} XP, +{enemy.gold} gold.")
            self.player.bestiary[enemy.name] = self.player.bestiary.get(enemy.name, 0) + 1
            boss_faction = {
                "heartwood stag": ("ashwardens", 15),
                "mirebound colossus": ("fenfolk", 15),
            }
            for boss_name, (faction, reputation) in boss_faction.items():
                if boss_name in enemy.name.lower():
                    value, gained = change_reputation(self.player, faction, reputation)
                    self.say(FACTIONS[faction]["name"] + " reputation +" + str(gained) + " (" + str(value) + ").")
                    break
            self.player.gold += enemy.gold
            for msg in self.player.gain_xp(enemy.xp):
                self.say(msg)
            if self.player.region == "blackfen" and self.player.herbs_quest_taken:
                self.player.blackfen_kills += 1
                self.say(f"Blackfen hunt: {self.player.blackfen_kills}/3.")
            if self.player.region == "ashenwood" and self.player.wardens_quest_taken:
                self.player.ashwood_kills += 1
                self.say(f"Old Patrol: {self.player.ashwood_kills}/3.")
            signature_drop = boss_drop(enemy.name)
            if signature_drop:
                if signature_drop not in self.player.inventory and signature_drop not in (self.player.weapon, self.player.armor):
                    self.player.inventory.append(signature_drop)
                    self.say(f"LEGENDARY DROP: {signature_drop}! A unique boss trophy is yours.")
            else:
                loot = roll_loot()
                if loot and loot not in self.player.inventory and loot not in (self.player.weapon, self.player.armor):
                    self.player.inventory.append(loot)
                    self.player.unidentified_items.append(loot)
                    self.say("UNIDENTIFIED LOOT: something valuable was recovered. Take it to the Cinderwatch workbench.")
            return True

    def use_skill(self, enemy):
        learned = [name for name in self.player.learned_skills if name in SKILLS]
        print("\nSKILLS")
        for index, name in enumerate(learned, 1):
            skill = SKILLS[name]
            print(str(index) + ") " + skill["name"] + " — " + str(skill["cost"]) + " MP")
        choice = input("Choose skill, or Enter to cancel: ").strip()
        if not choice or not choice.isdigit() or not 1 <= int(choice) <= len(learned):
            return False
        skill = SKILLS[learned[int(choice) - 1]]
        if self.player.mp < skill["cost"]:
            self.say("Not enough MP.")
            return False
        self.player.mp -= skill["cost"]
        damage = skill_damage(self.player, enemy, skill)
        enemy.hp -= damage
        self.say(skill["name"] + " deals " + str(damage) + " damage.")
        if skill.get("effect") and enemy.hp > 0:
            effect = dict(skill["effect"])
            enemy.status_effects.append(effect)
            self.say(enemy.name + " is afflicted with " + effect["kind"] + ".")
        return True

    def tick_enemy_effects(self, enemy):
        remaining = []
        for effect in enemy.status_effects:
            enemy.hp -= effect["damage"]
            effect["turns"] -= 1
            self.say(enemy.name + " suffers " + str(effect["damage"]) + " " + effect["kind"] + " damage.")
            if effect["turns"] > 0:
                remaining.append(effect)
        enemy.status_effects = remaining

    def skills(self):
        p = self.player
        profile = CLASSES[p.class_name]
        print("\n" + profile["name"] + " — " + profile["description"])
        print("Skill points: " + str(p.skill_points))
        for name in profile["skills"]:
            skill = SKILLS[name]
            print(skill["name"] + " (" + str(skill["cost"]) + " MP), level " + str(skill["level"]) + ": " + ("LEARNED" if name in p.learned_skills else "not learned"))
        choice = input("Enter skill key to learn, or Enter to close: ").strip().lower().replace(" ", "_")
        if choice in profile["skills"] and choice not in p.learned_skills:
            skill = SKILLS[choice]
            if p.level >= skill["level"] and p.skill_points > 0:
                p.skill_points -= 1
                p.learned_skills.append(choice)
                self.say("Learned " + skill["name"] + ".")
            else:
                self.say("You need the required level and one skill point.")

    def choose_class(self):
        print("\nChoose your path:")
        for key, profile in CLASSES.items():
            print(key + ") " + profile["name"] + " — " + profile["description"])
        choice = input("Class [warrior/ranger/mage/rogue] (warrior): ").strip().lower()
        if choice not in CLASSES:
            choice = "warrior"
        self.player.class_name = choice
        self.player.learned_skills = [CLASSES[choice]["starting_skill"]]
        self.say("You take the path of the " + CLASSES[choice]["name"] + ".")

    def equip(self, name):
        success, message = equip_item(self.player, name)
        self.say(message)
        return success

    def inventory(self):
        p = self.player
        print("\nINVENTORY")
        weapon_data = item_data(p.weapon)
        armor_data = item_data(p.armor)
        weapon_level = p.equipment_upgrades.get(p.weapon, 0)
        armor_level = p.equipment_upgrades.get(p.armor, 0)
        weapon_stats = [f"{weapon_data['attack'] + weapon_level:+d} ATK"]
        armor_stats = [f"{armor_data['defense'] + armor_level:+d} DEF"]
        for data, stats in ((weapon_data, weapon_stats), (armor_data, armor_stats)):
            if data.get("attack") and stats is not weapon_stats:
                stats.append(f"{data['attack']:+d} ATK")
            if data.get("defense") and stats is not armor_stats:
                stats.append(f"{data['defense']:+d} DEF")
            if data.get("max_hp"):
                stats.append(f"+{data['max_hp']} max HP")
            if data.get("max_mp"):
                stats.append(f"+{data['max_mp']} max MP")
        print(f"Equipped weapon: {p.weapon} [{RARITY_LABELS.get(weapon_data.get('rarity'), 'COMMON')}] ({', '.join(weapon_stats)})")
        print(f"Equipped armor:  {p.armor} [{RARITY_LABELS.get(armor_data.get('rarity'), 'COMMON')}] ({', '.join(armor_stats)})")
        crit_chance = equipment_crit_chance(p)
        damage_resistance = equipment_damage_reduction(p)
        curse_resistance = equipment_mp_resistance(p)
        if crit_chance:
            print(f"  Passive: +{int(crit_chance * 100)}% critical chance (including class affinity)")
        if damage_resistance:
            print(f"  Passive: {int(damage_resistance * 100)}% damage resistance")
        if curse_resistance:
            print(f"  Passive: {int(curse_resistance * 100)}% curse resistance")
        set_bonus = equipment_set_bonus(p)
        if set_bonus:
            print(f"  SET ACTIVE: {set_bonus['name']} — {set_bonus['description']}")
        for slot, name in (("weapon", p.weapon), ("armor", p.armor)):
            level = p.equipment_upgrades.get(name, 0)
            affix = p.equipment_enchantments.get(name)
            if level or affix:
                detail = [f"Forge +{level}"] if level else []
                if affix:
                    detail.append(ENCHANTMENTS[affix]["name"] + ": " + ENCHANTMENTS[affix]["description"])
                print(f"  {slot.title()} upgrades: " + " | ".join(detail))
        print(f"Potions: {p.potions} | Gold: {p.gold}")
        relic_name = RELICS[p.equipped_relic]["name"] if p.equipped_relic in RELICS else "None"
        print("Equipped relic: " + relic_name)
        print("Materials: " + " | ".join(f"{key} {p.resources.get(key, 0)}" for key in ("wood", "ore", "herbs", "crystal")))
        if not p.inventory:
            print("No unequipped equipment.")
        else:
            for index, name in enumerate(p.inventory, 1):
                data = item_data(name)
                if name in p.unidentified_items:
                    print(f"{index}) [UNIDENTIFIED] Unknown equipment — take to the workbench")
                    continue
                modifiers = []
                for stat, label in (("attack", "ATK"), ("defense", "DEF"), ("max_hp", "max HP"), ("max_mp", "max MP")):
                    value = data.get(stat, 0)
                    if stat in ("attack", "defense"):
                        value += p.equipment_upgrades.get(name, 0) if (
                            (stat == "attack" and data["kind"] == "weapon") or
                            (stat == "defense" and data["kind"] == "armor")
                        ) else 0
                    if value:
                        modifiers.append(f"{value:+d} {label}" if stat in ("attack", "defense") else f"+{value} {label}")
                if data.get("crit_chance"):
                    modifiers.append(f"+{int(data['crit_chance'] * 100)}% crit")
                if data.get("damage_reduction"):
                    modifiers.append(f"{int(data['damage_reduction'] * 100)}% resistance")
                if data.get("mp_resistance"):
                    modifiers.append(f"{int(data['mp_resistance'] * 100)}% curse resistance")
                level = p.equipment_upgrades.get(name, 0)
                if level:
                    modifiers.append(f"Forge +{level}")
                affix = p.equipment_enchantments.get(name)
                if affix:
                    modifiers.append(ENCHANTMENTS[affix]["name"])
                rarity = RARITY_LABELS.get(data.get("rarity"), "COMMON")
                print(f"{index}) [{rarity}] {name} ({', '.join(modifiers)})")
        if p.relics_owned:
            for index, relic_id in enumerate(p.relics_owned, 1):
                relic = RELICS.get(relic_id)
                if relic:
                    marker = " [EQUIPPED]" if p.equipped_relic == relic_id else ""
                    print(f"R{index}) {relic['name']} — {relic['description']}{marker}")
        choice = input("Equip item number, R# relic, U unequip, B bestiary, or Enter: ").strip().lower()
        if choice == "b":
            print("\nBESTIARY — KNOWN CREATURES")
            if not p.bestiary:
                print("No creatures recorded yet.")
            else:
                from .combat import enemy_element_profile
                for creature, count in sorted(p.bestiary.items()):
                    profile = enemy_element_profile(type("BestiaryEnemy", (), {"name": creature})())
                    clues = []
                    if profile["weak"]:
                        clues.append("weak: " + ", ".join(profile["weak"]))
                    if profile["resist"]:
                        clues.append("resists: " + ", ".join(profile["resist"]))
                    print(f"{creature} — defeated {count} time(s)" + (" | " + "; ".join(clues) if clues else " | no field notes"))
        if choice.isdigit() and 1 <= int(choice) <= len(p.inventory):
            self.equip(p.inventory[int(choice) - 1])
        elif choice.startswith("r") and choice[1:].isdigit():
            index = int(choice[1:]) - 1
            if 0 <= index < len(p.relics_owned):
                _, message = equip_relic(p, p.relics_owned[index])
                self.say(message)
        elif choice == "u":
            _, message = unequip_relic(p)
            self.say(message)
        input("Press Enter...")

    def character(self):
        p = self.player
        print("\nCHARACTER")
        print(f"{p.name} — Level {p.level} — {REGION_NAMES[p.region]}")
        print(f"HP {p.hp}/{p.max_hp} | MP {p.mp}/{p.max_mp}")
        print(f"Attack {p.attack} | Defense {p.defense}")
        print(f"XP {p.xp}/{p.level*20} | Gold {p.gold} | World seed {p.world_seed}")
        print("Materials: " + " | ".join(f"{key} {p.resources.get(key, 0)}" for key in ("wood", "ore", "herbs", "crystal")))
        input("\nPress Enter...")

    def quest(self):
        p = self.player
        print("\nQUEST LOG")
        print("THE ASHEN RELIC: " + ("Return the relic to the keeper." if p.relic_found else "Find the relic in the catacombs." if p.quest_taken else "Speak to the Cinderwatch keeper."))
        if p.wardens_quest_taken:
            print(f"THE OLD PATROL: Defeat Ashenwood enemies ({p.ashwood_kills}/3).")
        elif p.wardens_quest_done:
            print("THE OLD PATROL: Completed.")
        else:
            print("THE OLD PATROL: Find the ranger in Ashenwood.")
        if p.herbs_quest_taken:
            print(f"A QUIETER FEN: Defeat Blackfen enemies ({p.blackfen_kills}/3).")
        elif p.herbs_quest_done:
            print("A QUIETER FEN: Completed.")
        else:
            print("A QUIETER FEN: Find the herbalist in the Blackfen.")
        input("\nPress Enter...")

    def run(self):
        if not self.loaded_save:
            name = input("What is your name, wanderer? ").strip()
            if name:
                self.player.name = name[:18]
            self.choose_class()
        while self.running:
            self.render()
            command = input("> ").strip().lower()
            if command in ("w", "a", "s", "d"):
                directions = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}
                self.move(*directions[command])
            elif command == "i":
                self.inventory()
            elif command == "g":
                self.gather()
            elif command == "z":
                self.rest()
            elif command == "b":
                self.crafting_menu()
            elif command == "k":
                self.skills()
            elif command == "c":
                self.character()
            elif command == "q":
                self.quest()
            elif command == "l":
                self.regional_rumor()
            elif command == "f":
                self.factions()
            elif command == "h":
                print(HELP)
                input("Press Enter...")
            elif command == "save":
                self.save()
            elif command == "x":
                answer = input("Save before leaving? [Y/n] ").strip().lower()
                if answer != "n":
                    self.save()
                self.running = False
            else:
                self.say("Unknown command. Press H for help.")
        print("\nThe fog closes behind you. Until next time.")
