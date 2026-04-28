import pygame
import sys
from constants import (
    TILE_SIZE, GRID_WIDTH, GRID_HEIGHT, WINDOW_WIDTH, WINDOW_HEIGHT,
    BLACK, WHITE, YELLOW, RED, BLUE, GRAY,
    FPS, PACMAN_SPEED, GHOST_POINTS, POWER_PELLET_DURATION,
    Direction, GameState
)
from map import GameMap, MapTile
from player import Pacman
from ghost import Ghost, GhostType, GhostMode
from powerup import PowerUpManager, FruitPowerUp, PowerUpType

class GameMode:
    CLASSIC = 0
    TIMED = 1

class Game:
    def __init__(self, mode=GameMode.CLASSIC):
        pygame.init()
        
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Pac-Man')
        
        self.clock = pygame.time.Clock()
        self.delta_time = 0
        
        self.mode = mode
        self.state = GameState.MENU
        self.running = True
        
        self.score = 0
        self.high_score = 0
        self.level = 1
        self.ghosts_eaten_in_level = 0
        
        self.timed_mode_time = 120000
        self.time_remaining = self.timed_mode_time
        
        self.message = ''
        self.message_timer = 0
        self.message_duration = 2000
        
        self.paused = False
        self.game_over = False
        self.won = False
        
        self._init_game_objects()
        
        try:
            self.font_large = pygame.font.Font(None, 72)
            self.font_medium = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 36)
            self.font_tiny = pygame.font.Font(None, 24)
        except:
            self.font_large = pygame.font.SysFont('Arial', 72)
            self.font_medium = pygame.font.SysFont('Arial', 48)
            self.font_small = pygame.font.SysFont('Arial', 36)
            self.font_tiny = pygame.font.SysFont('Arial', 24)
    
    def _init_game_objects(self):
        self.game_map = GameMap()
        
        self.pacman = Pacman()
        if self.game_map.pacman_start_pos:
            self.pacman.set_start_position(self.game_map.pacman_start_pos)
        
        self.ghosts = []
        ghost_types = [GhostType.BLINKY, GhostType.PINKY, GhostType.INKY, GhostType.CLYDE]
        
        for i, ghost_type in enumerate(ghost_types):
            ghost = Ghost(ghost_type)
            if i < len(self.game_map.ghost_start_positions):
                ghost.set_start_position(self.game_map.ghost_start_positions[i])
            self.ghosts.append(ghost)
        
        self.powerup_manager = PowerUpManager()
        self.fruit = None
    
    def reset_level(self):
        self.game_map.reset()
        
        self.pacman.reset()
        if self.game_map.pacman_start_pos:
            self.pacman.set_start_position(self.game_map.pacman_start_pos)
        
        for i, ghost in enumerate(self.ghosts):
            ghost.reset()
            if i < len(self.game_map.ghost_start_positions):
                ghost.set_start_position(self.game_map.ghost_start_positions[i])
        
        self.powerup_manager.reset()
        self.fruit = None
        self.ghosts_eaten_in_level = 0
        
        self.state = GameState.PLAYING
        self.show_message('READY!', 3000)
    
    def next_level(self):
        self.level += 1
        self.reset_level()
        
        if self.mode == GameMode.TIMED:
            self.time_remaining += 30000
        
        self.show_message(f'LEVEL {self.level}!', 2000)
    
    def reset_game(self):
        self.score = 0
        self.level = 1
        self.time_remaining = self.timed_mode_time
        self.game_over = False
        self.won = False
        
        self._init_game_objects()
        self.reset_level()
    
    def show_message(self, text, duration=2000):
        self.message = text
        self.message_timer = duration
    
    def _check_collisions(self):
        pacman_grid = self.pacman.get_grid_position()
        pacman_pixel = self.pacman.get_pixel_position()
        
        points = self.game_map.eat_dot(pacman_grid[0], pacman_grid[1])
        if points > 0:
            self.score += points
            if self.score > self.high_score:
                self.high_score = self.score
            
            if points == 50:
                for ghost in self.ghosts:
                    ghost.scare(POWER_PELLET_DURATION)
                self.ghosts_eaten_in_level = 0
                self.show_message('POWER!', 1000)
        
        powerup, powerup_msg = self.powerup_manager.check_collision(pacman_grid)
        if powerup:
            self.show_message(powerup_msg, 1500)
            
            if powerup.type == PowerUpType.LIFE:
                self.pacman.gain_life()
            elif powerup.type == PowerUpType.POINTS:
                self.score += 500
                if self.score > self.high_score:
                    self.high_score = self.score
        
        if self.fruit:
            fruit_grid = self.fruit.get_grid_position()
            if pacman_grid[0] == fruit_grid[0] and pacman_grid[1] == fruit_grid[1]:
                points = self.fruit.get_points()
                self.score += points
                if self.score > self.high_score:
                    self.high_score = self.score
                self.show_message(self.fruit.collect(), 1500)
        
        for ghost in self.ghosts:
            ghost_grid = ghost.get_grid_position()
            ghost_pixel = ghost.get_pixel_position()
            
            dist_x = abs(pacman_pixel[0] - ghost_pixel[0])
            dist_y = abs(pacman_pixel[1] - ghost_pixel[1])
            
            if dist_x < TILE_SIZE // 2 and dist_y < TILE_SIZE // 2:
                if ghost.is_scared():
                    ghost.get_eaten()
                    points = GHOST_POINTS * (2 ** self.ghosts_eaten_in_level)
                    self.score += points
                    self.ghosts_eaten_in_level = min(self.ghosts_eaten_in_level + 1, 3)
                    self.show_message(f'{points}!', 1000)
                elif not ghost.is_eaten() and not self.pacman.invulnerable:
                    if self.pacman.lose_life():
                        self.state = GameState.GAME_OVER
                        self.game_over = True
                        self.show_message('GAME OVER', 5000)
                    else:
                        self._reset_positions()
                        self.show_message('', 2000)
    
    def _reset_positions(self):
        self.pacman.reset()
        for i, ghost in enumerate(self.ghosts):
            ghost.reset()
            if i < len(self.game_map.ghost_start_positions):
                ghost.set_start_position(self.game_map.ghost_start_positions[i])
    
    def _spawn_fruit(self):
        if self.fruit is None:
            dots_eaten = self.game_map.dots_eaten
            total_dots = self.game_map.total_dots
            
            if dots_eaten == total_dots // 3 or dots_eaten == total_dots * 2 // 3:
                self.fruit = FruitPowerUp(self.level)
    
    def _check_win_condition(self):
        if self.game_map.is_complete():
            self.state = GameState.WIN
            self.won = True
            self.show_message('YOU WIN!', 3000)
    
    def _update_timed_mode(self, delta_time):
        if self.mode == GameMode.TIMED and self.state == GameState.PLAYING:
            self.time_remaining -= delta_time
            if self.time_remaining <= 0:
                self.time_remaining = 0
                self.state = GameState.GAME_OVER
                self.game_over = True
                self.show_message('TIME UP!', 5000)
    
    def _update_game(self, delta_time):
        if self.mode == GameMode.TIMED and self.state == GameState.PLAYING:
            self._update_timed_mode(delta_time)
        
        if self.state != GameState.PLAYING:
            if self.message_timer > 0:
                self.message_timer -= delta_time
            return
        
        if self.message_timer > 0:
            self.message_timer -= delta_time
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.pacman.set_next_direction(Direction.UP)
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.pacman.set_next_direction(Direction.DOWN)
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.pacman.set_next_direction(Direction.LEFT)
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.pacman.set_next_direction(Direction.RIGHT)
        
        speed_multiplier = 1.0
        if self.powerup_manager.has_effect(PowerUpType.SPEED):
            speed_multiplier = 1.5
        original_speed = self.pacman.speed
        self.pacman.speed = PACMAN_SPEED * speed_multiplier
        
        self.pacman.update(delta_time, self.game_map)
        
        self.pacman.speed = original_speed
        
        player_grid = self.pacman.get_grid_position()
        player_dir = self.pacman.direction if self.pacman.direction != Direction.NONE else Direction.RIGHT
        
        blinky_pos = None
        for ghost in self.ghosts:
            if ghost.ghost_type == GhostType.BLINKY:
                blinky_pos = ghost.get_grid_position()
                break
        
        freeze_ghosts = self.powerup_manager.has_effect(PowerUpType.FREEZE)
        if not freeze_ghosts:
            for ghost in self.ghosts:
                ghost.update(delta_time, self.game_map, player_grid, player_dir, blinky_pos)
        
        self.powerup_manager.try_spawn(self.game_map)
        self.powerup_manager.update(delta_time)
        
        self._spawn_fruit()
        if self.fruit:
            should_remove = self.fruit.update(delta_time)
            if should_remove:
                self.fruit = None
        
        self._check_collisions()
        self._check_win_condition()
    
    def _draw_text(self, text, font, color, x, y, center=True):
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        
        self.screen.blit(text_surface, text_rect)
        return text_rect
    
    def _draw_hud(self):
        hud_y = 10
        spacing = 20
        
        self._draw_text(f'SCORE: {self.score}', self.font_small, WHITE, 10, hud_y, center=False)
        
        high_score_text = f'HIGH: {self.high_score}'
        high_score_surface = self.font_small.render(high_score_text, True, WHITE)
        high_score_width = high_score_surface.get_width()
        self._draw_text(high_score_text, self.font_small, WHITE, 
                       WINDOW_WIDTH - high_score_width - 10, hud_y, center=False)
        
        self._draw_text(f'LEVEL {self.level}', self.font_small, WHITE, 
                       WINDOW_WIDTH // 2, hud_y, center=True)
        
        life_text = 'LIVES: '
        life_surface = self.font_small.render(life_text, True, WHITE)
        life_x = 10
        life_y = WINDOW_HEIGHT - 30
        self._draw_text(life_text, self.font_small, WHITE, life_x, life_y, center=False)
        
        life_icon_x = life_x + life_surface.get_width() + 5
        for i in range(self.pacman.lives):
            pygame.draw.circle(self.screen, YELLOW, 
                             (life_icon_x + i * 25 + 10, life_y + 10), 10)
        
        if self.mode == GameMode.TIMED:
            time_seconds = max(0, int(self.time_remaining // 1000))
            minutes = time_seconds // 60
            seconds = time_seconds % 60
            time_text = f'TIME: {minutes:02d}:{seconds:02d}'
            
            time_color = WHITE
            if time_seconds < 10:
                time_color = RED
            
            time_surface = self.font_small.render(time_text, True, time_color)
            time_width = time_surface.get_width()
            self._draw_text(time_text, self.font_small, time_color, 
                           WINDOW_WIDTH - time_width - 10, life_y, center=False)
        
        active_effects = []
        if self.powerup_manager.has_effect(PowerUpType.SPEED):
            remaining = int(self.powerup_manager.get_effect_time_remaining(PowerUpType.SPEED) / 1000)
            active_effects.append(f'SPEED: {remaining}s')
        if self.powerup_manager.has_effect(PowerUpType.FREEZE):
            remaining = int(self.powerup_manager.get_effect_time_remaining(PowerUpType.FREEZE) / 1000)
            active_effects.append(f'FREEZE: {remaining}s')
        
        if active_effects:
            effect_text = ' | '.join(active_effects)
            self._draw_text(effect_text, self.font_tiny, YELLOW, 
                           WINDOW_WIDTH // 2, life_y, center=True)
    
    def _draw_game(self):
        self.screen.fill(BLACK)
        
        self.game_map.draw(self.screen)
        
        if self.fruit:
            self.fruit.draw(self.screen)
        
        self.powerup_manager.draw(self.screen)
        
        for ghost in self.ghosts:
            ghost.draw(self.screen)
        
        self.pacman.draw(self.screen)
        
        self._draw_hud()
        
        if self.message and self.message_timer > 0:
            if self.state == GameState.GAME_OVER:
                overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 128))
                self.screen.blit(overlay, (0, 0))
                
                self._draw_text(self.message, self.font_large, RED, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50)
                self._draw_text('Press ENTER to play again', self.font_medium, WHITE, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30)
                self._draw_text('Press ESC for menu', self.font_small, GRAY, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80)
            
            elif self.state == GameState.WIN:
                overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 128))
                self.screen.blit(overlay, (0, 0))
                
                self._draw_text(self.message, self.font_large, YELLOW, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50)
                self._draw_text(f'SCORE: {self.score}', self.font_medium, WHITE, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20)
                self._draw_text('Press ENTER for next level', self.font_small, WHITE, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80)
                self._draw_text('Press ESC for menu', self.font_small, GRAY, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 120)
            
            elif self.state == GameState.PLAYING:
                self._draw_text(self.message, self.font_medium, YELLOW, 
                               WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        
        elif self.state == GameState.PAUSED:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            self.screen.blit(overlay, (0, 0))
            
            self._draw_text('PAUSED', self.font_large, WHITE, 
                           WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30)
            self._draw_text('Press P to resume', self.font_medium, WHITE, 
                           WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30)
    
    def _draw_menu(self):
        self.screen.fill(BLACK)
        
        self._draw_text('PAC-MAN', self.font_large, YELLOW, 
                       WINDOW_WIDTH // 2, WINDOW_HEIGHT // 4)
        
        y_offset = WINDOW_HEIGHT // 2 - 80
        spacing = 70
        
        classic_label = 'CLASSIC MODE'
        if self.mode == GameMode.CLASSIC:
            classic_label = '> ' + classic_label + ' <'
        self._draw_text(classic_label, self.font_medium, 
                       YELLOW if self.mode == GameMode.CLASSIC else WHITE,
                       WINDOW_WIDTH // 2, y_offset)
        
        timed_label = 'TIMED MODE'
        if self.mode == GameMode.TIMED:
            timed_label = '> ' + timed_label + ' <'
        self._draw_text(timed_label, self.font_medium,
                       YELLOW if self.mode == GameMode.TIMED else WHITE,
                       WINDOW_WIDTH // 2, y_offset + spacing)
        
        self._draw_text('Press ENTER to start', self.font_small, WHITE,
                       WINDOW_WIDTH // 2, y_offset + spacing * 2)
        self._draw_text('Use arrow keys to select mode', self.font_tiny, GRAY,
                       WINDOW_WIDTH // 2, y_offset + spacing * 2 + 40)
        
        self._draw_text('CONTROLS:', self.font_small, WHITE,
                       20, WINDOW_HEIGHT - 100, center=False)
        self._draw_text('Arrow Keys/WASD - Move', self.font_tiny, GRAY,
                       20, WINDOW_HEIGHT - 70, center=False)
        self._draw_text('P - Pause', self.font_tiny, GRAY,
                       20, WINDOW_HEIGHT - 45, center=False)
        self._draw_text('ESC - Menu/Quit', self.font_tiny, GRAY,
                       20, WINDOW_HEIGHT - 20, center=False)
    
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    self._handle_menu_input(event.key)
                
                elif self.state == GameState.PLAYING:
                    self._handle_playing_input(event.key)
                
                elif self.state == GameState.PAUSED:
                    self._handle_paused_input(event.key)
                
                elif self.state == GameState.GAME_OVER:
                    self._handle_game_over_input(event.key)
                
                elif self.state == GameState.WIN:
                    self._handle_win_input(event.key)
    
    def _handle_menu_input(self, key):
        if key == pygame.K_UP or key == pygame.K_DOWN:
            self.mode = GameMode.TIMED if self.mode == GameMode.CLASSIC else GameMode.CLASSIC
        
        elif key == pygame.K_RETURN:
            self.reset_game()
        
        elif key == pygame.K_ESCAPE:
            self.running = False
    
    def _handle_playing_input(self, key):
        if key == pygame.K_p:
            self.state = GameState.PAUSED
        
        elif key == pygame.K_ESCAPE:
            self.state = GameState.MENU
            self.paused = False
    
    def _handle_paused_input(self, key):
        if key == pygame.K_p or key == pygame.K_RETURN:
            self.state = GameState.PLAYING
        
        elif key == pygame.K_ESCAPE:
            self.state = GameState.MENU
            self.paused = False
    
    def _handle_game_over_input(self, key):
        if key == pygame.K_RETURN:
            self.reset_game()
        
        elif key == pygame.K_ESCAPE:
            self.state = GameState.MENU
            self.game_over = False
    
    def _handle_win_input(self, key):
        if key == pygame.K_RETURN:
            self.next_level()
        
        elif key == pygame.K_ESCAPE:
            self.state = GameState.MENU
            self.won = False
    
    def run(self):
        while self.running:
            self.delta_time = self.clock.tick(FPS)
            
            self._handle_events()
            
            if self.state == GameState.MENU:
                self._draw_menu()
            
            elif self.state in [GameState.PLAYING, GameState.PAUSED, 
                               GameState.GAME_OVER, GameState.WIN]:
                self._update_game(self.delta_time)
                self._draw_game()
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()
