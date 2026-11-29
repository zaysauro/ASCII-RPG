import json
import os
import random
from .config import TITLE, SAVE_PATH
from .entities import Player
from .world import build_world, draw_world, can_walk
from .combat import random_enemy, player_damage, enemy_damage

HELP = """
W/A/S/D  Move       I  Inventory
Q        Quest      C  Character
H        Help       SAVE  Save game
X        Quit
"""

class Game:
    def __init__(self):
        self.player = Player()
        self.world = build_world()
        self.running = True
        self.messages = [
            "The old kingdom is ash. Something still moves beneath it.",
            "A dying courier spoke of a relic lost in the eastern catacombs.",
        ]
        self.load_if_present()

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
                    self.say("Your journey continues.")
                except (OSError, ValueError, KeyError, TypeError):
                    self.say("Save file could not be loaded; a new journey begins.")

    def save(self):
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump({"player": self.player.to_dict()}, f, indent=2)
        self.say("Game saved.")

    def header(self):
        p = self.player
        print("=" * 49)
        print(f" {TITLE:^45}")
        print("=" * 49)
        print(f" {p.name:<18} LVL {p.level:<3} GOLD {p.gold}")
        print(f" HP [{p.hp:>2}/{p.max_hp:<2}]  MP [{p.mp:>2}/{p.max_mp:<2}]  XP {p.xp}/{p.level*20}")
        print("-" * 49)

    def render(self):
        os.system("cls" if os.name == "nt" else "clear")
        self.header()
        print(draw_world(self.world, self.player))
        print("-" * 49)
        print(" @ You  V Village  C Catacombs  S Shrine  T Trees")
        print(" . Trail  # Boundary")
        print("-" * 49)
        for msg in self.messages[-4:]:
            print(" " + msg)
        print("-" * 49)
        print(" [WASD] Move  [I] Inventory  [Q] Quest  [H] Help")
        print(" [C] Character  [SAVE] Save  [X] Exit")

    def move(self, dx, dy):
        nx, ny = self.player.x + dx, self.player.y + dy
        if not can_walk(self.world, nx, ny):
            self.say("The black trees and broken stone block your way.")
            return
        self.player.x, self.player.y = nx, ny
        tile = self.world[ny][nx]
        if tile == "V":
            self.village()
        elif tile == "C":
            self.catacombs()
        elif tile == "S":
            self.shrine()
        elif random.random() < 0.19:
            self.encounter()

    def village(self):
        self.say("You enter Cinderwatch, the last village beneath the grey sky.")
        print("\nCINDERWATCH — A lantern burns above the inn.")
        print("A) Buy a healing potion (8 gold)")
        print("B) Speak to the keeper")
        print("Enter to leave")
        choice = input("> ").strip().lower()
        if choice == "a":
            if self.player.gold >= 8:
                self.player.gold -= 8
                self.player.potions += 1
                self.say("Potion purchased.")
            else:
                self.say("You do not have enough gold.")
        elif choice == "b":
            if not self.player.quest_taken:
                print("\nKEEPER: The catacombs have awakened. Find the Ashen Relic.")
                input("Press Enter...")
                self.player.quest_taken = True
                self.say("Quest accepted: The Ashen Relic.")
            elif self.player.relic_found:
                print("\nKEEPER: You brought it back. The old bells may ring again.")
                print("Reward: 40 gold and 30 XP.")
                input("Press Enter...")
                self.player.gold += 40
                for message in self.player.gain_xp(30):
                    self.say(message)
                self.player.relic_found = False
                self.player.quest_taken = False
                self.say("Quest completed. Cinderwatch remembers your name.")
            else:
                self.say("KEEPER: The relic lies somewhere in the catacombs.")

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
        self.say("You descend into the catacombs...")
        self.encounter(force=True)
        if self.player.hp > 0 and random.random() < 0.65:
            self.player.relic_found = True
            self.say("You found the ASHEN RELIC. Return it to the keeper.")

    def encounter(self, force=False):
        enemy = random_enemy()
        self.say(f"A {enemy.name} emerges from the mist!")
        while enemy.hp > 0 and self.player.hp > 0:
            self.render()
            print(f"\nA {enemy.name} ({enemy.hp} HP) blocks your path.")
            print("[A] Attack  [P] Potion  [R] Run")
            action = input("> ").strip().lower()
            if action == "a":
                damage = player_damage(self.player, enemy)
                enemy.hp -= damage
                self.say(f"You strike for {damage} damage.")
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
            elif action == "r" and not force:
                if random.random() < 0.65:
                    self.say("You escape into the fog.")
                    return
                self.say("You fail to escape!")
            else:
                self.say("You cannot flee from this encounter.")
                continue
            if enemy.hp > 0:
                damage = enemy_damage(self.player, enemy)
                self.player.hp -= damage
                self.say(f"{enemy.name} hits you for {damage}.")
        if self.player.hp <= 0:
            self.player.hp = max(1, self.player.max_hp // 2)
            self.player.gold = max(0, self.player.gold - 5)
            self.player.x, self.player.y = 5, 4
            self.say("You fall. Cinderwatch's healer drags you back. 5 gold lost.")
        else:
            self.say(f"{enemy.name} is slain. +{enemy.xp} XP, +{enemy.gold} gold.")
            self.player.gold += enemy.gold
            for message in self.player.gain_xp(enemy.xp):
                self.say(message)

    def inventory(self):
        p = self.player
        print("\nINVENTORY")
        print(f" Weapon: {p.weapon} (+{p.attack} ATK)")
        print(f" Armor:  {p.armor} ({p.defense} DEF)")
        print(f" Potions: {p.potions}")
        print(f" Gold: {p.gold}")
        input("\nPress Enter...")

    def character(self):
        p = self.player
        print("\nCHARACTER")
        print(f" {p.name} — Level {p.level}")
        print(f" HP {p.hp}/{p.max_hp} | MP {p.mp}/{p.max_mp}")
        print(f" Attack {p.attack} | Defense {p.defense}")
        print(f" XP {p.xp}/{p.level*20}")
        input("\nPress Enter...")

    def quest(self):
        if not self.player.quest_taken:
            status = "No active quest. Speak to the keeper in Cinderwatch."
        elif self.player.relic_found:
            status = "THE ASHEN RELIC: Return the relic to the keeper in Cinderwatch."
        else:
            status = "THE ASHEN RELIC: Search the catacombs east of the forest."
        print("\nQUEST LOG\n" + status)
        input("\nPress Enter...")

    def run(self):
        print(f"\n{TITLE}\nA kingdom buried in ash. A relic waiting in the dark.\n")
        name = input("What is your name, wanderer? ").strip()
        if name:
            self.player.name = name[:18]
        while self.running:
            self.render()
            command = input("> ").strip().lower()
            if command in ("w", "a", "s", "d"):
                directions = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}
                self.move(*directions[command])
            elif command == "i":
                self.inventory()
            elif command == "c":
                self.character()
            elif command == "q":
                self.quest()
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
