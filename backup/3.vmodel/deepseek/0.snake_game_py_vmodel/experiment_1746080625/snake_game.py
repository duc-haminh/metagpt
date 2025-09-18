# snake_game.py
import pygame
import random
import sys
from enum import Enum

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)

# Game states
class GameState(Enum):
    START = 0
    PLAY = 1
    PAUSE = 2
    GAME_OVER = 3

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class SnakeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 24)
        
        self.state = GameState.START
        self.prev_state = None
        self.direction = Direction.RIGHT
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.food = self._generate_food()
        self.score = 0
        self.high_score = 0
        self.food_value = 10
        self.difficulty = 1
        self.speed = FPS
        self.colors = {
            'background': BLACK,
            'snake': GREEN,
            'food': RED,
            'text': WHITE,
            'ui': BLUE
        }
        
    def _generate_food(self):
        while True:
            food = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if food not in self.snake:
                return food
    
    def _change_direction(self, new_direction):
        if (new_direction == Direction.UP and self.direction != Direction.DOWN) or \
           (new_direction == Direction.DOWN and self.direction != Direction.UP) or \
           (new_direction == Direction.LEFT and self.direction != Direction.RIGHT) or \
           (new_direction == Direction.RIGHT and self.direction != Direction.LEFT):
            self.direction = new_direction
    
    def _move_snake(self):
        head_x, head_y = self.snake[0]
        dir_x, dir_y = self.direction.value
        new_head = ((head_x + dir_x) % GRID_WIDTH, (head_y + dir_y) % GRID_HEIGHT)
        
        if new_head in self.snake[1:]:
            self.state = GameState.GAME_OVER
            return
        
        self.snake.insert(0, new_head)
        
        if new_head == self.food:
            self.score += self.food_value * self.difficulty
            self.high_score = max(self.score, self.high_score)
            self.difficulty = 1 + (self.score // 50) * 0.1
            self.speed = FPS + (self.score // 10)
            self.food = self._generate_food()
        else:
            self.snake.pop()
    
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.START and event.key == pygame.K_RETURN:
                    self.state = GameState.PLAY
                elif self.state == GameState.PLAY:
                    if event.key == pygame.K_UP:
                        self._change_direction(Direction.UP)
                    elif event.key == pygame.K_DOWN:
                        self._change_direction(Direction.DOWN)
                    elif event.key == pygame.K_LEFT:
                        self._change_direction(Direction.LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self._change_direction(Direction.RIGHT)
                    elif event.key == pygame.K_p:
                        self.prev_state = self.state
                        self.state = GameState.PAUSE
                elif self.state == GameState.PAUSE and event.key == pygame.K_p:
                    self.state = self.prev_state
                elif self.state == GameState.GAME_OVER and event.key == pygame.K_RETURN:
                    self._reset_game()
    
    def _reset_game(self):
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = Direction.RIGHT
        self.food = self._generate_food()
        self.score = 0
        self.difficulty = 1
        self.speed = FPS
        self.state = GameState.PLAY
    
    def _render(self):
        self.screen.fill(self.colors['background'])
        
        if self.state == GameState.START:
            self._render_start_screen()
        elif self.state == GameState.PLAY or self.state == GameState.PAUSE:
            self._render_game()
            if self.state == GameState.PAUSE:
                self._render_pause_screen()
        elif self.state == GameState.GAME_OVER:
            self._render_game()
            self._render_game_over()
        
        self._render_ui()
        pygame.display.update()
    
    def _render_game(self):
        for segment in self.snake:
            rect = pygame.Rect(segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(self.screen, self.colors['snake'], rect)
        
        food_rect = pygame.Rect(self.food[0] * GRID_SIZE, self.food[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(self.screen, self.colors['food'], food_rect)
    
    def _render_start_screen(self):
        title = self.font.render("SNAKE GAME", True, self.colors['text'])
        instruction = self.font.render("Press ENTER to Start", True, self.colors['text'])
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT // 2))
    
    def _render_pause_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        pause_text = self.font.render("PAUSED - Press P to Resume", True, self.colors['text'])
        self.screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, SCREEN_HEIGHT // 2))
    
    def _render_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        game_over = self.font.render("GAME OVER", True, self.colors['text'])
        score_text = self.font.render(f"Score: {self.score}", True, self.colors['text'])
        restart = self.font.render("Press ENTER to Restart", True, self.colors['text'])
        self.screen.blit(game_over, (SCREEN_WIDTH // 2 - game_over.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, SCREEN_HEIGHT // 2 + 50))
    
    def _render_ui(self):
        score_text = self.font.render(f"Score: {self.score}", True, self.colors['text'])
        high_score_text = self.font.render(f"High Score: {self.high_score}", True, self.colors['text'])
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(high_score_text, (10, 40))
    
    def run(self):
        while True:
            self._handle_events()
            
            if self.state == GameState.PLAY:
                self._move_snake()
            
            self._render()
            self.clock.tick(self.speed)

if __name__ == "__main__":
    game = SnakeGame()
    game.run()