import pygame
import os
import math

pygame.init()

TILE_SIZE = 40
ASSETS_DIR = os.path.join(os.path.dirname(__file__), 'assets')

if not os.path.exists(ASSETS_DIR):
    os.makedirs(ASSETS_DIR)

def save_image(surface, name):
    path = os.path.join(ASSETS_DIR, name)
    pygame.image.save(surface, path)
    print(f"Saved: {path}")

def create_pacman():
    for direction, angle in [('right', 0), ('down', 90), ('left', 180), ('up', 270)]:
        for mouth_open in [True, False]:
            surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            center = (TILE_SIZE // 2, TILE_SIZE // 2)
            radius = TILE_SIZE // 2 - 4
            
            if mouth_open:
                start_angle = math.radians(angle + 30)
                end_angle = math.radians(angle - 30)
            else:
                start_angle = math.radians(angle + 5)
                end_angle = math.radians(angle - 5)
            
            pygame.draw.arc(surface, (255, 255, 0), (4, 4, TILE_SIZE - 8, TILE_SIZE - 8), 
                           start_angle, end_angle, 0)
            
            points = [center]
            for i in range(0, 101):
                angle_rad = start_angle + (end_angle - start_angle) * (i / 100)
                x = center[0] + radius * math.cos(angle_rad)
                y = center[1] + radius * math.sin(angle_rad)
                points.append((x, y))
            points.append(center)
            
            if len(points) >= 3:
                pygame.draw.polygon(surface, (255, 255, 0), points)
            
            mouth_state = 'open' if mouth_open else 'closed'
            save_image(surface, f'pacman_{direction}_{mouth_state}.png')

def create_ghosts():
    ghost_colors = {
        'blinky': (255, 0, 0),
        'pinky': (255, 184, 255),
        'inky': (0, 255, 255),
        'clyde': (255, 184, 82),
        'scared': (0, 0, 255),
        'scared_flash': (255, 255, 255)
    }
    
    for ghost_name, color in ghost_colors.items():
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        center_x = TILE_SIZE // 2
        center_y = TILE_SIZE // 2
        radius = TILE_SIZE // 2 - 4
        
        pygame.draw.circle(surface, color, (center_x, center_y - 4), radius)
        
        bottom_points = [
            (center_x - radius, center_y + radius - 8),
            (center_x - radius + 6, center_y + radius),
            (center_x - radius + 12, center_y + radius - 6),
            (center_x - radius + 18, center_y + radius),
            (center_x, center_y + radius - 6),
            (center_x + radius - 18, center_y + radius),
            (center_x + radius - 12, center_y + radius - 6),
            (center_x + radius - 6, center_y + radius),
            (center_x + radius, center_y + radius - 8),
            (center_x + radius, center_y - 4),
        ]
        
        pygame.draw.polygon(surface, color, bottom_points)
        
        if 'scared' not in ghost_name:
            eye_x1 = center_x - 8
            eye_x2 = center_x + 8
            eye_y = center_y - 8
            
            pygame.draw.circle(surface, (255, 255, 255), (eye_x1, eye_y), 6)
            pygame.draw.circle(surface, (255, 255, 255), (eye_x2, eye_y), 6)
            pygame.draw.circle(surface, (0, 0, 255), (eye_x1, eye_y), 3)
            pygame.draw.circle(surface, (0, 0, 255), (eye_x2, eye_y), 3)
        else:
            pygame.draw.rect(surface, (255, 255, 255), (center_x - 10, center_y - 12, 8, 8), 2)
            pygame.draw.rect(surface, (255, 255, 255), (center_x + 2, center_y - 12, 8, 8), 2)
            
            mouth_points = [
                (center_x - 12, center_y + 4),
                (center_x - 8, center_y + 8),
                (center_x - 4, center_y + 4),
                (center_x, center_y + 8),
                (center_x + 4, center_y + 4),
                (center_x + 8, center_y + 8),
                (center_x + 12, center_y + 4),
            ]
            pygame.draw.lines(surface, (255, 255, 255), False, mouth_points, 2)
        
        save_image(surface, f'ghost_{ghost_name}.png')

def create_dot():
    surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    center = (TILE_SIZE // 2, TILE_SIZE // 2)
    pygame.draw.circle(surface, (255, 255, 200), center, 4)
    save_image(surface, 'dot.png')

def create_power_pellet():
    surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    center = (TILE_SIZE // 2, TILE_SIZE // 2)
    pygame.draw.circle(surface, (255, 255, 200), center, 10)
    save_image(surface, 'power_pellet.png')

def create_wall():
    surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    pygame.draw.rect(surface, (25, 25, 112), (0, 0, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, (0, 0, 139), (2, 2, TILE_SIZE - 4, TILE_SIZE - 4), 2)
    save_image(surface, 'wall.png')

def create_empty():
    surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    save_image(surface, 'empty.png')

def create_ghost_house():
    surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    pygame.draw.rect(surface, (128, 128, 128), (0, 0, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, (0, 0, 0), (4, 4, TILE_SIZE - 8, TILE_SIZE - 8))
    save_image(surface, 'ghost_house.png')

def create_powerups():
    powerup_types = {
        'speed': (0, 255, 0),
        'freeze': (0, 255, 255),
        'life': (255, 0, 255),
        'points': (255, 255, 0)
    }
    
    for name, color in powerup_types.items():
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        center = (TILE_SIZE // 2, TILE_SIZE // 2)
        
        pygame.draw.circle(surface, color, center, 12)
        pygame.draw.circle(surface, (255, 255, 255), center, 12, 2)
        
        save_image(surface, f'powerup_{name}.png')

def create_fruits():
    fruits = {
        'cherry': (255, 0, 0),
        'strawberry': (255, 50, 50),
        'orange': (255, 165, 0),
        'apple': (0, 255, 0),
        'melon': (0, 255, 100),
        'galaxian': (0, 0, 255),
        'bell': (255, 215, 0),
        'key': (200, 200, 255)
    }
    
    for name, color in fruits.items():
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        center = (TILE_SIZE // 2, TILE_SIZE // 2)
        
        pygame.draw.circle(surface, color, center, 10)
        pygame.draw.circle(surface, (255, 255, 255), center, 10, 1)
        
        save_image(surface, f'fruit_{name}.png')

def generate_all_assets():
    print("Generating Pac-Man game assets...")
    
    create_pacman()
    create_ghosts()
    create_dot()
    create_power_pellet()
    create_wall()
    create_empty()
    create_ghost_house()
    create_powerups()
    create_fruits()
    
    print("\nAll assets generated successfully!")
    print(f"Assets saved to: {ASSETS_DIR}")

if __name__ == '__main__':
    generate_all_assets()
