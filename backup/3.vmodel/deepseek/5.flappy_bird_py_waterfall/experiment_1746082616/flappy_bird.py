# flappy_bird.py
import pygame
import random
import sys
from enum import Enum

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRAVITY = 0.5
FLAP_STRENGTH = -10
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_FREQUENCY = 1500  # milliseconds
GROUND_HEIGHT = 100
BIRD_SIZE = 40

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 128, 0)
SKY_BLUE = (135, 206, 235)
GROUND_COLOR = (139, 69, 19)
RED = (255, 0, 0)

class GameState(Enum):
    START = 0
    PLAYING = 1
    GAME_OVER = 2

class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.size = BIRD_SIZE
        self.animation_frames = 0
        self.color = RED

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity
        self.animation_frames = (self.animation_frames + 1) % 10

    def flap(self):
        self.velocity = FLAP_STRENGTH

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

    def draw(self, screen):
        # Draw bird with simple animation
        if self.animation_frames < 5:
            pygame.draw.circle(screen, self.color, (self.x + self.size//2, self.y + self.size//2), self.size//2)
        else:
            pygame.draw.ellipse(screen, self.color, (self.x, self.y, self.size, self.size))

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = 60
        self.gap_y = random.randint(100, SCREEN_HEIGHT - GROUND_HEIGHT - 100 - PIPE_GAP)
        self.passed = False
        self.color = GREEN

    def update(self):
        self.x -= PIPE_SPEED

    def get_top_rect(self):
        return pygame.Rect(self.x, 0, self.width, self.gap_y)

    def get_bottom_rect(self):
        return pygame.Rect(self.x, self.gap_y + PIPE_GAP, self.width, SCREEN_HEIGHT - self.gap_y - PIPE_GAP - GROUND_HEIGHT)

    def draw(self, screen):
        # Draw top pipe
        pygame.draw.rect(screen, self.color, self.get_top_rect())
        pygame.draw.rect(screen, BLACK, self.get_top_rect(), 2)
        
        # Draw bottom pipe
        pygame.draw.rect(screen, self.color, self.get_bottom_rect())
        pygame.draw.rect(screen, BLACK, self.get_bottom_rect(), 2)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 30)
        
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.high_score = 0
        self.state = GameState.START
        self.last_pipe_time = 0
        self.difficulty = 1

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.state == GameState.START:
                        self.state = GameState.PLAYING
                    elif self.state == GameState.PLAYING:
                        self.bird.flap()
                    elif self.state == GameState.GAME_OVER:
                        self.reset_game()

    def update(self):
        if self.state != GameState.PLAYING:
            return

        # Update bird
        self.bird.update()

        # Generate new pipes
        current_time = pygame.time.get_ticks()
        if current_time - self.last_pipe_time > PIPE_FREQUENCY / self.difficulty:
            self.pipes.append(Pipe(SCREEN_WIDTH))
            self.last_pipe_time = current_time

        # Update pipes
        for pipe in self.pipes[:]:
            pipe.update()
            if pipe.x + pipe.width < 0:
                self.pipes.remove(pipe)

        # Check collisions
        if self.check_collisions():
            self.state = GameState.GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score

        # Update score
        self.update_score()

        # Increase difficulty
        self.difficulty = 1 + self.score * 0.05

    def check_collisions(self):
        # Check ground collision
        if self.bird.y + self.bird.size > SCREEN_HEIGHT - GROUND_HEIGHT:
            return True

        # Check pipe collisions
        bird_rect = self.bird.get_rect()
        for pipe in self.pipes:
            if bird_rect.colliderect(pipe.get_top_rect()) or bird_rect.colliderect(pipe.get_bottom_rect()):
                return True

        return False

    def update_score(self):
        for pipe in self.pipes:
            if not pipe.passed and self.bird.x > pipe.x + pipe.width:
                pipe.passed = True
                self.score += 1

    def render(self):
        # Draw background
        self.screen.fill(SKY_BLUE)

        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)

        # Draw bird
        self.bird.draw(self.screen)

        # Draw ground
        pygame.draw.rect(self.screen, GROUND_COLOR, (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT))
        pygame.draw.rect(self.screen, BLACK, (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT), 2)

        # Draw UI
        if self.state == GameState.START:
            start_text = self.font.render("Press SPACE to Start", True, BLACK)
            self.screen.blit(start_text, (SCREEN_WIDTH//2 - start_text.get_width()//2, SCREEN_HEIGHT//2))
        elif self.state == GameState.GAME_OVER:
            game_over_text = self.font.render("Game Over! Press SPACE to Restart", True, BLACK)
            self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, SCREEN_HEIGHT//2))

        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (20, 20))

        # Draw high score
        high_score_text = self.font.render(f"High Score: {self.high_score}", True, BLACK)
        self.screen.blit(high_score_text, (20, 60))

        pygame.display.flip()

    def reset_game(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.state = GameState.PLAYING
        self.last_pipe_time = pygame.time.get_ticks()
        self.difficulty = 1

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()