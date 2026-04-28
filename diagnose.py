#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Diagnostic script to check Pac-Man game logic"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from constants import (
    TILE_SIZE, GRID_WIDTH, GRID_HEIGHT, Direction
)
from map import GameMap, MapTile

UP = Direction.UP
DOWN = Direction.DOWN
LEFT = Direction.LEFT
RIGHT = Direction.RIGHT
NONE = Direction.NONE

def test_map():
    print("=" * 60)
    print("TESTING MAP INITIALIZATION")
    print("=" * 60)
    
    game_map = GameMap()
    
    print(f"\nMap dimensions: {game_map.width} x {game_map.height}")
    print(f"Pacman start position: {game_map.pacman_start_pos}")
    print(f"Total dots: {game_map.total_dots}")
    print(f"Ghost start positions: {game_map.ghost_start_positions}")
    
    px, py = game_map.pacman_start_pos
    print(f"\nChecking Pacman start position ({px}, {py}):")
    tile = game_map.get_tile_at(px, py)
    print(f"  Tile type: {tile}")
    print(f"  Is wall? {game_map.is_wall(px, py)}")
    print(f"  Is passable (for Pacman)? {game_map.is_passable(px, py, is_ghost=False)}")
    
    print(f"\nChecking surrounding positions:")
    for direction, name in [(UP, "UP"), (DOWN, "DOWN"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]:
        dx, dy = direction
        nx, ny = px + dx, py + dy
        is_passable = game_map.is_passable(nx, ny, is_ghost=False)
        tile_type = game_map.get_tile_at(nx, ny)
        print(f"  {name} ({nx}, {ny}): passable={is_passable}, tile={tile_type}")
    
    return game_map

def test_direction_comparison():
    print("\n" + "=" * 60)
    print("TESTING DIRECTION COMPARISON")
    print("=" * 60)
    
    print(f"\nDirection.UP = {Direction.UP}")
    print(f"Direction.DOWN = {Direction.DOWN}")
    print(f"Direction.LEFT = {Direction.LEFT}")
    print(f"Direction.RIGHT = {Direction.RIGHT}")
    print(f"Direction.NONE = {Direction.NONE}")
    
    print(f"\nDirection.UP == (0, -1): {Direction.UP == (0, -1)}")
    print(f"Direction.DOWN == (0, 1): {Direction.DOWN == (0, 1)}")
    print(f"Direction.LEFT == (-1, 0): {Direction.LEFT == (-1, 0)}")
    print(f"Direction.RIGHT == (1, 0): {Direction.RIGHT == (1, 0)}")
    print(f"Direction.NONE == (0, 0): {Direction.NONE == (0, 0)}")

def test_ghost_positions(game_map):
    print("\n" + "=" * 60)
    print("TESTING GHOST HOUSE AREA")
    print("=" * 60)
    
    print(f"\nGhost house area (x=8-10, y=8-10):")
    for y in range(8, 11):
        for x in range(8, 11):
            tile = game_map.get_tile_at(x, y)
            is_passable_ghost = game_map.is_passable(x, y, is_ghost=True)
            is_passable_pacman = game_map.is_passable(x, y, is_ghost=False)
            print(f"  ({x}, {y}): tile={tile}, ghost_passable={is_passable_ghost}, pacman_passable={is_passable_pacman}")
    
    print(f"\nGhost house gate area (x=9, y=7-9):")
    for y in range(7, 10):
        x = 9
        tile = game_map.get_tile_at(x, y)
        is_passable_ghost = game_map.is_passable(x, y, is_ghost=True, can_enter_gate=True)
        is_passable_ghost_no_gate = game_map.is_passable(x, y, is_ghost=True, can_enter_gate=False)
        print(f"  ({x}, {y}): tile={tile}, ghost_with_gate={is_passable_ghost}, ghost_no_gate={is_passable_ghost_no_gate}")

def main():
    print("Pac-Man Game Diagnostic")
    print("=" * 60)
    
    try:
        game_map = test_map()
        test_direction_comparison()
        test_ghost_positions(game_map)
        
        print("\n" + "=" * 60)
        print("DIAGNOSTIC COMPLETE")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
