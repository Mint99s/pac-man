import pygame
import os
from constants import (
    TILE_SIZE, GRID_WIDTH, GRID_HEIGHT, ASSETS_DIR,
    GHOST_HOUSE_X, GHOST_HOUSE_Y, DOT_POINTS, POWER_POINTS
)

PACMAN_MAP = [
    "###################",
    "#........#........#",
    "#.###.###.###.###.#",
    "#O...............O#",
    "#.###.#.#####.#.###.#",
    "#.....#...#...#.....#",
    "#####.### # ###.#####",
    "    #.#       #.#    ",
    "#####.# ##-## #.#####",
    "     .  #   #  .     ",
    "#####.# ##### #.#####",
    "    #.#       #.#    ",
    "#####.# ##### #.#####",
    "#........#........#",
    "#.###.###.###.###.#",
    "#O..#.....P.....#..O#",
    "###.#.#.#####.#.#.###",
    "#.....#...#...#.....#",
    "#.#########.#########",
    "#...................#",
    "###################"
]

VALIDATED_MAP = [
    "###################",
    "#........#........#",
    "#.###.###.###.###.#",
    "#O...............O#",
    "#.###.#.#####.#.###.#",
    "#.....#...#...#.....#",
    "#####.### # ###.#####",
    "    #.#       #.#    ",
    "#####.# ##-## #.#####",
    "     .  #   #  .     ",
    "#####.# ##### #.#####",
    "    #.#       #.#    ",
    "#####.# ##### #.#####",
    "#........#........#",
    "#.###.###.###.###.#",
    "#O..#.....P.....#..O#",
    "###.#.#.#####.#.#.###",
    "#.....#...#...#.....#",
    "#.#########.#########",
    "#...................#",
    "###################"
]

class MapTile:
    WALL = 0
    EMPTY = 1
    DOT = 2
    POWER_PELLET = 3
    GHOST_HOUSE = 4
    GHOST_HOUSE_GATE = 5

