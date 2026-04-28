import pygame
import os
import random
from constants import (
    TILE_SIZE, ASSETS_DIR, GHOST_SPEED, 
    GHOST_SPEED_SCARED, GRID_WIDTH, GRID_HEIGHT,
    GHOST_HOUSE_X, GHOST_HOUSE_Y, POWER_PELLET_DURATION
)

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

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
NONE = (0, 0)

ALL_DIRECTIONS = [UP, DOWN, LEFT, RIGHT]

def opposite(direction):
    dx, dy = direction
    return (-dx, -dy)

def manhattan_distance(pos1, pos2):
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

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
        
        self.direction = NONE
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
        
        self.in_house = self._is_in_ghost_house(self.start_grid_pos)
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
    
    def _is_in_ghost_house(self, pos):
        x, y = pos
        return 8 <= x <= 10 and 8 <= y <= 10
    
    def reset(self, full_reset=False):
        self.grid_x, self.grid_y = self.start_grid_pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.direction = NONE
        self.mode = GhostMode.SCATTER
        self.prev_mode = GhostMode.SCATTER
        self.scared_timer = 0
        self.mode_timer = 0
        self.mode_index = 0
        self.speed = self.normal_speed
        self.eaten = False
        self.in_house = self._is_in_ghost_house(self.start_grid_pos)
        self.release_timer = 0
    
    def set_start_position(self, pos):
        self.start_grid_pos = pos
        self.grid_x, self.grid_y = pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        self.in_house = self._is_in_ghost_house(pos)
    
    def get_grid_position(self):
        return (self.grid_x, self.grid_y)
    
    def get_pixel_position(self):
        return (self.pixel_x, self.pixel_y)
    
    def is_scared(self):
        return self.mode == GhostMode.SCARED and not self.eaten
    
    def is_eaten(self):
        return self.eaten
    
    def scare(self, duration=POWER_PELLET_DURATION):
        if not self.eaten:
            if self.mode != GhostMode.SCARED:
                self.prev_mode = self.mode
            self.mode = GhostMode.SCARED
            self.scared_timer = duration
            self.speed = self.scared_speed
            
            if self.direction != NONE:
                self.direction = opposite(self.direction)
    
    def get_eaten(self):
        self.eaten = True
        self.mode = GhostMode.EATEN
        self.speed = self.normal_speed * 2
    
    def _get_chase_target(self, player_pos, player_dir, blinky_pos=None):
        px, py = player_pos
        dx, dy = player_dir if player_dir != NONE else RIGHT
        
        if self.ghost_type == GhostType.BLINKY:
            return (px, py)
        
        elif self.ghost_type == GhostType.PINKY:
            target_x = px + dx * 4
            target_y = py + dy * 4
            if dx == 0 and dy == -1:
                target_x -= 4
            return (target_x, target_y)
        
        elif self.ghost_type == GhostType.INKY:
            if blinky_pos is None:
                return (px, py)
            
            temp_x = px + dx * 2
            temp_y = py + dy * 2
            
            bx, by = blinky_pos
            target_x = 2 * temp_x - bx
            target_y = 2 * temp_y - by
            
            return (target_x, target_y)
        
        elif self.ghost_type == GhostType.CLYDE:
            dist = manhattan_distance((self.grid_x, self.grid_y), (px, py))
            if dist > 8:
                return (px, py)
            else:
                return self.scatter_targets[GhostType.CLYDE]
        
        return (px, py)
    
    def _can_move(self, direction, game_map, can_enter_gate=False):
        if direction == NONE:
            return False
        
        dx, dy = direction
        new_x = self.grid_x + dx
        new_y = self.grid_y + dy
        
        return game_map.is_passable(new_x, new_y, is_ghost=True, can_enter_gate=can_enter_gate)
    
    def _get_valid_directions(self, game_map, can_enter_gate=False):
        valid = []
        opposite_dir = opposite(self.direction) if self.direction != NONE else NONE
        
        for direction in ALL_DIRECTIONS:
            if direction == opposite_dir and self.direction != NONE:
                continue
            
            if self._can_move(direction, game_map, can_enter_gate):
                valid.append(direction)
        
        return valid
    
    def _choose_direction_by_target(self, target, game_map, can_enter_gate=False):
        valid_directions = self._get_valid_directions(game_map, can_enter_gate)
        
        if not valid_directions:
            return NONE
        
        if len(valid_directions) == 1:
            return valid_directions[0]
        
        best_direction = None
        best_distance = float('inf')
        worst_distance = -1
        
        if self.mode == GhostMode.SCARED and not self.eaten:
            for direction in valid_directions:
                dx, dy = direction
                new_pos = (self.grid_x + dx, self.grid_y + dy)
                dist = manhattan_distance(new_pos, target)
                
                if dist > worst_distance:
                    worst_distance = dist
                    best_direction = direction
        else:
            for direction in valid_directions:
                dx, dy = direction
                new_pos = (self.grid_x + dx, self.grid_y + dy)
                dist = manhattan_distance(new_pos, target)
                
                if dist < best_distance:
                    best_distance = dist
                    best_direction = direction
        
        if best_direction is None:
            best_direction = random.choice(valid_directions)
        
        return best_direction
    
    def _is_at_grid_center(self):
        center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        offset_x = abs(self.pixel_x - center_x)
        offset_y = abs(self.pixel_y - center_y)
        
        threshold = self.speed * 2
        return offset_x < threshold and offset_y < threshold
    
    def _snap_to_grid_center(self):
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
    
    def _update_grid_position(self):
        new_grid_x = int(self.pixel_x // TILE_SIZE)
        new_grid_y = int(self.pixel_y // TILE_SIZE)
        
        if new_grid_x < 0 or new_grid_x >= GRID_WIDTH:
            if new_grid_y == 9:
                if new_grid_x < 0:
                    self.grid_x = GRID_WIDTH - 1
                else:
                    self.grid_x = 0
                self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
            return
        
        if 0 <= new_grid_x < GRID_WIDTH and 0 <= new_grid_y < GRID_HEIGHT:
            self.grid_x = new_grid_x
            self.grid_y = new_grid_y
    
    def update(self, delta_time, game_map, player_pos, player_dir, blinky_pos=None):
        if not self.in_house and self.mode != GhostMode.SCARED and self.mode != GhostMode.EATEN:
            self.mode_timer += delta_time
            
            if self.mode_index < len(self.mode_schedule):
                duration, mode = self.mode_schedule[self.mode_index]
                if self.mode_timer >= duration:
                    self.mode_timer = 0
                    self.mode_index += 1
                    
                    if self.mode == GhostMode.CHASE and mode == GhostMode.SCATTER:
                        self.mode = GhostMode.SCATTER
                        if self.direction != NONE:
                            self.direction = opposite(self.direction)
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
                self.direction = UP
        
        if self.eaten:
            if self.grid_x == GHOST_HOUSE_X and self.grid_y == GHOST_HOUSE_Y:
                self.eaten = False
                self.mode = self.prev_mode
                self.speed = self.normal_speed
        
        if self._is_at_grid_center():
            self._snap_to_grid_center()
            self._update_grid_position()
            
            can_enter_gate = self.eaten
            
            if self.eaten:
                target = (GHOST_HOUSE_X, GHOST_HOUSE_Y)
                can_enter_gate = True
            elif self.mode == GhostMode.SCATTER:
                target = self.scatter_targets[self.ghost_type]
            elif self.mode == GhostMode.CHASE:
                target = self._get_chase_target(player_pos, player_dir, blinky_pos)
            elif self.mode == GhostMode.SCARED:
                target = player_pos
            else:
                target = player_pos
            
            new_direction = self._choose_direction_by_target(target, game_map, can_enter_gate)
            if new_direction != NONE:
                self.direction = new_direction
        
        if self.direction != NONE:
            dx, dy = self.direction
            move_amount = self.speed * (delta_time / 16.67)
            
            new_pixel_x = self.pixel_x + dx * move_amount
            new_pixel_y = self.pixel_y + dy * move_amount
            
            if dx != 0:
                target_center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
                next_center_x = (self.grid_x + dx) * TILE_SIZE + TILE_SIZE // 2
                
                if dx > 0:
                    if new_pixel_x > next_center_x and self.grid_x + 1 >= GRID_WIDTH:
                        pass
                    elif new_pixel_x > next_center_x:
                        new_grid_x = self.grid_x + 1
                        can_enter_gate = self.eaten
                        if not game_map.is_passable(new_grid_x, self.grid_y, is_ghost=True, can_enter_gate=can_enter_gate):
                            new_pixel_x = target_center_x
                else:
                    if new_pixel_x < next_center_x and self.grid_x - 1 < 0:
                        pass
                    elif new_pixel_x < next_center_x:
                        new_grid_x = self.grid_x - 1
                        can_enter_gate = self.eaten
                        if not game_map.is_passable(new_grid_x, self.grid_y, is_ghost=True, can_enter_gate=can_enter_gate):
                            new_pixel_x = target_center_x
            
            if dy != 0:
                target_center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
                next_center_y = (self.grid_y + dy) * TILE_SIZE + TILE_SIZE // 2
                
                new_grid_y = self.grid_y + dy
                can_enter_gate = self.eaten
                if not game_map.is_passable(self.grid_x, new_grid_y, is_ghost=True, can_enter_gate=can_enter_gate):
                    if dy > 0 and new_pixel_y > target_center_y:
                        new_pixel_y = target_center_y
                    elif dy < 0 and new_pixel_y < target_center_y:
                        new_pixel_y = target_center_y
            
            self.pixel_x = new_pixel_x
            self.pixel_y = new_pixel_y
            
            if self.grid_y == 9:
                if self.pixel_x < -TILE_SIZE // 2:
                    self.pixel_x = GRID_WIDTH * TILE_SIZE + TILE_SIZE // 2
                elif self.pixel_x > GRID_WIDTH * TILE_SIZE + TILE_SIZE // 2:
                    self.pixel_x = -TILE_SIZE // 2
    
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
