# flappy_bird.py
import pygame
import random
import sys
import os
from pygame.locals import *

# Initialize pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GRAVITY = 0.5
FLAP_STRENGTH = -10
PIPE_GAP = 200
PIPE_FREQUENCY = 1500  # ms
GROUND_HEIGHT = 100
BIRD_START_X = 100
BIRD_START_Y = 300

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 128, 0)
SKY_BLUE = (135, 206, 235)
BROWN = (139, 69, 19)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)

class Bird:
    def __init__(self):
        self.x = BIRD_START_X
        self.y = BIRD_START_Y
        self.velocity = 0
        self.flap_strength = FLAP_STRENGTH
        self.gravity = GRAVITY
        self.width = 40
        self.height = 30
        self.animation_frames = 0
        self.current_frame = 0
        self.wing_up = False

    def flap(self):
        self.velocity = self.flap_strength
        self.wing_up = not self.wing_up

    def update(self):
        # Apply gravity
        self.velocity += self.gravity
        self.y += self.velocity
        
        # Update animation frame
        self.animation_frames += 1
        if self.animation_frames > 10:
            self.current_frame = (self.current_frame + 1) % 3
            self.animation_frames = 0

    def get_mask(self):
        # Simple rectangular mask for collision
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Pipe:
    def __init__(self, x, gap_y, speed, width=80):
        self.x = x
        self.gap_y = gap_y
        self.width = width
        self.speed = speed
        self.passed = False
        self.top_pipe = pygame.Rect(x, 0, width, gap_y - PIPE_GAP // 2)
        self.bottom_pipe = pygame.Rect(x, gap_y + PIPE_GAP // 2, width, SCREEN_HEIGHT - gap_y - PIPE_GAP // 2 - GROUND_HEIGHT)

    def update(self):
        self.x -= self.speed
        self.top_pipe.x = self.x
        self.bottom_pipe.x = self.x

    def collide(self, bird_rect):
        return self.top_pipe.colliderect(bird_rect) or self.bottom_pipe.colliderect(bird_rect)

class ScoreManager:
    def __init__(self):
        self.current_score = 0
        self.high_score = self.load_high_score()
        self.difficulty = 1
        self.score_since_last_difficulty = 0

    def update_score(self):
        self.current_score += 1
        self.score_since_last_difficulty += 1
        
        # Increase difficulty every 5 points
        if self.score_since_last_difficulty >= 5:
            self.difficulty += 1
            self.score_since_last_difficulty = 0
            
        # Update high score if needed
        if self.current_score > self.high_score:
            self.high_score = self.current_score
            self.save_high_score()

    def save_high_score(self):
        with open("highscore.txt", "w") as f:
            f.write(str(self.high_score))

    def load_high_score(self):
        try:
            with open("highscore.txt", "r") as f:
                return int(f.read())
        except (FileNotFoundError, ValueError):
            return 0

    def reset(self):
        self.current_score = 0
        self.difficulty = 1
        self.score_since_last_difficulty = 0

class GameState:
    def __init__(self):
        self.is_running = True
        self.is_game_over = False
        self.is_started = False
        self.current_frame = 0

class PipeGenerator:
    def __init__(self, score_manager):
        self.pipes = []
        self.last_pipe_time = 0
        self.score_manager = score_manager
        self.base_speed = 3

    def generate_pipes(self, current_time):
        if current_time - self.last_pipe_time > PIPE_FREQUENCY:
            gap_y = random.randint(150, SCREEN_HEIGHT - GROUND_HEIGHT - 150)
            speed = self.base_speed + (self.score_manager.difficulty * 0.2)
            self.pipes.append(Pipe(SCREEN_WIDTH, gap_y, speed))
            self.last_pipe_time = current_time

    def move_pipes(self):
        for pipe in self.pipes:
            pipe.update()

    def remove_pipes(self):
        self.pipes = [pipe for pipe in self.pipes if pipe.x > -pipe.width]

    def adjust_difficulty(self):
        pass  # Handled by ScoreManager

class CollisionDetector:
    def __init__(self, bird, pipe_generator, score_manager):
        self.bird = bird
        self.pipe_generator = pipe_generator
        self.score_manager = score_manager
        self.ground_rect = pygame.Rect(0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT)
        self.ceiling_rect = pygame.Rect(0, 0, SCREEN_WIDTH, 1)

    def check_collision(self):
        bird_rect = self.bird.get_mask()
        
        # Check ground and ceiling collision
        if bird_rect.colliderect(self.ground_rect) or bird_rect.colliderect(self.ceiling_rect):
            return True
        
        # Check pipe collision
        for pipe in self.pipe_generator.pipes:
            if pipe.collide(bird_rect):
                return True
        
        return False

    def check_score(self):
        bird_rect = self.bird.get_mask()
        for pipe in self.pipe_generator.pipes:
            if not pipe.passed and pipe.x + pipe.width < bird_rect.x:
                pipe.passed = True
                self.score_manager.update_score()

class PhysicsEngine:
    def __init__(self, bird, pipes):
        self.bird = bird
        self.pipes = pipes

    def apply_gravity(self):
        self.bird.velocity += self.bird.gravity

    def update_velocity(self):
        self.bird.y += self.bird.velocity

    def update_position(self):
        self.bird.update()

class UIRenderer:
    def __init__(self, screen, bird, pipe_generator, score_manager, game_state):
        self.screen = screen
        self.bird = bird
        self.pipe_generator = pipe_generator
        self.score_manager = score_manager
        self.game_state = game_state
        self.font = pygame.font.SysFont('Arial', 30)
        self.big_font = pygame.font.SysFont('Arial', 50)
        
        # Simple shapes for graphics
        self.bird_color = YELLOW
        self.pipe_color = GREEN
        self.ground_color = BROWN
        self.background_color = SKY_BLUE

    def render_bird(self):
        bird_rect = self.bird.get_mask()
        
        # Draw bird body
        pygame.draw.rect(self.screen, self.bird_color, bird_rect)
        
        # Draw beak
        pygame.draw.polygon(self.screen, RED, [
            (bird_rect.right, bird_rect.centery),
            (bird_rect.right + 20, bird_rect.centery),
            (bird_rect.right, bird_rect.centery + 10)
        ])
        
        # Draw eye
        pygame.draw.circle(self.screen, BLACK, (bird_rect.x + 30, bird_rect.y + 10), 5)
        
        # Draw wings (animated)
        if self.bird.wing_up:
            pygame.draw.polygon(self.screen, self.bird_color, [
                (bird_rect.x + 10, bird_rect.centery),
                (bird_rect.x - 10, bird_rect.centery - 20),
                (bird_rect.x + 10, bird_rect.centery - 10)
            ])
        else:
            pygame.draw.polygon(self.screen, self.bird_color, [
                (bird_rect.x + 10, bird_rect.centery),
                (bird_rect.x - 10, bird_rect.centery + 20),
                (bird_rect.x + 10, bird_rect.centery + 10)
            ])

    def render_pipes(self):
        for pipe in self.pipe_generator.pipes:
            # Top pipe
            pygame.draw.rect(self.screen, self.pipe_color, pipe.top_pipe)
            pygame.draw.rect(self.screen, BLACK, pipe.top_pipe, 2)
            
            # Bottom pipe
            pygame.draw.rect(self.screen, self.pipe_color, pipe.bottom_pipe)
            pygame.draw.rect(self.screen, BLACK, pipe.bottom_pipe, 2)

    def render_background(self):
        self.screen.fill(self.background_color)

    def render_ground(self):
        pygame.draw.rect(self.screen, self.ground_color, (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT))
        
        # Draw some ground details
        for i in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(
                self.screen, BLACK,
                (i, SCREEN_HEIGHT - GROUND_HEIGHT),
                (i + 25, SCREEN_HEIGHT - GROUND_HEIGHT + 10),
                3
            )

    def render_ui(self):
        # Score display
        score_text = self.font.render(f"Score: {self.score_manager.current_score}", True, BLACK)
        high_score_text = self.font.render(f"High Score: {self.score_manager.high_score}", True, BLACK)
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(high_score_text, (20, 60))
        
        # Game messages
        if not self.game_state.is_started:
            start_text = self.big_font.render("Press SPACE to Start", True, BLACK)
            self.screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, SCREEN_HEIGHT // 2))
        
        if self.game_state.is_game_over:
            game_over_text = self.big_font.render("Game Over!", True, BLACK)
            restart_text = self.font.render("Press SPACE to Restart", True, BLACK)
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))

    def render_animations(self):
        pass  # Simple animations are handled in the render methods

    def render_all(self):
        self.render_background()
        self.render_pipes()
        self.render_ground()
        self.render_bird()
        self.render_ui()

