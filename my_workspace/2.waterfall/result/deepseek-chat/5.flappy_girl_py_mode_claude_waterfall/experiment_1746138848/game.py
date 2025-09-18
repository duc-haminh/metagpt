import pygame
from pygame.math import Vector2
from enum import Enum
from config import *
import random

class Bird:
    def __init__(self, assets):
        self.position = Vector2(SCREEN_WIDTH // 4, SCREEN_HEIGHT // 2)
        self.velocity = 0
        self.gravity = GRAVITY
        self.flap_strength = FLAP_STRENGTH
        self.sprite = assets.bird_img
        self.rotation = 0
        self.max_rotation = 25
        self.animation_counter = 0

    def flap(self):
        self.velocity = self.flap_strength
        self.rotation = self.max_rotation

    def update(self):
        # Apply gravity
        self.velocity += self.gravity
        self.position.y += self.velocity

        # Rotate bird based on velocity
        if self.velocity < 0:
            self.rotation = min(self.max_rotation, self.rotation + 5)
        else:
            self.rotation = max(-90, self.rotation - 2)

    def draw(self, surface):
        # Rotate the bird sprite
        rotated_bird = pygame.transform.rotate(self.sprite, self.rotation)
        bird_rect = rotated_bird.get_rect(center=self.position)
        surface.blit(rotated_bird, bird_rect.topleft)

    def get_mask(self):
        return pygame.mask.from_surface(self.sprite)

class Pipe:
    def __init__(self, x, gap_y, gap_size, pipe_img):
        self.width = pipe_img.get_width()
        self.gap_y = gap_y
        self.gap_size = gap_size
        self.x = x
        self.passed = False
        self.pipe_img = pipe_img
        self.top_pipe = pygame.transform.flip(pipe_img, False, True)
        self.bottom_pipe = pipe_img

    def update(self, scroll_speed):
        self.x -= scroll_speed

    def draw(self, surface):
        # Draw top pipe
        surface.blit(self.top_pipe, (self.x, self.gap_y - self.top_pipe.get_height()))
        # Draw bottom pipe
        surface.blit(self.bottom_pipe, (self.x, self.gap_y + self.gap_size))

    def collide(self, bird):
        bird_mask = bird.get_mask()
        
        top_pipe_rect = pygame.Rect(self.x, self.gap_y - self.top_pipe.get_height(), 
                                   self.width, self.top_pipe.get_height())
        bottom_pipe_rect = pygame.Rect(self.x, self.gap_y + self.gap_size, 
                                      self.width, self.bottom_pipe.get_height())
        
        top_offset = (self.x - bird.position.x, self.gap_y - self.top_pipe.get_height() - bird.position.y)
        bottom_offset = (self.x - bird.position.x, self.gap_y + self.gap_size - bird.position.y)
        
        top_collision = bird_mask.overlap(pygame.mask.from_surface(self.top_pipe), top_offset)
        bottom_collision = bird_mask.overlap(pygame.mask.from_surface(self.bottom_pipe), bottom_offset)
        
        return top_collision or bottom_collision

class PipeSystem:
    def __init__(self, assets):
        self.pipes = []
        self.gap_size = PIPE_GAP_SIZE
        self.scroll_speed = PIPE_SCROLL_SPEED
        self.last_pipe_time = 0
        self.pipe_img = assets.pipe_img
        self.difficulty_level = 1

    def generate_pipe(self):
        gap_y = random.randint(200, SCREEN_HEIGHT - 200)
        new_pipe = Pipe(SCREEN_WIDTH, gap_y, self.gap_size, self.pipe_img)
        self.pipes.append(new_pipe)

    def update(self, current_time):
        # Generate new pipes
        if current_time - self.last_pipe_time > PIPE_FREQUENCY:
            self.generate_pipe()
            self.last_pipe_time = current_time

        # Update and remove off-screen pipes
        for pipe in self.pipes[:]:
            pipe.update(self.scroll_speed)
            if pipe.x < -pipe.width:
                self.pipes.remove(pipe)

    def draw(self, surface):
        for pipe in self.pipes:
            pipe.draw(surface)

    def increase_difficulty(self):
        self.difficulty_level += 1
        self.scroll_speed += 0.5
        self.gap_size = max(100, self.gap_size - 5)

class PhysicsEngine:
    @staticmethod
    def apply_gravity(bird):
        bird.velocity += bird.gravity

    @staticmethod
    def update_position(bird):
        bird.position.y += bird.velocity

class CollisionSystem:
    @staticmethod
    def check_collision(bird, pipes, ground_rect):
        # Check ground collision
        if bird.position.y + bird.sprite.get_height() // 2 > ground_rect.y:
            return True

        # Check pipe collisions
        for pipe in pipes:
            if pipe.collide(bird):
                return True

        return False

class ScoreManager:
    def __init__(self, assets):
        self.current_score = 0
        self.high_score = 0
        self.font = assets.font
        self.load_high_score()

    def increment_score(self):
        self.current_score += 1
        if self.current_score > self.high_score:
            self.high_score = self.current_score

    def reset(self):
        self.current_score = 0

    def save_high_score(self):
        try:
            with open('highscore.txt', 'w') as f:
                f.write(str(self.high_score))
        except IOError:
            pass

    def load_high_score(self):
        try:
            with open('highscore.txt', 'r') as f:
                self.high_score = int(f.read())
        except (IOError, ValueError):
            self.high_score = 0

class SoundManager:
    def __init__(self, assets):
        self.flap_sound = assets.flap_sound
        self.score_sound = assets.score_sound
        self.crash_sound = assets.crash_sound

    def play_flap(self):
        self.flap_sound.play()

    def play_score(self):
        self.score_sound.play()

    def play_crash(self):
        self.crash_sound.play()

class UIManager:
    def __init__(self, assets):
        self.font = assets.font
        self.large_font = pygame.font.Font(os.path.join(ASSETS_DIR, FONT_NAME), 48)
        self.assets = assets

    def draw_start_screen(self, surface):
        # Background
        surface.blit(self.assets.background_img, (0, 0))
        
        # Title
        title_text = self.large_font.render("Flappy Bird", True, WHITE)
        surface.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))
        
        # Instruction
        instruction_text = self.font.render("Press SPACE to Start", True, WHITE)
        surface.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, 300))
        
        # Bird
        bird_rect = self.assets.bird_img.get_rect(center=(SCREEN_WIDTH // 2, 200))
        surface.blit(self.assets.bird_img, bird_rect)

    def draw_game_over_screen(self, surface, score, high_score):
        # Background
        surface.blit(self.assets.background_img, (0, 0))
        
        # Game Over text
        game_over_text = self.large_font.render("Game Over", True, WHITE)
        surface.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 100))
        
        # Score
        score_text = self.font.render(f"Score: {score}", True, WHITE)
        surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 200))
        
        # High Score
        high_score_text = self.font.render(f"High Score: {high_score}", True, WHITE)
        surface.blit(high_score_text, (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, 250))
        
        # Restart instruction
        restart_text = self.font.render("Press SPACE to Restart", True, WHITE)
        surface.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 350))

    def draw_score(self, surface, score):
        score_text = self.font.render(str(score), True, WHITE)
        surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 50))

    def draw_ground(self, surface, ground_img, ground_x):
        surface.blit(ground_img, (ground_x, SCREEN_HEIGHT - ground_img.get_height()))
        surface.blit(ground_img, (ground_x + ground_img.get_width(), SCREEN_HEIGHT - ground_img.get_height()))

