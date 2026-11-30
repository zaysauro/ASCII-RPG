# ASHEN REALMS
**A dark-fantasy open-world ASCII RPG for the terminal.**

Explore the haunted frontier, visit Cinderwatch, descend into the catacombs, cross into the Blackfen, fight creatures, collect equipment, and complete quests.

## Requirements
- Python 3.10+
- No third-party dependencies

## Run
```bash
python3 main.py
```

## Controls
- `W/A/S/D`: move
- `I`: inventory and equip gear
- `K`: skill tree and skill learning
- `G`: gather a resource node beneath the player
- `Z`: build a wilderness camp (costs 2 wood) and recover HP/MP
- `B`: open the Cinderwatch workbench for crafting, identification, forging and enchanting
- `SAVE`: save game
- `C`: character sheet
- `Q`: quest log
- `L`: hear a deterministic local rumor for the current region
- `F`: inspect faction standings and reputation benefits
- `H`: help
- `X`: exit
- Combat-only: `A` attack, `S` skill, `P` potion, `G` guard, `R` run

## World legend
- `@` Player · `V` Cinderwatch · `C` Catacombs · `S` Shrine · `D` Blackfen Reliquary
- `>` / `<` Regional gates · `R` Ranger · `H` Herbalist
- `T` Dark trees · `M` Marsh · `w` Ashwood · `o` Ore
- `h` Fen herbs · `c` Crystal · `#` Boundary · `.` Trail

## Screenshots

![ASHEN REALMS ASCII dark-fantasy poster](docs/screenshots/ashen-realms-poster.svg)

[View the raw ASCII poster](docs/screenshots/ashen-realms-poster.txt)

![Ashenwood fog-of-war gameplay capture, world seed 912](docs/screenshots/ashenwood.svg)

![The Sunken Sepulchre](docs/screenshots/sunken-sepulchre.svg)

## Features in v0.14.0 (in progress)
- Elemental weapon enchantments: Flame, Frost, Storm and Venom; damage rises against matching weaknesses and falls against resistances
- Regional creatures and both major bosses have elemental profiles; unknown enemies remain neutral
- Persistent Bestiary records defeated creature counts and reveals known elemental weaknesses/resistances from inventory (B)
- Seeded rare royal treasure chambers can appear in the Sunken Sepulchre, yielding a unique Cinderstaff and bonus crystals; duplicate unique gear converts to ore
- Rare wilderness discoveries (starfall scars, sealed royal coffers and spirit wells) have distinct rewards and remain one-time events per world-time window
- Two regional roaming bosses can emerge from rare wilderness encounters: the Heartwood Stag in Ashenwood and the Mirebound Colossus in Blackfen, each with a legendary signature drop; victories also grant +15 reputation with the region's allied faction
- Bestiary and expanded enchantment state migrate safely from older saves

## Features in v0.13.0 (in progress)
- Three equipment sets activate bonuses only when both named weapon and armor pieces are equipped: Frontier Scout, Ashen Warden and Blackfen Regent
- The Cinderwatch workbench can forge owned weapons and armor up to +3 using escalating ore and crystal costs
- Equipment can receive one persistent random enchantment: Keen, Warded, Arcane or Vital
- Enemy equipment drops are unidentified; spend 1 crystal and 1 herb at the workbench before equipping, forging or enchanting them
- Forge levels, enchantments and unidentified-item state are persisted and validated during legacy save migration
- Inventory displays active set bonuses, forge levels, enchantment names and unidentified finds
- Tests cover set matching, forge material costs, enchantment effects, identification gates and save migration

