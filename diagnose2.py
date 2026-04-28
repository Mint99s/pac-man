#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Simple diagnostic without pygame display"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from constants import (
    TILE_SIZE, GRID_WIDTH, GRID_HEIGHT, Direction
)

UP = Direction.UP
DOWN = Direction.DOWN
LEFT = Direction.LEFT
RIGHT = Direction.RIGHT
NONE = Direction.NONE

class MapTile:
    WALL = 0
    EMPTY = 1
    DOT = 2
    POWER_PELLET = 3
    GHOST_HOUSE = 4
    GHOST_HOUSE_GATE = 5

def _is_wall_position(x, y):
    horizontal_walls = [
        (1, 2, 3), (5, 2, 3), (9, 2, 1), (11, 2, 3), (15, 2, 3),
        (1, 4, 3), (5, 4, 1), (7, 4, 5), (13, 4, 1), (15, 4, 3),
        (0, 6, 5), (6, 6, 3), (10, 6, 3), (14, 6, 5),
        (4, 7, 2), (13, 7, 2),
        (0, 8, 5), (6, 8, 2), (11, 8, 2), (14, 8, 5),
        (6, 10, 2), (11, 10, 2),
        (0, 10, 5), (6, 10, 2), (11, 10, 2), (14, 10, 5),
        (4, 11, 2), (13, 11, 2),
        (0, 12, 5), (6, 12, 2), (11, 12, 2), (14, 12, 5),
        (1, 14, 3), (5, 14, 3), (9, 14, 1), (11, 14, 3), (15, 14, 3),
        (0, 16, 3), (4, 16, 2), (6, 16, 1), (8, 16, 5), (14, 16, 2), (16, 16, 3),
        (1, 18, 9), (11, 18, 8),
    ]
    
    vertical_walls = [
        (2, 1, 2), (6, 1, 2), (12, 1, 2), (16, 1, 2),
        (2, 4, 2), (6, 3, 3), (12, 3, 3), (16, 4, 2),
        (5, 5, 2), (13, 5, 2),
        (9, 7, 3),
        (5, 8, 3), (13, 8, 3),
        (5, 11, 3), (13, 11, 3),
        (9, 11, 3),
        (5, 14, 2), (13, 14, 2),
        (2, 15, 3), (6, 15, 2), (12, 15, 2), (16, 15, 3),
        (4, 16, 3), (14, 16, 3),
        (2, 17, 2), (6, 17, 2), (12, 17, 2), (16, 17, 2),
        (9, 18, 3),
    ]
    
    for (wx, wy, length) in horizontal_walls:
        if y == wy and wx <= x < wx + length:
            return True
    
    for (wx, wy, length) in vertical_walls:
        if x == wx and wy <= y < wy + length:
            return True
    
    return False

def _get_default_tile(x, y, width=19, height=21):
    if x == 0 or x == width - 1 or y == 0 or y == height - 1:
        return MapTile.WALL
    
    if (8 <= x <= 10) and (8 <= y <= 10):
        if y == 8 and x == 9:
            return MapTile.GHOST_HOUSE_GATE
        return MapTile.GHOST_HOUSE
    
    if _is_wall_position(x, y):
        return MapTile.WALL
    
    if x == 9 and y == 15:
        return MapTile.DOT
    
    if (x == 1 and y == 3) or (x == 17 and y == 3) or \
       (x == 1 and y == 15) or (x == 17 and y == 15):
        return MapTile.POWER_PELLET
    
    if y == 9 and (x < 3 or x > 15):
        return MapTile.EMPTY
    
    if y == 7 and (x < 5 or x > 13):
        return MapTile.EMPTY
    
    if y == 11 and (x < 5 or x > 13):
        return MapTile.EMPTY
    
    return MapTile.DOT

def is_passable(x, y, width=19, height=21, is_ghost=False, can_enter_gate=False):
    tunnel_rows = [9]
    
    if x < 0 or x >= width:
        if y in tunnel_rows:
            return True
        return False
    
    if y < 0 or y >= height:
        return False
    
    tile = _get_default_tile(x, y, width, height)
    
    if tile == MapTile.WALL:
        return False
    
    if tile == MapTile.GHOST_HOUSE_GATE:
        return is_ghost and can_enter_gate
    
    if tile == MapTile.GHOST_HOUSE:
        return is_ghost
    
    return True

def main():
    print("=" * 60)
    print("Pac-Man Map Logic Diagnostic")
    print("=" * 60)
    
    px, py = 9, 15
    print(f"\nPacman start position ({px}, {py}):")
    
    tile = _get_default_tile(px, py)
    print(f"  Tile type: {tile}")
    print(f"  Is wall? {_is_wall_position(px, py)}")
    print(f"  Is passable (for Pacman)? {is_passable(px, py, is_ghost=False)}")
    
    print(f"\nChecking surrounding positions from ({px}, {py}):")
    for direction, name in [((0, -1), "UP"), ((0, 1), "DOWN"), ((-1, 0), "LEFT"), ((1, 0), "RIGHT")]:
        dx, dy = direction
        nx, ny = px + dx, py + dy
        tile = _get_default_tile(nx, ny)
        passable = is_passable(nx, ny, is_ghost=False)
        is_wall = _is_wall_position(nx, ny)
        print(f"  {name} ({nx}, {ny}): tile={tile}, is_wall={is_wall}, passable={passable}")
    
    print(f"\n" + "=" * 60)
    print("Checking ghost house area (x=8-10, y=8-10):")
    print("=" * 60)
    
    for y in range(8, 11):
        for x in range(8, 11):
            tile = _get_default_tile(x, y)
            passable_ghost = is_passable(x, y, is_ghost=True, can_enter_gate=True)
            passable_pacman = is_passable(x, y, is_ghost=False)
            print(f"  ({x}, {y}): tile={tile}, ghost_passable(with_gate)={passable_ghost}, pacman_passable={passable_pacman}")
    
    print(f"\n" + "=" * 60)
    print("Test: Can Pacman move RIGHT from (9,15)?")
    print("=" * 60)
    
    test_x, test_y = 9, 15
    direction = (1, 0)  # RIGHT
    dx, dy = direction
    target_x, target_y = test_x + dx, test_y + dy
    
    print(f"  Current position: ({test_x}, {test_y})")
    print(f"  Target position (RIGHT): ({target_x}, {target_y})")
    print(f"  Target is passable? {is_passable(target_x, target_y, is_ghost=False)}")
    
    tile_name = {
        MapTile.WALL: "WALL",
        MapTile.EMPTY: "EMPTY",
        MapTile.DOT: "DOT",
        MapTile.POWER_PELLET: "POWER_PELLET",
        MapTile.GHOST_HOUSE: "GHOST_HOUSE",
        MapTile.GHOST_HOUSE_GATE: "GHOST_HOUSE_GATE"
    }
    
    print(f"\n" + "=" * 60)
    print("Tile Legend:")
    print("=" * 60)
    for k, v in tile_name.items():
        print(f"  {k}: {v}")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