class GameManager:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        self.assets = Assets()
        self.assets.load_assets()
        
        self.bird = Bird(self.assets)
        self.pipe_system = PipeSystem(self.assets)
        self.physics_engine = PhysicsEngine()
        self.collision_system = CollisionSystem()
        self.score_manager = ScoreManager(self.assets)
        self.sound_manager = SoundManager(self.assets)
        self.ui_manager = UIManager(self.assets)
        
        self.game_state = GameState.START
        self.ground_x = 0
        self.ground_rect = pygame.Rect(0, SCREEN_HEIGHT - self.assets.ground_img.get_height(), 
                                     SCREEN_WIDTH * 2, self.assets.ground_img.get_height())

    def reset_game(self):
        self.bird = Bird(self.assets)
        self.pipe_system = PipeSystem(self.assets)
        self.score_manager.reset()
        self.game_state = GameState.PLAYING

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.game_state == GameState.START:
                        self.game_state = GameState.PLAYING
                    elif self.game_state == GameState.PLAYING:
                        self.bird.flap()
                        self.sound_manager.play_flap()
                    elif self.game_state == GameState.GAME_OVER:
                        self.reset_game()
        
        return True

    def update(self):
        current_time = pygame.time.get_ticks()
        
        if self.game_state == GameState.PLAYING:
            # Update bird
            self.bird.update()
            
            # Update pipes
            self.pipe_system.update(current_time)
            
            # Check for collisions
            if self.collision_system.check_collision(self.bird, self.pipe_system.pipes, self.ground_rect):
                self.sound_manager.play_crash()
                self.score_manager.save_high_score()
                self.game_state = GameState.GAME_OVER
            
            # Check for passed pipes and update score
            for pipe in self.pipe_system.pipes:
                if not pipe.passed and pipe.x + pipe.width < self.bird.position.x:
                    pipe.passed = True
                    self.score_manager.increment_score()
                    self.sound_manager.play_score()
                    
                    # Increase difficulty every 5 points
                    if self.score_manager.current_score % 5 == 0:
                        self.pipe_system.increase_difficulty()
        
        # Update ground position for scrolling
        self.ground_x -= self.pipe_system.scroll_speed
        if self.ground_x <= -self.assets.ground_img.get_width():
            self.ground_x = 0

    def render(self):
        # Draw background
        self.screen.blit(self.assets.background_img, (0, 0))
        
        if self.game_state == GameState.START:
            self.ui_manager.draw_start_screen(self.screen)
        elif self.game_state == GameState.PLAYING:
            # Draw pipes
            self.pipe_system.draw(self.screen)
            
            # Draw bird
            self.bird.draw(self.screen)
            
            # Draw score
            self.ui_manager.draw_score(self.screen, self.score_manager.current_score)
        elif self.game_state == GameState.GAME_OVER:
            self.ui_manager.draw_game_over_screen(self.screen, 
                                                 self.score_manager.current_score, 
                                                 self.score_manager.high_score)
        
        # Draw ground (always visible)
        self.ui_manager.draw_ground(self.screen, self.assets.ground_img, self.ground_x)
        
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        pygame.quit()