## Features in v0.12.0
- Five equipment rarity tiers from Common to Legendary, shown directly in the inventory
- Weapons can grant critical-hit chance; armor can grant percentage damage resistance, curse resistance and vitality bonuses
- Class affinities add distinct equipment synergies: Rangers with bows, Rogues with blades, Warriors with armor and Mages against curses
- Equipment swaps apply only the difference between old and new bonuses, preserving missing HP/MP and returning replaced gear to the pack
- Field enemies can drop additional uncommon and rare gear; Ashen Warden and Fen-Crowned Regent each award a guaranteed, unique signature equipment drop on defeat
- Equipment bonuses are applied by the combat resolver and persist through the existing weapon/armor save fields
- Tests cover rarity metadata, equipment swaps, passive combat effects, save round-trips and boss reward mapping

## Features in v0.11.0 (in progress)
- Combat telegraphs enemy intent before each enemy turn, exposing special attacks before they resolve
- Boss-specific attack cycles for the Fen-Crowned Regent and Ashen Warden; the Mired Knight uses an elite pattern
- Contextual Guard action reduces incoming HP damage and mana drain, rewarding timing instead of trading attacks
- Distinct enemy intents include lunges, feints, curses, shield bashes, crushing blows, tidal sweeps and gravebrand strikes
- Combat tests cover boss patterns, intent progression and guard mitigation

## Features in v0.10.0 (in progress)
- Separate Blackfen Reliquary dungeon reached from the D landmark in the Blackfen
- Seeded ASCII chamber map with a Thorn Key, optional secret cache, environmental trap, miniboss, locked gate and final guardian
- Room checkpoints, key ownership, secret discovery and dungeon completion persist across save/load
- Defeating the Fen-Crowned Regent awards the unique Mireglass Crown relic (+1 attack, +1 defense, +2 maximum MP)
- Dedicated tests cover deterministic generation, room ordering, enemy profiles, map rendering, save migration and relic equipment

## Features in v0.9.0 (in progress)
- Three-depth Sunken Sepulchre expedition with seven chambers per floor, seeded layouts, battle rooms, caches, traps and lore
- Each depth has a deterministic layout derived from the world seed; the Ashen Warden guards the third depth
- Progress is automatically saved after resolved rooms, allowing an expedition to resume after defeat or quitting between rooms
- Treasure rewards and trap damage scale with dungeon depth; the final Warden gains health, attack and rewards
- Caches award gold and occasional potions; traps deal bounded damage and cannot reduce the player below 1 HP
- Relic ownership and equipped state persist in saves, and swapping relics removes the previous bonus cleanly
- Three factions: Cinderwatch Compact, Ashenwood Wardens and Blackfen Kin
- Reputation ranges from -100 to +100, with six standing tiers from Hunted to Exalted
- Three faction-linked quest paths are represented by distinct contracts: The Ashen Relic, The Old Patrol and A Quieter Fen
- Completing The Ashen Relic grants Cinderwatch reputation; The Old Patrol grants Ashenwood Wardens reputation; A Quieter Fen grants Blackfen Kin reputation
- Positive Cinderwatch standing unlocks up to 15% market discounts
- Reputation and Ashenwood patrol progress are persisted in saves; older saves migrate with neutral standings
- Faction status screen (`F`) displays standing, reputation and current benefits
- Deterministic daily schedules for the Cinderwatch keeper, Ashenwood ranger and Blackfen herbalist
- Daily regional rumors in Cinderwatch, selected from the world seed and in-game day
- Rumors remain stable throughout a day, then refresh on the next in-game day
- Separate Ashenwood and Blackfen rumor pools add local lore and exploration hints
- Market rumor interaction is available without advancing time or changing save data
- NPC availability changes with the in-game clock; characters leave their stations during rest hours
- Morning, daytime and evening greetings reflect each NPC's current routine
- Existing quests remain compatible; schedules are derived from the saved world clock and require no save migration

## Features in v0.8.0 (in progress)
- Wilderness camping on open ground, with a two-wood campfire cost
- Rest advances the world clock by one hour and restores up to 12 HP and 4 MP
- Campfires can attract hostile encounters; severe weather increases the risk
- The Cinder Caravan visits Cinderwatch during daylight on selected world days, with seed-based stock
- Resting is unavailable when fully recovered or without enough wood

