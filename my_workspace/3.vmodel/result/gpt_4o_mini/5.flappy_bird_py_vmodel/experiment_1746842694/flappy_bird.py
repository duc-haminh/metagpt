# flappy_bird.py
import pygame
import random

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BIRD_WIDTH = 34
BIRD_HEIGHT = 24
PIPE_WIDTH = 80
PIPE_GAP = 150
GRAVITY = 0.5
FLAP_STRENGTH = -10
PIPE_SPEED = 5
FPS = 60

# Data Structures
class Bird:
    def __init__(self):
        self.position = pygame.Vector2(100, SCREEN_HEIGHT // 2)
        self.velocity = 0

class Pipe:
    def __init__(self, x, height):
        self.x = x
        self.height = height
        self.top = height
        self.bottom = SCREEN_HEIGHT - height - PIPE_GAP

class GameState:
    def __init__(self):
        self.is_running = True
        self.score = 0
        self.bird = Bird()
        self.pipes = []

# Game Components
class BirdController:
    def __init__(self, bird):
        self.bird = bird

    def flap(self):
        self.bird.velocity = FLAP_STRENGTH

    def update(self):
        self.bird.velocity += GRAVITY
        self.bird.position.y += self.bird.velocity

    def draw(self, screen):
        bird_image = pygame.Surface((BIRD_WIDTH, BIRD_HEIGHT))
        bird_image.fill((255, 255, 0))  # Yellow bird
        screen.blit(bird_image, self.bird.position)

    def check_collision(self, pipes):
        if self.bird.position.y > SCREEN_HEIGHT or self.bird.position.y < 0:
            return True
        for pipe in pipes:
            if (self.bird.position.x + BIRD_WIDTH > pipe.x and
                self.bird.position.x < pipe.x + PIPE_WIDTH):
                if self.bird.position.y < pipe.top or self.bird.position.y + BIRD_HEIGHT > pipe.bottom:
                    return True
        return False

class PipeGenerator:
    def __init__(self):
        self.pipes = []

    def generate(self):
        height = random.randint(100, 400)
        new_pipe = Pipe(SCREEN_WIDTH, height)
        self.pipes.append(new_pipe)

    def scroll(self):
        for pipe in self.pipes:
            pipe.x -= PIPE_SPEED
        self.pipes = [pipe for pipe in self.pipes if pipe.x + PIPE_WIDTH > 0]

    def draw(self, screen):
        for pipe in self.pipes:
            pygame.draw.rect(screen, (0, 255, 0), (pipe.x, 0, PIPE_WIDTH, pipe.top))
            pygame.draw.rect(screen, (0, 255, 0), (pipe.x, pipe.bottom, PIPE_WIDTH, SCREEN_HEIGHT))

class ScoreManager:
    def __init__(self):
        self.score = 0

    def increment(self):
        self.score += 1

    def display(self, screen):
        font = pygame.font.Font(None, 36)
        score_surface = font.render(str(self.score), True, (255, 255, 255))
        screen.blit(score_surface, (SCREEN_WIDTH // 2, 20))

class UIRenderer:
    def draw_background(self, screen):
        screen.fill((135, 206, 235))  # Sky blue

    def draw_game_over(self, screen):
        font = pygame.font.Font(None, 74)
        game_over_surface = font.render("Game Over", True, (255, 0, 0))
        screen.blit(game_over_surface, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 50))

# Main Game Class
class Game:
    def __init__(self):
        self.state = GameState()
        self.bird_controller = BirdController(self.state.bird)
        self.pipe_generator = PipeGenerator()
        self.score_manager = ScoreManager()
        self.ui_renderer = UIRenderer()

    def start(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.pipe_timer = 0

    def update(self):
        self.bird_controller.update()
        self.pipe_generator.scroll()
        self.pipe_timer += 1

        if self.pipe_timer > 60:  # Generate a pipe every second
            self.pipe_generator.generate()
            self.pipe_timer = 0

        if self.bird_controller.check_collision(self.pipe_generator.pipes):
            self.state.is_running = False

        for pipe in self.pipe_generator.pipes:
            if pipe.x + PIPE_WIDTH < self.state.bird.position.x and not hasattr(pipe, 'scored'):
                self.score_manager.increment()
                pipe.scored = True

    def render(self):
        self.ui_renderer.draw_background(self.screen)
        self.bird_controller.draw(self.screen)
        self.pipe_generator.draw(self.screen)
        self.score_manager.display(self.screen)

        if not self.state.is_running:
            self.ui_renderer.draw_game_over(self.screen)

        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.state.is_running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.state.is_running:
                    self.bird_controller.flap()
                if event.key == pygame.K_r and not self.state.is_running:
                    self.reset()

    def reset(self):
        self.state = GameState()
        self.bird_controller = BirdController(self.state.bird)
        self.pipe_generator = PipeGenerator()
        self.score_manager = ScoreManager()

    def run(self):
        while self.state.is_running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.start()
    game.run()
    pygame.quit()