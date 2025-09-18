# snake_game.py
import pygame
import random
import sys
from enum import Enum, auto
from pygame.math import Vector2

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
FPS = 10
INITIAL_SNAKE_LENGTH = 3

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

class GameState(Enum):
    START = auto()
    RUNNING = auto()
    PAUSED = auto()
    GAME_OVER = auto()

class SnakeController:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.body = [Vector2(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        for i in range(1, INITIAL_SNAKE_LENGTH):
            self.body.append(Vector2(self.body[0].x - i, self.body[0].y))
        self.direction = Vector2(1, 0)
        self.growth_pending = False
        
    def change_direction(self, new_direction):
        # Prevent 180-degree turns
        if (new_direction.x * -1, new_direction.y * -1) != (self.direction.x, self.direction.y):
            self.direction = new_direction
            
    def move(self):
        new_head = self.body[0] + self.direction
        self.body.insert(0, new_head)
        if not self.growth_pending:
            self.body.pop()
        else:
            self.growth_pending = False
            
    def grow(self):
        self.growth_pending = True

class FoodGenerator:
    def __init__(self):
        self.position = Vector2(0, 0)
        self.grid_size = (GRID_WIDTH, GRID_HEIGHT)
        self.generate()
        
    def generate(self, snake_body=None):
        if snake_body is None:
            snake_body = []
        while True:
            x = random.randint(0, self.grid_size[0] - 1)
            y = random.randint(0, self.grid_size[1] - 1)
            candidate = Vector2(x, y)
            if candidate not in snake_body:
                self.position = candidate
                break
                
    def check_position(self, position, snake_body):
        return position not in snake_body

class CollisionDetector:
    @staticmethod
    def check_food(snake_head, food_position):
        return snake_head == food_position
        
    @staticmethod
    def check_wall(snake_head):
        return (snake_head.x < 0 or snake_head.x >= GRID_WIDTH or
                snake_head.y < 0 or snake_head.y >= GRID_HEIGHT)
                
    @staticmethod
    def check_self(snake_head, snake_body):
        return snake_head in snake_body[1:]

class ScoreManager:
    def __init__(self):
        self.current_score = 0
        self.high_score = 0
        
    def increment(self, points=1):
        self.current_score += points
        self.update_high_score()
        
    def reset(self):
        self.current_score = 0
        
    def update_high_score(self):
        if self.current_score > self.high_score:
            self.high_score = self.current_score

class UIRenderer:
    def __init__(self, screen):
        self.screen = screen
        self.colors = {
            'snake': GREEN,
            'food': RED,
            'background': BLACK,
            'text': WHITE
        }
        self.fonts = {
            'score': pygame.font.SysFont('Arial', 24),
            'message': pygame.font.SysFont('Arial', 36)
        }
        
    def draw_snake(self, snake_body):
        for segment in snake_body:
            rect = pygame.Rect(segment.x * GRID_SIZE, segment.y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(self.screen, self.colors['snake'], rect)
            pygame.draw.rect(self.screen, BLACK, rect, 1)  # Border
            
    def draw_food(self, food_position):
        center = (food_position.x * GRID_SIZE + GRID_SIZE // 2, 
                  food_position.y * GRID_SIZE + GRID_SIZE // 2)
        pygame.draw.circle(self.screen, self.colors['food'], center, GRID_SIZE // 2)
        
    def draw_score(self, current_score, high_score):
        score_text = f"Score: {current_score} | High: {high_score}"
        score_surface = self.fonts['score'].render(score_text, True, self.colors['text'])
        score_rect = score_surface.get_rect(center=(SCREEN_WIDTH // 2, 20))
        self.screen.blit(score_surface, score_rect)
        
    def draw_message(self, message):
        message_surface = self.fonts['message'].render(message, True, self.colors['text'])
        message_rect = message_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(message_surface, message_rect)

class GameLoop:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Snake Game')
        self.clock = pygame.time.Clock()
        self.fps = FPS
        self.game_state = GameState.START
        
        self.snake = SnakeController()
        self.food = FoodGenerator()
        self.collision = CollisionDetector()
        self.score = ScoreManager()
        self.ui = UIRenderer(self.screen)
        
    def process_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if self.game_state == GameState.START or self.game_state == GameState.GAME_OVER:
                    if event.key == pygame.K_RETURN:
                        self.start_game()
                        
                elif self.game_state == GameState.RUNNING:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction(Vector2(0, -1))
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction(Vector2(0, 1))
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction(Vector2(-1, 0))
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction(Vector2(1, 0))
                    elif event.key == pygame.K_SPACE:
                        self.pause_game()
                        
                elif self.game_state == GameState.PAUSED:
                    if event.key == pygame.K_SPACE:
                        self.pause_game()
                        
    def update(self):
        if self.game_state != GameState.RUNNING:
            return
            
        # Move snake
        self.snake.move()
        
        # Check food collision
        if self.collision.check_food(self.snake.body[0], self.food.position):
            self.snake.grow()
            self.food.generate(self.snake.body)
            self.score.increment()
            # Increase speed slightly as score goes up
            self.fps = FPS + self.score.current_score // 5
            
        # Check wall/self collision
        if (self.collision.check_wall(self.snake.body[0]) or 
            self.collision.check_self(self.snake.body[0], self.snake.body)):
            self.end_game()
            
    def render(self):
        self.screen.fill(BLACK)
        
        # Draw game elements
        self.ui.draw_snake(self.snake.body)
        self.ui.draw_food(self.food.position)
        self.ui.draw_score(self.score.current_score, self.score.high_score)
        
        # Draw state-specific messages
        if self.game_state == GameState.START:
            self.ui.draw_message("Press ENTER to start")
        elif self.game_state == GameState.PAUSED:
            self.ui.draw_message("PAUSED - Press SPACE to continue")
        elif self.game_state == GameState.GAME_OVER:
            self.ui.draw_message("GAME OVER - Press ENTER to restart")
            
        pygame.display.update()
        
    def run(self):
        while True:
            self.process_input()
            self.update()
            self.render()
            self.clock.tick(self.fps)
            
    def start_game(self):
        self.snake.reset()
        self.food.generate()
        self.score.reset()
        self.fps = FPS
        self.game_state = GameState.RUNNING
        
    def pause_game(self):
        if self.game_state == GameState.RUNNING:
            self.game_state = GameState.PAUSED
        elif self.game_state == GameState.PAUSED:
            self.game_state = GameState.RUNNING
            
    def end_game(self):
        self.game_state = GameState.GAME_OVER
        self.score.update_high_score()

if __name__ == "__main__":
    game = GameLoop()
    game.run()