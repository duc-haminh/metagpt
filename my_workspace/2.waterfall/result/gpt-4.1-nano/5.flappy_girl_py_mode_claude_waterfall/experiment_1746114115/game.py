import pygame
import random
from assets import Assets
from config import SCREEN_WIDTH, SCREEN_HEIGHT, GRAVITY, PIPE_SPEED, PIPE_GAP, PIPE_WIDTH, PIPE_DISTANCE, MAX_PIPE_GAP, MIN_PIPE_GAP, DIFFICULTY_INCREMENT_SCORE

class Game:
    def __init__(self, screen, assets):
        self.screen = screen
        self.assets = assets
        self.state_manager = StateManager(self)
        self.score = 0
        self.font = pygame.font.SysFont("Arial", 32)
        self.reset()

    def reset(self):
        self.bird = Bird(self.assets.bird_image, SCREEN_WIDTH//4, SCREEN_HEIGHT//2)
        self.pipes = []
        self.spawn_pipe_timer = 0
        self.score = 0
        self.pipe_speed = PIPE_SPEED
        self.pipe_gap = PIPE_GAP
        self.difficulty_level = 1
        self.state_manager.change_state(StartState(self))
        self.background_x = 0

    def handle_event(self, event):
        self.state_manager.handle_event(event)

    def update(self):
        self.state_manager.update()
        # Parallax background movement
        self.background_x -= 1
        if self.background_x <= -self.assets.background.get_width():
            self.background_x = 0

    def render(self):
        # Draw background with parallax
        self.screen.blit(self.assets.background, (self.background_x, 0))
        self.screen.blit(self.assets.background, (self.background_x + self.assets.background.get_width(), 0))
        self.state_manager.render()

    def increase_score(self):
        self.score += 1
        self.assets.sound_system.play_score()
        # Increase difficulty
        if self.score % DIFFICULTY_INCREMENT_SCORE == 0:
            self.pipe_speed += 0.5
            self.pipe_gap = max(100, self.pipe_gap - 10)

    def game_over(self):
        self.assets.sound_system.play_game_over()
        self.state_manager.change_state(GameOverState(self))

class State:
    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def render(self):
        pass

class StartState(State):
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.game.state_manager.change_state(PlayingState(self.game))
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.game.state_manager.change_state(PlayingState(self.game))

    def render(self):
        # Draw main menu
        font = pygame.font.SysFont("Arial", 48)
        text = font.render("Flappy Bird", True, (255, 255, 255))
        start_text = font.render("Press SPACE or Click to Start", True, (255, 255, 255))
        self.game.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//3))
        self.game.screen.blit(start_text, (SCREEN_WIDTH//2 - start_text.get_width()//2, SCREEN_HEIGHT//2))

class PlayingState(State):
    def __init__(self, game):
        super().__init__(game)
        self.spawn_pipe_timer = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.game.bird.flap()
            self.game.assets.sound_system.play_flap()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.game.bird.flap()
            self.game.assets.sound_system.play_flap()

    def update(self):
        self.game.bird.update()
        # Generate pipes
        self.spawn_pipe_timer += 1
        if self.spawn_pipe_timer >= PIPE_DISTANCE:
            self.spawn_pipe()
            self.spawn_pipe_timer = 0
        # Update pipes
        for pipe in self.game.pipes:
            pipe.update(self.game.pipe_speed)
        # Remove off-screen pipes
        self.game.pipes = [p for p in self.game.pipes if p.x + PIPE_WIDTH > 0]
        # Check collisions
        for pipe in self.game.pipes:
            if pipe.collide(self.game.bird):
                self.game.game_over()
        if self.game.bird.y >= SCREEN_HEIGHT - self.game.assets.ground.get_height():
            self.game.game_over()
        if self.game.bird.y <= 0:
            self.game.bird.y = 0
        # Check for passing pipes to increment score
        for pipe in self.game.pipes:
            if not hasattr(pipe, 'scored') and pipe.x + PIPE_WIDTH < self.game.bird.x:
                pipe.scored = True
                self.game.increase_score()

    def spawn_pipe(self):
        gap_y = random.randint(100, SCREEN_HEIGHT - 100 - self.game.pipe_gap)
        top_pipe = Pipe(self.game.assets.pipe_image, SCREEN_WIDTH, 0, gap_y - self.game.assets.pipe_image.get_height())
        bottom_pipe = Pipe(self.game.assets.pipe_image, SCREEN_WIDTH, gap_y + self.game.pipe_gap)
        self.game.pipes.append(top_pipe)
        self.game.pipes.append(bottom_pipe)

    def render(self):
        # Draw bird
        self.game.bird.render(self.game.screen)
        # Draw pipes
        for pipe in self.game.pipes:
            pipe.render(self.game.screen)
        # Draw score
        score_text = self.game.font.render(f"Score: {self.game.score}", True, (255, 255, 255))
        self.game.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 10))

class GameOverState(State):
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.game.reset()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.game.reset()

    def render(self):
        # Draw game over screen
        font = pygame.font.SysFont("Arial", 48)
        text = font.render("Game Over", True, (255, 0, 0))
        score_text = font.render(f"Score: {self.game.score}", True, (255, 255, 255))
        restart_text = font.render("Press SPACE or Click to Restart", True, (255, 255, 255))
        self.game.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//3))
        self.game.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//3 + 60))
        self.game.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2))

class StateManager:
    def __init__(self, game):
        self.game = game
        self.current_state = None

    def change_state(self, new_state):
        self.current_state = new_state

    def handle_event(self, event):
        if self.current_state:
            self.current_state.handle_event(event)

    def update(self):
        if self.current_state:
            self.current_state.update()

    def render(self):
        if self.current_state:
            self.current_state.render()

class Bird:
    def __init__(self, image, x, y):
        self.image = image
        self.x = x
        self.y = y
        self.velocity = 0
        self.rect = self.image.get_rect(center=(self.x, self.y))
        self.width = self.image.get_width()
        self.height = self.image.get_height()

    def flap(self):
        self.velocity = -8

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity
        self.rect.center = (self.x, self.y)

    def render(self, screen):
        screen.blit(self.image, self.rect)

class Pipe:
    def __init__(self, image, x, y, y_offset=0):
        self.image = image
        self.x = x
        self.y = y + y_offset
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        self.scored = False

    def update(self, speed):
        self.x -= speed
        self.rect.topleft = (self.x, self.y)

    def render(self, screen):
        screen.blit(self.image, self.rect)

    def collide(self, bird):
        return self.rect.colliderect(bird.rect)

# Constants for SCREEN_WIDTH and SCREEN_HEIGHT are imported from config
from config import SCREEN_WIDTH, SCREEN_HEIGHT