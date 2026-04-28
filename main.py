#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Pac-Man Game
A classic Pac-Man game implemented with Python and Pygame.

Features:
- Classic Pac-Man maze gameplay
- Multiple game modes (Classic and Timed)
- Four different ghosts with unique AI behaviors
- Power-ups and fruit system
- Pause and game over screens

Controls:
- Arrow Keys or WASD: Move Pac-Man
- P: Pause the game
- ESC: Return to menu / Quit
- ENTER: Start game / Play again
"""

import pygame
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS
from game import Game, GameMode

def check_dependencies():
    try:
        import pygame
        print(f"Pygame version: {pygame.version.ver}")
        return True
    except ImportError:
        print("Error: Pygame is not installed.")
        print("Please install pygame with: pip install pygame")
        return False

def show_help():
    print("""
Pac-Man Game Controls:
=======================
MENU:
  Up/Down Arrows  - Select game mode
  Enter           - Start game
  ESC             - Quit

IN GAME:
  Arrow Keys/WASD - Move Pac-Man
  P               - Pause/Resume
  ESC             - Return to menu

GAME MODES:
  Classic Mode    - Traditional Pac-Man gameplay
  Timed Mode      - Eat all dots before time runs out!
""")

def main():
    print("=" * 50)
    print("           PAC-MAN GAME")
    print("=" * 50)
    
    if not check_dependencies():
        input("\nPress Enter to exit...")
        return 1
    
    print("\nInitializing game...")
    
    for arg in sys.argv:
        if arg.lower() in ['-h', '--help', '/?']:
            show_help()
            return 0
    
    try:
        game = Game()
        print("Game initialized successfully!")
        print("\nGame running... (Close the game window to exit)")
        print("-" * 50)
        
        game.run()
        
    except Exception as e:
        print(f"\nError occurred: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        pygame.quit()
    
    print("\nThanks for playing!")
    return 0

if __name__ == '__main__':
    sys.exit(main())
