import pygame
import os
import random
from constants import (
    TILE_SIZE, ASSETS_DIR, Direction, GHOST_SPEED, 
    GHOST_SPEED_SCARED, GRID_WIDTH, GRID_HEIGHT,
    GHOST_HOUSE_X, GHOST_HOUSE_Y
)
from map import MapTile

class GhostMode:
    SCATTER = 0
    CHASE = 1
    SCARED = 2
    EATEN = 3

class GhostType:
    BLINKY = 0
    PINKY = 1
    INKY = 2
    CLYDE = 3

class Ghost:
    def __init__(self, ghost_type, start_pos=None):
        self.ghost_type = ghost_type
        self.type_name = {
            GhostType.BLINKY: 'blinky',
            GhostType.PINKY: 'pinky',
            GhostType.INKY: 'inky',
            GhostType.CLYDE: 'clyde'
        }[ghost_type]
        
        self.start_grid_pos = start_pos if start_pos else (GHOST_HOUSE_X, GHOST_HOUSE_Y)
        
        self.scatter_targets = {
            GhostType.BLINKY: (GRID_WIDTH - 3, 0),
            GhostType.PINKY: (2, 0),
            GhostType.INKY: (GRID_WIDTH - 3, GRID_HEIGHT - 1),
            GhostType.CLYDE: (2, GRID_HEIGHT - 1)
        }
        
        self.grid_x, self.grid_y = self.start_grid_pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.direction = Direction.NONE
        self.speed = GHOST_SPEED
        self.normal_speed = GHOST_SPEED
        self.scared_speed = GHOST_SPEED_SCARED
        
        self.mode = GhostMode.SCATTER
        self.prev_mode = GhostMode.SCATTER
        self.scared_timer = 0
        self.mode_timer = 0
        self.mode_index = 0
        
        self.mode_schedule = [
            (7000, GhostMode.SCATTER),
            (20000, GhostMode.CHASE),
            (7000, GhostMode.SCATTER),
            (20000, GhostMode.CHASE),
            (5000, GhostMode.SCATTER),
            (20000, GhostMode.CHASE),
            (5000, GhostMode.SCATTER),
            (float('inf'), GhostMode.CHASE)
        ]
        
        self.in_house = self._is_ghost_house(self.start_grid_pos)
        self.release_timer = 0
        self.release_delay = {
            GhostType.BLINKY: 0,
            GhostType.PINKY: 3000,
            GhostType.INKY: 6000,
            GhostType.CLYDE: 9000
        }[ghost_type]
        
        self.eaten = False
        
        self._load_images()
    
    def _load_images(self):
        self.images = {}
        
        ghost_names = ['blinky', 'pinky', 'inky', 'clyde']
        for name in ghost_names:
            img_path = os.path.join(ASSETS_DIR, f'ghost_{name}.png')
            try:
                img = pygame.image.load(img_path).convert_alpha()
                img = pygame.transform.scale(img, (TILE_SIZE - 4, TILE_SIZE - 4))
                self.images[name] = img
            except:
                colors = {
                    'blinky': (255, 0, 0),
                    'pinky': (255, 184, 255),
                    'inky': (0, 255, 255),
                    'clyde': (255, 184, 82)
                }
                surface = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
                pygame.draw.circle(surface, colors[name], 
                                 ((TILE_SIZE - 4) // 2, (TILE_SIZE - 4) // 2), 
                                 (TILE_SIZE - 4) // 2 - 2)
                self.images[name] = surface
        
        for state in ['scared', 'scared_flash']:
            img_path = os.path.join(ASSETS_DIR, f'ghost_{state}.png')
            try:
                img = pygame.image.load(img_path).convert_alpha()
                img = pygame.transform.scale(img, (TILE_SIZE - 4, TILE_SIZE - 4))
                self.images[state] = img
            except:
                colors = {'scared': (0, 0, 255), 'scared_flash': (255, 255, 255)}
                surface = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
                pygame.draw.circle(surface, colors[state], 
                                 ((TILE_SIZE - 4) // 2, (TILE_SIZE - 4) // 2), 
                                 (TILE_SIZE - 4) // 2 - 2)
                self.images[state] = surface
        
        self.current_image = self.images[self.type_name]
    
    def _is_ghost_house(self, pos):
        x, y = pos
        return 8 <= x <= 10 and 8 <= y <= 10
    
    def reset(self, full_reset=False):
        self.grid_x, self.grid_y = self.start_grid_pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.direction = Direction.NONE
        self.mode = GhostMode.SCATTER
        self.prev_mode = GhostMode.SCATTER
        self.scared_timer = 0
        self.mode_timer = 0
        self.mode_index = 0
        self.speed = self.normal_speed
        self.eaten = False
        self.in_house = self._is_ghost_house(self.start_grid_pos)
        self.release_timer = 0
    
    def set_start_position(self, pos):
        self.start_grid_pos = pos
        self.grid_x, self.grid_y = pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        self.in_house = self._is_ghost_house(pos)
    
    def get_grid_position(self):
        return (self.grid_x, self.grid_y)
    
    def get_pixel_position(self):
        return (self.pixel_x, self.pixel_y)
    
    def is_scared(self):
        return self.mode == GhostMode.SCARED and not self.eaten
    
    def is_eaten(self):
        return self.eaten
    
    def scare(self, duration):
        if not self.eaten:
            if self.mode != GhostMode.SCARED:
                self.prev_mode = self.mode
            self.mode = GhostMode.SCARED
            self.scared_timer = duration
            self.speed = self.scared_speed
            
            if self.direction != Direction.NONE:
                dx, dy = self.direction
                self.direction = (-dx, -dy)
    
    def get_eaten(self):
        self.eaten = True
        self.mode = GhostMode.EATEN
        self.speed = self.normal_speed * 2
    
    def _get_chase_target(self, player, player_dir, blinky_pos=None):
        px, py = player
        
        if self.ghost_type == GhostType.BLINKY:
            return (px, py)
        
        elif self.ghost_type == GhostType.PINKY:
            dx, dy = player_dir
            target_x = px + dx * 4
            target_y = py + dy * 4
            if dx == 0 and dy == -1:
                target_x -= 4
            return (target_x, target_y)
        
        elif self.ghost_type == GhostType.INKY:
            if blinky_pos is None:
                return (px, py)
            
            dx, dy = player_dir
            temp_x = px + dx * 2
            temp_y = py + dy * 2
            
            bx, by = blinky_pos
            target_x = 2 * temp_x - bx
            target_y = 2 * temp_y - by
            
            return (target_x, target_y)
        
        elif self.ghost_type == GhostType.CLYDE:
            dist = self._manhattan_distance((self.grid_x, self.grid_y), (px, py))
            if dist > 8:
                return (px, py)
            else:
                return self.scatter_targets[GhostType.CLYDE]
        
        return (px, py)
    
    def _manhattan_distance(self, pos1, pos2):
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    def _get_available_directions(self, game_map):
        directions = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
        available = []
        
        opposite = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
            Direction.NONE: Direction.NONE
        }
        
        for direction in directions:
            if direction == opposite.get(self.direction, Direction.NONE) and self.direction != Direction.NONE:
                continue
            
            dx, dy = direction
            new_x = self.grid_x + dx
            new_y = self.grid_y + dy
            
            if self.eaten and new_x == GHOST_HOUSE_X and new_y == GHOST_HOUSE_Y:
                available.append(direction)
                continue
            
            is_ghost = not self.eaten
            if game_map.is_passable(new_x, new_y, is_ghost=is_ghost):
                available.append(direction)
        
        return available
    
    def _choose_direction(self, target, game_map):
        available = self._get_available_directions(game_map)
        
        if not available:
            return Direction.NONE
        
        if len(available) == 1:
            return available[0]
        
        best_direction = None
        best_distance = float('inf')
        worst_distance = -1
        
        if self.mode == GhostMode.SCARED and not self.eaten:
            for direction in available:
                dx, dy = direction
                new_pos = (self.grid_x + dx, self.grid_y + dy)
                dist = self._manhattan_distance(new_pos, target)
                
                if dist > worst_distance:
                    worst_distance = dist
                    best_direction = direction
        else:
            for direction in available:
                dx, dy = direction
                new_pos = (self.grid_x + dx, self.grid_y + dy)
                dist = self._manhattan_distance(new_pos, target)
                
                if dist < best_distance:
                    best_distance = dist
                    best_direction = direction
        
        if best_direction is None and available:
            best_direction = random.choice(available)
        
        return best_direction
    
    def is_at_center(self):
        center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        offset_x = abs(self.pixel_x - center_x)
        offset_y = abs(self.pixel_y - center_y)
        
        return offset_x < 2 and offset_y < 2
    
    def update(self, delta_time, game_map, player, player_dir, blinky_pos=None):
        current_time = pygame.time.get_ticks()
        
        if not self.in_house and self.mode != GhostMode.SCARED and self.mode != GhostMode.EATEN:
            self.mode_timer += delta_time
            
            if self.mode_index < len(self.mode_schedule):
                duration, mode = self.mode_schedule[self.mode_index]
                if self.mode_timer >= duration:
                    self.mode_timer = 0
                    self.mode_index += 1
                    
                    if self.mode == GhostMode.CHASE and mode == GhostMode.SCATTER:
                        self.mode = GhostMode.SCATTER
                        if self.direction != Direction.NONE:
                            dx, dy = self.direction
                            self.direction = (-dx, -dy)
                    elif self.mode == GhostMode.SCATTER and mode == GhostMode.CHASE:
                        self.mode = GhostMode.CHASE
        
        if self.mode == GhostMode.SCARED:
            self.scared_timer -= delta_time
            if self.scared_timer <= 0:
                self.mode = self.prev_mode
                self.speed = self.normal_speed
                self.eaten = False
        
        if self.in_house:
            self.release_timer += delta_time
            if self.release_timer >= self.release_delay:
                self.in_house = False
                self.grid_x = GHOST_HOUSE_X
                self.grid_y = GHOST_HOUSE_Y - 1
                self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
                self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
                self.direction = Direction.UP
        
        if self.eaten:
            if self.grid_x == GHOST_HOUSE_X and self.grid_y == GHOST_HOUSE_Y:
                self.eaten = False
                self.mode = self.prev_mode
                self.speed = self.normal_speed
        
        if self.is_at_center():
            self.grid_x = round(self.pixel_x / TILE_SIZE)
            self.grid_y = round(self.pixel_y / TILE_SIZE)
            
            if self.grid_x < 0:
                self.grid_x = GRID_WIDTH - 1
                self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
            elif self.grid_x >= GRID_WIDTH:
                self.grid_x = 0
                self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
            
            if self.eaten:
                target = (GHOST_HOUSE_X, GHOST_HOUSE_Y)
            elif self.mode == GhostMode.SCATTER:
                target = self.scatter_targets[self.ghost_type]
            elif self.mode == GhostMode.CHASE:
                target = self._get_chase_target(player, player_dir, blinky_pos)
            elif self.mode == GhostMode.SCARED:
                target = player
            else:
                target = player
            
            self.direction = self._choose_direction(target, game_map)
        
        if self.direction != Direction.NONE:
            dx, dy = self.direction
            move_amount = self.speed * (delta_time / 16.67)
            
            self.pixel_x += dx * move_amount
            self.pixel_y += dy * move_amount
    
    def update_image(self):
        if self.eaten:
            self.current_image = self.images['scared']
        elif self.mode == GhostMode.SCARED:
            flash_interval = 200
            current_time = pygame.time.get_ticks()
            if self.scared_timer < 2000 and (current_time // flash_interval) % 2 == 0:
                self.current_image = self.images['scared_flash']
            else:
                self.current_image = self.images['scared']
        else:
            self.current_image = self.images[self.type_name]
    
    def draw(self, screen):
        self.update_image()
        
        draw_x = self.pixel_x - (TILE_SIZE - 4) // 2
        draw_y = self.pixel_y - (TILE_SIZE - 4) // 2
        
        screen.blit(self.current_image, (draw_x, draw_y))