class GameLoop:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        
        self.game_state = GameState()
        self.score_manager = ScoreManager()
        self.bird = Bird()
        self.pipe_generator = PipeGenerator(self.score_manager)
        self.collision_detector = CollisionDetector(self.bird, self.pipe_generator, self.score_manager)
        self.physics_engine = PhysicsEngine(self.bird, self.pipe_generator.pipes)
        self.ui_renderer = UIRenderer(self.screen, self.bird, self.pipe_generator, self.score_manager, self.game_state)
        
        self.last_time = pygame.time.get_ticks()

    def process_input_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.game_state.is_running = False
            
            if event.type == KEYDOWN:
                if event.key == K_SPACE:
                    if not self.game_state.is_started and not self.game_state.is_game_over:
                        self.game_state.is_started = True
                    elif self.game_state.is_game_over:
                        self.reset_game()
                    else:
                        self.bird.flap()

    def update_game_state(self):
        current_time = pygame.time.get_ticks()
        
        if self.game_state.is_started and not self.game_state.is_game_over:
            self.physics_engine.update_position()
            self.pipe_generator.generate_pipes(current_time)
            self.pipe_generator.move_pipes()
            self.pipe_generator.remove_pipes()
            self.collision_detector.check_score()
            
            if self.collision_detector.check_collision():
                self.game_state.is_game_over = True

    def render_game_objects(self):
        self.ui_renderer.render_all()
        pygame.display.flip()

    def cap_fps(self):
        self.clock.tick(FPS)

    def reset_game(self):
        self.bird = Bird()
        self.pipe_generator = PipeGenerator(self.score_manager)
        self.collision_detector = CollisionDetector(self.bird, self.pipe_generator, self.score_manager)
        self.physics_engine = PhysicsEngine(self.bird, self.pipe_generator.pipes)
        self.ui_renderer.bird = self.bird
        self.ui_renderer.pipe_generator = self.pipe_generator
        self.game_state.is_game_over = False
        self.game_state.is_started = False
        self.score_manager.reset()

    def run(self):
        while self.game_state.is_running:
            self.process_input_events()
            self.update_game_state()
            self.render_game_objects()
            self.cap_fps()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = GameLoop()
    game.run()