class GameMap:
    def __init__(self):
        self.tile_size = TILE_SIZE
        self.width = GRID_WIDTH
        self.height = GRID_HEIGHT
        self.tiles = []
        self.original_tiles = []
        self.dots_eaten = 0
        self.total_dots = 0
        self.pacman_start_pos = (9, 15)
        self.ghost_start_positions = []
        self.tunnel_rows = [9]
        
        self._load_images()
        self._init_map()
        
    def _init_map(self):
        self.tiles = []
        self.original_tiles = []
        self.total_dots = 0
        self.dots_eaten = 0
        self.ghost_start_positions = []
        
        for y in range(self.height):
            tile_row = []
            original_row = []
            
            for x in range(self.width):
                tile = self._get_default_tile(x, y)
                tile_row.append(tile)
                original_row.append(tile)
                
                if tile == MapTile.DOT or tile == MapTile.POWER_PELLET:
                    self.total_dots += 1
            
            self.tiles.append(tile_row)
            self.original_tiles.append(original_row)
        
        self.ghost_start_positions = [
            (9, 9),
            (8, 9),
            (10, 9),
            (9, 8)
        ]
        
        print(f"Map initialized: {self.width}x{self.height}")
        print(f"Pacman start: {self.pacman_start_pos}")
        print(f"Total dots: {self.total_dots}")
    
    def _get_default_tile(self, x, y):
        if x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1:
            return MapTile.WALL
        
        if (8 <= x <= 10) and (8 <= y <= 10):
            if y == 8 and x == 9:
                return MapTile.GHOST_HOUSE_GATE
            return MapTile.GHOST_HOUSE
        
        if self._is_wall_position(x, y):
            return MapTile.WALL
        
        if x == 9 and y == 15:
            self.pacman_start_pos = (x, y)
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
    
    def _is_wall_position(self, x, y):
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
    
    def _load_images(self):
        self.wall_img = pygame.image.load(os.path.join(ASSETS_DIR, 'wall.png')).convert_alpha()
        self.wall_img = pygame.transform.scale(self.wall_img, (TILE_SIZE, TILE_SIZE))
        
        self.dot_img = pygame.image.load(os.path.join(ASSETS_DIR, 'dot.png')).convert_alpha()
        self.dot_img = pygame.transform.scale(self.dot_img, (TILE_SIZE, TILE_SIZE))
        
        self.power_img = pygame.image.load(os.path.join(ASSETS_DIR, 'power_pellet.png')).convert_alpha()
        self.power_img = pygame.transform.scale(self.power_img, (TILE_SIZE, TILE_SIZE))
        
        self.empty_img = pygame.image.load(os.path.join(ASSETS_DIR, 'empty.png')).convert_alpha()
        self.empty_img = pygame.transform.scale(self.empty_img, (TILE_SIZE, TILE_SIZE))
        
        self.ghost_house_img = pygame.image.load(os.path.join(ASSETS_DIR, 'ghost_house.png')).convert_alpha()
        self.ghost_house_img = pygame.transform.scale(self.ghost_house_img, (TILE_SIZE, TILE_SIZE))
    
    def reset(self):
        for y in range(self.height):
            for x in range(self.width):
                self.tiles[y][x] = self.original_tiles[y][x]
        
        self.dots_eaten = 0
    
    def is_valid_position(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height
    
    def is_wall(self, x, y):
        if not self.is_valid_position(x, y):
            return True
        return self.tiles[y][x] == MapTile.WALL
    
    def is_ghost_house_gate(self, x, y):
        if not self.is_valid_position(x, y):
            return False
        return self.tiles[y][x] == MapTile.GHOST_HOUSE_GATE
    
    def is_ghost_house(self, x, y):
        if not self.is_valid_position(x, y):
            return False
        return self.tiles[y][x] == MapTile.GHOST_HOUSE
    
    def is_tunnel(self, x, y):
        if y in self.tunnel_rows:
            if x < 0 or x >= self.width:
                return True
        return False
    
    def is_passable(self, x, y, is_ghost=False, can_enter_gate=False):
        if x < 0 or x >= self.width:
            if y in self.tunnel_rows:
                return True
            return False
        
        if y < 0 or y >= self.height:
            return False
        
        tile = self.tiles[y][x]
        
        if tile == MapTile.WALL:
            return False
        
        if tile == MapTile.GHOST_HOUSE_GATE:
            return is_ghost and can_enter_gate
        
        if tile == MapTile.GHOST_HOUSE:
            return is_ghost
        
        return True
    
    def can_move_to(self, from_x, from_y, direction, is_ghost=False, can_enter_gate=False):
        if direction == (0, 0):
            return False
        
        dx, dy = direction
        new_x = from_x + dx
        new_y = from_y + dy
        
        return self.is_passable(new_x, new_y, is_ghost, can_enter_gate)
    
    def get_valid_directions(self, x, y, is_ghost=False, can_enter_gate=False, 
                               exclude_direction=None):
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        valid = []
        
        def opposite(d):
            dx, dy = d
            return (-dx, -dy)
        
        for direction in directions:
            if exclude_direction and direction == opposite(exclude_direction):
                continue
            
            if self.can_move_to(x, y, direction, is_ghost, can_enter_gate):
                valid.append(direction)
        
        return valid
    
    def get_tile_at(self, x, y):
        if not self.is_valid_position(x, y):
            if y in self.tunnel_rows:
                return MapTile.EMPTY
            return MapTile.WALL
        return self.tiles[y][x]
    
    def eat_dot(self, x, y):
        if not self.is_valid_position(x, y):
            return 0
        
        tile = self.tiles[y][x]
        
        if tile == MapTile.DOT:
            self.tiles[y][x] = MapTile.EMPTY
            self.dots_eaten += 1
            return DOT_POINTS
        
        if tile == MapTile.POWER_PELLET:
            self.tiles[y][x] = MapTile.EMPTY
            self.dots_eaten += 1
            return POWER_POINTS
        
        return 0
    
    def is_complete(self):
        return self.dots_eaten >= self.total_dots
    
    def get_pixel_position(self, grid_x, grid_y):
        return (grid_x * self.tile_size, grid_y * self.tile_size)
    
    def get_grid_position(self, pixel_x, pixel_y):
        return (int(pixel_x // self.tile_size), int(pixel_y // self.tile_size))
    
    def get_center_pixel(self, grid_x, grid_y):
        return (
            grid_x * self.tile_size + self.tile_size // 2,
            grid_y * self.tile_size + self.tile_size // 2
        )
    
    def get_wrapped_position(self, grid_x, grid_y):
        wrapped_x = grid_x
        wrapped_y = grid_y
        
        if grid_y in self.tunnel_rows:
            if grid_x < 0:
                wrapped_x = self.width - 1
            elif grid_x >= self.width:
                wrapped_x = 0
        
        return (wrapped_x, wrapped_y)
    
    def draw(self, screen):
        for y in range(self.height):
            for x in range(self.width):
                tile = self.tiles[y][x]
                pixel_x = x * self.tile_size
                pixel_y = y * self.tile_size
                
                screen.fill((0, 0, 0), (pixel_x, pixel_y, self.tile_size, self.tile_size))
                
                if tile == MapTile.WALL:
                    screen.blit(self.wall_img, (pixel_x, pixel_y))
                elif tile == MapTile.DOT:
                    screen.blit(self.dot_img, (pixel_x, pixel_y))
                elif tile == MapTile.POWER_PELLET:
                    screen.blit(self.power_img, (pixel_x, pixel_y))
                elif tile == MapTile.GHOST_HOUSE:
                    screen.blit(self.ghost_house_img, (pixel_x, pixel_y))
                elif tile == MapTile.GHOST_HOUSE_GATE:
                    pygame.draw.rect(screen, (128, 128, 128), 
                                   (pixel_x, pixel_y + self.tile_size // 2 - 2, 
                                    self.tile_size, 4))
