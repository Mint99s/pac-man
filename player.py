import pygame
import os
from constants import (
    TILE_SIZE, ASSETS_DIR, Direction, PACMAN_SPEED,
    INITIAL_LIVES, GRID_WIDTH
)

class Pacman:
    def __init__(self, start_pos=None):
        self.start_grid_pos = start_pos if start_pos else (9, 15)
        
        self.grid_x, self.grid_y = self.start_grid_pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.direction = Direction.NONE
        self.next_direction = Direction.NONE
        self.speed = PACMAN_SPEED
        
        self.lives = INITIAL_LIVES
        self.invulnerable = False
        self.invulnerable_timer = 0
        self.invulnerable_duration = 3000
        
        self.animation_frame = 0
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
        
        self.direction = Direction.NONE
        self.next_direction = Direction.NONE
        self.moving = False
        self.mouth_open = True
        self.animation_frame = 0
        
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
    
    def can_move(self, direction, game_map):
        if direction == Direction.NONE:
            return False
        
        dx, dy = direction
        new_x = self.grid_x + dx
        new_y = self.grid_y + dy
        
        return game_map.is_passable(new_x, new_y)
    
    def is_at_center(self):
        center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        offset_x = abs(self.pixel_x - center_x)
        offset_y = abs(self.pixel_y - center_y)
        
        return offset_x < 2 and offset_y < 2
    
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
            self.animation_frame = 1 if self.mouth_open else 0
        
        if self.is_at_center():
            if self.next_direction != Direction.NONE and self.can_move(self.next_direction, game_map):
                self.direction = self.next_direction
            
            self.grid_x = round(self.pixel_x / TILE_SIZE)
            self.grid_y = round(self.pixel_y / TILE_SIZE)
            
            if self.grid_x < 0:
                self.grid_x = GRID_WIDTH - 1
                self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
            elif self.grid_x >= GRID_WIDTH:
                self.grid_x = 0
                self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
            
            if self.direction != Direction.NONE and not self.can_move(self.direction, game_map):
                self.direction = Direction.NONE
        
        if self.direction != Direction.NONE:
            self.moving = True
            dx, dy = self.direction
            move_amount = self.speed * (delta_time / 16.67)
            
            self.pixel_x += dx * move_amount
            self.pixel_y += dy * move_amount
        else:
            self.moving = False
    
    def update_animation(self):
        if not self.moving:
            self.mouth_open = True
        
        dir_name = 'right'
        if self.direction == Direction.LEFT:
            dir_name = 'left'
        elif self.direction == Direction.UP:
            dir_name = 'up'
        elif self.direction == Direction.DOWN:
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
