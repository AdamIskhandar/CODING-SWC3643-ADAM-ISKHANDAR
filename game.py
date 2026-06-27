"""
game.py – Entry point for Fantasy Kingdom: The River of Trials.

Run this file to start the game:
    python game.py

File structure
──────────────
game.py          ← entry point  (this file)
constants.py     ← screen config, colours, layout values, shared helpers
entity.py        ← Entity class (characters & items)
boat.py          ← Boat class
puzzle_rules.py  ← PuzzleRules (stateless rules engine)
level.py         ← Level class + LEVELS list
game_manager.py  ← GameManager (main loop, input, update, draw)
generate_assets.py ← run once to create assets/images/*.png
"""

from game_manager import GameManager

if __name__ == "__main__":
    game = GameManager()
    game.run()
