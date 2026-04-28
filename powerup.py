import pygame
import os
import random
from constants import (
    TILE_SIZE, ASSETS_DIR, GRID_WIDTH, GRID_HEIGHT,
    GHOST_HOUSE_X, GHOST_HOUSE_Y
)
from map import MapTile

class PowerUpType:
    SPEED = 'speed'
    FREEZE = 'freeze'
    LIFE = 'life'
    POINTS = 'points'

class PowerUp:
    def __init__(self, powerup_type, grid_pos):
        self.type = powerup_type
        self.grid_x, self.grid_y = grid_pos
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.duration = 5000
        self.effect_timer = 0
        self.active = False
        self.collected = False
        
        self.spawn_time = pygame.time.get_ticks()
        self.lifetime = 10000
        
        self._load_image()
    
    def _load_image(self):
        img_path = os.path.join(ASSETS_DIR, f'powerup_{self.type}.png')
        try:
            self.image = pygame.image.load(img_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (TILE_SIZE - 8, TILE_SIZE - 8))
        except:
            colors = {
                PowerUpType.SPEED: (0, 255, 0),
                PowerUpType.FREEZE: (0, 255, 255),
                PowerUpType.LIFE: (255, 0, 255),
                PowerUpType.POINTS: (255, 255, 0)
            }
            self.image = pygame.Surface((TILE_SIZE - 8, TILE_SIZE - 8), pygame.SRCALPHA)
            pygame.draw.circle(self.image, colors.get(self.type, (255, 255, 255)),
                             ((TILE_SIZE - 8) // 2, (TILE_SIZE - 8) // 2),
                             (TILE_SIZE - 8) // 2 - 2)
    
    def get_grid_position(self):
        return (self.grid_x, self.grid_y)
    
    def collect(self):
        self.collected = True
        self.active = True
        self.effect_timer = self.duration
        
        effects = {
            PowerUpType.SPEED: 'Speed increased!',
            PowerUpType.FREEZE: 'Ghosts frozen!',
            PowerUpType.LIFE: 'Extra life!',
            PowerUpType.POINTS: 'Bonus points!'
        }
        return effects.get(self.type, 'Power-up collected!')
    
    def update(self, delta_time):
        if self.active:
            self.effect_timer -= delta_time
            if self.effect_timer <= 0:
                self.active = False
        
        if not self.collected:
            current_time = pygame.time.get_ticks()
            if current_time - self.spawn_time > self.lifetime:
                return True
        
        return False
    
    def is_expired(self):
        return not self.active and self.collected
    
    def draw(self, screen):
        if self.collected:
            return
        
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.spawn_time
        
        if elapsed > self.lifetime - 3000:
            flash_interval = 200
            if (current_time // flash_interval) % 2 == 0:
                return
        
        draw_x = self.pixel_x - (TILE_SIZE - 8) // 2
        draw_y = self.pixel_y - (TILE_SIZE - 8) // 2
        
        screen.blit(self.image, (draw_x, draw_y))

class PowerUpManager:
    def __init__(self):
        self.powerups = []
        self.active_effects = {}
        
        self.spawn_probability = 0.002
        self.max_powerups = 2
        
        self.types = [
            PowerUpType.SPEED,
            PowerUpType.FREEZE,
            PowerUpType.LIFE,
            PowerUpType.POINTS
        ]
        self.type_weights = [3, 3, 1, 3]
    
    def reset(self):
        self.powerups = []
        self.active_effects = {}
    
    def _find_valid_spawn_position(self, game_map):
        valid_positions = []
        
        for y in range(1, GRID_HEIGHT - 1):
            for x in range(1, GRID_WIDTH - 1):
                tile = game_map.get_tile_at(x, y)
                
                if tile == MapTile.EMPTY:
                    if abs(x - GHOST_HOUSE_X) > 2 or abs(y - GHOST_HOUSE_Y) > 2:
                        already_used = False
                        for pu in self.powerups:
                            if pu.grid_x == x and pu.grid_y == y:
                                already_used = True
                                break
                        
                        if not already_used:
                            valid_positions.append((x, y))
        
        if valid_positions:
            return random.choice(valid_positions)
        return None
    
    def try_spawn(self, game_map):
        if len(self.powerups) >= self.max_powerups:
            return
        
        if random.random() < self.spawn_probability:
            pos = self._find_valid_spawn_position(game_map)
            if pos:
                powerup_type = random.choices(self.types, weights=self.type_weights, k=1)[0]
                new_powerup = PowerUp(powerup_type, pos)
                self.powerups.append(new_powerup)
    
    def check_collision(self, player_grid_pos):
        px, py = player_grid_pos
        
        for powerup in self.powerups[:]:
            if powerup.grid_x == px and powerup.grid_y == py and not powerup.collected:
                message = powerup.collect()
                
                if powerup.type not in self.active_effects:
                    self.active_effects[powerup.type] = []
                self.active_effects[powerup.type].append(powerup)
                
                return powerup, message
        
        return None, None
    
    def update(self, delta_time):
        for powerup in self.powerups[:]:
            should_remove = powerup.update(delta_time)
            
            if should_remove:
                self.powerups.remove(powerup)
            elif powerup.is_expired():
                for effect_type, effect_list in self.active_effects.items():
                    if powerup in effect_list:
                        effect_list.remove(powerup)
                        if not effect_list:
                            del self.active_effects[effect_type]
                        break
                self.powerups.remove(powerup)
    
    def has_effect(self, effect_type):
        return effect_type in self.active_effects and len(self.active_effects[effect_type]) > 0
    
    def get_effect_time_remaining(self, effect_type):
        if not self.has_effect(effect_type):
            return 0
        
        max_time = 0
        for powerup in self.active_effects[effect_type]:
            if powerup.effect_timer > max_time:
                max_time = powerup.effect_timer
        
        return max_time
    
    def draw(self, screen):
        for powerup in self.powerups:
            powerup.draw(screen)

class FruitPowerUp:
    def __init__(self, level):
        self.level = level
        self.fruit_types = [
            ('cherry', 100),
            ('strawberry', 300),
            ('orange', 500),
            ('apple', 700),
            ('melon', 1000),
            ('galaxian', 2000),
            ('bell', 3000),
            ('key', 5000)
        ]
        
        fruit_index = min(self.level - 1, len(self.fruit_types) - 1)
        self.fruit_name, self.points = self.fruit_types[fruit_index]
        
        self.grid_x = GHOST_HOUSE_X
        self.grid_y = GHOST_HOUSE_Y + 2
        self.pixel_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        self.pixel_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        self.spawn_time = pygame.time.get_ticks()
        self.lifetime = 9000
        self.collected = False
        
        self._load_image()
    
    def _load_image(self):
        img_path = os.path.join(ASSETS_DIR, f'fruit_{self.fruit_name}.png')
        try:
            self.image = pygame.image.load(img_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (TILE_SIZE - 8, TILE_SIZE - 8))
        except:
            self.image = pygame.Surface((TILE_SIZE - 8, TILE_SIZE - 8), pygame.SRCALPHA)
            pygame.draw.circle(self.image, (255, 0, 0),
                             ((TILE_SIZE - 8) // 2, (TILE_SIZE - 8) // 2),
                             (TILE_SIZE - 8) // 2 - 2)
    
    def get_grid_position(self):
        return (self.grid_x, self.grid_y)
    
    def get_points(self):
        return self.points
    
    def collect(self):
        self.collected = True
        return f'{self.fruit_name.title()}! +{self.points}'
    
    def update(self, delta_time):
        if self.collected:
            return True
        
        current_time = pygame.time.get_ticks()
        if current_time - self.spawn_time > self.lifetime:
            return True
        
        return False
    
    def draw(self, screen):
        if self.collected:
            return
        
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.spawn_time
        
        if elapsed > self.lifetime - 3000:
            flash_interval = 200
            if (current_time // flash_interval) % 2 == 0:
                return
        
        draw_x = self.pixel_x - (TILE_SIZE - 8) // 2
        draw_y = self.pixel_y - (TILE_SIZE - 8) // 2
        
        screen.blit(self.image, (draw_x, draw_y))
