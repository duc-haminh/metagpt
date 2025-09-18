# flappy_bird.py
import pygame
import sys
import random

# Initialize pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60
GRAVITY = 0.5
FLAP_STRENGTH = -10
PIPE_SPEED = -2
PIPE_GAP = 150
PIPE_FREQUENCY = 1500  # milliseconds

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
SKY_BLUE = (135, 206, 235)

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()

class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.radius = 15
        
    def flap(self):
        self.velocity = FLAP_STRENGTH
        
    def update(self):
        # Apply gravity
        self.velocity += GRAVITY
        self.y += self.velocity
        
        # Prevent bird from going above the screen
        if self.y < 0:
            self.y = 0
            self.velocity = 0
            
    def draw(self):
        pygame.draw.circle(screen, (255, 255, 0), (self.x, int(self.y)), self.radius)
        # Draw eye
        pygame.draw.circle(screen, BLACK, (self.x + 5, int(self.y) - 5), 3)
        # Draw beak
        pygame.draw.polygon(screen, (255, 165, 0), [
            (self.x + self.radius, self.y),
            (self.x + self.radius + 10, self.y - 5),
            (self.x + self.radius + 10, self.y + 5)
        ])

class Pipe:
    def __init__(self):
        self.x = SCREEN_WIDTH
        self.width = 60
        self.gap_height = PIPE_GAP
        self.top_height = random.randint(50, SCREEN_HEIGHT - 200 - self.gap_height)
        self.bottom_height = SCREEN_HEIGHT - self.top_height - self.gap_height
        self.passed = False
        
    def update(self):
        self.x += PIPE_SPEED
        
    def draw(self):
        # Top pipe
        pygame.draw.rect(screen, GREEN, (self.x, 0, self.width, self.top_height))
        # Bottom pipe
        pygame.draw.rect(screen, GREEN, 
                         (self.x, SCREEN_HEIGHT - self.bottom_height, 
                          self.width, self.bottom_height))
        
    def is_offscreen(self):
        return self.x < -self.width
        
    def collide(self, bird):
        # Check if bird is within pipe's x range
        if bird.x + bird.radius > self.x and bird.x - bird.radius < self.x + self.width:
            # Check if bird is outside the gap
            if bird.y - bird.radius < self.top_height or bird.y + bird.radius > SCREEN_HEIGHT - self.bottom_height:
                return True
        return False

class GameManager:
    def __init__(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.last_pipe = pygame.time.get_ticks()
        self.game_state = "playing"  # "playing", "game_over"
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.game_state == "playing":
                    self.bird.flap()
                elif event.key == pygame.K_SPACE and self.game_state == "game_over":
                    self.__init__()  # Reset game
                    
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_state == "playing":
                    self.bird.flap()
                elif self.game_state == "game_over":
                    self.__init__()  # Reset game
                    
    def update(self):
        if self.game_state == "playing":
            # Update bird
            self.bird.update()
            
            # Check for collisions with ground or ceiling
            if self.bird.y + self.bird.radius >= SCREEN_HEIGHT or self.bird.y - self.bird.radius <= 0:
                self.game_state = "game_over"
            
            # Generate new pipes
            current_time = pygame.time.get_ticks()
            if current_time - self.last_pipe > PIPE_FREQUENCY:
                self.pipes.append(Pipe())
                self.last_pipe = current_time
                
            # Update pipes and check for collisions
            for pipe in self.pipes:
                pipe.update()
                
                # Check for collision
                if pipe.collide(self.bird):
                    self.game_state = "game_over"
                    
                # Check for scoring
                if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                    
                # Remove offscreen pipes
                if pipe.is_offscreen():
                    self.pipes.remove(pipe)
                    
    def draw(self):
        # Draw background
        screen.fill(SKY_BLUE)
        
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw()
            
        # Draw bird
        self.bird.draw()
        
        # Draw score
        font = pygame.font.SysFont('Arial', 30)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 20))
        
        # Game over message
        if self.game_state == "game_over":
            font = pygame.font.SysFont('Arial', 40)
            game_over_text = font.render("Game Over!", True, WHITE)
            restart_text = font.render("Press SPACE to restart", True, WHITE)
            screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))
            
        pygame.display.update()

def main():
    game = GameManager()
    
    while True:
        game.handle_events()
        game.update()
        game.draw()
        clock.tick(FPS)

if __name__ == "__main__":
    main()