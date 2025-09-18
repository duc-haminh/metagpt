# flappy_bird.py
import pygame
import sys
import os
import random
from enum import Enum

# Initialize Pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 288
SCREEN_HEIGHT = 512
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRAVITY = 980
FLAP_STRENGTH = -300
TERMINAL_VELOCITY = 400
PIPE_SCROLL_SPEED = -120
PIPE_GAP_HEIGHT = 100
PIPE_SPAWN_INTERVAL = 1500  # ms
GROUND_LEVEL = 400
COLLISION_BUFFER = 3

class GameState(Enum):
    START = 0
    PLAYING = 1
    GAME_OVER = 2

class Bird:
    def __init__(self, x, y):
        self.frames = [
            pygame.transform.scale(pygame.image.load("assets/bird1.png").convert_alpha(), (34, 24)),
            pygame.transform.scale(pygame.image.load("assets/bird2.png").convert_alpha(), (34, 24)),
            pygame.transform.scale(pygame.image.load("assets/bird3.png").convert_alpha(), (34, 24))
        ]
        self.rect = pygame.Rect(x, y, 34, 24)
        self.velocity = 0
        self.rotation = 0
        self.animation_frame = 0
        self.animation_timer = 0

    def flap(self):
        self.velocity = FLAP_STRENGTH

    def reset(self):
        self.rect.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.rotation = 0
        self.animation_frame = 0
        self.animation_timer = 0

    def update(self, dt):
        self.velocity = min(self.velocity + GRAVITY * dt, TERMINAL_VELOCITY)
        self.rect.y += self.velocity * dt
        self.rotation = max(-30, min(self.velocity * 0.15, 90))
        
        self.animation_timer += dt
        if self.animation_timer >= 0.15:
            self.animation_frame = (self.animation_frame + 1) % 3
            self.animation_timer = 0

class PipePair:
    def __init__(self, x, gap_center):
        self.gap_center = gap_center
        pipe_image = pygame.image.load("assets/pipe.png").convert_alpha()
        self.top_pipe = pygame.transform.flip(pipe_image, False, True)
        self.bottom_pipe = pipe_image
        
        # Calculate positions
        top_y = gap_center - PIPE_GAP_HEIGHT // 2 - 320  # Pipe height is 320px
        bottom_y = gap_center + PIPE_GAP_HEIGHT // 2
        
        self.top_rect = pygame.Rect(x, top_y, 52, 320)
        self.bottom_rect = pygame.Rect(x, bottom_y, 52, 320)
        self.scored = False

    def update(self, dx):
        self.top_rect.x += dx
        self.bottom_rect.x += dx

class PipeGenerator:
    def __init__(self):
        self.pipes = []
        self.last_spawn = pygame.time.get_ticks()

    def spawn_pipe(self):
        gap_center = random.randint(150, 350)
        self.pipes.append(PipePair(SCREEN_WIDTH, gap_center))

    def update(self, dt, current_score):
        # Adjust difficulty
        scroll_speed = PIPE_SCROLL_SPEED - (current_score // 5) * 10
        
        # Move pipes
        for pipe in self.pipes:
            pipe.update(scroll_speed * dt)
        
        # Remove off-screen pipes
        self.pipes = [p for p in self.pipes if p.top_rect.right > -50]
        
        # Spawn new pipes
        if pygame.time.get_ticks() - self.last_spawn > PIPE_SPAWN_INTERVAL:
            self.spawn_pipe()
            self.last_spawn = pygame.time.get_ticks()

    def reset(self):
        self.pipes = []
        self.last_spawn = pygame.time.get_ticks()

class ScoreManager:
    def __init__(self):
        self.current_score = 0
        self.high_score = 0
        self.score_file = "score.dat"
        
        if os.path.exists(self.score_file):
            with open(self.score_file, 'r') as f:
                try:
                    self.high_score = int(f.read())
                except:
                    pass

    def increment(self):
        self.current_score += 1

    def save(self):
        if self.current_score > self.high_score:
            self.high_score = self.current_score
            with open(self.score_file, 'w') as f:
                f.write(str(self.high_score))

    def reset(self):
        self.save()
        self.current_score = 0

def check_collision(bird_rect, pipes):
    # Ground collision
    if bird_rect.bottom >= GROUND_LEVEL - COLLISION_BUFFER:
        return True
    
    # Pipe collision
    bird_collision_rect = bird_rect.inflate(-6, -6)
    for pipe in pipes:
        if bird_collision_rect.colliderect(pipe.top_rect) or \
           bird_collision_rect.colliderect(pipe.bottom_rect):
            return True
    return False

def main():
    # Initialize display
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    base_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Flappy Bird")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 40)
    
    # Load assets
    background = pygame.transform.scale(
        pygame.image.load("assets/background.png").convert(), 
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    ground = pygame.transform.scale(
        pygame.image.load("assets/ground.png").convert(),
        (SCREEN_WIDTH, 112)
    )
    
    # Initialize game objects
    bird = Bird(50, SCREEN_HEIGHT // 2)
    pipe_generator = PipeGenerator()
    score_manager = ScoreManager()
    game_state = GameState.START

    running = True
    while running:
        dt = clock.tick(60) / 1000
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if game_state == GameState.START:
                    game_state = GameState.PLAYING
                    bird.flap()
                elif game_state == GameState.PLAYING:
                    bird.flap()
                elif game_state == GameState.GAME_OVER:
                    game_state = GameState.START
                    bird.reset()
                    pipe_generator.reset()
                    score_manager.reset()

        # Update game state
        if game_state == GameState.PLAYING:
            bird.update(dt)
            pipe_generator.update(dt, score_manager.current_score)
            
            # Update score
            for pipe in pipe_generator.pipes:
                if not pipe.scored and pipe.top_rect.right < bird.rect.left:
                    score_manager.increment()
                    pipe.scored = True
            
            # Check collisions
            if check_collision(bird.rect, pipe_generator.pipes):
                game_state = GameState.GAME_OVER
                score_manager.save()

        # Rendering
        base_surface.blit(background, (0, 0))
        
        # Draw pipes
        for pipe in pipe_generator.pipes:
            base_surface.blit(pipe.top_pipe, pipe.top_rect.topleft)
            base_surface.blit(pipe.bottom_pipe, pipe.bottom_rect.topleft)
        
        # Draw bird
        rotated_bird = pygame.transform.rotate(
            bird.frames[bird.animation_frame], bird.rotation
        )
        new_rect = rotated_bird.get_rect(center=bird.rect.center)
        base_surface.blit(rotated_bird, new_rect.topleft)
        
        # Draw ground
        base_surface.blit(ground, (0, GROUND_LEVEL))
        
        # Draw UI
        if game_state == GameState.PLAYING:
            score_text = font.render(f"{score_manager.current_score}", True, (255, 255, 255))
            base_surface.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 50))
        
        if game_state == GameState.START:
            text = font.render("Press SPACE to Start", True, (255, 255, 255))
            base_surface.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 200))
        
        if game_state == GameState.GAME_OVER:
            text = font.render("Game Over!", True, (255, 0, 0))
            base_surface.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 200))
            hs_text = font.render(f"High Score: {score_manager.high_score}", True, (255, 255, 255))
            base_surface.blit(hs_text, (SCREEN_WIDTH//2 - hs_text.get_width()//2, 250))

        # Scale to window
        scaled_surface = pygame.transform.scale(base_surface, (WINDOW_WIDTH, WINDOW_HEIGHT))
        screen.blit(scaled_surface, (0, 0))
        pygame.display.update()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()