## Features in v0.7.0 (in progress)
- Persistent in-game clock: one hour passes every six successful movement/gather actions
- Day, morning, dusk and night periods, with the current day and time shown in the HUD
- Deterministic regional weather forecasts: clear skies, fog, rain and thunderstorms
- Night and severe weather reduce exploration visibility
- Fog and storms make wilderness encounters more likely
- Seeded wilderness events: abandoned caches, ash pilgrims, scavenger remains and forgotten waystones
- Event rewards affect gold, materials, HP or MP; each event window resolves only once per save
- World time is saved and legacy saves migrate with a zeroed clock

## Features in v0.6.0
- Harvestable resource nodes: ashwood, iron ore, fen herbs and rare crystal
- Resource nodes are generated deterministically from the world's seed
- Gathering depletes a node permanently; depleted nodes stay depleted after saving and reloading
- Four recipes for weapons, armor and healing tonics
- Crafting consumes materials only after validating the full recipe cost
- Material inventory and gathered-node state are stored in the save file
- Crafted gear can be equipped through the existing inventory system

## Features in v0.5.0
- Seeded regional maps: the same save always rebuilds the same world
- Fog of war with a five-tile discovery radius
- Explored terrain remains visible as a dimmed lowercase memory after leaving the area
- Exploration state persists independently for Ashenwood and the Blackfen
- Legacy saves automatically receive a world seed and an empty exploration journal

## Features in v0.4.0
- Four playable classes: Warrior, Ranger, Mage and Rogue
- Class-specific skills with MP costs and level requirements
- Skill points earned on level-up
- Damage-over-time effects: burn, poison and bleed
- Enemy archetypes: aggressive, guarded, tactical and caster
- Backward-compatible save migration for class progression

## Features in v0.3.0
- Multi-chamber Sunken Sepulchre dungeon
- Unique Ashen Warden boss encounter with dedicated rewards
- Dungeon completion guarantees the main-quest relic after defeating the boss

## Features in v0.2.0
- Two explorable regions: Ashenwood and the Blackfen
- Regional gates and distinct enemy encounters
- Cinderwatch market with healing potions and equipment
- Equipment drops, inventory, and weapon/armor upgrades
- Main quest: The Ashen Relic
- Blackfen side quest: A Quieter Fen
- Turn-based combat, XP, levels, gold, and healing shrine
- JSON save/load with backward compatibility for v0.1 saves

## Project layout
```text
main.py
ashen_realms/
  __init__.py
  config.py
  entities.py
  world.py
  combat.py
  items.py
  crafting.py
  environment.py
  events.py
  merchants.py
  npcs.py
  factions.py
  splash.py
  blackfen_dungeon.py
  progression.py
  game.py
tests/
  test_core.py
  test_rumors.py
  test_factions.py
```

## Tests
```bash
python3 -m unittest discover -s tests -v
```

## Roadmap
- [x] 0.2: second region, equipment drops, shop, NPCs, side quest
- [x] 0.3: multi-room dungeon and boss encounter
- [x] 0.4: classes, skill trees, status effects and enemy archetypes
- [x] 0.5: seeded world generation and persistent fog of war
- [x] 0.6: gathering, resource persistence and crafting recipes
- [x] 0.7: regional environment, weather and persistent wilderness events
- [x] 0.8: wilderness camping, ASCII title screen and traveling merchant prototype
- [x] 0.9 foundation: daily NPC schedules and time-aware dialogue
- [x] 0.9 expansion: factions, reputation and the Sunken Sepulchre\n- [x] 0.10: Blackfen Reliquary, secret chambers, keyed gates and unique relic reward\n- [x] 0.11: telegraphed enemy attacks, boss patterns and defensive combat
- [x] 0.12: rarity equipment, passive combat modifiers and unique boss trophies
- [x] 0.13: equipment sets, forging, identification and enchantments
- [ ] 0.14: elemental combat, regional weaknesses and persistent Bestiary
