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
        
        self.direction = (0, 0)
        self.next_direction = (0, 0)
        self.speed = PACMAN_SPEED
        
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
        
        self.direction = (0, 0)
        self.next_direction = (0, 0)
        self.moving = False
        self.mouth_open = True
        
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
    
    def can_move_in_direction(self, direction, game_map):
        if direction == (0, 0):
            return False
        
        dx, dy = direction
        new_x = self.grid_x + dx
        new_y = self.grid_y + dy
        
        return game_map.is_passable(new_x, new_y, is_ghost=False)
    
    def is_at_grid_center(self):
        center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        offset_x = abs(self.pixel_x - center_x)
        offset_y = abs(self.pixel_y - center_y)
        
        threshold = self.speed * 2
        return offset_x < threshold and offset_y < threshold
    
    def snap_to_grid_center(self):
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
    
    def update_grid_position(self):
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
        
        if 0 <= new_grid_x < GRID_WIDTH and 0 <= new_grid_y < 21:
            self.grid_x = new_grid_x
            self.grid_y = new_grid_y
    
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
        
        if self.is_at_grid_center():
            self.snap_to_grid_center()
            self.update_grid_position()
            
            if self.next_direction != (0, 0):
                if self.can_move_in_direction(self.next_direction, game_map):
                    self.direction = self.next_direction
                    self.next_direction = (0, 0)
            
            if self.direction != (0, 0):
                if not self.can_move_in_direction(self.direction, game_map):
                    self.direction = (0, 0)
        
        if self.direction != (0, 0):
            self.moving = True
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
                        if not game_map.is_passable(new_grid_x, self.grid_y, is_ghost=False):
                            new_pixel_x = target_center_x
                            self.direction = (0, 0)
                else:
                    if new_pixel_x < next_center_x and self.grid_x - 1 < 0:
                        pass
                    elif new_pixel_x < next_center_x:
                        new_grid_x = self.grid_x - 1
                        if not game_map.is_passable(new_grid_x, self.grid_y, is_ghost=False):
                            new_pixel_x = target_center_x
                            self.direction = (0, 0)
            
            if dy != 0:
                target_center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
                next_center_y = (self.grid_y + dy) * TILE_SIZE + TILE_SIZE // 2
                
                new_grid_y = self.grid_y + dy
                if not game_map.is_passable(self.grid_x, new_grid_y, is_ghost=False):
                    if dy > 0 and new_pixel_y > target_center_y:
                        new_pixel_y = target_center_y
                        self.direction = (0, 0)
                    elif dy < 0 and new_pixel_y < target_center_y:
                        new_pixel_y = target_center_y
                        self.direction = (0, 0)
            
            self.pixel_x = new_pixel_x
            self.pixel_y = new_pixel_y
            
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
        if self.direction == (-1, 0):
            dir_name = 'left'
        elif self.direction == (0, -1):
            dir_name = 'up'
        elif self.direction == (0, 1):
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
