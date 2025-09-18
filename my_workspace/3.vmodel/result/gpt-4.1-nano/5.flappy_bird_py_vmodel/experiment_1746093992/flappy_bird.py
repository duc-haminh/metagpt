# flappy_bird.py
import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
GREEN = (0, 200, 0)
RED = (255, 0, 0)

# Physics constants
GRAVITY = 980  # pixels/sec^2
FLAP_STRENGTH = 350  # pixels/sec

# Bird attributes
BIRD_WIDTH = 34
BIRD_HEIGHT = 24

# Pipe attributes
PIPE_WIDTH = 80
PIPE_GAP = 200  # initial, will be adjusted by DifficultyManager
PIPE_SPEED = 200  # initial, will be adjusted

# Game States
STATE_START = 'Start'
STATE_PLAYING = 'Playing'
STATE_GAMEOVER = 'GameOver'

# Set up display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()

# Load assets (simple colored rectangles for simplicity)
# For a real game, replace with images
def draw_bird(surface, position):
    pygame.draw.rect(surface, RED, (*position, BIRD_WIDTH, BIRD_HEIGHT))

def draw_pipe(surface, pipe):
    # Draw top pipe
    pygame.draw.rect(surface, GREEN, pipe.top_pipe_rect)
    # Draw bottom pipe
    pygame.draw.rect(surface, GREEN, pipe.bottom_pipe_rect)

# Vector2D class
class Vector2D:
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y

