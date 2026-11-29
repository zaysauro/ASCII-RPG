# ASHEN REALMS
**A dark-fantasy open-world ASCII RPG for the terminal.**

Explore the haunted frontier, visit Cinderwatch, descend into the catacombs, fight creatures, gain levels, and recover the Ashen Relic.

## Requirements
- Python 3.10+
- No third-party dependencies

## Run
```bash
python3 main.py
```

## Controls
- `W/A/S/D`: move
- `I`: inventory
- `C`: character sheet
- `Q`: quest log
- `H`: help
- `SAVE`: save game
- `X`: exit

## World legend
- `@` Player · `V` Cinderwatch · `C` Catacombs · `S` Shrine
- `T` Impassable forest · `#` Boundary · `.` Trail

## Features in v0.1.0
- Forest map with landmarks and a connected exploration trail
- Village hub, healing shrine, and catacombs
- Turn-based combat with multiple enemy types
- Potions, gold, XP, levels, and character stats
- First quest: The Ashen Relic
- JSON save/load

## Project layout
```text
main.py
ashen_realms/
  __init__.py
  config.py
  entities.py
  world.py
  combat.py
  game.py
tests/
  test_core.py
```

Run tests: `python3 -m unittest discover -s tests`.

## Roadmap
- [ ] 0.2: equipment drops, shops, NPC dialogue, map transitions
- [ ] 0.3: multi-region world, dungeon rooms, boss encounters
- [ ] 0.4: crafting, skills, magic, status effects
- [ ] 0.5: richer saves, settings, expanded automated tests
