# flappy_bird.py

import pygame
import random

# Constants
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 600
FPS = 60
GRAVITY = 0.5
FLAP_STRENGTH = -10
PIPE_WIDTH = 80
PIPE_GAP_HEIGHT = 150
PIPE_SCROLL_SPEED = 3

# Bird class
class Bird:
    def __init__(self):
        self.position = [100, WINDOW_HEIGHT // 2]
        self.velocity = 0
        self.gravity = GRAVITY
        self.flap_strength = FLAP_STRENGTH

    def flap(self):
        self.velocity = self.flap_strength

    def update(self):
        self.velocity += self.gravity
        self.position[1] += self.velocity

    def draw(self, screen):
        pygame.draw.circle(screen, (255, 255, 0), (int(self.position[0]), int(self.position[1])), 15)

# Pipe class
class Pipe:
    def __init__(self, x):
        self.position = [x, random.randint(50, WINDOW_HEIGHT - PIPE_GAP_HEIGHT - 50)]
        self.scroll_speed = PIPE_SCROLL_SPEED

    def update(self):
        self.position[0] -= self.scroll_speed

    def draw(self, screen):
        # Draw top pipe
        pygame.draw.rect(screen, (0, 255, 0), (self.position[0], 0, PIPE_WIDTH, self.position[1]))
        # Draw bottom pipe
        pygame.draw.rect(screen, (0, 255, 0), (self.position[0], self.position[1] + PIPE_GAP_HEIGHT, PIPE_WIDTH, WINDOW_HEIGHT))

# GameManager class
class GameManager:
    def __init__(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.game_state = 'menu'
        self.spawn_pipe()

    def spawn_pipe(self):
        self.pipes.append(Pipe(WINDOW_WIDTH))

    def update(self):
        if self.game_state == 'playing':
            self.bird.update()
            for pipe in self.pipes:
                pipe.update()
            self.check_collision()
            self.update_score()
            # Remove off-screen pipes
            self.pipes = [pipe for pipe in self.pipes if pipe.position[0] > -PIPE_WIDTH]

            # Spawn new pipe
            if len(self.pipes) == 0 or self.pipes[-1].position[0] < WINDOW_WIDTH - 200:
                self.spawn_pipe()

    def check_collision(self):
        # Check collision with ground
        if self.bird.position[1] >= WINDOW_HEIGHT:
            self.game_state = 'game_over'
        # Check collision with pipes
        for pipe in self.pipes:
            if (pipe.position[0] < self.bird.position[0] + 15 < pipe.position[0] + PIPE_WIDTH) and \
               (self.bird.position[1] < pipe.position[1] or self.bird.position[1] > pipe.position[1] + PIPE_GAP_HEIGHT):
                self.game_state = 'game_over'

    def update_score(self):
        for pipe in self.pipes:
            if pipe.position[0] + PIPE_WIDTH < self.bird.position[0] and not hasattr(pipe, 'scored'):
                self.score += 1
                pipe.scored = True

    def reset_game(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.game_state = 'menu'
        self.spawn_pipe()

# Main game loop
def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    game_manager = GameManager()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and game_manager.game_state == 'playing':
                    game_manager.bird.flap()
                if event.key == pygame.K_RETURN and game_manager.game_state == 'menu':
                    game_manager.game_state = 'playing'
                if event.key == pygame.K_r and game_manager.game_state == 'game_over':
                    game_manager.reset_game()

        screen.fill((135, 206, 235))  # Sky color
        game_manager.update()

        if game_manager.game_state == 'playing':
            game_manager.bird.draw(screen)
            for pipe in game_manager.pipes:
                pipe.draw(screen)
            # Draw score
            font = pygame.font.Font(None, 36)
            score_text = font.render(str(game_manager.score), True, (255, 255, 255))
            screen.blit(score_text, (WINDOW_WIDTH // 2, 20))
        elif game_manager.game_state == 'menu':
            font = pygame.font.Font(None, 48)
            title_text = font.render("Flappy Bird", True, (255, 255, 255))
            start_text = font.render("Press Enter to Start", True, (255, 255, 255))
            screen.blit(title_text, (WINDOW_WIDTH // 2 - title_text.get_width() // 2, WINDOW_HEIGHT // 2 - 20))
            screen.blit(start_text, (WINDOW_WIDTH // 2 - start_text.get_width() // 2, WINDOW_HEIGHT // 2 + 20))
        elif game_manager.game_state == 'game_over':
            font = pygame.font.Font(None, 48)
            game_over_text = font.render("Game Over", True, (255, 0, 0))
            restart_text = font.render("Press R to Restart", True, (255, 255, 255))
            screen.blit(game_over_text, (WINDOW_WIDTH // 2 - game_over_text.get_width() // 2, WINDOW_HEIGHT // 2 - 20))
            screen.blit(restart_text, (WINDOW_WIDTH // 2 - restart_text.get_width() // 2, WINDOW_HEIGHT // 2 + 20))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()