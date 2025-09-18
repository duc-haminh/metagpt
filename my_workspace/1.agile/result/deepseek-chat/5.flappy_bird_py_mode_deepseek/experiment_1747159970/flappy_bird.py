# flappy_bird.py
import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRAVITY = 0.5
FLAP_STRENGTH = -8
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_FREQUENCY = 1500  # milliseconds

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
SKY_BLUE = (135, 206, 235)

# Game states
MENU = 0
PLAYING = 1
GAME_OVER = 2

class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.width = 40
        self.height = 30
        
    def flap(self):
        self.velocity = FLAP_STRENGTH
        
    def update(self):
        # Apply gravity
        self.velocity += GRAVITY
        self.y += self.velocity
        
        # Keep bird within screen bounds
        if self.y < 0:
            self.y = 0
            self.velocity = 0
            
    def draw(self, screen):
        pygame.draw.rect(screen, (255, 255, 0), (self.x, self.y, self.width, self.height))
        # Draw eye
        pygame.draw.circle(screen, BLACK, (self.x + 30, self.y + 10), 5)
        # Draw beak
        pygame.draw.polygon(screen, (255, 165, 0), [(self.x + 40, self.y + 15), 
                                                  (self.x + 50, self.y + 15), 
                                                  (self.x + 40, self.y + 20)])
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = 60
        self.gap_y = random.randint(100, SCREEN_HEIGHT - 100 - PIPE_GAP)
        self.passed = False
        
    def update(self):
        self.x -= PIPE_SPEED
        
    def draw(self, screen):
        # Draw top pipe
        pygame.draw.rect(screen, GREEN, (self.x, 0, self.width, self.gap_y))
        # Draw bottom pipe
        pygame.draw.rect(screen, GREEN, (self.x, self.gap_y + PIPE_GAP, 
                                        self.width, SCREEN_HEIGHT - self.gap_y - PIPE_GAP))
        
    def is_off_screen(self):
        return self.x < -self.width
        
    def collide(self, bird_rect):
        top_pipe = pygame.Rect(self.x, 0, self.width, self.gap_y)
        bottom_pipe = pygame.Rect(self.x, self.gap_y + PIPE_GAP, 
                                 self.width, SCREEN_HEIGHT - self.gap_y - PIPE_GAP)
        return bird_rect.colliderect(top_pipe) or bird_rect.colliderect(bottom_pipe)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird Clone")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 30)
        
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.high_score = 0
        self.state = MENU
        self.last_pipe = pygame.time.get_ticks()
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.state == MENU:
                        self.state = PLAYING
                    elif self.state == PLAYING:
                        self.bird.flap()
                    elif self.state == GAME_OVER:
                        self.reset_game()
                        
    def spawn_pipe(self):
        now = pygame.time.get_ticks()
        if now - self.last_pipe > PIPE_FREQUENCY:
            self.pipes.append(Pipe(SCREEN_WIDTH))
            self.last_pipe = now
            
    def update(self):
        if self.state != PLAYING:
            return
            
        self.bird.update()
        
        # Spawn new pipes
        self.spawn_pipe()
        
        # Update pipes
        for pipe in self.pipes:
            pipe.update()
            
            # Check for scoring
            if not pipe.passed and pipe.x < self.bird.x:
                pipe.passed = True
                self.score += 1
                if self.score > self.high_score:
                    self.high_score = self.score
                    
            # Remove off-screen pipes
            if pipe.is_off_screen():
                self.pipes.remove(pipe)
                
        # Check collisions
        bird_rect = self.bird.get_rect()
        
        # Check pipe collisions
        for pipe in self.pipes:
            if pipe.collide(bird_rect):
                self.state = GAME_OVER
                
        # Check ground and ceiling collisions
        if bird_rect.bottom >= SCREEN_HEIGHT or bird_rect.top <= 0:
            self.state = GAME_OVER
            
    def draw(self):
        self.screen.fill(SKY_BLUE)
        
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)
            
        # Draw bird
        self.bird.draw(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (20, 20))
        
        # Draw game state messages
        if self.state == MENU:
            start_text = self.font.render("Press SPACE to start", True, BLACK)
            self.screen.blit(start_text, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2))
        elif self.state == GAME_OVER:
            game_over_text = self.font.render("Game Over! Press SPACE to restart", True, BLACK)
            high_score_text = self.font.render(f"High Score: {self.high_score}", True, BLACK)
            self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2))
            self.screen.blit(high_score_text, (SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 + 40))
            
        pygame.display.update()
        
    def reset_game(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.state = PLAYING
        self.last_pipe = pygame.time.get_ticks()
        
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()