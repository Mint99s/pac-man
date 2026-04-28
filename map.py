import pygame
import os
from constants import (
    TILE_SIZE, GRID_WIDTH, GRID_HEIGHT, ASSETS_DIR,
    GHOST_HOUSE_X, GHOST_HOUSE_Y, DOT_POINTS, POWER_POINTS
)

CLASSIC_MAP = [
    "###################",
    "#........#........#",
    "#.###.###.###.###.#",
    "#O.................O#",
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
    PACMAN_START = 6

class GameMap:
    def __init__(self):
        self.tile_size = TILE_SIZE
        self.width = GRID_WIDTH
        self.height = GRID_HEIGHT
        self.tiles = []
        self.original_tiles = []
        self.dots_eaten = 0
        self.total_dots = 0
        self.pacman_start_pos = None
        self.ghost_start_positions = []
        
        self._load_images()
        self._parse_map(CLASSIC_MAP)
        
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
    
    def _parse_map(self, map_layout):
        self.tiles = []
        self.original_tiles = []
        self.total_dots = 0
        self.dots_eaten = 0
        
        for y, row in enumerate(map_layout):
            tile_row = []
            original_row = []
            
            for x, char in enumerate(row):
                if char == '#':
                    tile_row.append(MapTile.WALL)
                    original_row.append(MapTile.WALL)
                elif char == '.' or char == 'P':
                    tile_row.append(MapTile.DOT)
                    original_row.append(MapTile.DOT)
                    self.total_dots += 1
                    if char == 'P':
                        self.pacman_start_pos = (x, y)
                elif char == 'O':
                    tile_row.append(MapTile.POWER_PELLET)
                    original_row.append(MapTile.POWER_PELLET)
                    self.total_dots += 1
                elif char == '-':
                    tile_row.append(MapTile.GHOST_HOUSE_GATE)
                    original_row.append(MapTile.GHOST_HOUSE_GATE)
                    self.ghost_start_positions.append((x, y))
                elif char == ' ':
                    tile_row.append(MapTile.EMPTY)
                    original_row.append(MapTile.EMPTY)
                else:
                    tile_row.append(MapTile.GHOST_HOUSE)
                    original_row.append(MapTile.GHOST_HOUSE)
                    if char not in ['#', '.', 'O', 'P', '-', ' ']:
                        self.ghost_start_positions.append((x, y))
            
            self.tiles.append(tile_row)
            self.original_tiles.append(original_row)
        
        if not self.pacman_start_pos:
            self.pacman_start_pos = (9, 15)
        
        if len(self.ghost_start_positions) < 4:
            base_x = GHOST_HOUSE_X
            base_y = GHOST_HOUSE_Y
            self.ghost_start_positions = [
                (base_x, base_y),
                (base_x - 1, base_y),
                (base_x + 1, base_y),
                (base_x, base_y - 1)
            ]
    
    def reset(self):
        for y in range(self.height):
            for x in range(self.width):
                self.tiles[y][x] = self.original_tiles[y][x]
        
        self.dots_eaten = 0
        self.total_dots = sum(row.count(MapTile.DOT) + row.count(MapTile.POWER_PELLET) 
                               for row in self.original_tiles)
    
    def is_wall(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return True
        return self.tiles[y][x] == MapTile.WALL
    
    def is_passable(self, x, y, is_ghost=False, is_scared=False):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            if y == 9:
                return True
            return False
        
        tile = self.tiles[y][x]
        
        if tile == MapTile.WALL:
            return False
        
        if tile == MapTile.GHOST_HOUSE_GATE:
            return is_ghost
        
        return True
    
    def get_tile_at(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return MapTile.EMPTY
        return self.tiles[y][x]
    
    def eat_dot(self, x, y):
        tile = self.get_tile_at(x, y)
        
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