# Bird class
class Bird:
    def __init__(self):
        self.position = Vector2D(100, SCREEN_HEIGHT // 2)
        self.velocity = 0.0
        self.acceleration = GRAVITY
        self.width = BIRD_WIDTH
        self.height = BIRD_HEIGHT
        self.image = None  # Placeholder for sprite

    def flap(self):
        self.velocity = -FLAP_STRENGTH

    def update_physics(self, delta_time):
        # delta_time in seconds
        self.velocity += self.acceleration * delta_time
        self.position.y += self.velocity * delta_time

    def get_bounding_box(self):
        return pygame.Rect(self.position.x, self.position.y, self.width, self.height)

    def render(self, surface):
        draw_bird(surface, (self.position.x, self.position.y))

# Pipe class
class Pipe:
    def __init__(self, x_position, gap_y, gap_size):
        self.x_position = x_position
        self.gap_y = gap_y
        self.width = PIPE_WIDTH
        self.gap_size = gap_size
        self.top_pipe_rect = None
        self.bottom_pipe_rect = None
        self.scored = False
        self.update_rects()

    def update_rects(self):
        top_height = self.gap_y - self.gap_size / 2
        bottom_y = self.gap_y + self.gap_size / 2
        self.top_pipe_rect = pygame.Rect(self.x_position, 0, self.width, top_height)
        self.bottom_pipe_rect = pygame.Rect(self.x_position, bottom_y, self.width, SCREEN_HEIGHT - bottom_y)

    def move(self, delta_x):
        self.x_position += delta_x
        self.update_rects()

    def is_off_screen(self):
        return self.x_position + self.width < 0

# PipeManager class
class PipeManager:
    def __init__(self):
        self.pipes = []
        self.spawn_interval = 2.0  # seconds
        self.time_since_last_spawn = 0.0
        self.pipe_speed = 200  # pixels/sec
        self.gap_size = 200

    def generate_pipe(self):
        gap_y = random.uniform(150 + self.gap_size / 2, SCREEN_HEIGHT - 150 - self.gap_size / 2)
        new_pipe = Pipe(SCREEN_WIDTH, gap_y, self.gap_size)
        self.pipes.append(new_pipe)

    def update_pipes(self, delta_time):
        self.time_since_last_spawn += delta_time
        if self.time_since_last_spawn >= self.spawn_interval:
            self.generate_pipe()
            self.time_since_last_spawn = 0.0
        for pipe in self.pipes:
            pipe.move(-self.pipe_speed * delta_time)
        # Remove off-screen pipes
        self.pipes = [p for p in self.pipes if not p.is_off_screen()]

    def get_pipes(self):
        return self.pipes

    def reset(self):
        self.pipes.clear()
        self.time_since_last_spawn = 0.0

# CollisionDetection class
class CollisionDetection:
    @staticmethod
    def check_collision(bird, pipes):
        bird_rect = bird.get_bounding_box()
        # Check ground and ceiling
        if bird_rect.top <= 0 or bird_rect.bottom >= SCREEN_HEIGHT:
            return True
        # Check pipes
        for pipe in pipes:
            if bird_rect.colliderect(pipe.top_pipe_rect) or bird_rect.colliderect(pipe.bottom_pipe_rect):
                return True
        return False

# UI class
class UI:
    def __init__(self):
        self.font = pygame.font.SysFont(None, 48)
        self.small_font = pygame.font.SysFont(None, 36)

    def render_game(self, bird, pipes, score):
        # Draw background
        screen.fill(SKY_BLUE)
        # Draw pipes
        for pipe in pipes:
            draw_pipe(screen, pipe)
        # Draw bird
        bird.render(screen)
        # Draw score
        self.update_score_display(score)

    def render_start_menu(self):
        screen.fill(SKY_BLUE)
        title_text = self.font.render("Flappy Bird", True, BLACK)
        start_text = self.small_font.render("Press SPACE to Start", True, BLACK)
        screen.blit(title_text, ((SCREEN_WIDTH - title_text.get_width()) // 2, SCREEN_HEIGHT // 3))
        screen.blit(start_text, ((SCREEN_WIDTH - start_text.get_width()) // 2, SCREEN_HEIGHT // 2))
        pygame.display.flip()

    def render_game_over(self, score):
        screen.fill(SKY_BLUE)
        game_over_text = self.font.render("Game Over", True, BLACK)
        score_text = self.small_font.render(f"Score: {score}", True, BLACK)
        restart_text = self.small_font.render("Press R to Restart", True, BLACK)
        screen.blit(game_over_text, ((SCREEN_WIDTH - game_over_text.get_width()) // 2, SCREEN_HEIGHT // 3))
        screen.blit(score_text, ((SCREEN_WIDTH - score_text.get_width()) // 2, SCREEN_HEIGHT // 2))
        screen.blit(restart_text, ((SCREEN_WIDTH - restart_text.get_width()) // 2, SCREEN_HEIGHT // 1.5))
        pygame.display.flip()

    def update_score_display(self, score):
        score_surface = self.font.render(str(score), True, WHITE)
        screen.blit(score_surface, (10, 10))

# ScoreManager class
class ScoreManager:
    def __init__(self):
        self.score = 0

    def increment(self):
        self.score += 1

    def reset(self):
        self.score = 0

    def get_score(self):
        return self.score

# DifficultyManager class
class DifficultyManager:
    def __init__(self):
        self.current_score = 0
        self.pipe_speed = PIPE_SPEED
        self.gap_size = PIPE_GAP

    def update_difficulty(self, score):
        self.current_score = score
        # Increase difficulty at certain thresholds
        if score >= 10:
            self.pipe_speed = PIPE_SPEED + 50
            self.gap_size = 180
        if score >= 20:
            self.pipe_speed = PIPE_SPEED + 100
            self.gap_size = 160
        if score >= 30:
            self.pipe_speed = PIPE_SPEED + 150
            self.gap_size = 140

    def get_pipe_speed(self):
        return self.pipe_speed

    def get_gap_size(self):
        return self.gap_size

# GameController class
class GameController:
    def __init__(self):
        self.state = STATE_START
        self.bird = Bird()
        self.pipe_manager = PipeManager()
        self.score_manager = ScoreManager()
        self.difficulty_manager = DifficultyManager()
        self.ui = UI()

    def initialize(self):
        self.reset_game()

    def process_input(self, event):
        if self.state == STATE_START:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.change_state(STATE_PLAYING)
        elif self.state == STATE_PLAYING:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.bird.flap()
        elif self.state == STATE_GAMEOVER:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.reset_game()

    def update(self):
        delta_time = clock.get_time() / 1000.0  # seconds
        if self.state == STATE_PLAYING:
            # Update physics
            self.bird.update_physics(delta_time)
            # Update pipes
            self.pipe_manager.update_pipes(delta_time)
            # Update difficulty
            self.difficulty_manager.update_difficulty(self.score_manager.get_score())
            self.pipe_manager.pipe_speed = self.difficulty_manager.get_pipe_speed()
            self.pipe_manager.gap_size = self.difficulty_manager.get_gap_size()
            # Check collisions
            if CollisionDetection.check_collision(self.bird, self.pipe_manager.get_pipes()):
                self.change_state(STATE_GAMEOVER)
            # Update score
            for pipe in self.pipe_manager.get_pipes():
                if not pipe.scored and self.bird.position.x > pipe.x_position + pipe.width:
                    pipe.scored = True
                    self.score_manager.increment()

    def change_state(self, new_state):
        self.state = new_state
        if new_state == STATE_START:
            self.reset_game()
        elif new_state == STATE_GAMEOVER:
            pass  # Additional game over handling if needed

    def reset_game(self):
        self.bird = Bird()
        self.pipe_manager.reset()
        self.score_manager.reset()
        self.difficulty_manager = DifficultyManager()

    def run(self):
        self.initialize()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.process_input(event)

            if self.state == STATE_START:
                self.ui.render_start_menu()
            elif self.state == STATE_PLAYING:
                self.update()
                self.ui.render_game(self.bird, self.pipe_manager.get_pipes(), self.score_manager.get_score())
            elif self.state == STATE_GAMEOVER:
                self.ui.render_game_over(self.score_manager.get_score())

            pygame.display.flip()
            clock.tick(FPS)

        pygame.quit()
        sys.exit()

# Main execution
if __name__ == "__main__":
    game = GameController()
    game.run()