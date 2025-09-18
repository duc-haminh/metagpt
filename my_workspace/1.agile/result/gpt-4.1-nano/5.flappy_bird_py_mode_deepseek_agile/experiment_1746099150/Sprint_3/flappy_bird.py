# flappy_bird.py
import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600

# Set up display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird Clone")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Bird class managing physics and rendering
class Bird:
    def __init__(self):
        self.position = [100, SCREEN_HEIGHT // 2]
        self.velocity = 0
        self.gravity = 0.5
        self.flap_strength = -10
        self.width = 34
        self.height = 24
        # For simplicity, using a rectangle as bird
        self.rect = pygame.Rect(self.position[0], self.position[1], self.width, self.height)

    def update(self):
        # Apply gravity
        self.velocity += self.gravity
        self.position[1] += self.velocity
        # Update rect position
        self.rect.topleft = (self.position[0], self.position[1])

    def flap(self):
        # Give the bird an upward velocity
        self.velocity = self.flap_strength

    def draw(self, surface):
        # Draw the bird as a simple rectangle
        pygame.draw.rect(surface, BLUE, self.rect)

# Pipe class managing obstacle position and movement
class Pipe:
    def __init__(self, x, gap_y, gap_height=150, pipe_width=52, scroll_speed=3):
        self.x = x
        self.gap_y = gap_y
        self.gap_height = gap_height
        self.pipe_width = pipe_width
        self.scroll_speed = scroll_speed
        # Rects for top and bottom pipes
        self.top_rect = pygame.Rect(self.x, 0, self.pipe_width, self.gap_y)
        self.bottom_rect = pygame.Rect(self.x, self.gap_y + self.gap_height, self.pipe_width, SCREEN_HEIGHT - (self.gap_y + self.gap_height))

    def update(self):
        self.x -= self.scroll_speed
        self.top_rect.x = self.x
        self.bottom_rect.x = self.x

    def draw(self, surface):
        pygame.draw.rect(surface, GREEN, self.top_rect)
        pygame.draw.rect(surface, GREEN, self.bottom_rect)

    def is_off_screen(self):
        return self.x + self.pipe_width < 0

    def collides_with(self, bird):
        return self.top_rect.colliderect(bird.rect) or self.bottom_rect.colliderect(bird.rect)

# GameManager class to handle game state, score, and pipes
class GameManager:
    def __init__(self):
        self.score = 0
        self.game_state = 'menu'  # 'menu', 'playing', 'game_over'
        self.pipes = []
        self.bird = Bird()
        self.spawn_pipe_event = pygame.USEREVENT + 1
        self.pipe_spawn_interval = 1500  # milliseconds
        self.pipe_speed = 3
        self.font = pygame.font.SysFont(None, 36)

    def start_game(self):
        self.score = 0
        self.pipes.clear()
        self.bird = Bird()
        self.game_state = 'playing'
        pygame.time.set_timer(self.spawn_pipe_event, self.pipe_spawn_interval)

    def reset(self):
        self.start_game()

    def spawn_pipe(self):
        gap_y = random.randint(100, SCREEN_HEIGHT - 250)
        new_pipe = Pipe(SCREEN_WIDTH, gap_y, gap_height=150, scroll_speed=self.pipe_speed)
        self.pipes.append(new_pipe)

    def update(self):
        if self.game_state != 'playing':
            return
        # Update bird
        self.bird.update()

        # Update pipes
        for pipe in self.pipes:
            pipe.update()

        # Remove off-screen pipes
        self.pipes = [pipe for pipe in self.pipes if not pipe.is_off_screen()]

        # Check for collisions
        self.handle_collisions()

        # Check for passing pipes to increment score
        for pipe in self.pipes:
            # If the pipe has just passed the bird
            if not hasattr(pipe, 'passed') and pipe.x + pipe.pipe_width < self.bird.rect.x:
                self.score += 1
                pipe.passed = True

    def handle_collisions(self):
        # Check collision with ground or ceiling
        if self.bird.rect.top <= 0 or self.bird.rect.bottom >= SCREEN_HEIGHT:
            self.game_over()
            return
        # Check collision with pipes
        for pipe in self.pipes:
            if pipe.collides_with(self.bird):
                self.game_over()
                return

    def game_over(self):
        self.game_state = 'game_over'
        pygame.time.set_timer(self.spawn_pipe_event, 0)

    def draw(self, surface):
        # Draw bird
        self.bird.draw(surface)
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(surface)
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        surface.blit(score_text, (10, 10))
        # Draw game over message
        if self.game_state == 'game_over':
            game_over_text = self.font.render("Game Over! Press Space to Restart", True, WHITE)
            rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            surface.blit(game_over_text, rect)
        elif self.game_state == 'menu':
            start_text = self.font.render("Press Space to Start", True, WHITE)
            rect = start_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            surface.blit(start_text, rect)

# Main game loop
def main():
    game_manager = GameManager()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game_manager.game_state == 'menu':
                        game_manager.start_game()
                    elif game_manager.game_state == 'playing':
                        game_manager.bird.flap()
                    elif game_manager.game_state == 'game_over':
                        game_manager.reset()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_manager.game_state == 'playing':
                    game_manager.bird.flap()
                elif game_manager.game_state == 'menu':
                    game_manager.start_game()
                elif game_manager.game_state == 'game_over':
                    game_manager.reset()

            elif event.type == game_manager.spawn_pipe_event:
                game_manager.spawn_pipe()

        # Update game entities
        if game_manager.game_state == 'playing':
            game_manager.update()

        # Render
        screen.fill(BLACK)
        game_manager.draw(screen)
        pygame.display.flip()

        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()