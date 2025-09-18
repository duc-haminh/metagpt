import pygame
import random
from assets import Assets
from config import Config
from utils import UI

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((Config.WIDTH, Config.HEIGHT))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        self.assets = Assets()
        self.ui = UI()
        self.state = "start"
        self.bird = None
        self.pipes = []
        self.score_manager = None
        self.gravity = Config.GRAVITY
        self.score = 0
        self.pipe_speed = Config.PIPE_SPEED

    def start_game(self):
        self.bird = Bird()
        self.pipes = []
        self.score_manager = ScoreManager()
        self.score = 0
        self.pipe_speed = Config.PIPE_SPEED
        self.state = "playing"

    def game_over(self):
        self.state = "game_over"

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(Config.FPS)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if self.state == "start" and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.start_game()
            if self.state == "game_over" and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.start_game()
            if self.state == "playing":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.bird.flap()

    def update(self):
        if self.state == "playing":
            self.bird.update(self.gravity)
            self.update_pipes()
            self.check_collisions()
            self.score_manager.update(self.pipes, self.bird)

    def update_pipes(self):
        if random.randint(1, 100) < Config.PIPE_FREQUENCY:
            self.pipes.append(Pipe())
        for pipe in self.pipes:
            pipe.move(self.pipe_speed)

    def check_collisions(self):
        for pipe in self.pipes:
            if self.bird.check_collision(pipe):
                self.game_over()
        if self.bird.y > Config.HEIGHT - Config.GROUND_HEIGHT:
            self.game_over()

    def render(self):
        self.screen.fill(Config.BACKGROUND_COLOR)
        if self.state == "start":
            self.ui.draw_start_screen(self.screen)
        elif self.state == "playing":
            self.bird.draw(self.screen)
            for pipe in self.pipes:
                pipe.draw(self.screen)
            self.score_manager.display_score(self.screen, self.score)
        elif self.state == "game_over":
            self.ui.draw_game_over_screen(self.screen, self.score)
        pygame.display.flip()

class Bird:
    def __init__(self):
        self.x = Config.BIRD_X
        self.y = Config.BIRD_Y
        self.velocity = Config.BIRD_VELOCITY

    def flap(self):
        self.velocity = Config.FLAP_VELOCITY

    def update(self, gravity):
        self.velocity += gravity
        self.y += self.velocity

    def draw(self, screen):
        screen.blit(Assets.bird_image, (self.x, self.y))

    def check_collision(self, pipe):
        bird_rect = pygame.Rect(self.x, self.y, Assets.bird_image.get_width(), Assets.bird_image.get_height())
        if bird_rect.colliderect(pipe.get_rect()):
            return True
        return False

class Pipe:
    def __init__(self):
        self.x = Config.WIDTH
        self.height = random.randint(Config.PIPE_MIN_HEIGHT, Config.PIPE_MAX_HEIGHT)
        self.gap = Config.PIPE_GAP

    def move(self, speed):
        self.x -= speed

    def draw(self, screen):
        screen.blit(Assets.pipe_image, (self.x, self.height - Assets.pipe_image.get_height()))
        screen.blit(Assets.pipe_image, (self.x, self.height + self.gap))

    def get_rect(self):
        return pygame.Rect(self.x, 0, Assets.pipe_image.get_width(), self.height)

class ScoreManager:
    def __init__(self):
        self.score = 0

    def update(self, pipes, bird):
        for pipe in pipes:
            if pipe.x + Assets.pipe_image.get_width() < bird.x and not pipe.passed:
                self.score += 1
                pipe.passed = True

    def display_score(self, screen, score):
        font = pygame.font.SysFont("Arial", 30)
        score_surface = font.render(f"Score: {score}", True, Config.TEXT_COLOR)
        screen.blit(score_surface, (10, 10))