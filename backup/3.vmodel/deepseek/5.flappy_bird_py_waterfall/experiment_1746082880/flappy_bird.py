# flappy_bird.py
import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRAVITY = 0.4
JUMP_STRENGTH = -8
PIPE_SPEED = 3
PIPE_GAP = 200
PIPE_FREQUENCY = 1500  # milliseconds
GROUND_HEIGHT = 100
BIRD_WIDTH = 40
BIRD_HEIGHT = 30
PIPE_WIDTH = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
SKY_BLUE = (135, 206, 235)

# Game states
START_SCREEN = 0
PLAYING = 1
GAME_OVER = 2

class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.width = BIRD_WIDTH
        self.height = BIRD_HEIGHT
        self.animation_frames = 0
        self.current_frame = 0
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
    def update(self):
        # Apply gravity
        self.velocity += GRAVITY
        self.y += self.velocity
        
        # Keep bird within screen bounds
        if self.y < 0:
            self.y = 0
            self.velocity = 0
        elif self.y > SCREEN_HEIGHT - GROUND_HEIGHT - self.height:
            self.y = SCREEN_HEIGHT - GROUND_HEIGHT - self.height
            self.velocity = 0
            return True  # Hit the ground
            
        # Update animation frame
        self.animation_frames += 1
        if self.animation_frames % 5 == 0:
            self.current_frame = (self.current_frame + 1) % 3
            
        # Update collision rect
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        return False
        
    def jump(self):
        self.velocity = JUMP_STRENGTH
        
    def draw(self, screen):
        # Simple bird drawing with animation
        color = RED if self.current_frame == 0 else (255, 165, 0) if self.current_frame == 1 else (255, 255, 0)
        pygame.draw.rect(screen, color, self.rect)
        # Draw beak
        pygame.draw.polygon(screen, (255, 200, 0), [
            (self.x + self.width, self.y + self.height // 2),
            (self.x + self.width + 10, self.y + self.height // 2 - 5),
            (self.x + self.width + 10, self.y + self.height // 2 + 5)
        ])
        # Draw eye
        pygame.draw.circle(screen, BLACK, (self.x + self.width - 10, self.y + 10), 5)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.gap_y = random.randint(150, SCREEN_HEIGHT - GROUND_HEIGHT - 150)
        self.top_height = self.gap_y - PIPE_GAP // 2
        self.bottom_y = self.gap_y + PIPE_GAP // 2
        self.bottom_height = SCREEN_HEIGHT - self.bottom_y - GROUND_HEIGHT
        self.width = PIPE_WIDTH
        self.passed = False
        self.top_rect = pygame.Rect(self.x, 0, self.width, self.top_height)
        self.bottom_rect = pygame.Rect(self.x, self.bottom_y, self.width, self.bottom_height)
        
    def update(self, speed):
        self.x -= speed
        self.top_rect = pygame.Rect(self.x, 0, self.width, self.top_height)
        self.bottom_rect = pygame.Rect(self.x, self.bottom_y, self.width, self.bottom_height)
        
    def draw(self, screen):
        pygame.draw.rect(screen, GREEN, self.top_rect)
        pygame.draw.rect(screen, GREEN, self.bottom_rect)
        # Add pipe edges
        pygame.draw.rect(screen, (0, 200, 0), 
                         pygame.Rect(self.x - 5, self.top_height - 20, self.width + 10, 20))
        pygame.draw.rect(screen, (0, 200, 0), 
                         pygame.Rect(self.x - 5, self.bottom_y, self.width + 10, 20))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 32)
        self.large_font = pygame.font.SysFont('Arial', 48)
        self.reset_game()
        
    def reset_game(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.high_score = 0
        self.game_state = START_SCREEN
        self.last_pipe_time = 0
        self.scroll_speed = PIPE_SPEED
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.game_state == START_SCREEN:
                        self.game_state = PLAYING
                        self.last_pipe_time = pygame.time.get_ticks()
                    elif self.game_state == PLAYING:
                        self.bird.jump()
                    elif self.game_state == GAME_OVER:
                        self.reset_game()
                        
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        if self.game_state == PLAYING:
            # Update bird
            hit_ground = self.bird.update()
            
            # Generate new pipes
            if current_time - self.last_pipe_time > PIPE_FREQUENCY:
                self.pipes.append(Pipe(SCREEN_WIDTH))
                self.last_pipe_time = current_time
                
            # Update pipes and check collisions
            for pipe in self.pipes[:]:
                pipe.update(self.scroll_speed)
                
                # Check if bird passed the pipe
                if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                    self.scroll_speed = PIPE_SPEED + self.score * 0.1
                    
                # Check collision
                if (self.bird.rect.colliderect(pipe.top_rect) or 
                    self.bird.rect.colliderect(pipe.bottom_rect)):
                    self.game_state = GAME_OVER
                    
                # Remove pipes that are off screen
                if pipe.x < -pipe.width:
                    self.pipes.remove(pipe)
                    
            # Check if bird hit the ground
            if hit_ground:
                self.game_state = GAME_UPDATE
                
            # Update high score
            if self.score > self.high_score:
                self.high_score = self.score
                
    def draw(self):
        # Draw sky background
        self.screen.fill(SKY_BLUE)
        
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)
            
        # Draw bird
        self.bird.draw(self.screen)
        
        # Draw ground
        pygame.draw.rect(self.screen, (139, 69, 19), 
                         (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT))
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        
        high_score_text = self.font.render(f"High Score: {self.high_score}", True, WHITE)
        self.screen.blit(high_score_text, (20, 60))
        
        # Draw game messages
        if self.game_state == START_SCREEN:
            start_text = self.large_font.render("Press SPACE to Start", True, WHITE)
            self.screen.blit(start_text, 
                            (SCREEN_WIDTH // 2 - start_text.get_width() // 2, 
                             SCREEN_HEIGHT // 2 - start_text.get_height() // 2))
            
        elif self.game_state == GAME_OVER:
            game_over_text = self.large_font.render("Game Over", True, RED)
            self.screen.blit(game_over_text, 
                            (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                             SCREEN_HEIGHT // 2 - game_over_text.get_height() // 2 - 50))
                            
            restart_text = self.font.render("Press SPACE to Restart", True, WHITE)
            self.screen.blit(restart_text, 
                            (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                             SCREEN_HEIGHT // 2 - restart_text.get_height() // 2 + 50))
        
        pygame.display.update()
        
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()