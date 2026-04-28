import pygame
import os
from constants import (
    TILE_SIZE, ASSETS_DIR, Direction, PACMAN_SPEED,
    INITIAL_LIVES, GRID_WIDTH
)

UP = Direction.UP
DOWN = Direction.DOWN
LEFT = Direction.LEFT
RIGHT = Direction.RIGHT
NONE = Direction.NONE

class Pacman:
    def __init__(self, start_pos=None):
        self.start_grid_pos = start_pos if start_pos else (9, 15)
        
        self.grid_x, self.grid_y = self.start_grid_pos
        
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.direction = NONE
        self.next_direction = NONE
        self.speed = PACMAN_SPEED
        self.base_speed = PACMAN_SPEED
        
        self.lives = INITIAL_LIVES
        self.invulnerable = False
        self.invulnerable_timer = 0
        self.invulnerable_duration = 3000
        
        self.animation_timer = 0
        self.animation_interval = 100
        self.mouth_open = True
        
        self.moving = False
        
        self._load_images()
    
    def _load_images(self):
        self.images = {
            'right': [],
            'left': [],
            'up': [],
            'down': []
        }
        
        for direction in ['right', 'left', 'up', 'down']:
            for mouth_state in ['open', 'closed']:
                img_name = f'pacman_{direction}_{mouth_state}.png'
                img_path = os.path.join(ASSETS_DIR, img_name)
                try:
                    img = pygame.image.load(img_path).convert_alpha()
                    img = pygame.transform.scale(img, (TILE_SIZE - 4, TILE_SIZE - 4))
                    self.images[direction].append(img)
                except:
                    surface = pygame.Surface((TILE_SIZE - 4, TILE_SIZE - 4), pygame.SRCALPHA)
                    pygame.draw.circle(surface, (255, 255, 0), 
                                     ((TILE_SIZE - 4) // 2, (TILE_SIZE - 4) // 2), 
                                     (TILE_SIZE - 4) // 2 - 2)
                    self.images[direction].append(surface)
        
        self.current_image = self.images['right'][0]
    
    def reset(self, full_reset=False):
        self.grid_x, self.grid_y = self.start_grid_pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.direction = NONE
        self.next_direction = NONE
        self.moving = False
        self.mouth_open = True
        self.speed = self.base_speed
        
        if full_reset:
            self.lives = INITIAL_LIVES
        
        self.invulnerable = True
        self.invulnerable_timer = self.invulnerable_duration
    
    def set_start_position(self, pos):
        self.start_grid_pos = pos
        self.grid_x, self.grid_y = pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
    
    def get_grid_position(self):
        return (self.grid_x, self.grid_y)
    
    def get_pixel_position(self):
        return (self.pixel_x, self.pixel_y)
    
    def set_next_direction(self, direction):
        self.next_direction = direction
    
    def _can_move_to(self, direction, game_map):
        if direction == NONE:
            return False
        
        dx, dy = direction
        target_x = self.grid_x + dx
        target_y = self.grid_y + dy
        
        return game_map.is_passable(target_x, target_y, is_ghost=False)
    
    def _get_grid_center(self, gx, gy):
        return (gx * TILE_SIZE + TILE_SIZE // 2, gy * TILE_SIZE + TILE_SIZE // 2)
    
    def _is_nearly_at_center(self):
        center_x, center_y = self._get_grid_center(self.grid_x, self.grid_y)
        
        offset_x = abs(self.pixel_x - center_x)
        offset_y = abs(self.pixel_y - center_y)
        
        threshold = self.speed * 2
        return offset_x < threshold and offset_y < threshold
    
    def _snap_to_center(self):
        center_x, center_y = self._get_grid_center(self.grid_x, self.grid_y)
        self.pixel_x = center_x
        self.pixel_y = center_y
    
    def _update_grid_from_pixel(self):
        new_gx = int(self.pixel_x // TILE_SIZE)
        new_gy = int(self.pixel_y // TILE_SIZE)
        
        if new_gx < 0 or new_gx >= GRID_WIDTH:
            if self.grid_y == 9:
                if new_gx < 0:
                    self.grid_x = GRID_WIDTH - 1
                else:
                    self.grid_x = 0
                self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
            return
        
        if 0 <= new_gx < GRID_WIDTH and 0 <= new_gy < 21:
            self.grid_x = new_gx
            self.grid_y = new_gy
    
    def update(self, delta_time, game_map):
        if self.invulnerable:
            self.invulnerable_timer -= delta_time
            if self.invulnerable_timer <= 0:
                self.invulnerable = False
                self.invulnerable_timer = 0
        
        self.animation_timer += delta_time
        if self.animation_timer >= self.animation_interval:
            self.animation_timer = 0
            self.mouth_open = not self.mouth_open
        
        at_center = self._is_nearly_at_center()
        
        if at_center:
            self._snap_to_center()
            self._update_grid_from_pixel()
            
            if self.next_direction != NONE:
                if self._can_move_to(self.next_direction, game_map):
                    self.direction = self.next_direction
                    self.next_direction = NONE
            
            if self.direction != NONE:
                if not self._can_move_to(self.direction, game_map):
                    self.direction = NONE
        
        if self.direction != NONE:
            self.moving = True
            dx, dy = self.direction
            move_amount = self.speed * (delta_time / 16.67)
            
            new_px = self.pixel_x + dx * move_amount
            new_py = self.pixel_y + dy * move_amount
            
            if dx != 0:
                current_center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
                next_center_x = (self.grid_x + dx) * TILE_SIZE + TILE_SIZE // 2
                
                passed_center = False
                if dx > 0:
                    passed_center = new_px >= next_center_x
                else:
                    passed_center = new_px <= next_center_x
                
                if passed_center:
                    target_gx = self.grid_x + dx
                    if 0 <= target_gx < GRID_WIDTH:
                        if not game_map.is_passable(target_gx, self.grid_y, is_ghost=False):
                            new_px = current_center_x
                            self.direction = NONE
            
            if dy != 0:
                current_center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
                next_center_y = (self.grid_y + dy) * TILE_SIZE + TILE_SIZE // 2
                
                passed_center = False
                if dy > 0:
                    passed_center = new_py >= next_center_y
                else:
                    passed_center = new_py <= next_center_y
                
                if passed_center:
                    target_gy = self.grid_y + dy
                    if 0 <= target_gy < 21:
                        if not game_map.is_passable(self.grid_x, target_gy, is_ghost=False):
                            new_py = current_center_y
                            self.direction = NONE
            
            self.pixel_x = new_px
            self.pixel_y = new_py
            
            if self.grid_y == 9:
                if self.pixel_x < -TILE_SIZE // 2:
                    self.pixel_x = GRID_WIDTH * TILE_SIZE + TILE_SIZE // 2
                elif self.pixel_x > GRID_WIDTH * TILE_SIZE + TILE_SIZE // 2:
                    self.pixel_x = -TILE_SIZE // 2
        else:
            self.moving = False
    
    def update_animation(self):
        if not self.moving:
            self.mouth_open = True
        
        dir_name = 'right'
        if self.direction == LEFT:
            dir_name = 'left'
        elif self.direction == UP:
            dir_name = 'up'
        elif self.direction == DOWN:
            dir_name = 'down'
        
        frame_idx = 0 if self.mouth_open else 1
        if dir_name in self.images and len(self.images[dir_name]) > frame_idx:
            self.current_image = self.images[dir_name][frame_idx]
    
    def lose_life(self):
        self.lives -= 1
        return self.lives <= 0
    
    def gain_life(self):
        self.lives += 1
    
    def draw(self, screen):
        self.update_animation()
        
        draw_x = self.pixel_x - (TILE_SIZE - 4) // 2
        draw_y = self.pixel_y - (TILE_SIZE - 4) // 2
        
        if self.invulnerable:
            flash_interval = 100
            current_time = pygame.time.get_ticks()
            if (current_time // flash_interval) % 2 == 0:
                temp_img = self.current_image.copy()
                temp_img.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(temp_img, (draw_x, draw_y))
            else:
                screen.blit(self.current_image, (draw_x, draw_y))
        else:
            screen.blit(self.current_image, (draw_x, draw_y))
